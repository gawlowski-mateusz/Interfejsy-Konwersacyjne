"""Wspólny interfejs systemów TTS.

Każdy adapter zamienia tekst na próbki mono 16 bit. Czas mierzy wywołujący (synth.py)
od przekazania tekstu do syntezatora do otrzymania całego dźwięku (kryterium 7);
adaptery strumieniowe zgłaszają dodatkowo chwilę otrzymania pierwszego fragmentu dźwięku.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field

import numpy as np


@dataclass
class Synthesis:
    samples: np.ndarray          # int16, mono
    sample_rate: int
    first_audio_s: float | None = None   # od wywołania do pierwszego fragmentu dźwięku
    extra: dict = field(default_factory=dict)


class TTSSystem:
    def __init__(self, cfg: dict) -> None:
        self.cfg = cfg

    def load(self) -> None:
        """Wczytanie modelu / utworzenie klienta — nie wlicza się do czasu syntezy."""

    def synthesize(self, text: str, sample_rate: int) -> Synthesis:
        raise NotImplementedError

    def describe(self) -> dict:
        return dict(self.cfg)

    @staticmethod
    def _clock() -> float:
        return time.perf_counter()
