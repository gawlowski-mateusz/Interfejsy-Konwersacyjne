"""Miary klasyfikacji (bez zewnętrznych bibliotek ML, żeby było jasne, co jest liczone).

Brak poprawnej odpowiedzi narzędzia (None) traktujemy jako błędną klasyfikację: w macierzy pomyłek
trafia do osobnej kolumny „brak”, a w precyzji nie obciąża żadnej klasy.
Precyzja klasy, której narzędzie ani razu nie przewidziało, jest nieokreślona — w średniej
makro przyjmujemy wtedy 0 (konwencja scikit-learn, zero_division=0) i zaznaczamy to w raporcie.
"""

from __future__ import annotations

import math
from collections import Counter

import numpy as np
from scipy.stats import binomtest

MISSING = "brak"


def confusion(y_true: list[str], y_pred: list[str | None], labels: list[str]) -> list[list[int]]:
    """Wiersze: klasa referencyjna, kolumny: klasa przewidziana (+ kolumna „brak”)."""
    cols = labels + [MISSING]
    idx = {c: i for i, c in enumerate(cols)}
    m = [[0] * len(cols) for _ in labels]
    for t, p in zip(y_true, y_pred):
        m[labels.index(t)][idx[p if p in idx else MISSING]] += 1
    return m


def per_class(y_true, y_pred, labels) -> dict:
    out = {}
    for c in labels:
        tp = sum(t == c and p == c for t, p in zip(y_true, y_pred))
        fp = sum(t != c and p == c for t, p in zip(y_true, y_pred))
        fn = sum(t == c and p != c for t, p in zip(y_true, y_pred))
        prec = tp / (tp + fp) if tp + fp else None
        rec = tp / (tp + fn) if tp + fn else None
        if rec is None:          # klasy nie ma w ocenie referencyjnej
            f1 = None
        elif not prec or not rec:  # brak trafień albo klasa nigdy nieprzewidziana
            f1 = 0.0
        else:
            f1 = 2 * prec * rec / (prec + rec)
        out[c] = {"precision": prec, "recall": rec, "f1": f1, "support": tp + fn,
                  "predicted": tp + fp, "tp": tp, "fp": fp, "fn": fn}
    return out


def summary(y_true, y_pred, labels) -> dict:
    pc = per_class(y_true, y_pred, labels)
    present = [c for c in labels if pc[c]["support"]]
    n = len(y_true)
    acc = sum(t == p for t, p in zip(y_true, y_pred)) / n if n else None

    def macro(key):
        vals = [(pc[c][key] or 0.0) for c in present]
        return sum(vals) / len(vals) if vals else None

    def weighted(key):
        return sum((pc[c][key] or 0.0) * pc[c]["support"] for c in present) / n if n else None

    return {"n": n, "accuracy": acc, "macro_precision": macro("precision"),
            "macro_recall": macro("recall"), "macro_f1": macro("f1"),
            "weighted_f1": weighted("f1"), "balanced_accuracy": macro("recall"),
            "kappa": cohen_kappa(y_true, y_pred), "per_class": pc,
            "confusion": confusion(y_true, y_pred, labels),
            "undefined_precision": [c for c in present if pc[c]["precision"] is None],
            "missing": sum(p is None for p in y_pred)}


def cohen_kappa(a: list, b: list) -> float | None:
    """Zgodność dwóch ocen poprawiona o zgodność przypadkową (brak odpowiedzi = osobna kategoria)."""
    a = [x if x is not None else MISSING for x in a]
    b = [x if x is not None else MISSING for x in b]
    n = len(a)
    if not n:
        return None
    po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / n ** 2
    return (po - pe) / (1 - pe) if pe < 1 else None


def mcnemar(correct_a: list[bool], correct_b: list[bool]) -> dict:
    """Dokładny test McNemara (dwumianowy na parach niezgodnych)."""
    b = sum(x and not y for x, y in zip(correct_a, correct_b))  # A dobrze, B źle
    c = sum(y and not x for x, y in zip(correct_a, correct_b))  # B dobrze, A źle
    p = binomtest(b, b + c, 0.5).pvalue if b + c else 1.0
    return {"a_only": b, "b_only": c, "both": sum(x and y for x, y in zip(correct_a, correct_b)),
            "neither": sum(not x and not y for x, y in zip(correct_a, correct_b)), "p": p}


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float] | None:
    if not n:
        return None
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return ((c - h) / d, (c + h) / d)


def bootstrap(y_true, y_pred, labels, samples=10000, seed=2026) -> dict:
    """95% CI dla accuracy i macro-F1 przez losowanie wypowiedzi ze zwracaniem."""
    rng = np.random.default_rng(seed)
    n = len(y_true)
    if not n:
        return {"accuracy": None, "macro_f1": None}
    t = np.array(y_true, dtype=object)
    p = np.array([x if x is not None else MISSING for x in y_pred], dtype=object)
    accs, f1s = [], []
    for _ in range(samples):
        i = rng.integers(0, n, n)
        tt, pp = t[i], p[i]
        accs.append(float(np.mean(tt == pp)))
        f = []
        for c in labels:
            sup = np.sum(tt == c)
            if not sup:
                continue
            tp = np.sum((tt == c) & (pp == c))
            pred = np.sum(pp == c)
            prec = tp / pred if pred else 0.0
            rec = tp / sup
            f.append(2 * prec * rec / (prec + rec) if prec + rec else 0.0)
        f1s.append(float(np.mean(f)))
    q = lambda v: (float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5)))
    return {"accuracy": q(accs), "macro_f1": q(f1s)}


def binary(y_true, y_pred, positive: set[str]) -> dict:
    """Wykrywanie jednej grupy klas (np. złości) jako zadanie binarne — sygnał dla dialogu."""
    t = [x in positive for x in y_true]
    p = [x in positive for x in y_pred]
    tp = sum(a and b for a, b in zip(t, p))
    fp = sum(b and not a for a, b in zip(t, p))
    fn = sum(a and not b for a, b in zip(t, p))
    tn = sum(not a and not b for a, b in zip(t, p))
    prec = tp / (tp + fp) if tp + fp else None
    rec = tp / (tp + fn) if tp + fn else None
    return {"tp": tp, "fp": fp, "fn": fn, "tn": tn, "precision": prec, "recall": rec,
            "false_alarm_rate": fp / (fp + tn) if fp + tn else None,
            "f1": 2 * prec * rec / (prec + rec) if prec and rec else 0.0}
