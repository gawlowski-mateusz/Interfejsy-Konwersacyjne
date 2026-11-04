"""Whisper large-v3 przez faster-whisper (CTranslate2), lokalnie."""

from __future__ import annotations

from pathlib import Path

from ..audio import read_wav
from .base import ASRSystem, Transcription, add_nvidia_dll_dirs


class WhisperSystem(ASRSystem):
    supports_hints = True  # initial_prompt

    def load(self) -> None:
        device = self.cfg.get("device", "cuda")
        if device == "cuda":
            add_nvidia_dll_dirs()  # cuBLAS / cuDNN z pakietów pip na Windows
        from faster_whisper import WhisperModel

        self.model = WhisperModel(
            self.cfg.get("model", "large-v3"),
            device=device,
            compute_type=self.cfg.get("compute_type", "float16"),
            cpu_threads=self.cfg.get("cpu_threads", 0),
        )

    def runtime_info(self) -> dict:
        m = self.model.model  # ctranslate2.models.Whisper
        return {"device": m.device, "compute_type": m.compute_type}

    def transcribe(self, audio: Path, hints: list[str] | None = None) -> Transcription:
        prompt = None
        if hints:
            # Prompt dekodera ma limit 224 tokenów; dłuższą listę obcinamy.
            prompt = ", ".join(hints)[: self.cfg.get("max_prompt_chars", 600)]
        # Nagranie jest już w formacie 16 kHz mono, więc przekazujemy próbki
        # bezpośrednio (omija dekoder PyAV i jego zależności wersji).
        segments, info = self.model.transcribe(
            read_wav(audio),
            language=self.cfg.get("language", "pl"),
            beam_size=self.cfg.get("beam_size", 5),
            vad_filter=self.cfg.get("vad_filter", True),
            condition_on_previous_text=self.cfg.get("condition_on_previous_text", False),
            initial_prompt=prompt,
        )
        # segments to generator — dekodowanie odbywa się dopiero przy iteracji
        text = " ".join(s.text.strip() for s in segments)
        return Transcription(text, extra={"language_probability": info.language_probability})
