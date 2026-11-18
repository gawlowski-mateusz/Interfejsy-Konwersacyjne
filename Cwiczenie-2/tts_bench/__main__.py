"""Wiersz poleceń: python -m tts_bench <polecenie> [opcje]

  validate      sprawdza zbiór tekstów (nazwy, kodowanie) i podaje statystyki
  synthesize    generuje mowę wybranym systemem dla wszystkich tekstów i mierzy czas
  prepare-test  tworzy zanonimizowany zestaw odsłuchowy (30 tekstów × systemy) z formularzem
  asr-check     transkrybuje zsyntezowaną mowę (Google Chirp 3) — pomocnicza miara zrozumiałości
  evaluate      liczy wyniki (czasy, miary obiektywne, oceny odsłuchowe) i generuje raport oraz LaTeX
  pdf           kompiluje sprawozdanie (sprawozdanie/sprawozdanie.tex) do PDF
"""

from __future__ import annotations

import argparse
import json
import sys

from .config import load_config


def cmd_validate(cfg, args) -> int:
    from .dataset import dataset_stats, evaluation_subset, load_dataset

    ds = load_dataset(cfg)
    for w in ds.warnings:
        print(f"UWAGA  {w}")
    for e in ds.errors:
        print(f"BŁĄD   {e}")
    stats = dataset_stats(ds)
    stats["evaluation_subset"] = [t.id for t in evaluation_subset(cfg, ds)]
    print(json.dumps(stats, ensure_ascii=False, indent=2))
    return 1 if ds.errors else 0


def cmd_synthesize(cfg, args) -> int:
    from .synth import run_synthesis

    for name in (cfg.systems if args.system == "all" else [args.system]):
        run_synthesis(cfg, name, ids=args.ids, force=args.force, warmup=not args.no_warmup)
    return 0


def cmd_prepare_test(cfg, args) -> int:
    from .listening import prepare_listening_test

    paths = prepare_listening_test(cfg, force=args.force)
    for k, p in paths.items():
        print(f"{k}: {p}")
    return 0


def cmd_asr_check(cfg, args) -> int:
    from .asr_check import run_asr_check

    for name in (cfg.systems if args.system == "all" else [args.system]):
        run_asr_check(cfg, name, ids=args.ids, force=args.force)
    return 0


def cmd_evaluate(cfg, args) -> int:
    from .evaluate import evaluate_all, write_outputs

    result = evaluate_all(cfg)
    for k, p in write_outputs(result, cfg).items():
        print(f"{k}: {p}")
    return cmd_pdf(cfg, args) if args.pdf else 0


def cmd_pdf(cfg, args) -> int:
    import shutil
    import subprocess

    tex_dir = cfg.base / "sprawozdanie"
    if not (cfg.out_dir / "latex" / "makra.tex").exists():
        print("Brak wyniki/latex — najpierw uruchom `evaluate`.")
        return 1
    if not shutil.which("lualatex"):
        print("Brak lualatex w PATH — zainstaluj dystrybucję LaTeX (np. MiKTeX).")
        return 1
    # dwa przebiegi LuaLaTeX (spis treści, odwołania); pliki pomocnicze w build/
    cmd = ["lualatex", "-interaction=nonstopmode", "-halt-on-error", "-output-directory=build",
           "sprawozdanie.tex"]
    (tex_dir / "build").mkdir(exist_ok=True)
    for _ in range(2):
        done = subprocess.run(cmd, cwd=tex_dir, capture_output=True, text=True,
                              encoding="utf-8", errors="replace")
        if done.returncode:
            print(done.stdout[-3000:])
            print(f"Kompilacja nieudana (kod {done.returncode}) — szczegóły w sprawozdanie/build/")
            return done.returncode
    shutil.copy(tex_dir / "build" / "sprawozdanie.pdf", tex_dir / "sprawozdanie.pdf")
    print(f"pdf: {tex_dir / 'sprawozdanie.pdf'}")
    named = cfg.section("output").get("pdf_name")
    if named:  # kopia pod nazwą do oddania (konwencja z ćwiczenia 1)
        shutil.copy(tex_dir / "sprawozdanie.pdf", tex_dir / named)
        print(f"pdf: {tex_dir / named}")
    return 0


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(prog="tts_bench", description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--config", help="ścieżka do config.toml")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("validate")
    p = sub.add_parser("synthesize")
    p.add_argument("--system", required=True, help="nazwa z [systems] albo „all”")
    p.add_argument("--ids", nargs="+", help="tylko wskazane teksty")
    p.add_argument("--force", action="store_true", help="usuń poprzednie wyniki")
    p.add_argument("--no-warmup", action="store_true")
    p = sub.add_parser("prepare-test")
    p.add_argument("--force", action="store_true", help="nadpisz istniejący zestaw odsłuchowy")
    p = sub.add_parser("asr-check")
    p.add_argument("--system", default="all")
    p.add_argument("--ids", nargs="+")
    p.add_argument("--force", action="store_true")
    p = sub.add_parser("evaluate")
    p.add_argument("--pdf", action="store_true", help="po ewaluacji skompiluj sprawozdanie do PDF")
    sub.add_parser("pdf")

    args = parser.parse_args(argv)
    cfg = load_config(args.config)
    handler = {"validate": cmd_validate, "synthesize": cmd_synthesize,
               "prepare-test": cmd_prepare_test, "asr-check": cmd_asr_check,
               "evaluate": cmd_evaluate, "pdf": cmd_pdf}[args.cmd]
    return handler(cfg, args)


if __name__ == "__main__":
    raise SystemExit(main())
