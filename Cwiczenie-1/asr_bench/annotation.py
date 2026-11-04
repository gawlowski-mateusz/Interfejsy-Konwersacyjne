"""Transkrypcje referencyjne z oznaczeniami informacji kluczowych.

Składnia (oznaczenia dodawane do transkrypcji ze zbioru nagrania-testowe):

    [ne: Kędzierzyna-Koźla]          nazwa własna (osoba, firma, miejsce, produkt)
    [czas: dwudziestego ósmego października]   data lub określenie czasu
    [liczba: sto dwadzieścia trzy]   liczba, kwota, numer, kod
    [intencja: zwrócić bilet]        słowa decydujące o intencji użytkownika
    [wykrz: ojej]                    wykrzyknienie zapisane słownie
    [ne,kod: J160]                   oznaczenie alfanumeryczne (numer części, model, rozmiar)
    <śmiech>, <kaszel>               zdarzenia pozawerbalne nieliczone do WER

Jeden fragment może mieć kilka etykiet, np. [intencja,ne: …].

Każdy segment (tekst zwykły lub oznaczony fragment) jest normalizowany osobno,
dzięki czemu wiadomo, które słowa znormalizowanej referencji należą do encji.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from .normalize import Normalizer

TAGS = {
    "ne": "nazwa własna",
    "czas": "data / określenie czasu",
    "liczba": "liczba",
    "intencja": "słowa kluczowe intencji",
    "kod": "oznaczenie alfanumeryczne (numer części, model, rozmiar)",
    "wykrz": "wykrzyknienie / dźwięk pozawerbalny",
}

_SPAN = re.compile(r"\[([^\[\]:]+):([^\[\]]*)\]")


class AnnotationError(ValueError):
    pass


@dataclass
class Span:
    tags: frozenset[str]
    text: str          # tekst oryginalny fragmentu
    start: int         # indeks pierwszego słowa w znormalizowanej referencji
    end: int           # indeks za ostatnim słowem

    def __len__(self) -> int:
        return self.end - self.start


@dataclass
class Reference:
    raw: str                     # treść pliku z oznaczeniami
    plain: str                   # transkrypcja bez oznaczeń
    tokens: list[str]            # znormalizowane słowa
    spans: list[Span] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    def spans_with(self, *tags: str) -> list[Span]:
        return [s for s in self.spans if s.tags & set(tags)]


def strip_markup(raw: str) -> str:
    return re.sub(r"\s+", " ", _SPAN.sub(lambda m: m.group(2).strip(), raw)).strip()


def parse_reference(raw: str, normalizer: Normalizer) -> Reference:
    raw = raw.strip()
    tokens: list[str] = []
    pending: list[tuple[frozenset[str], str, int, int]] = []
    warnings: list[str] = []
    pos = 0
    for m in _SPAN.finditer(raw):
        tokens.extend(normalizer.tokens_with_boundaries(raw[pos:m.start()]))
        tags = frozenset(t.strip().lower() for t in m.group(1).split(","))
        unknown = tags - TAGS.keys()
        if unknown:
            raise AnnotationError(f"nieznana etykieta {sorted(unknown)} w „{m.group(0)}”")
        span_tokens = normalizer.tokens_with_boundaries(m.group(2))
        pending.append((tags, m.group(0), len(tokens), len(tokens) + len(span_tokens)))
        tokens.extend(span_tokens)
        pos = m.end()
    tokens.extend(normalizer.tokens_with_boundaries(raw[pos:]))

    leftover = _SPAN.sub("", raw)
    if "[" in leftover or "]" in leftover:
        raise AnnotationError("niezamknięty lub zagnieżdżony nawias [ ]")
    if leftover.count("<") != leftover.count(">"):
        raise AnnotationError("niezamknięty znacznik < >")

    # Liczby sklejamy dopiero na całej wypowiedzi, tak jak w hipotezie,
    # i przeliczamy granice fragmentów na indeksy słów wynikowych.
    final, index = normalizer.finalize(tokens)
    spans: list[Span] = []
    for tags, source, start, end in pending:
        idx = [i for i in index[start:end] if i >= 0]
        if not idx:
            warnings.append(f"fragment „{source}” jest pusty po normalizacji i zostanie pominięty")
            continue
        text = _SPAN.match(source).group(2).strip()
        spans.append(Span(tags, text, idx[0], idx[-1] + 1))
    return Reference(raw, strip_markup(raw), final, spans, warnings)
