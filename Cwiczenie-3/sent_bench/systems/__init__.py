"""Fabryka narzędzi na podstawie [systems.<nazwa>] w config.toml."""

from __future__ import annotations


def make_classifier(cfg, name: str):
    s = cfg.system(name)
    if s["adapter"] == "bielik":
        from .bielik import BielikClassifier
        return BielikClassifier(s, cfg.base)
    if s["adapter"] == "gemini":
        from .gemini import GeminiClassifier
        return GeminiClassifier(s)
    raise SystemExit(f"Nieznany adapter: {s['adapter']}")
