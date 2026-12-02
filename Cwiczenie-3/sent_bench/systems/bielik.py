"""Bielik 11B v2.3 Instruct (SpeakLeash) — lokalnie przez llama.cpp (llama-cpp-python), CPU.

Odpowiedź jest ograniczona gramatyką wygenerowaną ze schematu JSON (te same pola co w Gemini),
więc model nie może zwrócić etykiety spoza zbioru. Temperatura 0 i stałe ziarno — wynik powtarzalny.
Wspólny początek polecenia (instrukcja systemowa) jest liczony raz i ponownie używany z pamięci
podręcznej llama.cpp, dlatego pierwsze wywołanie (rozgrzewka) nie wlicza się do pomiaru.
"""

from __future__ import annotations

import time
from pathlib import Path

from ..prompt import JSON_SCHEMA, SYSTEM_PROMPT, USER_TEMPLATE
from .base import Classifier, Reply


class BielikClassifier(Classifier):
    name = "bielik"

    def __init__(self, cfg, base: Path):
        self.cfg = cfg
        self.path = (base / cfg["model"]).resolve()
        self.llm = None

    def load(self) -> float:
        from llama_cpp import Llama

        if not self.path.exists():
            raise SystemExit(f"Brak modelu {self.path} — patrz README.md (pobieranie GGUF)")
        t0 = time.perf_counter()
        self.llm = Llama(model_path=str(self.path), n_ctx=self.cfg.get("n_ctx", 4096),
                         n_threads=self.cfg.get("threads", 8), seed=self.cfg.get("seed", 2026),
                         n_gpu_layers=0, verbose=False)
        return time.perf_counter() - t0

    def classify(self, text: str) -> Reply:
        t0 = time.perf_counter()
        out = self.llm.create_chat_completion(
            messages=[{"role": "system", "content": SYSTEM_PROMPT},
                      {"role": "user", "content": USER_TEMPLATE.format(text=text)}],
            response_format={"type": "json_object", "schema": JSON_SCHEMA},
            temperature=self.cfg.get("temperature", 0.0), seed=self.cfg.get("seed", 2026),
            max_tokens=256)
        dt = time.perf_counter() - t0
        u = out.get("usage", {})
        return Reply(out["choices"][0]["message"]["content"], dt, self.path.name,
                     u.get("prompt_tokens"), u.get("completion_tokens"))

    def info(self) -> dict:
        return {"model": self.path.name, "threads": self.cfg.get("threads", 8),
                "n_ctx": self.cfg.get("n_ctx", 4096), "temperature": self.cfg.get("temperature", 0.0)}
