"""Miary jakości transkrypcji liczone dla jednej wypowiedzi i dla zbiorów wypowiedzi.

WER i CER wyznacza biblioteka jiwer; z dopasowania słów (alignment) korzystają
też miary informacji kluczowych: fragment oznaczony w referencji jest rozpoznany
poprawnie, gdy wszystkie jego słowa są w dopasowaniu zgodne („equal”) i wewnątrz
fragmentu nie ma wstawień.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from typing import Iterable

import jiwer

from .annotation import Reference

# Grupy etykiet odpowiadające kryteriom z tabeli ćwiczenia
ENTITY_GROUPS = {
    "named_entities": ("ne",),
    "dates_numbers": ("czas", "liczba"),
    "exclamations": ("wykrz",),
}


@dataclass
class SpanResult:
    tags: frozenset[str]
    text: str
    ok: bool
    hyp: str  # fragment hipotezy dopasowany do encji (do analizy błędów)
    ref: str = ""  # znormalizowany fragment referencji

    @property
    def cer(self) -> float:
        """Odsetek błędnych znaków fragmentu — podstawa dopasowania przybliżonego."""
        if not self.hyp:
            return 1.0
        return jiwer.cer(self.ref, self.hyp) if self.ref else 0.0


@dataclass
class UtteranceScore:
    id: str
    ref: list[str]
    hyp: list[str]
    sub: int
    dele: int
    ins: int
    hits: int
    c_sub: int
    c_dele: int
    c_ins: int
    c_n: int
    spans: list[SpanResult] = field(default_factory=list)
    intent_ok: bool | None = None       # None: wypowiedź bez oznaczonej intencji
    intent_slots_ok: bool | None = None  # wariant ścisły: intencja + wszystkie encje
    substitutions: list[tuple[str, str]] = field(default_factory=list)
    deletions: list[str] = field(default_factory=list)
    insertions: list[str] = field(default_factory=list)

    @property
    def n(self) -> int:
        return len(self.ref)

    @property
    def errors(self) -> int:
        return self.sub + self.dele + self.ins

    @property
    def wer(self) -> float:
        return self.errors / self.n if self.n else float(self.ins > 0)

    @property
    def c_errors(self) -> int:
        return self.c_sub + self.c_dele + self.c_ins


def score_utterance(uid: str, ref: Reference, hyp_tokens: list[str]) -> UtteranceScore:
    ref_tokens = ref.tokens
    ref_s, hyp_s = " ".join(ref_tokens), " ".join(hyp_tokens)

    if ref_tokens:
        w = jiwer.process_words(ref_s, hyp_s)
        chunks = w.alignments[0]
        sub, dele, ins, hits = w.substitutions, w.deletions, w.insertions, w.hits
    else:  # referencja pusta po normalizacji (np. same zdarzenia pozawerbalne)
        chunks = []
        sub = dele = hits = 0
        ins = len(hyp_tokens)

    if ref_s:
        c = jiwer.process_characters(ref_s, hyp_s)
        c_sub, c_dele, c_ins = c.substitutions, c.deletions, c.insertions
    else:
        c_sub = c_dele = 0
        c_ins = len(hyp_s)

    equal = [False] * len(ref_tokens)
    hyp_of_ref: list[list[str]] = [[] for _ in ref_tokens]
    insert_points: list[int] = []
    substitutions: list[tuple[str, str]] = []
    deletions: list[str] = []
    insertions: list[str] = []
    for ch in chunks:
        r = ref_tokens[ch.ref_start_idx:ch.ref_end_idx]
        h = hyp_tokens[ch.hyp_start_idx:ch.hyp_end_idx]
        if ch.type == "equal":
            for k in range(ch.ref_start_idx, ch.ref_end_idx):
                equal[k] = True
                hyp_of_ref[k] = [ref_tokens[k]]
        elif ch.type == "substitute":
            substitutions.extend(zip(r, h))
            for off, k in enumerate(range(ch.ref_start_idx, ch.ref_end_idx)):
                hyp_of_ref[k] = [h[off]]
        elif ch.type == "delete":
            deletions.extend(r)
        elif ch.type == "insert":
            insertions.extend(h)
            insert_points.append(ch.ref_start_idx)
    if not ref_tokens:
        insertions = list(hyp_tokens)

    spans: list[SpanResult] = []
    for s in ref.spans:
        ok = all(equal[s.start:s.end]) and not any(s.start < p < s.end for p in insert_points)
        hyp_text = " ".join(t for k in range(s.start, s.end) for t in hyp_of_ref[k])
        spans.append(SpanResult(s.tags, s.text, ok, hyp_text, " ".join(ref_tokens[s.start:s.end])))

    intent = [r for r in spans if "intencja" in r.tags]
    intent_ok = all(r.ok for r in intent) if intent else None
    slots = [r for r in spans if r.tags & {"intencja", "ne", "czas", "liczba"}]
    intent_slots_ok = all(r.ok for r in slots) if intent else None

    return UtteranceScore(
        uid, ref_tokens, hyp_tokens, sub, dele, ins, hits,
        c_sub, c_dele, c_ins, len(ref_s), spans, intent_ok, intent_slots_ok,
        substitutions, deletions, insertions,
    )


# -- agregacja ---------------------------------------------------------------

@dataclass
class Aggregate:
    utterances: int
    words: int
    sub: int
    dele: int
    ins: int
    chars: int
    c_errors: int

    @property
    def wer(self) -> float | None:
        return (self.sub + self.dele + self.ins) / self.words if self.words else None

    @property
    def cer(self) -> float | None:
        return self.c_errors / self.chars if self.chars else None

    def as_dict(self) -> dict:
        return {
            "utterances": self.utterances, "words": self.words, "S": self.sub,
            "D": self.dele, "I": self.ins, "WER": self.wer, "CER": self.cer,
        }


def aggregate(scores: Iterable[UtteranceScore]) -> Aggregate:
    """WER zbioru = suma błędów / suma słów referencji (nie średnia z wypowiedzi)."""
    scores = list(scores)
    return Aggregate(
        utterances=len(scores),
        words=sum(s.n for s in scores),
        sub=sum(s.sub for s in scores),
        dele=sum(s.dele for s in scores),
        ins=sum(s.ins for s in scores),
        chars=sum(s.c_n for s in scores),
        c_errors=sum(s.c_errors for s in scores),
    )


def span_accuracy(scores: Iterable[UtteranceScore], tags: Iterable[str],
                  max_cer: float | None = None) -> tuple[int, int]:
    """(poprawnie rozpoznane, wszystkie) dla fragmentów z którąkolwiek z etykiet.

    max_cer=None: reguła ścisła (wszystkie słowa zgodne). max_cer=x: dopasowanie przybliżone —
    fragment liczy się, jeśli odsetek błędnych znaków nie przekracza x (np. „toyota corolli”
    wobec „toyoty corolli”), czyli gdy dopasowanie rozmyte do katalogu znalazłoby właściwą nazwę.
    """
    tags = set(tags)
    hits = total = 0
    for s in scores:
        for r in s.spans:
            if r.tags & tags:
                total += 1
                hits += r.ok if max_cer is None else (r.ok or r.cer <= max_cer)
    return hits, total


def intent_accuracy(scores: Iterable[UtteranceScore], strict: bool = False) -> tuple[int, int]:
    vals = [(s.intent_slots_ok if strict else s.intent_ok) for s in scores]
    vals = [v for v in vals if v is not None]
    return sum(vals), len(vals)


def error_counters(scores: Iterable[UtteranceScore]) -> dict[str, Counter]:
    subs, dels, ins = Counter(), Counter(), Counter()
    for s in scores:
        subs.update(f"{r} → {h}" for r, h in s.substitutions)
        dels.update(s.deletions)
        ins.update(s.insertions)
    return {"substitutions": subs, "deletions": dels, "insertions": ins}


def ratio(pair: tuple[int, int]) -> float | None:
    hits, total = pair
    return hits / total if total else None

