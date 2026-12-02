"""Gemini (Google) — przez Gemini API (Google AI Studio), plan bezpłatny.

Ta sama instrukcja systemowa i schemat odpowiedzi co dla Bielika (structured output, temperatura 0).
Klucz API czytany ze zmiennej środowiskowej (domyślnie GEMINI_API_KEY) — nie trafia do wyników.
Czas obejmuje przesłanie przez internet. Między zapytaniami zachowany jest odstęp (limit planu
bezpłatnego); przy odpowiedzi 429/503 zapytanie jest ponawiane z rosnącym odstępem.
"""

from __future__ import annotations

import os
import time

from ..prompt import JSON_SCHEMA, SYSTEM_PROMPT, USER_TEMPLATE
from .base import Classifier, Reply


def _windows_user_env(name: str) -> str | None:
    """Zmienna ustawiona przez `setx` jest widoczna dopiero w nowo uruchomionych programach —
    w już otwartym terminalu odczytujemy ją z rejestru (zmienne użytkownika)."""
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as h:
            return winreg.QueryValueEx(h, name)[0] or None
    except (ImportError, OSError):
        return None


class GeminiClassifier(Classifier):
    name = "gemini"

    def __init__(self, cfg):
        self.cfg = cfg
        self.client = None
        self._last = 0.0

    def load(self) -> float:
        from google import genai

        env = self.cfg.get("api_key_env", "GEMINI_API_KEY")
        key = os.environ.get(env) or _windows_user_env(env)
        if not key:
            raise SystemExit(f"Brak klucza w zmiennej {self.cfg.get('api_key_env', 'GEMINI_API_KEY')} "
                             "— utwórz go w Google AI Studio (README.md)")
        t0 = time.perf_counter()
        self.client = genai.Client(api_key=key)
        return time.perf_counter() - t0

    def _config(self):
        from google.genai import types

        return types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT, temperature=self.cfg.get("temperature", 0.0),
            response_mime_type="application/json", response_json_schema=JSON_SCHEMA)

    def classify(self, text: str) -> Reply:
        from google.genai import errors

        wait = self.cfg.get("min_interval_s", 4.5) - (time.monotonic() - self._last)
        if wait > 0:
            time.sleep(wait)
        delay = 10.0
        for attempt in range(6):
            self._last = time.monotonic()
            t0 = time.perf_counter()
            try:
                r = self.client.models.generate_content(
                    model=self.cfg["model"], contents=USER_TEMPLATE.format(text=text),
                    config=self._config())
            except errors.APIError as e:
                if getattr(e, "code", None) in (429, 500, 503) and attempt < 5:
                    time.sleep(delay)
                    delay *= 2
                    continue
                raise
            dt = time.perf_counter() - t0
            u = r.usage_metadata
            return Reply(r.text or "", dt, getattr(r, "model_version", "") or self.cfg["model"],
                         getattr(u, "prompt_token_count", None),
                         getattr(u, "candidates_token_count", None))
        raise RuntimeError("Gemini: wyczerpano ponowienia")

    def info(self) -> dict:
        return {"model": self.cfg["model"], "temperature": self.cfg.get("temperature", 0.0),
                "min_interval_s": self.cfg.get("min_interval_s", 4.5)}
