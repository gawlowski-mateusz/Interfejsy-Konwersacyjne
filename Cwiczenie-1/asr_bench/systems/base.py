"""Wspólny interfejs systemów ASR.

Każdy adapter dostaje plik WAV 16 kHz mono i zwraca tekst. Czas mierzy
wywołujący (run.py) od wczytania pliku do otrzymania tekstu, więc dla usług
chmurowych obejmuje kodowanie, przesłanie danych i opóźnienia sieciowe.
"""

from __future__ import annotations

import importlib.util
import os
import sys
from dataclasses import dataclass, field
from pathlib import Path


def add_nvidia_dll_dirs() -> list[str]:
    """Windows: biblioteki CUDA 12 / cuDNN 9 z pakietów pip `nvidia-*` nie leżą w PATH.

    CTranslate2 (faster-whisper) i onnxruntime-gpu szukają cublas64_12.dll, cudnn64_9.dll
    itd. w PATH — dodajemy katalogi site-packages/nvidia/*/bin, jeśli pakiety są zainstalowane.
    """
    if sys.platform != "win32":
        return []
    spec = importlib.util.find_spec("nvidia")
    if spec is None or not spec.submodule_search_locations:
        return []
    dirs = [str(d) for root in spec.submodule_search_locations for d in Path(root).glob("*/bin")]
    for d in dirs:
        os.add_dll_directory(d)
    if dirs:
        os.environ["PATH"] = os.pathsep.join(dirs + [os.environ.get("PATH", "")])
    return dirs


@dataclass
class Transcription:
    text: str
    # Opóźnienie od końca przesłania nagrania do wyniku; ustawiają je adaptery
    # strumieniowe. Dla trybu wsadowego jest równe całemu czasowi przetwarzania.
    post_speech_latency: float | None = None
    extra: dict = field(default_factory=dict)


class ASRSystem:
    supports_hints = False

    def __init__(self, cfg: dict) -> None:
        self.cfg = cfg

    def load(self) -> None:
        """Wczytanie modelu / utworzenie klienta. Nie wlicza się do czasu transkrypcji."""

    def transcribe(self, audio: Path, hints: list[str] | None = None) -> Transcription:
        raise NotImplementedError

    def runtime_info(self) -> dict:
        """Faktycznie użyte urządzenie / dostawcy obliczeń — zapisywane w metadanych."""
        return {}

    def describe(self) -> dict:
        """Parametry zapisywane w metadanych przebiegu (bez sekretów)."""
        return {k: v for k, v in self.cfg.items() if "key" not in k.lower() and "secret" not in k.lower()}
