"""Pomocnicza miara zrozumiałości: normalizacja skrótów i rozbieżności na prawdziwych transkrypcjach."""

import pytest

from tts_bench.asr_check import normalizer
from tts_bench.evaluate import asr_summary
from tts_bench.synth import load_records

from conftest import CFG, DATASET

norm = normalizer()
REQUIRES_ASR = pytest.mark.skipif(
    not all((CFG.out_dir / s / "asr.jsonl").exists() for s in CFG.systems),
    reason="brak transkrypcji ASR (uruchom asr-check)")


@pytest.mark.parametrize("text, spoken", [
    # poprawne rozwinięcie skrótu nie jest błędem (teksty: 266853-4, 272995-3, 264463-3)
    ("Ustaw grzałkę na 24–25 °C, ok. 3 tyg.", "Ustaw grzałkę na 24-25 stopni Celsjusza, około 3 tygodni"),
    ("Wrocław Gł., ul. Legnicka", "Wrocław Główny, ulica Legnicka"),
    ("Na stanie jest 14 szt., godz. 15:30, w ciągu 24 h", "Na stanie jest 14 sztuk, godzina 15:30, w ciągu 24 godzin"),
    ("od 15.07.2026 do 22.07.2026", "od 15 lipca 2026 roku do 22 lipca 2026 roku"),
])
def test_correct_abbreviation_expansion_matches(text, spoken):
    assert norm(text) == norm(spoken)


@pytest.mark.parametrize("text, wrong", [
    ("temp. 175 °C", "temp. 175 stopni C"),           # Piper, 272642-3: symbol nierozwinięty
    ("Wrocław Gł.", "Wrocław G"),                      # Piper, 266539-3
    ("zamówienie nr 48216", "zamówienie nr 48016"),    # Piper, 272652-3
])
def test_wrong_reading_stays_an_error(text, wrong):
    assert norm(text) != norm(wrong)


@REQUIRES_ASR
def test_asr_discrepancies_on_group_texts():
    by = {s: asr_summary(load_records(CFG.out_dir / s / "asr.jsonl"), DATASET.texts, norm)
          for s in CFG.systems}
    # 264463-3: Chirp 3 HD rozwinął „nr kat.” jako „numer katolicki”
    assert ("kat", "katolicki") in [tuple(d) for d in by["google"]["per_text"]["264463-3"]["diffs"]]
    # Piper nie rozwija „°C” — rozbieżność „celsjusza → c” w kilku tekstach
    assert any(("celsjusza", "c") == tuple(d) for d, _ in by["piper"]["top_diffs"])
    for s in CFG.systems:
        assert by[s]["texts"] == 164 and 0 <= by[s]["wer"] < 0.1
