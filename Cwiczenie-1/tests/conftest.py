"""Wspólne dane testów: wyłącznie zbiór nagrania-testowe (data/) i wyniki systemów (results/).

Testy wymagające nagrań audio lub wyników transkrypcji są pomijane, jeśli ich brak
(np. w świeżej kopii repozytorium, do której nie trafiają nagrania).
"""

from pathlib import Path

import pytest

from asr_bench.config import load_config
from asr_bench.dataset import load_dataset
from asr_bench.normalize import Normalizer
from asr_bench.run import load_results

ROOT = Path(__file__).resolve().parent.parent
CFG = load_config(ROOT / "config.toml")
NORM = Normalizer.from_config(CFG.section("normalization"))
DATASET = load_dataset(CFG, NORM)
SYSTEMS = ("whisper", "parakeet")
RESULTS = {s: load_results(CFG.results_dir / s / "base.jsonl") for s in SYSTEMS}

REQUIRES_DATA = pytest.mark.skipif(not DATASET.utterances, reason="brak transkrypcji w data/")
REQUIRES_AUDIO = pytest.mark.skipif(
    not any(u.audio for u in DATASET.utterances), reason="brak nagrań w data/audio (uruchom prepare)")
REQUIRES_RESULTS = pytest.mark.skipif(
    not DATASET.utterances
    or not all({u.id for u in DATASET.utterances} <= set(r) for r in RESULTS.values()),
    reason="brak kompletnych wyników w results/ (uruchom transcribe)")


def reference(uid: str):
    return DATASET.by_id()[uid].ref


def hypothesis(system: str, uid: str) -> str:
    return RESULTS[system][uid]["text"]
