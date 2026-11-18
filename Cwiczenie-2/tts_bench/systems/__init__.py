from .base import Synthesis, TTSSystem


def create_system(cfg: dict) -> TTSSystem:
    adapter = cfg.get("adapter")
    if adapter == "piper":
        from .piper_tts import PiperSystem
        return PiperSystem(cfg)
    if adapter == "google":
        from .google_tts import GoogleTTSSystem
        return GoogleTTSSystem(cfg)
    raise SystemExit(f"Nieznany adapter TTS: {adapter}")


__all__ = ["Synthesis", "TTSSystem", "create_system"]
