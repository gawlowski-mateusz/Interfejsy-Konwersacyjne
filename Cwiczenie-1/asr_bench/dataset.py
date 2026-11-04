"""Wspólny zbiór testowy: nazewnictwo plików, metadane, walidacja i statystyki.

Nazwy plików jak we wspólnej bazie nagrania-testowe: <nr albumu>-<nr nagrania>,
np. 272644-3.wav i 272644-3.txt. Kategoria wynika z numeru nagrania wg kolejności
z opisu ćwiczenia (1-2 POL, 3 SPO, 4 ENT, 5 HAL; opcjonalnie 6 OGL).

Mówca i kategoria wynikają z nazwy pliku; metadata.csv (opcjonalny) uzupełnia
lub nadpisuje pozostałe pola.
"""

from __future__ import annotations

import csv
import re
import wave
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

from .annotation import TAGS, AnnotationError, Reference, parse_reference
from .config import Config
from .normalize import Normalizer

CATEGORIES = {
    "POL": "polecenia i pytania typowe dla interfejsu",
    "SPO": "wypowiedzi spontaniczne (wahania, powtórzenia, wykrzyknienia, urwane)",
    "ENT": "nazwy własne, liczby, daty, terminy specjalistyczne",
    "HAL": "trudne warunki akustyczne (szum w tle)",
    "OGL": "ogólne nagrania mowy",
}
ACOUSTIC = {"czyste", "zaklocone"}
ALBUM_ID_RE = re.compile(r"^(\d{5,6})-([1-6])$")
ALBUM_CATEGORIES = {"1": "POL", "2": "POL", "3": "SPO", "4": "ENT", "5": "HAL", "6": "OGL"}
AUDIO_EXT = (".wav", ".flac", ".mp3", ".m4a", ".ogg", ".opus", ".webm", ".aac")

# Wymagania z opisu ćwiczenia
MIN_UTTERANCES = 200
MIN_SPEAKERS = 25
MAX_MINUTES = 90


def parse_id(uid: str) -> tuple[str, str] | None:
    """(mówca, kategoria) z nazwy nagrania albo None, gdy nazwa nie pasuje do konwencji."""
    if m := ALBUM_ID_RE.match(uid):
        return m.group(1), ALBUM_CATEGORIES[m.group(2)]
    return None


@dataclass
class Utterance:
    id: str
    speaker: str
    category: str
    acoustic: str
    transcript: Path
    ref: Reference
    audio: Path | None = None
    duration: float | None = None
    meta: dict = field(default_factory=dict)


@dataclass
class Dataset:
    utterances: list[Utterance]
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    excluded: list[str] = field(default_factory=list)  # wyłączone z oceny ([dataset] exclude)

    def by_id(self) -> dict[str, Utterance]:
        return {u.id: u for u in self.utterances}


def wav_info(path: Path) -> tuple[float, int, int, int] | None:
    """(czas trwania [s], częstotliwość, kanały, bajty na próbkę) dla plików WAV PCM."""
    try:
        with wave.open(str(path), "rb") as w:
            return w.getnframes() / w.getframerate(), w.getframerate(), w.getnchannels(), w.getsampwidth()
    except (wave.Error, EOFError):
        return None


def _read_metadata(path: Path) -> dict[str, dict]:
    if not path.exists():
        return {}
    with open(path, encoding="utf-8-sig", newline="") as f:
        sample = f.read(4096)
        f.seek(0)
        dialect = csv.Sniffer().sniff(sample, delimiters=",;\t")
        return {row["id"].strip(): {k: (v or "").strip() for k, v in row.items()}
                for row in csv.DictReader(f, dialect=dialect) if row.get("id")}


def load_dataset(cfg: Config, normalizer: Normalizer, audio_dir: Path | None = None) -> Dataset:
    ds_cfg = cfg.section("dataset")
    transcripts_dir = cfg.path("dataset", "transcripts_dir")
    audio_dir = audio_dir or cfg.path("dataset", "audio_dir")
    metadata = _read_metadata(cfg.path("dataset", "metadata")) if "metadata" in ds_cfg else {}

    ds = Dataset([])
    if not transcripts_dir.exists():
        ds.errors.append(f"brak katalogu transkrypcji {transcripts_dir}")
        return ds

    audio_files = {p.stem: p for p in audio_dir.glob("*") if p.suffix.lower() in AUDIO_EXT} \
        if audio_dir.exists() else {}
    exclude = set(ds_cfg.get("exclude", []))

    for txt in sorted(transcripts_dir.glob("*.txt")):
        uid = txt.stem
        if uid in exclude:
            ds.excluded.append(uid)
            continue
        parsed = parse_id(uid)
        if not parsed:
            ds.errors.append(f"{txt.name}: nazwa niezgodna z konwencją <nr albumu>-<nr>")
            continue
        speaker, category = parsed
        meta = metadata.get(uid, {})
        acoustic = meta.get("acoustic") or ("zaklocone" if category == "HAL" else "czyste")
        if acoustic not in ACOUSTIC:
            ds.errors.append(f"{uid}: acoustic='{acoustic}', dozwolone: {sorted(ACOUSTIC)}")
            continue
        try:
            ref = parse_reference(txt.read_text(encoding="utf-8-sig"), normalizer)
        except AnnotationError as e:
            ds.errors.append(f"{txt.name}: {e}")
            continue
        if not ref.tokens:
            ds.warnings.append(f"{uid}: referencja pusta po normalizacji")
        ds.warnings.extend(f"{uid}: {w}" for w in ref.warnings)

        audio = audio_files.get(uid)
        duration = None
        if audio is None:
            ds.warnings.append(f"{uid}: brak pliku audio w {audio_dir}")
        elif audio.suffix.lower() == ".wav":
            info = wav_info(audio)
            if info is None:
                ds.warnings.append(f"{uid}: nieczytelny WAV (uruchom `prepare`)")
            else:
                duration, rate, channels, width = info
                if (rate, channels, width) != (16000, 1, 2):
                    ds.warnings.append(f"{uid}: WAV {rate} Hz, {channels} kan., {8 * width} bit "
                                       "— oczekiwane 16 kHz mono 16 bit (uruchom `prepare`)")
        ds.utterances.append(Utterance(uid, speaker, category, acoustic, txt, ref, audio, duration, meta))

    for uid in sorted(set(audio_files) - {u.id for u in ds.utterances} - exclude):
        if parse_id(uid):
            ds.warnings.append(f"{uid}: plik audio bez transkrypcji")
    for uid in sorted(set(metadata) - {u.id for u in ds.utterances}):
        ds.warnings.append(f"{uid}: wiersz w metadata.csv bez transkrypcji")
    return ds


def dataset_stats(ds: Dataset) -> dict:
    utts = ds.utterances
    durations = [u.duration for u in utts if u.duration is not None]
    speakers = Counter(u.speaker for u in utts)
    tags = Counter(t for u in utts for s in u.ref.spans for t in s.tags)
    stats = {
        "utterances": len(utts),
        "speakers": len(speakers),
        "words_reference": sum(len(u.ref.plain.split()) for u in utts),
        "words_normalized": sum(len(u.ref.tokens) for u in utts),
        "minutes": sum(durations) / 60 if durations else None,
        "with_audio": sum(u.audio is not None for u in utts),
        "mean_duration_s": sum(durations) / len(durations) if durations else None,
        "per_category": {c: sum(u.category == c for u in utts) for c in CATEGORIES},
        "per_acoustic": {a: sum(u.acoustic == a for u in utts) for a in sorted(ACOUSTIC)},
        "per_tag": {t: tags.get(t, 0) for t in TAGS},
        "utterances_with_intent": sum(any("intencja" in s.tags for s in u.ref.spans) for u in utts),
        "per_speaker_min": min(speakers.values()) if speakers else 0,
        "per_speaker_max": max(speakers.values()) if speakers else 0,
        "excluded": list(ds.excluded),
    }
    checks = []
    if stats["utterances"] < MIN_UTTERANCES:
        checks.append(f"liczba wypowiedzi {stats['utterances']} < {MIN_UTTERANCES}")
    if stats["speakers"] < MIN_SPEAKERS:
        checks.append(f"liczba mówców {stats['speakers']} < {MIN_SPEAKERS}")
    if stats["minutes"] is not None and stats["minutes"] > MAX_MINUTES:
        checks.append(f"łączny czas {stats['minutes']:.1f} min > {MAX_MINUTES} min")
    stats["requirements_unmet"] = checks
    return stats
