"""Wczytywanie config.toml; ścieżki względne liczone od katalogu pliku konfiguracji."""

from __future__ import annotations

import tomllib
from dataclasses import dataclass
from pathlib import Path

DEFAULT_CONFIG = Path(__file__).resolve().parent.parent / "config.toml"


@dataclass
class Config:
    raw: dict
    base: Path

    def section(self, name: str) -> dict:
        return self.raw.get(name, {})

    def path(self, section: str, key: str) -> Path:
        return (self.base / self.raw[section][key]).resolve()

    def system(self, name: str) -> dict:
        systems = self.raw.get("systems", {})
        if name not in systems:
            raise SystemExit(f"Brak systemu „{name}” w [systems] (dostępne: {', '.join(systems)})")
        return systems[name]

    @property
    def systems(self) -> list[str]:
        return list(self.raw.get("systems", {}))

    @property
    def out_dir(self) -> Path:
        return self.path("output", "dir")


def load_config(path: str | Path | None = None) -> Config:
    p = Path(path) if path else DEFAULT_CONFIG
    with open(p, "rb") as f:
        raw = tomllib.load(f)
    return Config(raw, p.resolve().parent)
