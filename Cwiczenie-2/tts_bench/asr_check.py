"""Pomocnicza miara zrozumiałości: transkrypcja zsyntezowanej mowy przez ASR.

Każde nagranie TTS jest transkrybowane przez Google Chirp 3 (jak w ćwiczeniu 1),
a wynik porównywany z tekstem źródłowym (WER/CER po normalizacji z ćwiczenia 1:
liczebniki → cyfry, ujednolicone jednostki i skróty). Rozbieżności wskazują
kandydatów na błędy wymowy do weryfikacji w odsłuchu — nie zastępują go:
ASR może poprawić złą wymowę z kontekstu albo pomylić poprawną.
"""

from __future__ import annotations

import io
import json
import re
import sys
import time
import wave
from pathlib import Path

import numpy as np

from .audio import frame_db, read_wav
from .config import Config
from .dataset import load_dataset
from .synth import load_records

MAX_S = 55.0     # rozpoznawanie synchroniczne przyjmuje do ok. 60 s nagrania


# Skróty z tekstów testowych i ich formy mówione (dowolny przypadek). TTS powinien skrót
# rozwinąć — poprawne rozwinięcie nie jest błędem, a pominięcie lub odczyt literami nadal tak.
ABBREVIATIONS: dict[str, list[str]] = {
    "ok": ["około"],
    "ul": ["ulica", "ulicy", "ulicę", "ulicą"],
    "gł": ["główny", "główna", "głównego", "głównej", "głównym"],
    "szt": ["sztuka", "sztuki", "sztukę", "sztuk"],
    "min": ["minuta", "minuty", "minut", "minutę"],
    "tyg": ["tydzień", "tygodnie", "tygodni", "tygodniu"],
    "kat": ["katalogowy", "katalogowym", "katalogowego"],
    "wew": ["wewnętrzny", "wewnętrzna", "wewnętrznego"],
    "centr": ["centralny", "centralna", "centralnego"],
    "odj": ["odjazd", "odjazdu"],
    "wys": ["wysokość", "wysokości"],
    "sob": ["sobota", "sobotę", "soboty"],
    "max": ["maksymalnie", "maksimum"],
}
# formy wielowyrazowe: wspólny zapis przed normalizacją (tekst i transkrypcja)
PHRASES = [
    (re.compile(r"°\s*c\b"), " stopni celsjusza"),          # symbol → forma mówiona
    (re.compile(r"\bstopni(?:a|e|ach)?\s+celsjusza\b"), "stopni celsjusza"),
    (re.compile(r"\bmiędzy\s+innymi\b"), "m.in."),
    (re.compile(r"\btak\s+zwan\w*"), "tzw."),
]
_YEAR = re.compile(r"^(19|20)\d\d$")


def normalizer():
    """Normalizator tekstu z ćwiczenia 1 (Cwiczenie-1/asr_bench/normalize.py) + skróty TTS."""
    ex1 = Path(__file__).resolve().parents[2] / "Cwiczenie-1"
    if str(ex1) not in sys.path:
        sys.path.insert(0, str(ex1))
    from asr_bench.normalize import DEFAULT_CANONICAL, Normalizer

    canonical = {k: list(v) for k, v in DEFAULT_CANONICAL.items()}
    canonical["godz"] = canonical.get("godz", []) + ["h"]   # „24 h” czytane „godziny”
    for abbr, forms in ABBREVIATIONS.items():
        canonical[abbr] = canonical.get(abbr, []) + forms
    base = Normalizer(canonical=canonical)

    def norm(text: str) -> list[str]:
        text = text.lower()
        for pattern, repl in PHRASES:
            text = pattern.sub(repl, text)
        tokens = base(text)
        # „15.07.2026” czytane „…2026 roku” — dopowiedziane „roku” po roku nie jest błędem
        return [t for i, t in enumerate(tokens)
                if not (t == "roku" and i and _YEAR.match(tokens[i - 1]))]

    return norm


def _wav_bytes(x: np.ndarray, rate: int) -> bytes:
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())
    return buf.getvalue()


def _split(x: np.ndarray, rate: int) -> list[np.ndarray]:
    """Nagranie dłuższe niż MAX_S dzielone w najcichszym miejscu środkowej części."""
    if len(x) <= MAX_S * rate:
        return [x]
    db = frame_db(x, rate)
    hop = int(0.02 * rate)
    lo, hi = len(db) // 3, 2 * len(db) // 3
    cut = (lo + int(np.argmin(db[lo:hi]))) * hop
    return _split(x[:cut], rate) + _split(x[cut:], rate)


def run_asr_check(cfg: Config, system_name: str, ids: list[str] | None = None,
                  force: bool = False) -> Path:
    from google.api_core.client_options import ClientOptions
    from google.cloud.speech_v2 import SpeechClient
    from google.cloud.speech_v2.types import cloud_speech as cs

    sec = cfg.section("asr_check")
    location = sec.get("location", "eu")
    client = SpeechClient(client_options=ClientOptions(api_endpoint=f"{location}-speech.googleapis.com"))
    recognizer = f"projects/{sec['project']}/locations/{location}/recognizers/_"
    config = cs.RecognitionConfig(auto_decoding_config=cs.AutoDetectDecodingConfig(),
                                  language_codes=[sec.get("language", "pl-PL")],
                                  model=sec.get("model", "chirp_3"))

    ds = load_dataset(cfg)
    out = cfg.out_dir / system_name / "asr.jsonl"
    if force and out.exists():
        out.unlink()
    done = set(load_records(out))
    audio_dir = cfg.out_dir / "audio" / system_name
    todo = [t for t in ds.texts if (not ids or t.id in ids) and t.id not in done
            and (audio_dir / f"{t.id}.wav").exists()]
    print(f"[{system_name}] ASR: {len(todo)} nagrań (gotowe wcześniej: {len(done)})")
    with open(out, "a", encoding="utf-8") as f:
        for k, t in enumerate(todo, 1):
            x, rate = read_wav(audio_dir / f"{t.id}.wav")
            parts = []
            for piece in _split(x, rate):
                for attempt in range(3):
                    try:
                        resp = client.recognize(request=cs.RecognizeRequest(
                            recognizer=recognizer, config=config,
                            content=_wav_bytes(piece, rate)), timeout=120)
                        break
                    except Exception as e:  # chwilowy błąd sieci / limitu
                        print(f"  {t.id}: {e!r}"[:200])
                        time.sleep(5 * (attempt + 1))
                else:
                    raise SystemExit(f"Nie udało się rozpoznać {t.id}")
                parts += [r.alternatives[0].transcript.strip() for r in resp.results if r.alternatives]
            rec = {"id": t.id, "asr": " ".join(parts)}
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            f.flush()
            print(f"  {k:>3}/{len(todo)} {t.id}", flush=True)
    return out
