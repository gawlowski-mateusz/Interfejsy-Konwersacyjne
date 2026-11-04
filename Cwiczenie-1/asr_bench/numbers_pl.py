"""Zamiana polskich liczebników zapisanych słownie na cyfry.

Obsługiwane są liczebniki główne i porządkowe we wszystkich przypadkach
(np. „piętnastą” -> 15, „dwa tysiące dwudziestego szóstego” -> 2026).
Forma fleksyjna jest celowo gubiona: po normalizacji liczy się tylko wartość.

Kolejne słowa liczebnika łączy się w jedną liczbę, dopóki tworzą poprawny
zapis pozycyjny (setki -> dziesiątki -> jedności, mnożniki malejąco).
Słowo, które nie może kontynuować liczby, rozpoczyna nową.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

# Klasy pozycji w obrębie grupy trzycyfrowej.
UNIT, TENS, HUND = 1, 2, 3

_CARDINALS: dict[int, list[str]] = {
    0: ["zero", "zera", "zeru", "zerem"],
    1: ["jeden", "jedna", "jedno", "jednego", "jednej", "jednemu", "jednym", "jedną"],
    2: ["dwa", "dwie", "dwóch", "dwom", "dwoma", "dwu", "dwaj"],
    3: ["trzy", "trzech", "trzem", "trzema", "trzej"],
    4: ["cztery", "czterech", "czterem", "czterema", "czterej"],
    5: ["pięć", "pięciu", "pięcioma"],
    6: ["sześć", "sześciu", "sześcioma"],
    7: ["siedem", "siedmiu", "siedmioma"],
    8: ["osiem", "ośmiu", "ośmioma"],
    9: ["dziewięć", "dziewięciu", "dziewięcioma"],
    10: ["dziesięć", "dziesięciu", "dziesięcioma"],
    20: ["dwadzieścia", "dwudziestu", "dwudziestoma"],
    30: ["trzydzieści", "trzydziestu", "trzydziestoma"],
    40: ["czterdzieści", "czterdziestu", "czterdziestoma"],
    100: ["sto", "stu"],
    200: ["dwieście", "dwustu", "dwustoma"],
    300: ["trzysta", "trzystu", "trzystoma"],
    400: ["czterysta", "czterystu", "czterystoma"],
}

# 11-19: rdzeń + -naście / -nastu / -nastoma
_TEENS = {
    11: "jedena", 12: "dwuna", 13: "trzyna", 14: "czterna", 15: "piętna",
    16: "szesna", 17: "siedemna", 18: "osiemna", 19: "dziewiętna",
}
_TEEN_NOMINATIVE = {12: "dwanaście"}

# 50-90: forma mianownika + forma zależna
_TENS_HIGH = {
    50: ("pięćdziesiąt", "pięćdziesięci"),
    60: ("sześćdziesiąt", "sześćdziesięci"),
    70: ("siedemdziesiąt", "siedemdziesięci"),
    80: ("osiemdziesiąt", "osiemdziesięci"),
    90: ("dziewięćdziesiąt", "dziewięćdziesięci"),
}

# 500-900: forma mianownika + forma zależna
_HUND_HIGH = {
    500: ("pięćset", "pięciuset"),
    600: ("sześćset", "sześciuset"),
    700: ("siedemset", "siedmiuset"),
    800: ("osiemset", "ośmiuset"),
    900: ("dziewięćset", "dziewięciuset"),
}

_MULTIPLIERS: dict[int, list[str]] = {
    1000: ["tysiąc", "tysiąca", "tysiącu", "tysiącem", "tysiące", "tysięcy",
           "tysiącami", "tysiącach", "tysiącom"],
    10**6: ["milion", "miliona", "milionie", "milionem", "miliony", "milionów",
            "milionami", "milionach", "milionom"],
    10**9: ["miliard", "miliarda", "miliardzie", "miliardem", "miliardy",
            "miliardów", "miliardami", "miliardach", "miliardom"],
}

# Rdzenie liczebników porządkowych; końcówkę przymiotnikową dopasowuje _ORD_ENDING.
_ORDINAL_STEMS = {
    1: "pierwsz", 2: "drug", 3: "trzec", 4: "czwart", 5: "piąt", 6: "szóst",
    7: "siódm", 8: "ósm", 9: "dziewiąt", 10: "dziesiąt", 11: "jedenast",
    12: "dwunast", 13: "trzynast", 14: "czternast", 15: "piętnast",
    16: "szesnast", 17: "siedemnast", 18: "osiemnast", 19: "dziewiętnast",
    20: "dwudziest", 30: "trzydziest", 40: "czterdziest", 50: "pięćdziesiąt",
    60: "sześćdziesiąt", 70: "siedemdziesiąt", 80: "osiemdziesiąt",
    90: "dziewięćdziesiąt", 100: "setn", 200: "dwusetn", 300: "trzechsetn",
    400: "czterechsetn", 500: "pięćsetn", 600: "sześćsetn", 700: "siedemsetn",
    800: "osiemsetn", 900: "dziewięćsetn", 1000: "tysięczn", 2000: "dwutysięczn",
}
_ORD_ENDING = r"(?:y|a|e|ego|ej|emu|ym|ą|ych|ymi|i|ia|ie|iego|iej|iemu|im|ią|ich|imi)"


@dataclass(frozen=True)
class NumWord:
    value: int
    ordinal: bool

    @property
    def is_multiplier(self) -> bool:
        return self.value >= 1000 and not (self.ordinal and self.value == 2000)

    @property
    def position(self) -> int:
        if self.value >= 100:
            return HUND
        if self.value >= 20:
            return TENS
        return UNIT  # 0-19: po „naście” nie może już wystąpić jedność


def _build_lexicon() -> dict[str, NumWord]:
    lex: dict[str, NumWord] = {}
    for value, forms in _CARDINALS.items():
        for f in forms:
            lex[f] = NumWord(value, False)
    for value, stem in _TEENS.items():
        nom = _TEEN_NOMINATIVE.get(value, stem + "ście")
        for f in (nom, stem + "stu", stem + "stoma"):
            lex[f] = NumWord(value, False)
    for value, (nom, obl) in _TENS_HIGH.items():
        for f in (nom, obl + "u", obl + "oma"):
            lex[f] = NumWord(value, False)
    for value, (nom, obl) in _HUND_HIGH.items():
        for f in (nom, obl):
            lex[f] = NumWord(value, False)
    for value, forms in _MULTIPLIERS.items():
        for f in forms:
            lex[f] = NumWord(value, False)
    return lex


_LEXICON = _build_lexicon()
_ORDINAL_RE = [
    (re.compile(f"^{stem}{_ORD_ENDING}$"), value) for value, stem in _ORDINAL_STEMS.items()
]


def lookup(token: str) -> NumWord | None:
    """Zwraca wartość słowa liczebnikowego albo None."""
    hit = _LEXICON.get(token)
    if hit is not None:
        return hit
    for pattern, value in _ORDINAL_RE:
        if pattern.match(token):
            return NumWord(value, True)
    return None


class _NumberBuilder:
    """Składa kolejne słowa liczebnika w jedną wartość."""

    def __init__(self) -> None:
        self.total = 0           # suma zamkniętych grup (z mnożnikami)
        self.group = 0           # bieżąca grupa trzycyfrowa
        self.last_pos: int | None = None  # najniższa zajęta pozycja w grupie
        self.last_mult: int | None = None  # ostatni użyty mnożnik
        self.has_ordinal = False
        self.closed = False      # np. po „zero”

    @property
    def empty(self) -> bool:
        return self.total == 0 and self.group == 0 and self.last_pos is None \
            and self.last_mult is None and not self.closed

    def accepts(self, w: NumWord) -> bool:
        if self.closed:
            return False
        if self.empty:
            return True
        if w.value == 0:
            return False
        if self.has_ordinal and not w.ordinal:
            return False  # po porządkowym może wystąpić tylko kolejny porządkowy
        if w.is_multiplier:
            if self.has_ordinal:
                return False
            return self.last_mult is None or w.value < self.last_mult
        if self.last_pos is None:  # właśnie po mnożniku
            return True
        if w.value >= 10 and self.last_pos == TENS:
            return False  # „dwadzieścia dwanaście” to dwie liczby
        return w.position < self.last_pos

    def add(self, w: NumWord) -> None:
        if w.value == 0:
            self.closed = True
            self.last_pos = UNIT
            return
        if w.is_multiplier:
            self.total += (self.group or 1) * w.value
            self.group = 0
            self.last_pos = None
            self.last_mult = w.value
        else:
            self.group += w.value
            self.last_pos = w.position
        self.has_ordinal = self.has_ordinal or w.ordinal

    def value(self) -> int:
        return self.total + self.group

    def detach_group(self) -> "_NumberBuilder | None":
        """Przy „dwa tysiące trzy tysiące” oddaje grupę „trzy” jako początek nowej liczby."""
        if self.last_mult is None or self.group == 0 or self.has_ordinal:
            return None
        rest = _NumberBuilder()
        rest.group, rest.last_pos = self.group, self.last_pos
        self.group, self.last_pos = 0, None
        return rest


def words_to_digits(tokens: list[str]) -> list[str]:
    """Zamienia ciągi słów liczebnikowych na liczby zapisane cyframi."""
    out: list[str] = []
    builder: _NumberBuilder | None = None
    for tok in tokens:
        w = lookup(tok)
        if w is None:
            if builder is not None:
                out.append(str(builder.value()))
                builder = None
            out.append(tok)
            continue
        if builder is not None and not builder.accepts(w):
            rest = builder.detach_group() if w.is_multiplier else None
            out.append(str(builder.value()))
            builder = rest if rest is not None and rest.accepts(w) else None
        if builder is None and w.is_multiplier and out and out[-1].isdigit():
            out[-1] = str(int(out[-1]) * w.value)  # „165 tysięcy” = „165 tys.” = 165000
            continue
        if builder is None:
            builder = _NumberBuilder()
        builder.add(w)
    if builder is not None:
        out.append(str(builder.value()))
    return out
