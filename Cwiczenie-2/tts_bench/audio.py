"""Audio: wspólny format WAV, analiza mowy i pauz, wyrównanie głośności do odsłuchu."""

from __future__ import annotations

import wave
from pathlib import Path

import numpy as np

FRAME_S = 0.02          # ramka analizy 20 ms
SILENCE_DB = -40.0      # ramka cichsza niż (szczyt wypowiedzi − 40 dB) = cisza


def write_wav(path: Path, samples: np.ndarray, rate: int) -> None:
    """Zapis mono PCM 16 bit; wejście int16 albo float w zakresie [-1, 1]."""
    path.parent.mkdir(parents=True, exist_ok=True)
    if samples.dtype != np.int16:
        samples = np.clip(samples, -1.0, 1.0)
        samples = (samples * 32767).astype(np.int16)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(samples.tobytes())


def read_wav(path: Path) -> tuple[np.ndarray, int]:
    """Próbki float32 w [-1, 1] i częstotliwość próbkowania."""
    with wave.open(str(path), "rb") as w:
        if w.getnchannels() != 1 or w.getsampwidth() != 2:
            raise ValueError(f"{path.name}: oczekiwano mono PCM 16 bit")
        rate = w.getframerate()
        data = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16)
    return data.astype(np.float32) / 32768.0, rate


def frame_db(x: np.ndarray, rate: int) -> np.ndarray:
    hop = max(1, int(FRAME_S * rate))
    n = len(x) // hop
    if n == 0:
        return np.array([-120.0])
    rms = np.sqrt(np.mean(x[: n * hop].reshape(n, hop) ** 2, axis=1))
    return 20 * np.log10(rms + 1e-9)


def speech_profile(x: np.ndarray, rate: int, pause_min_s: float = 0.25) -> dict:
    """Czas mowy (bez ciszy na początku i końcu), cisza początkowa i pauzy wewnątrz wypowiedzi."""
    db = frame_db(x, rate)
    active = db > db.max() + SILENCE_DB
    idx = np.flatnonzero(active)
    total = len(x) / rate
    if not len(idx):
        return {"duration_s": total, "speech_s": 0.0, "lead_silence_s": total, "pauses": 0,
                "pause_total_s": 0.0, "longest_pause_s": 0.0}
    first, last = idx[0], idx[-1]
    pauses, run = [], 0
    for a in active[first:last + 1]:
        if not a:
            run += 1
        else:
            if run * FRAME_S >= pause_min_s:
                pauses.append(run * FRAME_S)
            run = 0
    return {
        "duration_s": total,
        "speech_s": (last - first + 1) * FRAME_S,
        "lead_silence_s": first * FRAME_S,
        "pauses": len(pauses),
        "pause_total_s": float(sum(pauses)),
        "longest_pause_s": float(max(pauses, default=0.0)),
    }


def clipping_ratio(x: np.ndarray) -> float:
    return float(np.mean(np.abs(x) >= 0.999))


def normalize_loudness(x: np.ndarray, rate: int, target_dbfs: float = -20.0,
                       peak_dbfs: float = -1.0) -> np.ndarray:
    """Wyrównanie głośności: RMS fragmentów mowy = target, szczyt nie wyżej niż peak_dbfs.

    Różna głośność systemów wpływałaby na oceny odsłuchowe niezależnie od jakości mowy.
    """
    db = frame_db(x, rate)
    hop = max(1, int(FRAME_S * rate))
    active = db > db.max() + SILENCE_DB
    frames = x[: (len(x) // hop) * hop].reshape(-1, hop)[active]
    rms = float(np.sqrt(np.mean(frames ** 2))) if len(frames) else 1e-9
    gain = 10 ** (target_dbfs / 20) / (rms + 1e-12)
    peak = float(np.max(np.abs(x))) * gain
    limit = 10 ** (peak_dbfs / 20)
    if peak > limit:
        gain *= limit / peak
    return (x * gain).astype(np.float32)
