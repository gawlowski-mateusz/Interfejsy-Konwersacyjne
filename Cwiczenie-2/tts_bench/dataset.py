"""Wspólny zbiór tekstów testowych (teksty-testowe/).

Konwencja ustalona w roku (readme.txt): folder „Imię Nazwisko”, w nim 5 plików
<nr indeksu>-<nr>-<kategoria>.txt w UTF-8, jedna wypowiedź na plik.
"""

from __future__ import annotations

import random
import re
from dataclasses import dataclass, field
from pathlib import Path

from .config import Config

CATEGORIES = {
    "info": "krótkie komunikaty informacyjne",
    "qna": "pytania i odpowiedzi",
    "numbers": "liczby, daty, godziny i skróty",
    "long": "zdania złożone i dłuższe wypowiedzi",
    "unique-foreign": "nazwy własne i wyrazy obcojęzyczne",
}
NAME_RE = re.compile(r"^(\d{6})-([1-5])-(info|qna|numbers|long|unique-foreign)$")


@dataclass
class Text:
    id: str            # np. 264463-3
    index: str         # nr indeksu autora
    category: str
    text: str
    path: Path

    @property
    def words(self) -> int:
        return len(self.text.split())

    @property
    def marked(self) -> bool:
        """Wypowiedź z pytaniem lub wykrzyknikiem (istotna intonacja)."""
        return "?" in self.text or "!" in self.text


@dataclass
class Dataset:
    texts: list[Text] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    def by_id(self) -> dict[str, Text]:
        return {t.id: t for t in self.texts}


def load_dataset(cfg: Config) -> Dataset:
    root = cfg.path("dataset", "texts_dir")
    ds = Dataset()
    if not root.exists():
        ds.errors.append(f"Brak katalogu z tekstami: {root}")
        return ds
    for f in sorted(root.glob("*/*.txt")):
        m = NAME_RE.match(f.stem)
        if not m:
            ds.errors.append(f"{f.relative_to(root)}: nazwa niezgodna z konwencją")
            continue
        raw = f.read_bytes()
        if raw.startswith(b"\xef\xbb\xbf"):
            ds.warnings.append(f"{f.name}: znacznik BOM (pomijany)")
        try:
            text = raw.decode("utf-8-sig").strip()
        except UnicodeDecodeError:
            ds.errors.append(f"{f.name}: plik nie jest w UTF-8")
            continue
        if not text:
            ds.errors.append(f"{f.name}: pusty plik")
            continue
        if "\n" in text:
            ds.warnings.append(f"{f.name}: kilka linii — złączone spacją")
            text = " ".join(text.split())
        ds.texts.append(Text(f"{m[1]}-{m[2]}", m[1], m[3], text, f))
    ids = [t.id for t in ds.texts]
    for dup in {i for i in ids if ids.count(i) > 1}:
        ds.errors.append(f"{dup}: powtórzony identyfikator")
    return ds


def dataset_stats(ds: Dataset) -> dict:
    per_cat = {c: [t for t in ds.texts if t.category == c] for c in CATEGORIES}
    return {
        "texts": len(ds.texts),
        "authors": len({t.index for t in ds.texts}),
        "characters": sum(len(t.text) for t in ds.texts),
        "words": sum(t.words for t in ds.texts),
        "per_category": {c: len(v) for c, v in per_cat.items()},
        "mean_words": {c: round(sum(t.words for t in v) / len(v), 1) if v else 0
                       for c, v in per_cat.items()},
        "marked": sum(t.marked for t in ds.texts),
    }


def evaluation_subset(cfg: Config, ds: Dataset) -> list[Text]:
    """Teksty do odsłuchu: wszystkie teksty grupy + po N z każdej kategorii ze wspólnej bazy.

    Losowanie deterministyczne (ziarno z config.toml), bez tekstów grupy.
    """
    sec = cfg.section("dataset")
    group = set(sec.get("group_indices", []))
    per_cat = sec.get("common_per_category", 4)
    rng = random.Random(sec.get("seed", 2026))
    own = [t for t in ds.texts if t.index in group]
    common = []
    for cat in CATEGORIES:
        pool = sorted((t for t in ds.texts if t.category == cat and t.index not in group),
                      key=lambda t: t.id)
        common += rng.sample(pool, min(per_cat, len(pool)))
    return own + sorted(common, key=lambda t: t.id)
