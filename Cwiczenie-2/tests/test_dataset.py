"""Zbiór tekstów i wybór podzbioru do odsłuchu."""

import pytest

from tts_bench.dataset import CATEGORIES, NAME_RE, dataset_stats, evaluation_subset

from conftest import CFG, DATASET, REQUIRES_TEXTS


@pytest.mark.parametrize("name, ok", [
    ("264463-3-numbers", True), ("272652-5-unique-foreign", True),
    ("264463-3-liczby", False), ("264463-6-info", False), ("26446-1-info", False),
])
def test_file_naming_convention(name, ok):
    assert bool(NAME_RE.match(name)) is ok


@REQUIRES_TEXTS
def test_dataset_loads_without_errors():
    assert not DATASET.errors
    st = dataset_stats(DATASET)
    assert st["texts"] == 164 and st["authors"] == 33
    assert set(st["per_category"]) == set(CATEGORIES)
    assert st["per_category"]["info"] == 32 and st["per_category"]["long"] == 33


@REQUIRES_TEXTS
def test_group_texts_are_in_the_dataset():
    by = DATASET.by_id()
    # 264463-3: liczby, kwoty, data, godzina i skróty — przypadek trudny dla TTS
    t = by["264463-3"]
    assert t.category == "numbers" and "87139-50100" in t.text and "godz." in t.text
    assert by["272652-2"].marked          # pytania — intonacja


@REQUIRES_TEXTS
def test_evaluation_subset_is_group_plus_20_common_texts():
    sub = evaluation_subset(CFG, DATASET)
    ids = [t.id for t in sub]
    group = set(CFG.section("dataset")["group_indices"])
    own = [t for t in sub if t.index in group]
    common = [t for t in sub if t.index not in group]
    assert len(own) == 10 and len(common) == 20 and len(set(ids)) == 30
    assert {c: sum(t.category == c for t in common) for c in CATEGORIES} == {c: 4 for c in CATEGORIES}
    assert ids == [t.id for t in evaluation_subset(CFG, DATASET)]   # deterministyczne
