"""Piper TTS (VITS w ONNX), lokalnie na CPU.

Piper syntezuje tekst zdanie po zdaniu (fonemizacja espeak-ng → model ONNX),
więc pierwszy fragment dźwięku jest gotowy po pierwszym zdaniu.
"""

from __future__ import annotations

import numpy as np

from .base import Synthesis, TTSSystem


class PiperSystem(TTSSystem):
    def load(self) -> None:
        import onnxruntime as ort
        from piper import PiperVoice, SynthesisConfig

        models = self.cfg["_base"] / self.cfg.get("models_dir", "modele/piper")
        model = models / f"{self.cfg['voice']}.onnx"
        if not model.exists():
            raise SystemExit(f"Brak modelu {model} — pobierz: python -m piper.download_voices "
                             f"--download-dir {models} {self.cfg['voice']}")
        self.voice = PiperVoice.load(model)
        # limit wątków CPU (jak w ćwiczeniu 1): sesja ONNX tworzona ponownie z opcjami
        opts = ort.SessionOptions()
        if self.cfg.get("cpu_threads"):
            opts.intra_op_num_threads = int(self.cfg["cpu_threads"])
        self.voice.session = ort.InferenceSession(str(model), sess_options=opts,
                                                  providers=["CPUExecutionProvider"])
        self.syn_config = SynthesisConfig(length_scale=self.cfg.get("length_scale"),
                                          noise_scale=self.cfg.get("noise_scale"),
                                          noise_w_scale=self.cfg.get("noise_w_scale"))
        self.native_rate = self.voice.config.sample_rate

    def synthesize(self, text: str, sample_rate: int) -> Synthesis:
        if sample_rate != self.native_rate:
            raise SystemExit(f"Piper generuje {self.native_rate} Hz; ustaw [audio] sample_rate")
        t0 = self._clock()
        chunks, first = [], None
        for chunk in self.voice.synthesize(text, syn_config=self.syn_config):
            if first is None:
                first = self._clock() - t0
            chunks.append(chunk.audio_int16_array)
        samples = np.concatenate(chunks) if chunks else np.zeros(0, dtype=np.int16)
        return Synthesis(samples, self.native_rate, first, {"sentences": len(chunks)})

    def describe(self) -> dict:
        d = {k: v for k, v in self.cfg.items() if not k.startswith("_")}
        d["sample_rate_native"] = getattr(self, "native_rate", None)
        return d
