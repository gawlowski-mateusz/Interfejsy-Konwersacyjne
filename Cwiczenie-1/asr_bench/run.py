"""Transkrypcja zbioru testowego jednym systemem i zapis wyników z pomiarem czasu.

Wynik: results/<system>/<wariant>.jsonl (jedna linia na nagranie) oraz
results/<system>/<wariant>.meta.json (parametry, sprzęt, czas wczytania modelu).
Przerwany przebieg można wznowić — nagrania z poprawnym wynikiem są pomijane.
"""

from __future__ import annotations

import json
import platform
import time
from datetime import datetime, timezone
from pathlib import Path

from .audio import SAMPLE_RATE
from .config import Config
from .dataset import load_dataset, wav_info
from .normalize import Normalizer
from .systems import create_system


def read_hints(path: Path) -> list[str]:
    if not path.exists():
        raise SystemExit(f"Brak pliku podpowiedzi {path}")
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    return [l.strip() for l in lines if l.strip() and not l.lstrip().startswith("#")]


def load_results(path: Path) -> dict[str, dict]:
    """Ostatni zapis dla każdego nagrania (po wznowieniu mogą być duplikaty).

    Linie uszkodzone przez przerwany zapis (np. puste bajty po wyłączeniu procesu)
    są pomijane — te nagrania zostaną przetworzone ponownie przy wznowieniu.
    """
    out: dict[str, dict] = {}
    if path.exists():
        with open(path, encoding="utf-8", errors="replace") as f:
            for line in f:
                line = line.strip().strip("\x00")
                if not line:
                    continue
                try:
                    rec = json.loads(line)
                except json.JSONDecodeError:
                    print(f"  uwaga: pomijam uszkodzoną linię w {path.name}")
                    continue
                out[rec["id"]] = rec
    return out


def hardware_info() -> dict:
    info = {"platform": platform.platform(), "processor": platform.processor(),
            "python": platform.python_version(), "host": platform.node()}
    try:  # platform.processor() na Windows nie podaje nazwy modelu procesora
        import winreg

        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,
                            r"HARDWARE\DESCRIPTION\System\CentralProcessor\0") as key:
            info["processor"] = winreg.QueryValueEx(key, "ProcessorNameString")[0].strip()
    except (ImportError, OSError):
        pass
    gpu = nvidia_gpu()
    if gpu:
        info["gpu"] = gpu["name"]
        info["gpu_details"] = gpu
    info["libraries"] = library_versions()
    return info


def nvidia_gpu() -> dict | None:
    """Nazwa, pamięć i sterownik pierwszej karty NVIDIA (nvidia-smi), albo None."""
    import shutil
    import subprocess

    if not shutil.which("nvidia-smi"):
        return None
    try:
        out = subprocess.run(
            ["nvidia-smi", "--query-gpu=name,memory.total,driver_version",
             "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.SubprocessError):
        return None
    line = out.stdout.strip().splitlines()[0] if out.returncode == 0 and out.stdout.strip() else ""
    parts = [p.strip() for p in line.split(",")]
    if len(parts) < 3:
        return None
    return {"name": parts[0], "memory_mib": int(parts[1]) if parts[1].isdigit() else parts[1],
            "driver": parts[2]}


def library_versions() -> dict:
    from importlib import metadata

    out = {}
    for pkg in ("faster-whisper", "ctranslate2", "onnx-asr", "onnxruntime", "onnxruntime-gpu",
                "onnxruntime-directml", "nemo_toolkit", "google-cloud-speech", "amazon-transcribe"):
        try:
            out[pkg] = metadata.version(pkg)
        except metadata.PackageNotFoundError:
            pass
    return out


def run_transcription(cfg: Config, system_name: str, variant: str = "base",
                      audio_dir: Path | None = None, use_hints: bool = False,
                      ids: list[str] | None = None, limit: int | None = None,
                      force: bool = False, warmup: bool = True,
                      profile: str | None = None) -> Path:
    sys_cfg = cfg.system(system_name, profile)
    ds = load_dataset(cfg, Normalizer.from_config(cfg.section("normalization")), audio_dir)
    items = [u for u in ds.utterances if u.audio is not None and (not ids or u.id in ids)]
    if not items:
        raise SystemExit("Brak nagrań do transkrypcji (sprawdź `validate`)")
    non_wav = [u.id for u in items if u.audio.suffix.lower() != ".wav"]
    if non_wav:
        raise SystemExit(f"Nagrania nie są w formacie WAV (uruchom `prepare`): {non_wav[:5]}")

    out_dir = cfg.results_dir / system_name
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / f"{variant}.jsonl"
    if force and out_file.exists():
        out_file.unlink()
    done = {k for k, r in load_results(out_file).items() if r.get("status") == "ok"}
    todo = [u for u in items if u.id not in done][:limit]
    print(f"[{system_name}/{variant}] do transkrypcji: {len(todo)} (gotowe wcześniej: {len(done)})")

    hints = read_hints(cfg.path("dataset", "hints_file")) if use_hints else None
    system = create_system(sys_cfg)
    if hints and not system.supports_hints:
        print(f"  uwaga: {system_name} nie obsługuje podpowiedzi — będą zignorowane")
        hints = None

    t0 = time.perf_counter()
    system.load()
    load_time = time.perf_counter() - t0
    runtime = system.runtime_info()
    if runtime:
        print(f"  urządzenie: {runtime}")

    if warmup and todo:
        # Pierwsze wywołanie bywa wolniejsze (kompilacja jąder GPU, połączenie TLS).
        # Błąd tutaj (np. brak biblioteki CUDA) oznaczałby same błędy w całym przebiegu.
        try:
            system.transcribe(todo[0].audio, hints)
        except Exception as e:
            raise SystemExit(f"Rozgrzewka nieudana, przerywam przebieg: {e!r}")

    started = datetime.now(timezone.utc).isoformat()
    with open(out_file, "a", encoding="utf-8") as f:
        for k, u in enumerate(todo, 1):
            duration = wav_info(u.audio)[0]
            start = time.perf_counter()
            try:
                tr = system.transcribe(u.audio, hints)
                status, text, error = "ok", tr.text, None
                post_latency, extra = tr.post_speech_latency, tr.extra
            except Exception as e:
                status, text, error, post_latency, extra = "error", "", repr(e), None, {}
            elapsed = time.perf_counter() - start
            rec = {
                "id": u.id, "text": text, "status": status, "error": error,
                "processing_time": elapsed, "audio_duration": duration,
                "rtf": elapsed / duration if duration else None,
                "post_speech_latency": post_latency if post_latency is not None else elapsed,
                "extra": extra, "timestamp": datetime.now(timezone.utc).isoformat(),
            }
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            f.flush()
            mark = "OK " if status == "ok" else "ERR"
            print(f"  {mark} {k:>4}/{len(todo)} {u.id}  {elapsed:6.2f} s  {text[:70]}")
            # Opcjonalna przerwa odciąża CPU przy długich przebiegach; nie wlicza się do pomiaru.
            time.sleep(sys_cfg.get("pause_s", 0))

    meta = {
        "system": system_name, "variant": variant, "profile": profile,
        "config": system.describe(), "runtime": runtime,
        "hints": len(hints) if hints else 0, "audio_dir": str(audio_dir or cfg.path("dataset", "audio_dir")),
        "sample_rate": SAMPLE_RATE, "model_load_time_s": load_time, "started": started,
        "finished": datetime.now(timezone.utc).isoformat(), "hardware": hardware_info(),
    }
    (out_dir / f"{variant}.meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2),
                                                 encoding="utf-8")
    return out_file
