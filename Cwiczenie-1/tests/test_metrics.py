"""Metryki na danych ze zbioru nagrania-testowe: prawdziwe referencje
(data/transkrypcje) i prawdziwe wyniki systemów (results/*/base.jsonl)."""

import pytest

from asr_bench.annotation import AnnotationError, parse_reference
from asr_bench.metrics import aggregate, intent_accuracy, score_utterance, span_accuracy

from conftest import NORM, REQUIRES_RESULTS, hypothesis, reference

pytestmark = REQUIRES_RESULTS


def score(system, uid):
    return score_utterance(uid, reference(uid), NORM(hypothesis(system, uid)))


def test_single_substitution():
    # 272664-2, Parakeet: „zimno” -> „zimny”, reszta zgodna
    s = score("parakeet", "272664-2")
    assert (s.sub, s.dele, s.ins, s.n) == (1, 0, 0, 15)
    assert s.substitutions == [("zimno", "zimny")]
    assert s.wer == pytest.approx(1 / 15)
    assert s.c_errors == 1  # o -> y, jedna operacja na poziomie znaków


def test_empty_hypothesis_is_all_deletions():
    # 266539-5, Whisper: filtr VAD odrzucił przesterowane nagranie w hałasie
    s = score("whisper", "266539-5")
    assert s.hyp == [] and (s.sub, s.dele, s.ins) == (0, s.n, 0)
    assert not any(r.ok for r in s.spans)


def test_corpus_wer_is_pooled_not_averaged():
    a, b = score("parakeet", "272664-2"), score("whisper", "266539-5")
    agg = aggregate([a, b])
    assert agg.wer == pytest.approx((1 + 12) / (15 + 12))
    assert agg.wer != pytest.approx((a.wer + b.wer) / 2)


def test_entities_whisper_vs_parakeet():
    # 272644-1: Parakeet skleił „B760, 32” w „B7632” — błąd w nazwie i w liczbie
    w, p = score("whisper", "272644-1"), score("parakeet", "272644-1")
    assert [r.ok for r in w.spans] == [True, True, True, True]
    assert [r.ok for r in p.spans] == [True, False, False, True]
    assert p.spans[1].hyp == "asus b 7632"


def test_insertion_at_entity_boundary_is_not_entity_error():
    # 266877-4, Parakeet: „w Wy Katowicach” — wstawione „wy” przed nazwą
    s = score("parakeet", "266877-4")
    assert "wy" in s.insertions
    katowice = next(r for r in s.spans if r.text == "Katowicach")
    assert katowice.ok


def test_intent_requires_all_intent_spans():
    # 272678-4: Parakeet „peperoni”, „kapriciosa” — intencja (zamówienie dań) niepoprawna
    w, p = score("whisper", "272678-4"), score("parakeet", "272678-4")
    assert w.intent_ok and not p.intent_ok
    assert intent_accuracy([w, p]) == (1, 2)


def test_strict_intent_also_requires_entities():
    # 266877-4, Parakeet: intencja „zwrócić bilet” dobra, ale nazwa pociągu „TLK” zgubiona
    s = score("parakeet", "266877-4")
    assert s.intent_ok and not s.intent_slots_ok
    assert span_accuracy([s], ["ne"]) == (3, 4)  # TLK, Kędzierzyna-Koźla, Rzeszowa Głównego, Katowicach


def test_fuzzy_entity_match_lexus_is():
    # 264463-5: Whisper „Lexus PS” (1 błędna litera) — dopasowanie przybliżone tak, ścisłe nie;
    # Parakeet „XXPS” — nie da się dopasować do katalogu
    lexus = lambda s: next(r for r in s.spans if r.text == "Lexus IS")  # noqa: E731
    w, p = lexus(score("whisper", "264463-5")), lexus(score("parakeet", "264463-5"))
    assert not w.ok and w.cer <= 0.25
    assert not p.ok and p.cer > 0.25
    assert span_accuracy([score("whisper", "264463-5")], ["ne"], max_cer=0.25) == (1, 2)


def test_annotation_errors_on_real_transcript():
    raw = reference("266877-4").raw
    with pytest.raises(AnnotationError):
        parse_reference(raw.replace("[ne:", "[miasto:", 1), NORM)  # nieznana etykieta
    with pytest.raises(AnnotationError):
        parse_reference(raw.replace("]", "", 1), NORM)              # niezamknięty nawias
