"""Synteza zbioru tekstów jednym systemem z pomiarem czasu (kryterium 7).

Wynik: wyniki/audio/<system>/<id tekstu>.wav (wspólny format) oraz
wyniki/<system>/synteza.jsonl (czasy, długość dźwięku) i synteza.meta.json.
Przerwany przebieg można wznowić — teksty z poprawnym wynikiem są pomijane.
"""

from __future__ import annotations

import json
import platform
import time
from datetime import datetime, timezone
from importlib import metadata
from pathlib import Path

from .audio import write_wav
from .config import Config
from .dataset import load_dataset
from .systems import create_system


def load_records(path: Path) -> dict[str, dict]:
    out: dict[str, dict] = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
            line = line.strip().strip("\x00")
            if not line:
                continue
            try:
                rec = json.loads(line)
            except json.JSONDecodeError:
                continue
            out[rec["id"]] = rec
    return out


def hardware_info() -> dict:
    info = {"platform": platform.platform(), "python": platform.python_version(),
            "processor": platform.processor()}
    try:
        import winreg

        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,
                            r"HARDWARE\DESCRIPTION\System\CentralProcessor\0") as key:
            info["processor"] = winreg.QueryValueEx(key, "ProcessorNameString")[0].strip()
    except (ImportError, OSError):
        pass
    libs = {}
    for pkg in ("piper-tts", "onnxruntime", "google-cloud-texttospeech"):
        try:
            libs[pkg] = metadata.version(pkg)
        except metadata.PackageNotFoundError:
            pass
    info["libraries"] = libs
    return info


def run_synthesis(cfg: Config, system_name: str, ids: list[str] | None = None,
                  force: bool = False, warmup: bool = True) -> Path:
    sys_cfg = dict(cfg.system(system_name))
    sys_cfg["_base"] = cfg.base
    rate = cfg.section("audio").get("sample_rate", 22050)
    ds = load_dataset(cfg)
    if ds.errors:
        raise SystemExit("Błędy w zbiorze tekstów — uruchom `validate`")
    texts = [t for t in ds.texts if not ids or t.id in ids]

    out_dir = cfg.out_dir / system_name
    audio_dir = cfg.out_dir / "audio" / system_name
    out_dir.mkdir(parents=True, exist_ok=True)
    log = out_dir / "synteza.jsonl"
    if force and log.exists():
        log.unlink()
    done = {k for k, r in load_records(log).items()
            if r.get("status") == "ok" and (audio_dir / f"{k}.wav").exists()}
    todo = [t for t in texts if t.id not in done]
    print(f"[{system_name}] do syntezy: {len(todo)} (gotowe wcześniej: {len(done)})")

    system = create_system(sys_cfg)
    t0 = time.perf_counter()
    system.load()
    load_time = time.perf_counter() - t0
    if warmup and todo:
        # pierwsze wywołanie: kompilacja grafu ONNX / połączenie TLS — poza pomiarem
        system.synthesize("Dzień dobry.", rate)

    started = datetime.now(timezone.utc).isoformat()
    with open(log, "a", encoding="utf-8") as f:
        for k, t in enumerate(todo, 1):
            start = time.perf_counter()
            try:
                syn = system.synthesize(t.text, rate)
                elapsed = time.perf_counter() - start
                write_wav(audio_dir / f"{t.id}.wav", syn.samples, syn.sample_rate)
                dur = len(syn.samples) / syn.sample_rate
                rec = {"id": t.id, "status": "ok", "error": None, "synthesis_s": elapsed,
                       "first_audio_s": syn.first_audio_s, "audio_s": dur,
                       "rtf": elapsed / dur if dur else None, "chars": len(t.text),
                       "extra": syn.extra}
            except Exception as e:  # zapisujemy błąd — wchodzi do oceny stabilności
                elapsed = time.perf_counter() - start
                rec = {"id": t.id, "status": "error", "error": repr(e)[:500],
                       "synthesis_s": elapsed, "chars": len(t.text)}
            rec["timestamp"] = datetime.now(timezone.utc).isoformat()
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            f.flush()
            mark = "OK " if rec["status"] == "ok" else "ERR"
            print(f"  {mark} {k:>3}/{len(todo)} {t.id:<10} {elapsed:6.2f} s  "
                  f"{rec.get('audio_s', 0):5.1f} s audio", flush=True)
            time.sleep(sys_cfg.get("pause_s", 0))

    meta = {"system": system_name, "config": system.describe(), "sample_rate": rate,
            "model_load_s": load_time, "started": started,
            "finished": datetime.now(timezone.utc).isoformat(), "hardware": hardware_info()}
    (out_dir / "synteza.meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2),
                                               encoding="utf-8")
    return log
