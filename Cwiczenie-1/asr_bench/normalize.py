"""Normalizacja tekstu przed pomiarem (etap 1, p. 3.4).

Ta sama funkcja jest stosowana do referencji i do hipotez wszystkich systemów.
Kolejność kroków:

 1. Unicode NFKC („CO₂” = „CO2”), usunięcie znaczników pozawerbalnych <...>,
 2. zamiana na małe litery, obce znaki diakrytyczne -> litery podstawowe („Škoda” = „Skoda”),
 3. reguły dla zapisów cyfrowych (daty, godziny, liczebniki „15-go”, ułamki,
    rozdzielenie liter i cyfr w kodach: „i5-13600K” = „i5 13600 K”, „750W” = „750 W”,
    znak mnożenia: „4x4” = „4 na 4”),
 4. usunięcie interpunkcji (łączniki i ukośniki zamieniane na spację),
 5. ujednolicenie białych znaków i podział na słowa,
 6. usunięcie wypełniaczy wahania (y, yyy, eee, mmm) i skrócenie wydłużeń
    („naaaaa” = „na”, „nieee” = „nie”),
 7. zamiana liczebników zapisanych słownie na cyfry,
 8. ujednolicenie skrótów i jednostek wg słownika (np. „zł” = „złotych”),
 9. sklejenie liczb, których nie rozdziela interpunkcja, w jeden ciąg cyfr
    („500 600 700” = „500600700” = „pięćset sześćset siedemset”).

Polskie znaki diakrytyczne są zachowywane („zle” ≠ „źle”).
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field

from .numbers_pl import words_to_digits

MONTHS_GENITIVE = [
    "stycznia", "lutego", "marca", "kwietnia", "maja", "czerwca", "lipca",
    "sierpnia", "września", "października", "listopada", "grudnia",
]

DEFAULT_FILLERS = r"^(?:y+|e+|m{2,}|e+m+|y+m+|hm+)$"

# forma kanoniczna -> warianty (wariant może być skrótem rozwijanym do kilku słów)
DEFAULT_CANONICAL: dict[str, list[str]] = {
    "procent": ["%", "procenta", "procentów", "procentach", "procentami"],
    # jednostki: forma słowna w dowolnym przypadku = skrót
    "gb": ["gigabajt", "gigabajty", "gigabajtów", "gigabajta", "giga"],
    "tb": ["terabajt", "terabajty", "terabajtów", "terabajta", "tera"],
    "w": ["wat", "waty", "watów", "wata"],
    "km": ["kilometr", "kilometry", "kilometrów", "kilometra", "kilometrach"],
    "m": ["metr", "metry", "metrów", "metra", "metrach"],
    "cm": ["centymetr", "centymetry", "centymetrów", "centymetra"],
    "mm": ["milimetr", "milimetry", "milimetrów", "milimetra"],
    "kw": ["kilowat", "kilowaty", "kilowatów", "kilowata"],
    "kwh": ["kilowatogodzina", "kilowatogodziny", "kilowatogodzin", "kilowatogodzinę"],
    "l": ["litr", "litry", "litrów", "litra", "litrach"],
    "kg": ["kilogram", "kilogramy", "kilogramów", "kilograma"],
    "g": ["gram", "gramy", "gramów", "grama"],
    "mg": ["miligram", "miligramy", "miligramów", "miligrama"],
    "godz": ["godzina", "godzinę", "godzinie", "godziny", "godzin", "godziną", "godzinach"],
    "zł": ["złoty", "złote", "złotych", "pln"],
    "gr": ["grosz", "grosze", "groszy"],
    "roku": ["r"],
    "numer": ["nr"],
    "telefon": ["tel"],
    "doktor": ["dr"],
    "na przykład": ["np"],
    "i tak dalej": ["itd"],
    "to jest": ["tj"],
}

_NONVERBAL = re.compile(r"<[^<>]*>")
_DATE = re.compile(r"\b(\d{1,2})\.(\d{1,2})\.(\d{4}|\d{2})\b")
_FULL_HOUR = re.compile(r"\b([01]?\d|2[0-3])[:.]00\b")
_ORDINAL_SUFFIX = re.compile(
    r"\b(\d+)-?(?:szy|sza|sze|szego|szej|szym|gi|ga|gie|giego|giej|gim|ci|cia|cie"
    r"|ciego|ciej|cim|ty|ta|te|tego|tej|tym|my|ma|me|mego|mej|mym|go|ego|ej|mu|ym)\b"
)
_DECIMAL = re.compile(r"\b(\d+),(\d+)\b")
_MONEY = re.compile(r"\b(\d+),(\d{2})\s*(?:zł|złotych|pln)\b")
_PERCENT = re.compile(r"%")
_DIGIT_DOT = re.compile(r"(?<=\d)\.(?=\d)")
_LETTER_DIGIT = re.compile(r"(?<=[^\W\d_])(?=\d)|(?<=\d)(?=[^\W\d_])")
_TIMES_SIGN = re.compile(r"(?<=\d)\s*[x×]\s*(?=\d)")
# ukośnik między liczbami: „215/65/16”, „17/2026” (czytane „na” albo „łamane przez”)
_SLASH = re.compile(r"(?<=\d)\s*/\s*(?=\d)")
POLISH_LETTERS = set("ąćęłńóśźż")


def _fold_foreign(text: str) -> str:
    """Obce znaki diakrytyczne -> litery podstawowe („Škoda” = „Skoda”, „Béziera” = „Beziera”).
    Polskie znaki zostają, bo zmieniają znaczenie słowa."""
    def fold(c: str) -> str:
        if c.isascii() or c in POLISH_LETTERS:
            return c
        base = "".join(ch for ch in unicodedata.normalize("NFD", c) if unicodedata.category(ch) != "Mn")
        return base or c
    return "".join(fold(c) for c in text)
_NUMBER_ABBREV = {"tys": "tysięcy", "mln": "milionów", "mld": "miliardów"}  # przed zamianą liczebników
_ELONGATION = re.compile(r"([^\W\d_])\1{2,}")   # tylko litery: „000” zostaje
_ACRONYM_SUFFIX = re.compile(r"\b([A-ZĄĆĘŁŃÓŚŹŻ]{2,})-([a-ząćęłńóśźż]{1,4})\b")
_SEPARATORS = re.compile(r"[-‐‑‒–—/\\]")
_TIME = re.compile(r"\b([01]?\d|2[0-3])[:.]([0-5]\d)\b")
_BOUNDARY_CHARS = re.compile(r"[,.;:!?…()\"„”“«»]")
_PUNCT = re.compile(r"[^\w\s%|]|_")
BOUNDARY = "|"
_DIGITS = re.compile(r"^\d+$")


@dataclass
class Normalizer:
    fillers: str = DEFAULT_FILLERS
    canonical: dict[str, list[str]] = field(default_factory=lambda: dict(DEFAULT_CANONICAL))
    numbers_to_digits: bool = True
    join_adjacent_numbers: bool = True

    def __post_init__(self) -> None:
        self._filler_re = re.compile(self.fillers)
        self._canon: dict[str, list[str]] = {}
        for target, variants in self.canonical.items():
            for v in [target, *variants]:
                self._canon[v.lower()] = target.split()

    @classmethod
    def from_config(cls, cfg: dict | None) -> "Normalizer":
        cfg = cfg or {}
        canonical = dict(DEFAULT_CANONICAL)
        canonical.update(cfg.get("canonical", {}))
        return cls(
            fillers=cfg.get("fillers_regex", DEFAULT_FILLERS),
            canonical=canonical,
            numbers_to_digits=cfg.get("numbers_to_digits", True),
            join_adjacent_numbers=cfg.get("join_adjacent_numbers", True),
        )

    # -- poszczególne kroki -------------------------------------------------

    @staticmethod
    def _digit_rules(text: str) -> str:
        def date(m: re.Match) -> str:
            day, month, year = int(m.group(1)), int(m.group(2)), m.group(3)
            if 1 <= month <= 12:
                return f"{day} {MONTHS_GENITIVE[month - 1]} {year}"
            return m.group(0)

        text = _DATE.sub(date, text)
        text = _FULL_HOUR.sub(r"\1", text)          # 15:00 -> 15 („o piętnastej”)
        text = _TIME.sub(r"\1 \2", text)            # 15:30 -> 1530 („piętnasta trzydzieści”)
        text = _ORDINAL_SUFFIX.sub(r"\1", text)     # 15-go -> 15
        text = _TIMES_SIGN.sub(" na ", text)         # 4x4, 65×16 -> „4 na 4”, „65 na 16”
        text = _SLASH.sub(" na ", text)              # 215/65/16 -> „215 na 65 na 16”
        text = _LETTER_DIGIT.sub(" ", text)         # 750w -> 750 w, i5 -> i 5, 2,0ti -> 2,0 ti
        text = _MONEY.sub(r"\1 zł i \2 gr", text)   # 2350,40 zł -> 2350 zł i 40 gr
        text = _DECIMAL.sub(r"\1 przecinek \2", text)  # 2,5 -> 2 przecinek 5
        text = _DIGIT_DOT.sub(" ", text)            # 2.0 -> 20 („dwa zero”)
        text = _PERCENT.sub(" % ", text)
        return text

    def tokenize(self, text: str) -> list[str]:
        """Podział na słowa; granice zdań i list zostają jako znacznik BOUNDARY."""
        text = unicodedata.normalize("NFKC", text)
        text = _NONVERBAL.sub(" ", text)
        text = _ACRONYM_SUFFIX.sub(r"\1\2", text)   # RAM-u -> RAMu, BLIK-iem -> BLIKiem
        text = _fold_foreign(text.lower())
        text = self._digit_rules(text)
        text = _SEPARATORS.sub(" ", text)
        text = _BOUNDARY_CHARS.sub(f" {BOUNDARY} ", text)
        text = _PUNCT.sub(" ", text)
        return text.split()

    def tokens_with_boundaries(self, text: str) -> list[str]:
        """Kroki 1-8; znaczniki BOUNDARY zostają do sklejania liczb."""
        tokens = [_NUMBER_ABBREV.get(t, t) for t in (_ELONGATION.sub(r"\1", t)
                  for t in self.tokenize(text) if not self._filler_re.match(t))]
        if self.numbers_to_digits:
            tokens = words_to_digits(tokens)
        tokens = _slash_words(tokens)
        out: list[str] = []
        for t in tokens:
            out.extend(self._canon.get(t, [t]))
        return out

    def finalize(self, tokens: list[str]) -> tuple[list[str], list[int]]:
        """Krok 8 i usunięcie znaczników; indeks wyjściowy dla każdego słowa (-1 = znacznik)."""
        return join_numbers_with_index(tokens, self.join_adjacent_numbers)

    def __call__(self, text: str) -> list[str]:
        return self.finalize(self.tokens_with_boundaries(text))[0]

    def text(self, text: str) -> str:
        return " ".join(self(text))


def _slash_words(tokens: list[str]) -> list[str]:
    """„17 łamane przez 2026” -> „17 na 2026” — ta sama postać co zapis „17/2026”.

    Liczba po lewej może być oddzielona przecinkiem (znacznik BOUNDARY), jak w „17, łamane przez”.
    """
    out: list[str] = []
    i = 0
    while i < len(tokens):
        prev = next((t for t in reversed(out) if t != BOUNDARY), "")
        if (tokens[i] == "łamane" and i + 2 < len(tokens) and tokens[i + 1] == "przez"
                and _DIGITS.match(prev) and _DIGITS.match(tokens[i + 2])):
            while out and out[-1] == BOUNDARY:  # „17, łamane” — przecinek nie dzieli zapisu
                out.pop()
            out.append("na")
            i += 2
            continue
        out.append(tokens[i])
        i += 1
    return out


def join_numbers_with_index(tokens: list[str], join: bool = True) -> tuple[list[str], list[int]]:
    """Skleja liczby niepooddzielane interpunkcją i usuwa znaczniki BOUNDARY.

    Zwraca listę słów i, dla każdego słowa wejściowego, indeks słowa wyjściowego
    (-1 dla znacznika granicy).
    """
    out: list[str] = []
    index: list[int] = []
    joinable = False  # czy ostatnie słowo wyjściowe jest liczbą bez granicy po niej
    for t in tokens:
        if t == BOUNDARY:
            joinable = False
            index.append(-1)
            continue
        is_num = bool(_DIGITS.match(t))
        if join and is_num and joinable:
            out[-1] += t
        else:
            out.append(t)
        joinable = is_num
        index.append(len(out) - 1)
    return out, index
