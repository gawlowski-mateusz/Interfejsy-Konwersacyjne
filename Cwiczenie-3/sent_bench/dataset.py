"""Wspólny zbiór wypowiedzi z oceną referencyjną (teksty-sentyment/) i ich cechy.

Konwencja z readme.txt zbioru: <Imię Nazwisko>/<nr indeksu>-<sentyment>-<emocja>.txt,
jedna wypowiedź w pliku; nazwa pliku jest oceną referencyjną autora.
"""

from __future__ import annotations

import re
import unicodedata
from collections import Counter
from dataclasses import dataclass, field

SENTIMENTS = {"positive": "pozytywny", "negative": "negatywny", "neutral": "neutralny"}
EMOTIONS = {"joy": "radość", "sadness": "smutek", "anger": "złość", "fear": "strach / niepokój",
            "irony": "ironia / sarkazm", "none": "brak dominującej emocji"}
# typowe połączenia sentymentu i emocji; pozostałe (np. neutral-anger, positive-sadness)
# to wypowiedzi mieszane lub niejednoznaczne w ocenie samego autora
CANONICAL = {("positive", "joy"), ("positive", "none"), ("neutral", "none"), ("negative", "anger"),
             ("negative", "fear"), ("negative", "sadness"), ("negative", "irony")}
TYPOS = {"postive": "positive"}  # literówki w nazwach plików (poprawiane przy wczytywaniu)

NAME_RE = re.compile(r"^(?P<idx>\d{6})-(?P<sent>[a-z]+)-(?P<emo>[a-z]+)$")
NEGATION_RE = re.compile(r"\b(nie|nic|nikt|nikomu|nigdy|nigdzie|żaden|żadnej|żadnego|żadnych|ani)\b",
                         re.IGNORECASE)
CONTRAST_RE = re.compile(r"\b(ale|niby|chociaż|choć|mimo|jednak|natomiast)\b", re.IGNORECASE)
ASCII_EMOTICON_RE = re.compile(r"(?<!\w)(?:[:;=]-?[()DPpOo/\\|]|xD|XD|;p|:p)(?!\w)")
# słowa potoczne i nieformalne występujące w zbiorze (lista robocza, nie słownik)
COLLOQUIAL = {"serio", "sztos", "spoko", "mega", "stary", "ogarnąć", "ogarniecie", "wywala", "wywaliło",
              "kurczę", "szlag", "jaram", "apka", "buły", "miejscówkę", "piąteczek", "piątunio", "xd",
              "totalnie", "gadasz", "gadać", "wciskasz", "weź", "oj", "hmm", "dzionek", "masakra"}


@dataclass
class Utterance:
    id: str
    author: str
    index: str
    sentiment: str
    emotion: str
    text: str
    raw_name: str
    tags: dict = field(default_factory=dict)

    @property
    def words(self) -> int:
        return len(self.text.split())


@dataclass
class Dataset:
    items: list[Utterance]
    excluded: list[tuple[str, str]]
    warnings: list[str]
    errors: list[str]


def has_emoji(text: str) -> bool:
    if ASCII_EMOTICON_RE.search(text):
        return True
    return any(unicodedata.category(c) == "So" and ord(c) > 0x2000 for c in text)


def text_tags(text: str, sentiment: str, emotion: str, short: int, long: int, group: bool) -> dict:
    words = re.findall(r"\w+", text.lower())
    n = len(text.split())
    return {
        "negacja": bool(NEGATION_RE.search(text)),
        "emotikony": has_emoji(text),
        "ironia": emotion == "irony",
        "mieszane": (sentiment, emotion) not in CANONICAL or bool(CONTRAST_RE.search(text)),
        "potoczne": any(w in COLLOQUIAL for w in words),
        "krotkie": n <= short,
        "rozbudowane": n >= long,
        "grupa": group,
    }


TAG_LABELS = {
    "negacja": "z negacją",
    "emotikony": "z emotikonami",
    "ironia": "ironia / sarkazm (ocena referencyjna)",
    "mieszane": "mieszane lub niejednoznaczne",
    "potoczne": "potoczne, nieformalne",
    "krotkie": "krótkie (≤ 10 słów)",
    "rozbudowane": "rozbudowane (≥ 30 słów)",
    "grupa": "teksty naszej grupy",
}


def load_dataset(cfg) -> Dataset:
    ds_cfg = cfg.section("dataset")
    root = cfg.path("dataset", "texts_dir")
    exclude = set(ds_cfg.get("exclude", []))
    group = set(ds_cfg.get("group_indices", []))
    short, long = ds_cfg.get("short_words", 10), ds_cfg.get("long_words", 30)
    items, excluded, warnings, errors = [], [], [], []
    if not root.exists():
        return Dataset([], [], [], [f"brak katalogu {root}"])
    for f in sorted(root.glob("*/*.txt")):
        m = NAME_RE.match(f.stem)
        if not m:
            errors.append(f"nazwa niezgodna z konwencją: {f.parent.name}/{f.name}")
            continue
        sent = TYPOS.get(m["sent"], m["sent"])
        emo = m["emo"]
        if sent != m["sent"]:
            warnings.append(f"literówka w nazwie {f.name}: „{m['sent']}” → „{sent}”")
        if f.stem in exclude:
            excluded.append((f.stem, "wyłączony w config.toml"))
            continue
        if sent not in SENTIMENTS or emo not in EMOTIONS:
            excluded.append((f.stem, f"etykieta spoza schematu readme.txt ({sent}-{emo})"))
            continue
        raw = f.read_bytes()
        text = raw.decode("utf-8-sig").strip()
        if not text:
            errors.append(f"pusty plik: {f.name}")
            continue
        text = " ".join(text.split())  # wiersze wiersza (272743-negative-sadness) → jedna linia
        uid = f"{m['idx']}-{sent}-{emo}"
        items.append(Utterance(uid, f.parent.name, m["idx"], sent, emo, text, f.stem,
                               text_tags(text, sent, emo, short, long, m["idx"] in group)))
    texts = Counter(u.text for u in items)
    for t, n in texts.items():
        if n > 1:
            warnings.append(f"ten sam tekst {n}×: {', '.join(u.id for u in items if u.text == t)}")
    return Dataset(items, excluded, warnings, errors)


def dataset_stats(ds: Dataset) -> dict:
    it = ds.items
    return {
        "texts": len(it),
        "authors": len({u.author for u in it}),
        "words": sum(u.words for u in it),
        "excluded": ds.excluded,
        "sentiment": dict(Counter(u.sentiment for u in it)),
        "emotion": dict(Counter(u.emotion for u in it)),
        "pairs": dict(Counter(f"{u.sentiment}-{u.emotion}" for u in it).most_common()),
        "tags": {k: sum(u.tags[k] for u in it) for k in TAG_LABELS},
        "group_texts": sum(u.tags["grupa"] for u in it),
        "words_min": min((u.words for u in it), default=0),
        "words_max": max((u.words for u in it), default=0),
        "words_median": sorted(u.words for u in it)[len(it) // 2] if it else 0,
    }
