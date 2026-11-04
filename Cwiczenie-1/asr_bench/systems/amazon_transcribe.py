"""Amazon Transcribe Streaming (pl-PL) przez pakiet amazon-transcribe.

Tryb strumieniowy odpowiada przepływowi interfejsu konwersacyjnego i nie wymaga
S3. Uwierzytelnienie: standardowy łańcuch AWS (zmienne środowiskowe, ~/.aws).

realtime = false: audio wysyłane bez czekania (mierzy czas przetwarzania, RTF);
realtime = true:  audio wysyłane w tempie mowy (symuluje mikrofon); wtedy
post_speech_latency = czas od końca nagrania do ostatecznej transkrypcji.
"""

from __future__ import annotations

import asyncio
import time
import wave
from pathlib import Path

from .base import ASRSystem, Transcription


class AmazonTranscribeSystem(ASRSystem):
    supports_hints = True  # custom vocabulary (tworzona wcześniej: `python -m asr_bench aws-vocab`)

    def load(self) -> None:
        import amazon_transcribe  # noqa: F401  (wczesny błąd, jeśli pakietu brak)

    def transcribe(self, audio: Path, hints: list[str] | None = None) -> Transcription:
        text, latency = asyncio.run(self._stream(audio, use_vocabulary=bool(hints)))
        return Transcription(text, post_speech_latency=latency)

    async def _stream(self, audio: Path, use_vocabulary: bool) -> tuple[str, float]:
        from amazon_transcribe.client import TranscribeStreamingClient
        from amazon_transcribe.handlers import TranscriptResultStreamHandler

        class Collector(TranscriptResultStreamHandler):
            def __init__(self, stream):
                super().__init__(stream)
                self.parts: list[str] = []

            async def handle_transcript_event(self, event):
                for result in event.transcript.results:
                    if not result.is_partial and result.alternatives:
                        self.parts.append(result.alternatives[0].transcript)

        with wave.open(str(audio), "rb") as w:
            rate = w.getframerate()
            pcm = w.readframes(w.getnframes())

        kwargs = {}
        if use_vocabulary:
            name = self.cfg.get("vocabulary_name")
            if not name:
                raise SystemExit("Wariant z podpowiedziami wymaga [systems.amazon].vocabulary_name")
            kwargs["vocabulary_name"] = name

        client = TranscribeStreamingClient(region=self.cfg.get("region", "eu-central-1"))
        stream = await client.start_stream_transcription(
            language_code=self.cfg.get("language", "pl-PL"),
            media_sample_rate_hz=rate,
            media_encoding="pcm",
            **kwargs,
        )
        chunk_ms = self.cfg.get("chunk_ms", 100)
        chunk = rate * 2 * chunk_ms // 1000
        realtime = self.cfg.get("realtime", False)
        end_of_audio = 0.0

        async def send() -> None:
            nonlocal end_of_audio
            for i in range(0, len(pcm), chunk):
                await stream.input_stream.send_audio_event(audio_chunk=pcm[i:i + chunk])
                if realtime:
                    await asyncio.sleep(chunk_ms / 1000)
            await stream.input_stream.end_stream()
            end_of_audio = time.perf_counter()

        handler = Collector(stream.output_stream)
        await asyncio.gather(send(), handler.handle_events())
        return " ".join(handler.parts), time.perf_counter() - end_of_audio
