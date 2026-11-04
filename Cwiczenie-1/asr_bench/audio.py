"""Przygotowanie nagrań: konwersja do wspólnego formatu i kontrola poziomów.

Format roboczy wszystkich systemów: WAV PCM, 16 kHz, mono, 16 bit.
"""

from __future__ import annotations

import hashlib
import shutil
import subprocess
import wave
from pathlib import Path

import numpy as np

SAMPLE_RATE = 16000


def read_wav(path: Path) -> np.ndarray:
    """Wczytuje WAV PCM 16 bit jako float32 w zakresie [-1, 1] (mono)."""
    with wave.open(str(path), "rb") as w:
        if w.getsampwidth() != 2:
            raise ValueError(f"{path.name}: oczekiwano 16 bit PCM")
        data = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float32) / 32768
        rate, channels = w.getframerate(), w.getnchannels()
    if channels > 1:
        data = data.reshape(-1, channels).mean(axis=1)
    if rate != SAMPLE_RATE:
        data = _resample(data, rate)
    return data


def write_wav(path: Path, data: np.ndarray) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    pcm = (np.clip(data, -1, 1) * 32767).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SAMPLE_RATE)
        w.writeframes(pcm.tobytes())


def _resample(data: np.ndarray, rate: int) -> np.ndarray:
    from math import gcd

    from scipy.signal import resample_poly

    g = gcd(rate, SAMPLE_RATE)
    return resample_poly(data, SAMPLE_RATE // g, rate // g).astype(np.float32)


def _load_av(path: Path) -> np.ndarray:
    """Dekodowanie przez PyAV (np. M4A/AAC), gdy soundfile nie obsługuje formatu."""
    import av

    chunks, rate = [], None
    with av.open(str(path)) as container:
        stream = container.streams.audio[0]
        for frame in container.decode(stream):
            data = frame.to_ndarray().astype(np.float32)
            if frame.format.name.startswith(("s16",)):
                data /= 32768
            elif frame.format.name.startswith(("s32",)):
                data /= 2 ** 31
            # układ planarny: (kanały, próbki); spakowany: (1, próbki × kanały)
            if not frame.format.is_planar:
                data = data.reshape(-1, len(frame.layout.channels)).T
            chunks.append(data.mean(axis=0))
            rate = frame.sample_rate
    data = np.concatenate(chunks) if chunks else np.zeros(0, np.float32)
    return data if rate == SAMPLE_RATE else _resample(data, rate)


def load_any(path: Path) -> np.ndarray:
    """Dowolny format audio -> mono 16 kHz float32 (soundfile, PyAV albo ffmpeg)."""
    if path.suffix.lower() == ".wav":
        try:
            return read_wav(path)
        except (ValueError, wave.Error):
            pass
    try:
        import soundfile as sf

        data, rate = sf.read(str(path), dtype="float32", always_2d=True)
        data = data.mean(axis=1)
        return data if rate == SAMPLE_RATE else _resample(data, rate)
    except Exception:
        try:
            return _load_av(path)
        except ImportError:
            pass
        if not shutil.which("ffmpeg"):
            raise RuntimeError(f"{path.name}: nieobsługiwany format — zainstaluj PyAV albo ffmpeg") from None
        out = subprocess.run(
            ["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(SAMPLE_RATE),
             "-f", "s16le", "-"], capture_output=True, check=True).stdout
        return np.frombuffer(out, dtype="<i2").astype(np.float32) / 32768


def estimate_snr(data: np.ndarray, frame: int = 320) -> float:
    """Szacunkowy SNR [dB]: energia ramek najgłośniejszych (95. percentyl, mowa)
    minus najcichszych (10. percentyl, tło), ramki 20 ms."""
    n = data.size // frame
    if n < 10:
        return float("nan")
    energy = 10 * np.log10(np.mean(data[: n * frame].reshape(n, frame) ** 2, axis=1) + 1e-12)
    return float(np.percentile(energy, 95) - np.percentile(energy, 10))


def level_report(data: np.ndarray) -> dict:
    rms = float(np.sqrt(np.mean(data ** 2))) if data.size else 0.0
    return {
        "duration_s": data.size / SAMPLE_RATE,
        "peak_dbfs": 20 * np.log10(max(float(np.abs(data).max(initial=0)), 1e-9)),
        "rms_dbfs": 20 * np.log10(max(rms, 1e-9)),
        "clipped_pct": 100 * float(np.mean(np.abs(data) >= 0.999)) if data.size else 0.0,
        "snr_est_db": estimate_snr(data),
    }


def stable_seed(*parts: object) -> int:
    return int.from_bytes(hashlib.sha256("|".join(map(str, parts)).encode()).digest()[:8], "little")
