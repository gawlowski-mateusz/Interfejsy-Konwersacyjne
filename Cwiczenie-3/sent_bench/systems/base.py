"""Wspólny interfejs narzędzia: jedna wypowiedź → surowa odpowiedź modelu i czas."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Reply:
    raw: str                 # tekst odpowiedzi modelu (JSON)
    seconds: float           # czas od wysłania wypowiedzi do otrzymania całej odpowiedzi
    model_version: str = ""  # wersja modelu podana przez usługę/plik
    tokens_in: int | None = None
    tokens_out: int | None = None


class Classifier:
    name = "base"

    def load(self) -> float:
        """Wczytuje model / tworzy klienta; zwraca czas w sekundach."""
        return 0.0

    def classify(self, text: str) -> Reply:
        raise NotImplementedError

    def info(self) -> dict:
        return {}
