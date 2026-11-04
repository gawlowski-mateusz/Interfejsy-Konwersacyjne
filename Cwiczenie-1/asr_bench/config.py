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

    def path(self, section: str, key: str) -> Path:
        return (self.base / self.raw[section][key]).resolve()

    def section(self, name: str) -> dict:
        return self.raw.get(name, {})

    def system(self, name: str, profile: str | None = None) -> dict:
        """Ustawienia systemu; `profile` nakłada [systems.<name>.profiles.<profile>]."""
        systems = self.raw.get("systems", {})
        if name not in systems:
            raise SystemExit(f"Brak systemu „{name}” w [systems] (dostępne: {', '.join(systems)})")
        cfg = {k: v for k, v in systems[name].items() if k != "profiles"}
        if profile:
            profiles = systems[name].get("profiles", {})
            if profile not in profiles:
                raise SystemExit(f"Brak profilu „{profile}” w [systems.{name}.profiles] "
                                 f"(dostępne: {', '.join(profiles) or 'brak'})")
            cfg.update(profiles[profile])
        return cfg

    @property
    def systems(self) -> list[str]:
        return list(self.raw.get("systems", {}))

    @property
    def results_dir(self) -> Path:
        return self.path("results", "dir")


def load_config(path: str | Path | None = None) -> Config:
    p = Path(path) if path else DEFAULT_CONFIG
    with open(p, "rb") as f:
        raw = tomllib.load(f)
    return Config(raw, p.resolve().parent)
