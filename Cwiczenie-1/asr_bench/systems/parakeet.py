"""Parakeet-TDT-0.6b-v3, lokalnie. Brak mechanizmu podpowiedzi.

backend = "nemo": oryginalna implementacja NVIDIA NeMo (GPU NVIDIA, najlepiej Linux),
backend = "onnx": te same wagi wyeksportowane do ONNX (pakiet onnx-asr), działa
                  na CPU bez CUDA i bez NeMo; z `providers` także na GPU
                  (CUDA: NVIDIA, pakiet onnxruntime-gpu; DirectML: AMD/Intel na Windows,
                  pakiet onnxruntime-directml).
"""

from __future__ import annotations

from pathlib import Path

from .base import ASRSystem, Transcription, add_nvidia_dll_dirs


def _sessions(obj, seen: set[int] | None = None, depth: int = 0):
    """Sesje onnxruntime wewnątrz obiektu modelu onnx-asr (enkoder, dekoder)."""
    import onnxruntime as rt

    seen = set() if seen is None else seen
    if id(obj) in seen or depth > 4:
        return
    seen.add(id(obj))
    if isinstance(obj, rt.InferenceSession):
        yield obj
        return
    for value in getattr(obj, "__dict__", {}).values():
        yield from _sessions(value, seen, depth + 1)


class ParakeetSystem(ASRSystem):
    def load(self) -> None:
        self.backend = self.cfg.get("backend", "nemo")
        if self.backend == "onnx":
            import onnx_asr
            import onnxruntime as rt

            providers = self.cfg.get("providers")
            if providers and "CUDAExecutionProvider" in providers:
                add_nvidia_dll_dirs()
                if hasattr(rt, "preload_dlls"):  # onnxruntime-gpu >= 1.21
                    rt.preload_dlls()
            options = rt.SessionOptions()
            if self.cfg.get("cpu_threads"):  # 0 = wszystkie rdzenie
                options.intra_op_num_threads = self.cfg["cpu_threads"]
            self.model = onnx_asr.load_model(self.cfg.get("onnx_model", "nemo-parakeet-tdt-0.6b-v3"),
                                             quantization=self.cfg.get("quantization"),
                                             sess_options=options, providers=providers)
            # onnxruntime po cichu wraca na CPU, gdy dostawca GPU się nie załaduje —
            # pomiar „na GPU” byłby wtedy w rzeczywistości pomiarem CPU.
            wanted = (providers or ["CPUExecutionProvider"])[0]
            used = self.runtime_info()["providers"]
            if any(p[0] != wanted for p in used.values()):
                raise SystemExit(f"Parakeet: żądany dostawca {wanted}, użyty {used}. "
                                 "Sprawdź `python -m asr_bench gpu-check`.")
            return
        import nemo.collections.asr as nemo_asr

        self.model = nemo_asr.models.ASRModel.from_pretrained(
            model_name=self.cfg.get("model", "nvidia/parakeet-tdt-0.6b-v3"))
        self.model.eval()

    def runtime_info(self) -> dict:
        if getattr(self, "backend", None) != "onnx":
            return {}
        return {"providers": {f"sesja{k}": s.get_providers()
                              for k, s in enumerate(_sessions(self.model))}}

    def transcribe(self, audio: Path, hints: list[str] | None = None) -> Transcription:
        if self.backend == "onnx":
            return Transcription(self.model.recognize(str(audio)))
        out = self.model.transcribe([str(audio)], batch_size=1, verbose=False)
        if isinstance(out, tuple):  # część wersji NeMo zwraca (najlepsze, wszystkie) hipotezy
            out = out[0]
        hyp = out[0]
        return Transcription(getattr(hyp, "text", hyp))
