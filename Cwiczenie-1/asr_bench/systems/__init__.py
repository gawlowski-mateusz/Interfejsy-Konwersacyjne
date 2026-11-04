"""Rejestr adapterów; moduły importowane leniwie, bo zależności są ciężkie i opcjonalne."""

from __future__ import annotations

from importlib import import_module

from .base import ASRSystem, Transcription

ADAPTERS = {
    "whisper": ("whisper", "WhisperSystem"),
    "parakeet": ("parakeet", "ParakeetSystem"),
    "google_chirp": ("google_chirp", "GoogleChirpSystem"),
    "amazon_transcribe": ("amazon_transcribe", "AmazonTranscribeSystem"),
}


def create_system(cfg: dict) -> ASRSystem:
    adapter = cfg.get("adapter")
    if adapter not in ADAPTERS:
        raise SystemExit(f"Nieznany adapter „{adapter}” (dostępne: {', '.join(ADAPTERS)})")
    module, cls = ADAPTERS[adapter]
    return getattr(import_module(f".{module}", __name__), cls)(cfg)


__all__ = ["ASRSystem", "Transcription", "create_system", "ADAPTERS"]
