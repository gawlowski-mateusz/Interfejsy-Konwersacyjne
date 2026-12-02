"""Wspólne polecenie dla obu modeli i odczyt odpowiedzi.

Polecenie zawiera wyłącznie definicje etykiet z readme.txt zbioru — bez przykładów ze zbioru
(zero-shot) i bez wskazówek, jak autorzy łączyli etykiety, żeby nie dostrajać narzędzi do testu.
"""

from __future__ import annotations

import json
import re

from .dataset import EMOTIONS, SENTIMENTS

SYSTEM_PROMPT = """Jesteś modułem analizy sentymentu i emocji w asystencie konwersacyjnym.
Dostajesz jedną wypowiedź użytkownika w języku polskim. Określ:

1. sentyment — ogólny wydźwięk wypowiedzi, dokładnie jedna z wartości:
   positive (pozytywny), negative (negatywny), neutral (neutralny);
2. emocja — dominująca emocja, dokładnie jedna z wartości:
   joy (radość), sadness (smutek), anger (złość), fear (strach / niepokój),
   irony (ironia / sarkazm), none (brak dominującej emocji);
3. pewnosc — jak bardzo jesteś pewien obu etykiet, liczba całkowita od 0 do 100;
4. uzasadnienie — jedno krótkie zdanie po polsku: na czym opierasz ocenę.

Uwzględnij negacje, emotikony, język potoczny, ironię i wypowiedzi, w których występują
jednocześnie pozytywne i negatywne emocje. Odpowiedz wyłącznie obiektem JSON:
{"uzasadnienie": "...", "sentyment": "...", "emocja": "...", "pewnosc": 0}"""

USER_TEMPLATE = "Wypowiedź użytkownika:\n{text}"

JSON_SCHEMA = {
    "type": "object",
    "properties": {
        "uzasadnienie": {"type": "string"},
        "sentyment": {"type": "string", "enum": list(SENTIMENTS)},
        "emocja": {"type": "string", "enum": list(EMOTIONS)},
        "pewnosc": {"type": "integer"},
    },
    "required": ["uzasadnienie", "sentyment", "emocja", "pewnosc"],
}

_ALIASES = {
    # odpowiedzi po polsku lub w innej formie → etykiety schematu
    "pozytywny": "positive", "negatywny": "negative", "neutralny": "neutral",
    "radość": "joy", "smutek": "sadness", "złość": "anger", "strach": "fear", "niepokój": "fear",
    "ironia": "irony", "sarkazm": "irony", "brak": "none", "sarcasm": "irony", "neutral": "neutral",
}


def _norm(value, allowed: dict) -> str | None:
    if not isinstance(value, str):
        return None
    v = value.strip().lower()
    v = _ALIASES.get(v, v)
    return v if v in allowed else None


def parse_response(raw: str) -> dict:
    """JSON z odpowiedzi modelu → {sentiment, emotion, confidence, rationale, valid}."""
    text = raw.strip()
    m = re.search(r"\{.*\}", text, re.S)  # na wypadek komentarza przed/po obiekcie
    try:
        data = json.loads(m.group(0) if m else text)
    except (json.JSONDecodeError, AttributeError):
        return {"sentiment": None, "emotion": None, "confidence": None, "rationale": None,
                "valid": False}
    conf = data.get("pewnosc")
    try:
        conf = max(0, min(100, int(conf)))
    except (TypeError, ValueError):
        conf = None
    out = {"sentiment": _norm(data.get("sentyment"), SENTIMENTS),
           "emotion": _norm(data.get("emocja"), EMOTIONS),
           "confidence": conf,
           "rationale": (data.get("uzasadnienie") or "").strip() or None}
    out["valid"] = out["sentiment"] is not None and out["emotion"] is not None
    return out
