"""Testy wyłącznie na wspólnym zbiorze tekstów (teksty-testowe/) i wygenerowanych nagraniach."""

from pathlib import Path

import pytest

from tts_bench.config import load_config
from tts_bench.dataset import load_dataset

ROOT = Path(__file__).resolve().parent.parent
CFG = load_config(ROOT / "config.toml")
DATASET = load_dataset(CFG)

REQUIRES_TEXTS = pytest.mark.skipif(not DATASET.texts, reason="brak teksty-testowe/")
REQUIRES_AUDIO = pytest.mark.skipif(
    not all((CFG.out_dir / "audio" / s).exists() for s in CFG.systems),
    reason="brak nagrań w wyniki/audio (uruchom synthesize)")
REQUIRES_TEST_SET = pytest.mark.skipif(
    not (CFG.out_dir / "odsluch" / "klucz" / "klucz.csv").exists(),
    reason="brak zestawu odsłuchowego (uruchom prepare-test)")
