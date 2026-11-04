"""Zbiór nagrania-testowe: walidacja, poziomy nagrań i pełna ewaluacja z raportem."""

import pytest

from asr_bench.audio import estimate_snr, read_wav
from asr_bench.config import load_config
from asr_bench.dataset import dataset_stats, parse_id
from asr_bench.evaluate import CRITERIA, evaluate_all, write_outputs

from conftest import CFG, DATASET, REQUIRES_AUDIO, REQUIRES_DATA, REQUIRES_RESULTS


def test_naming_convention_of_the_dataset():
    assert parse_id("272644-1") == ("272644", "POL")
    assert parse_id("272644-3") == ("272644", "SPO")
    assert parse_id("272644-4") == ("272644", "ENT")
    assert parse_id("272644-5") == ("272644", "HAL")
    assert parse_id("272691-4​") is None  # niewidoczny znak z oddanego pliku — usuwa go `prepare`


@REQUIRES_DATA
def test_dataset_validates():
    assert not DATASET.errors
    st = dataset_stats(DATASET)
    # 190 nagrań z transkrypcjami, 4 wyłączone (referencja niezgodna z nagraniem)
    assert st["excluded"] == ["276263-2", "276263-3", "276263-4", "276264-2"]
    assert st["utterances"] == 186 and st["speakers"] == 38
    assert st["per_category"] == {"POL": 74, "SPO": 37, "ENT": 37, "HAL": 38, "OGL": 0}
    assert st["per_acoustic"] == {"czyste": 156, "zaklocone": 30}
    assert st["utterances_with_intent"] == 186
    # ćwiczenie: ok. 200 wypowiedzi i ≥ 25 mówców — liczba mówców spełniona
    assert st["speakers"] >= 25
    assert st["requirements_unmet"] == ["liczba wypowiedzi 186 < 200"]


@REQUIRES_DATA
def test_domain_subset_is_the_automotive_speakers():
    domain = set(CFG.section("domain")["speakers"])
    utts = [u for u in DATASET.utterances if u.speaker in domain]
    assert len(utts) == 25
    # 264463-5: zamienniki filtra kabinowego do Lexusa IS z 2003 r. — sedno projektu
    spans = {s.text: s.tags for s in DATASET.by_id()["264463-5"].ref.spans}
    assert spans["Lexus IS"] == {"ne"} and "intencja" in spans["filtra kabinowego"]
    assert "kod" in {t for s in DATASET.by_id()["264463-4"].ref.spans for t in s.tags}


@REQUIRES_DATA
def test_all_references_parse_cleanly():
    for u in DATASET.utterances:
        assert u.ref.tokens and not u.ref.warnings, u.id
        for s in u.ref.spans:
            assert 0 <= s.start < s.end <= len(u.ref.tokens), u.id


@REQUIRES_AUDIO
def test_noisy_recording_has_lower_snr_than_same_speaker():
    by_id = DATASET.by_id()
    for speaker in ("272650", "266877", "272999"):
        clean = estimate_snr(read_wav(by_id[f"{speaker}-1"].audio))
        noisy = estimate_snr(read_wav(by_id[f"{speaker}-5"].audio))
        assert noisy < clean - 10, speaker


@REQUIRES_AUDIO
def test_audio_is_16khz_mono():
    assert not [w for w in DATASET.warnings if "oczekiwane 16 kHz" in w]
    assert all(u.duration and u.duration > 1 for u in DATASET.utterances)


@REQUIRES_RESULTS
def test_full_evaluation_and_report(tmp_path):
    result = evaluate_all(CFG)
    systems = {s.name: s for s in result["systems"]}
    assert set(systems) >= {"whisper", "parakeet"}
    for s in systems.values():
        o = s.metrics["overall"]
        assert o["words"] == sum(x.n for x in s.scores.values())
        assert o["S"] + o["D"] + o["I"] == sum(x.errors for x in s.scores.values())
        assert all(v is None or 0 <= v <= 1 for v in s.criteria.values())
        assert set(s.criteria) == set(CRITERIA)
        assert 0 <= s.total <= 1
        rob = s.metrics["robustness"]
        noisy_speakers = {u.speaker for u in DATASET.utterances if u.acoustic == "zaklocone"}
        assert rob["speakers"] == len(noisy_speakers) and rob["delta"] == rob["delta_matched"]
        assert s.metrics["domain"]["utterances"] == 25

    n = len(DATASET.utterances)
    pair = result["pairs"][0]["groups"]["wszystkie"]
    assert pair["utterances"] == n
    assert pair["a_better"] + pair["b_better"] + pair["ties"] == n
    assert pair["ci95"][0] <= pair["delta_wer"] <= pair["ci95"][1]
    assert result["pairs"][0]["groups"]["domena"]["utterances"] == 25

    paths = write_outputs(result, tmp_path)
    report = paths["report"].read_text(encoding="utf-8")
    for heading in ("## 1. Zbiór testowy", "## 2. Ocena ważona", "## 6. Odporność",
                    "## 10. Porównanie sparowane", "## 12. Zestawienie pomocnicze"):
        assert heading in report
    rows = paths["utterances"].read_text(encoding="utf-8-sig").splitlines()
    assert len(rows) == 1 + n * len(systems)
    assert (paths["latex"] / "makra.tex").exists() and (paths["latex"] / "tab_domena.tex").exists()


@REQUIRES_RESULTS
def test_reference_check_finds_exactly_the_excluded_recordings():
    # bez listy wykluczeń reguła kontroli referencji wskazuje te same 4 nagrania
    cfg = load_config(CFG.base / "config.toml")
    excluded = cfg.raw["dataset"].pop("exclude")
    result = evaluate_all(cfg)
    assert sorted(x["id"] for x in result["suspect_refs"]) == sorted(excluded)


@REQUIRES_RESULTS
def test_domain_hints_experiment():
    whisper = next(s for s in evaluate_all(CFG)["systems"] if s.name == "whisper")
    if "hints" not in whisper.metrics:
        pytest.skip("brak wariantu hints")
    changes = {(c["id"], c["text"]): c["fixed"] for c in whisper.metrics["hints_changes"]}
    assert changes[("264463-5", "ASO Toyota")] is True    # „asset toyota” -> „ASO Toyota”
    assert len(whisper.variants["hints"]) == 25           # tylko podzbiór motoryzacyjny


@pytest.mark.parametrize("bad", ["272644_1", "272644", "272644-7"])
def test_names_outside_convention_rejected(bad):
    assert parse_id(bad) is None
