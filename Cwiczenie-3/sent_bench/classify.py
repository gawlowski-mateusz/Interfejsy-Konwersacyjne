"""Klasyfikacja wszystkich wypowiedzi wybranym narzędziem: wyniki/<system>/klasyfikacja.jsonl.

Każda wypowiedź jest wysyłana osobno (tak jak w działającym asystencie). Wynik zapisywany jest
od razu, więc przerwany przebieg można wznowić — gotowe wypowiedzi są pomijane.
"""

from __future__ import annotations

import json
import platform
import time
from datetime import datetime

from .dataset import load_dataset
from .prompt import SYSTEM_PROMPT, parse_response
from .systems import make_classifier

WARMUP_TEXT = "Dzień dobry, chciałbym zapytać o status zamówienia."  # spoza zbioru


def load_records(path) -> list[dict]:
    if not path.exists():
        return []
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def hardware_info() -> dict:
    proc = platform.processor()
    try:
        import subprocess
        out = subprocess.run(["powershell", "-NoProfile", "-Command",
                              "(Get-CimInstance Win32_Processor).Name"],
                             capture_output=True, text=True, timeout=20).stdout.strip()
        proc = out or proc
    except Exception:
        pass
    return {"processor": proc, "system": f"{platform.system()} {platform.release()}",
            "python": platform.python_version()}


def run_classification(cfg, name: str, ids=None, force=False, limit=None) -> dict:
    ds = load_dataset(cfg)
    out_dir = cfg.out_dir / name
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / "klasyfikacja.jsonl"
    if force and path.exists():
        path.unlink()
    done = {r["id"] for r in load_records(path)}
    todo = [u for u in ds.items if (not ids or u.id in ids) and u.id not in done]
    if limit:
        todo = todo[:limit]
    print(f"{name}: {len(done)} gotowe, {len(todo)} do klasyfikacji")
    if not todo:
        return {"done": len(done), "new": 0}
    clf = make_classifier(cfg, name)
    load_s = clf.load()
    warm = clf.classify(WARMUP_TEXT)  # rozgrzewka (pamięć podręczna polecenia, połączenie)
    meta = {"system": name, "info": clf.info(), "model_load_s": load_s, "warmup_s": warm.seconds,
            "hardware": hardware_info(), "started": datetime.now().isoformat(timespec="seconds"),
            "prompt_chars": len(SYSTEM_PROMPT)}
    (out_dir / "klasyfikacja.meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2),
                                                    encoding="utf-8")
    t_start = time.perf_counter()
    with open(path, "a", encoding="utf-8") as f:
        for k, u in enumerate(todo, 1):
            try:
                rep = clf.classify(u.text)
                parsed = parse_response(rep.raw)
                rec = {"id": u.id, "raw": rep.raw, "seconds": round(rep.seconds, 4),
                       "model_version": rep.model_version, "tokens_in": rep.tokens_in,
                       "tokens_out": rep.tokens_out, **parsed, "error": None}
            except Exception as e:  # błąd usługi zapisujemy jako brak odpowiedzi
                rec = {"id": u.id, "raw": "", "seconds": None, "model_version": "",
                       "sentiment": None, "emotion": None, "confidence": None, "rationale": None,
                       "valid": False, "error": f"{type(e).__name__}: {e}"[:500]}
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            f.flush()
            mark = f"{rec['sentiment']}/{rec['emotion']}" if rec["valid"] else f"BŁĄD {rec['error']}"
            print(f"[{k}/{len(todo)}] {u.id}: {mark} ({rec['seconds']} s)", flush=True)
    return {"done": len(done), "new": len(todo), "seconds": time.perf_counter() - t_start}
