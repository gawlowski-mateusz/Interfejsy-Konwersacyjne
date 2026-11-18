"""Google Cloud Text-to-Speech (głosy Chirp 3 HD).

Tryb strumieniowy (streaming_synthesize) zwraca dźwięk fragmentami — pozwala zmierzyć
czas do pierwszego fragmentu, istotny w dialogu. Tryb wsadowy (synthesize_speech) zwraca
cały plik po zakończeniu syntezy. W obu przypadkach dźwięk to PCM 16 bit mono
w żądanej częstotliwości próbkowania.

Uwierzytelnienie: gcloud auth application-default login (jak w ćwiczeniu 1).
"""

from __future__ import annotations

import io
import wave

import numpy as np

from .base import Synthesis, TTSSystem


class GoogleTTSSystem(TTSSystem):
    def load(self) -> None:
        from google.cloud import texttospeech as tts

        self.tts = tts
        self.client = tts.TextToSpeechClient()
        self.voice = tts.VoiceSelectionParams(language_code=self.cfg.get("language", "pl-PL"),
                                              name=self.cfg["voice"])

    def synthesize(self, text: str, sample_rate: int) -> Synthesis:
        tts = self.tts
        rate = self.cfg.get("speaking_rate", 1.0)
        if self.cfg.get("streaming", True):
            config = tts.StreamingSynthesizeConfig(
                voice=self.voice,
                streaming_audio_config=tts.StreamingAudioConfig(
                    audio_encoding=tts.AudioEncoding.PCM, sample_rate_hertz=sample_rate,
                    speaking_rate=rate))

            def requests():
                yield tts.StreamingSynthesizeRequest(streaming_config=config)
                yield tts.StreamingSynthesizeRequest(input=tts.StreamingSynthesisInput(text=text))

            t0 = self._clock()
            parts, first = [], None
            for resp in self.client.streaming_synthesize(requests(), timeout=60):
                if resp.audio_content:
                    if first is None:
                        first = self._clock() - t0
                    parts.append(resp.audio_content)
            pcm = b"".join(parts)
            return Synthesis(np.frombuffer(pcm, dtype=np.int16).copy(), sample_rate, first,
                             {"chunks": len(parts)})
        resp = self.client.synthesize_speech(
            input=tts.SynthesisInput(text=text), voice=self.voice,
            audio_config=tts.AudioConfig(audio_encoding=tts.AudioEncoding.LINEAR16,
                                         sample_rate_hertz=sample_rate, speaking_rate=rate),
            timeout=60)
        with wave.open(io.BytesIO(resp.audio_content), "rb") as w:
            samples = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).copy()
            return Synthesis(samples, w.getframerate())

    def describe(self) -> dict:
        return {k: v for k, v in self.cfg.items() if not k.startswith("_")}
