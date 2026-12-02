"""Miary na małych przykładach policzonych ręcznie (porównanie z definicjami)."""

import pytest

from sent_bench.metrics import binary, cohen_kappa, confusion, mcnemar, summary, wilson

LABELS = ["positive", "negative", "neutral"]
TRUE = ["positive", "positive", "negative", "negative", "negative", "neutral"]
PRED = ["positive", "negative", "negative", "negative", None, "positive"]


def test_confusion_has_missing_column():
    m = confusion(TRUE, PRED, LABELS)
    assert m == [[1, 1, 0, 0],   # positive: 1 dobrze, 1 jako negative
                 [0, 2, 0, 1],   # negative: 2 dobrze, 1 brak odpowiedzi
                 [1, 0, 0, 0]]   # neutral: jako positive


def test_per_class_and_macro():
    s = summary(TRUE, PRED, LABELS)
    assert s["accuracy"] == pytest.approx(3 / 6)
    pc = s["per_class"]
    # positive: TP=1, FP=1 (neutral→positive), FN=1 → P=0.5, R=0.5, F1=0.5
    assert (pc["positive"]["precision"], pc["positive"]["recall"]) == (0.5, 0.5)
    # negative: TP=2, FP=1, FN=1 → P=R=2/3
    assert pc["negative"]["precision"] == pytest.approx(2 / 3)
    # neutral: nigdy nieprzewidziany → precyzja nieokreślona, F1 = 0
    assert pc["neutral"]["precision"] is None and pc["neutral"]["f1"] == 0.0
    assert s["macro_f1"] == pytest.approx((0.5 + 2 / 3 + 0) / 3)
    assert s["undefined_precision"] == ["neutral"] and s["missing"] == 1


def test_kappa_perfect_and_chance():
    assert cohen_kappa(["a", "b", "a", "b"], ["a", "b", "a", "b"]) == pytest.approx(1.0)
    assert cohen_kappa(["a", "a", "b", "b"], ["a", "b", "a", "b"]) == pytest.approx(0.0)


def test_mcnemar_counts_discordant_pairs():
    m = mcnemar([True, True, True, False, False], [True, False, False, True, False])
    assert (m["both"], m["a_only"], m["b_only"], m["neither"]) == (1, 2, 1, 1)
    assert m["p"] == pytest.approx(1.0)  # 2 vs 1 — brak podstaw do różnicy


def test_wilson_interval_contains_proportion():
    lo, hi = wilson(7, 10)
    assert lo < 0.7 < hi and 0 <= lo and hi <= 1


def test_binary_signal():
    b = binary(["anger", "fear", "anger", "joy"], ["anger", "anger", None, "joy"], {"anger"})
    assert (b["tp"], b["fp"], b["fn"], b["tn"]) == (1, 1, 1, 1)
    assert b["precision"] == 0.5 and b["recall"] == 0.5
