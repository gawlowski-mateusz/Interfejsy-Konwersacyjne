"""Testy na wspólnym zbiorze teksty-sentyment/ i na prostych przykładach liczonych ręcznie."""

from pathlib import Path

import pytest

from sent_bench.config import load_config
from sent_bench.dataset import load_dataset

ROOT = Path(__file__).resolve().parent.parent
CFG = load_config(ROOT / "config.toml")
DATASET = load_dataset(CFG)

REQUIRES_TEXTS = pytest.mark.skipif(not DATASET.items, reason="brak teksty-sentyment/")
