"""Wiersz poleceń: python -m asr_bench <polecenie> [opcje]

  validate     sprawdza zbiór testowy (nazwy, oznaczenia, audio) i podaje statystyki
  prepare      konwertuje nagrania do WAV 16 kHz mono 16 bit i raportuje poziomy
  transcribe   uruchamia wybrany system ASR na zbiorze i zapisuje wyniki z czasami
  gpu-check    sprawdza, czy Whisper i Parakeet widzą kartę NVIDIA (profil gpu)
  evaluate     liczy wszystkie kryteria, ocenę ważoną i generuje raport oraz tabele LaTeX
  pdf          kompiluje sprawozdanie (sprawozdanie/sprawozdanie.tex) do PDF
  aws-vocab    tworzy słownik custom vocabulary w Amazon Transcribe z pliku podpowiedzi
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path

from .config import load_config

_INVISIBLE = re.compile(r"[\u200b-\u200f\u2060\ufeff]")


def clean_stem(stem: str) -> str:
    """Nazwa bez niewidocznych znaków (np. spacji o zerowej szerokości z kopiowania)."""
    return _INVISIBLE.sub("", stem).strip()


def cmd_validate(cfg, args) -> int:
    from .dataset import dataset_stats, load_dataset
    from .normalize import Normalizer

    ds = load_dataset(cfg, Normalizer.from_config(cfg.section("normalization")))
    for w in ds.warnings:
        print(f"UWAGA  {w}")
    for e in ds.errors:
        print(f"BŁĄD   {e}")
    stats = dataset_stats(ds)
    print(json.dumps(stats, ensure_ascii=False, indent=2))
    cfg.results_dir.mkdir(parents=True, exist_ok=True)
    (cfg.results_dir / "zbior_statystyki.json").write_text(
        json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf-8")
    return 1 if ds.errors else 0


def cmd_prepare(cfg, args) -> int:
    from .audio import level_report, load_any, write_wav
    from .dataset import AUDIO_EXT, parse_id

    src, dst = Path(args.input), cfg.path("dataset", "audio_dir")
    # Nagrania mogą leżeć w podfolderach uczestników.
    files = sorted(p for p in src.rglob("*") if p.suffix.lower() in AUDIO_EXT)
    rows = []
    for p in files:
        uid = clean_stem(p.stem)
        if not parse_id(uid):
            print(f"POMIJAM {p.name}: nazwa niezgodna z konwencją")
            continue
        data = load_any(p)
        write_wav(dst / f"{uid}.wav", data)
        rep = level_report(data)
        flags = []
        if rep["clipped_pct"] > 0.1:
            flags.append("przesterowanie")
        if rep["rms_dbfs"] < -40:
            flags.append("bardzo cicho")
        rows.append({"id": uid, **{k: round(v, 2) for k, v in rep.items()}, "uwagi": ", ".join(flags)})
        print(f"{uid}: {rep['duration_s']:.1f} s, RMS {rep['rms_dbfs']:.1f} dBFS {' '.join(flags)}")
    if rows:
        cfg.results_dir.mkdir(parents=True, exist_ok=True)
        with open(cfg.results_dir / "poziomy_nagran.csv", "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]), delimiter=";")
            w.writeheader()
            w.writerows(rows)
        write_acoustic_metadata(cfg, rows)
    print(f"Przekonwertowano {len(rows)} plików do {dst}")
    return 0


def write_acoustic_metadata(cfg, rows: list[dict], margin_db: float = 5.0) -> None:
    """Warunki akustyczne z pomiaru: nagranie HAL jest zakłócone, jeśli jego szacowany SNR
    jest o ponad `margin_db` niższy od mediany pozostałych nagrań tej samej osoby."""
    import statistics

    from .dataset import _read_metadata, parse_id

    path = cfg.path("dataset", "metadata")
    old = _read_metadata(path) if path.exists() else {}
    snr = {r["id"]: r["snr_est_db"] for r in rows}
    flags = {r["id"]: r["uwagi"] for r in rows}
    out = []
    for uid in sorted(snr):
        speaker, category = parse_id(uid)
        meta = dict(old.get(uid, {}))
        note = flags[uid]
        acoustic = "czyste"
        if category == "HAL":
            others = [v for k, v in snr.items() if k != uid and parse_id(k)[0] == speaker
                      and parse_id(k)[1] != "HAL"]
            ref = statistics.median(others) if others else None
            if ref is None or snr[uid] < ref - margin_db:
                acoustic = "zaklocone"
            else:
                note = "; ".join(filter(None, [note, f"nagranie HAL bez wyraźnego hałasu "
                                               f"(SNR {snr[uid]:.0f} dB, pozostałe {ref:.0f} dB)"]))
        out.append({"id": uid, "acoustic": acoustic, "snr_est_db": f"{snr[uid]:.1f}",
                    "interface": meta.get("interface", ""), "notes": note})
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["id", "acoustic", "snr_est_db", "interface", "notes"])
        w.writeheader()
        w.writerows(out)
    noisy = sum(r["acoustic"] == "zaklocone" for r in out)
    print(f"Warunki akustyczne: {noisy} zakłóconych, {len(out) - noisy} czystych -> {path}")


def cmd_transcribe(cfg, args) -> int:
    from .run import run_transcription

    names = cfg.systems if args.system == "all" else [args.system]
    # wariant domyślny: base / hints, a z profilem: gpu / gpu-hints
    variant = args.variant or "-".join(filter(None, [args.profile, "hints" if args.hints else None])) \
        or "base"
    ids = args.ids
    if args.domain:  # nagrania mówców z [domain] (podzbiór motoryzacyjny)
        speakers = set(cfg.section("domain").get("speakers", []))
        ids = [i for i in (ids or []) if i.split("-")[0] in speakers] if ids else \
            [f"{s}-{k}" for s in sorted(speakers) for k in range(1, 6)]
    for name in names:
        run_transcription(cfg, name, variant, use_hints=args.hints, ids=ids, limit=args.limit,
                          force=args.force, warmup=not args.no_warmup, profile=args.profile)
    return 0


def cmd_gpu_check(cfg, args) -> int:
    """Czy karta NVIDIA jest widoczna dla CTranslate2 (Whisper) i onnxruntime (Parakeet)."""
    from .run import library_versions, nvidia_gpu
    from .systems.base import add_nvidia_dll_dirs

    ok = True
    gpu = nvidia_gpu()
    print(f"karta (nvidia-smi): {gpu or 'nie znaleziono — zainstaluj sterownik NVIDIA'}")
    if gpu and isinstance(gpu.get("memory_mib"), int) and gpu["memory_mib"] < 5000:
        print("  uwaga: mniej niż 5 GB VRAM — Whisper w int8_float16 (profil gpu), "
              "systemy uruchamiaj osobno, nie `--system all`")
    dirs = add_nvidia_dll_dirs()
    print(f"biblioteki CUDA z pip (nvidia-*): {len(dirs)} katalogów")
    libs = library_versions()
    print(f"pakiety: {libs}")
    if "onnxruntime" in libs and "onnxruntime-gpu" in libs:
        ok = False
        print("  BŁĄD: zainstalowane jednocześnie onnxruntime i onnxruntime-gpu (ten sam moduł) — "
              "pip uninstall -y onnxruntime; pip install --force-reinstall --no-deps onnxruntime-gpu")
    try:
        import ctranslate2

        n = ctranslate2.get_cuda_device_count()
        types = sorted(ctranslate2.get_supported_compute_types("cuda")) if n else []
        print(f"CTranslate2 (Whisper): urządzeń CUDA {n}, typy obliczeń {types}")
        want = cfg.system("whisper", "gpu").get("compute_type")
        if not n or want not in types:
            ok = False
            print(f"  BŁĄD: profil gpu wymaga CUDA i typu {want}")
    except ImportError:
        ok = False
        print("CTranslate2: brak pakietu (pip install faster-whisper)")
    try:
        import onnxruntime as rt

        if hasattr(rt, "preload_dlls"):
            try:
                rt.preload_dlls()
            except Exception as e:  # brak cuDNN/CUDA — pokaże się niżej jako brak dostawcy
                print(f"  onnxruntime.preload_dlls: {e!r}")
        providers = rt.get_available_providers()
        print(f"onnxruntime (Parakeet): {providers}")
        if "CUDAExecutionProvider" not in providers:
            ok = False
            print("  BŁĄD: brak CUDAExecutionProvider (pip uninstall onnxruntime; "
                  "pip install onnxruntime-gpu)")
    except ImportError:
        ok = False
        print("onnxruntime: brak pakietu (pip install \"onnx-asr[gpu,hub]\")")
    print("OK — można uruchomić `transcribe --profile gpu`" if ok else
          "Środowisko niegotowe — patrz README.md, „Pomiar na GPU”.")
    return 0 if ok else 1


def cmd_evaluate(cfg, args) -> int:
    from .evaluate import evaluate_all, write_outputs

    result = evaluate_all(cfg)
    paths = write_outputs(result, cfg.results_dir)
    for s in result["systems"]:
        o = s.metrics["overall"]
        total = "—" if s.total is None else f"{100 * s.total:.1f}"
        print(f"{s.name:>12}: WER {100 * (o['WER'] or 0):5.1f}%  CER {100 * (o['CER'] or 0):5.1f}%  "
              f"ocena {total}")
    for k, p in paths.items():
        print(f"{k}: {p}")
    return cmd_pdf(cfg, args) if args.pdf else 0


def cmd_pdf(cfg, args) -> int:
    import shutil
    import subprocess

    tex_dir = cfg.base / "sprawozdanie"
    if not (cfg.results_dir / "latex" / "makra.tex").exists():
        print("Brak results/latex — najpierw uruchom `evaluate`.")
        return 1
    # latexmk czyta ustawienia (LuaLaTeX, katalog pomocniczy) z sprawozdanie/latexmkrc.
    # latexmk to skrypt Perla — MiKTeX instaluje latexmk.exe także bez Perla, który wtedy nie działa.
    if shutil.which("latexmk") and shutil.which("perl"):
        cmd = ["latexmk", "-r", "latexmkrc", "sprawozdanie.tex"]
        runs = [cmd]
    elif shutil.which("lualatex"):
        # -aux-directory (MiKTeX): pliki pomocnicze w build/ jak w latexmkrc, PDF obok .tex
        cmd = ["lualatex", "-interaction=nonstopmode", "-halt-on-error", "-file-line-error",
               "-aux-directory=build", "sprawozdanie.tex"]
        runs = [cmd, cmd]  # drugi przebieg: spis treści i odwołania
    else:
        print("Brak latexmk i lualatex w PATH — zainstaluj dystrybucję LaTeX (np. MiKTeX).")
        return 1
    for run in runs:
        done = subprocess.run(run, cwd=tex_dir)
        if done.returncode:
            print(f"Kompilacja nieudana (kod {done.returncode}) — szczegóły w sprawozdanie/build/*.log")
            return done.returncode
    print(f"pdf: {tex_dir / 'sprawozdanie.pdf'}")
    return 0


def cmd_aws_vocab(cfg, args) -> int:
    import boto3

    from .run import read_hints

    sys_cfg = cfg.system(args.system)
    phrases = read_hints(cfg.path("dataset", "hints_file"))
    # Custom vocabulary: frazy wielowyrazowe łączy się myślnikami, bez interpunkcji.
    # Zestaw znaków dla pl-PL to małe litery (bez cyfr i wielkich liter): frazy zapisujemy
    # małymi literami, a frazy z cyframi pomijamy (liczby trzeba by zapisać słownie).
    with_digits = [p for p in phrases if any(c.isdigit() for c in p)]
    if with_digits:
        print(f"Pomijam frazy z cyframi (niedozwolone w custom vocabulary): {', '.join(with_digits)}")
    entries = sorted({"-".join(p.replace(".", "").replace(",", "").lower().split())
                      for p in phrases if p not in with_digits})
    client = boto3.client("transcribe", region_name=sys_cfg.get("region", "eu-central-1"))
    name = args.name or sys_cfg.get("vocabulary_name") or "asr-bench-pl"
    params = {"VocabularyName": name, "LanguageCode": sys_cfg.get("language", "pl-PL"),
              "Phrases": entries}
    try:
        client.get_vocabulary(VocabularyName=name)
        client.update_vocabulary(**params)  # np. ponownie po odrzuceniu przez walidację
        action = "Zaktualizowano"
    except client.exceptions.NotFoundException:
        client.create_vocabulary(**params)
        action = "Utworzono"
    except client.exceptions.BadRequestException as e:
        if "couldn't be found" not in str(e) and "not found" not in str(e).lower():
            raise
        client.create_vocabulary(**params)
        action = "Utworzono"
    print(f"{action} słownik {name} ({len(entries)} fraz). Status (PENDING -> READY) sprawdź "
          f"w konsoli AWS; wpisz vocabulary_name = \"{name}\" w [systems.{args.system}].")
    return 0


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(prog="asr_bench", description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--config", help="ścieżka do config.toml")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("validate")
    p = sub.add_parser("prepare")
    p.add_argument("--input", required=True, help="katalog z surowymi nagraniami")
    p = sub.add_parser("transcribe")
    p.add_argument("--system", required=True, help="nazwa z [systems] albo „all”")
    p.add_argument("--variant", help="nazwa wariantu wyników (domyślnie base / hints)")
    p.add_argument("--hints", action="store_true", help="użyj podpowiedzi słownictwa")
    p.add_argument("--ids", nargs="+", help="tylko wskazane nagrania")
    p.add_argument("--domain", action="store_true",
                   help="tylko podzbiór dziedzinowy z [domain] (np. wariant z podpowiedziami)")
    p.add_argument("--limit", type=int)
    p.add_argument("--force", action="store_true", help="usuń poprzednie wyniki wariantu")
    p.add_argument("--no-warmup", action="store_true")
    p.add_argument("--profile", help="profil z [systems.<nazwa>.profiles], np. gpu")
    sub.add_parser("gpu-check")
    p = sub.add_parser("evaluate")
    p.add_argument("--pdf", action="store_true", help="po ewaluacji skompiluj sprawozdanie do PDF")
    sub.add_parser("pdf")
    p = sub.add_parser("aws-vocab")
    p.add_argument("--system", default="amazon")
    p.add_argument("--name")

    args = parser.parse_args(argv)
    cfg = load_config(args.config)
    handler = {"validate": cmd_validate, "prepare": cmd_prepare,
               "transcribe": cmd_transcribe, "evaluate": cmd_evaluate, "pdf": cmd_pdf,
               "aws-vocab": cmd_aws_vocab, "gpu-check": cmd_gpu_check}[args.cmd]
    return handler(cfg, args)


if __name__ == "__main__":
    raise SystemExit(main())
