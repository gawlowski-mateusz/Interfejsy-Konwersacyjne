"""Wygenerowane nagrania: wspólny format, analiza mowy, wyrównanie głośności, anonimizacja."""

import json
import re

import numpy as np

from tts_bench.audio import frame_db, normalize_loudness, read_wav, speech_profile
from tts_bench.listening import load_key

from conftest import CFG, DATASET, REQUIRES_AUDIO, REQUIRES_TEST_SET


@REQUIRES_AUDIO
def test_all_systems_share_the_same_audio_format():
    rate = CFG.section("audio")["sample_rate"]
    for s in CFG.systems:
        x, r = read_wav(CFG.out_dir / "audio" / s / "264463-1.wav")
        assert r == rate and x.ndim == 1 and len(x) > rate      # mono, > 1 s


@REQUIRES_AUDIO
def test_speech_profile_on_question_with_pause():
    # 264463-2 ma trzy zdania (dwa pytania) — oba systemy robią między nimi pauzy
    for s in CFG.systems:
        x, rate = read_wav(CFG.out_dir / "audio" / s / "264463-2.wav")
        p = speech_profile(x, rate)
        assert 0 < p["speech_s"] <= p["duration_s"]
        assert p["pauses"] >= 2


@REQUIRES_AUDIO
def test_loudness_normalization_equalizes_systems():
    levels = []
    for s in CFG.systems:
        x, rate = read_wav(CFG.out_dir / "audio" / s / "264463-4.wav")
        y = normalize_loudness(x, rate, -20.0, -1.0)
        db = frame_db(y, rate)
        hop = int(0.02 * rate)
        active = db > db.max() - 40
        frames = y[: len(db) * hop].reshape(-1, hop)[active]
        levels.append(20 * np.log10(np.sqrt(np.mean(frames ** 2))))
        assert np.max(np.abs(y)) <= 10 ** (-1 / 20) + 1e-4
    assert abs(levels[0] - levels[1]) < 1.5


@REQUIRES_TEST_SET
def test_anonymization_key_covers_every_clip_once():
    key = load_key(CFG)
    files = {p.stem for p in (CFG.out_dir / "odsluch" / "audio").glob("*.wav")}
    assert set(key) == files and len(key) == 60
    pairs = {(k["system"], k["text_id"]) for k in key.values()}
    assert len(pairs) == 60                                   # każdy tekst raz w każdym systemie
    form = (CFG.out_dir / "odsluch" / "formularz.html").read_text(encoding="utf-8")
    data = json.loads(re.search(r"const D = (\{.*?\});\n", form, re.S).group(1))
    # formularz nie zdradza systemu: nagrania mają tylko kod i tekst
    assert all(set(c) == {"code", "text"} for c in data["clips"]) and len(data["clips"]) == 60
    assert set(data["stability"]) == {"A", "B"}
    assert all(t in DATASET.by_id() for _, t in pairs)
