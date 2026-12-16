"""Sprawdza spójność projektu dialogu i generuje dokument ze scenariuszami rozmów.

Źródła:  dialog/intencje.json        — intencje (deklaracje funkcji Gemini)
         makieta/scenariusze.js     — scenariusze rozmów (makieta + dokument)

Użycie (w katalogu Projekt/):
    python dialog/sprawdz.py               # tylko sprawdzenie; kod wyjścia 1 przy błędach
    python dialog/sprawdz.py --markdown    # + zapis scenariusze-rozmow.md
    python dialog/sprawdz.py --deklaracje  # + zapis dialog/deklaracje-gemini.json (gotowe do API)

Sprawdzane reguły (odwołania do wymagań z etapu 1 i zasad z etapu 2):
  * każda wypowiedź użytkownika ma interpretację; funkcja istnieje, argumenty zgodne ze schematem,
    emocja obecna (poza zdarzeniami z aplikacji i reguł),
  * mowa (tekst dla syntezy): bez cyfr i skrótów (WF-16), najwyżej ok. 25 słów (WN-06, limit 28),
    najwyżej jedno pytanie (WF-04), bez form rodzajowych asystenta („sprawdziłem/-am”),
  * najwyżej 3 karty z wynikami w jednej odpowiedzi (WF-07), najwyżej 5 podpowiedzi,
  * ceny: brutto = netto × 1,23; sumy w podsumowaniu zamówienia zgodne z pozycjami.
"""

from __future__ import annotations

import argparse
import copy
import json
import re
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

PROJEKT = Path(__file__).resolve().parent.parent
INTENCJE = PROJEKT / "dialog" / "intencje.json"
SCENARIUSZE = PROJEKT / "makieta" / "scenariusze.js"
DOKUMENT = PROJEKT / "scenariusze-rozmow.md"
DEKLARACJE = PROJEKT / "dialog" / "deklaracje-gemini.json"

VAT = Decimal("1.23")
LIMIT_SLOW = 28
ZRODLA_BEZ_EMOCJI = {"regula", "aplikacja"}
SKROTY = re.compile(r"(?<!\w)(zł|szt\.?|nr|godz\.?|kpl\.?|ul\.)(?!\w)", re.IGNORECASE)
FORMA_RODZAJOWA = re.compile(r"\b\w+(łem|łam|łabym|łbym)\b", re.IGNORECASE)
# rzeczowniki w narzędniku z tą samą końcówką (nie są formami czasownika)
NIE_CZASOWNIKI = {"oryginałem", "kanałem", "materiałem", "działem", "udziałem", "zapałem", "upałem"}
KANALY = {"glos": "głos", "tekst": "tekst", "skan": "skan VIN", "dotyk": "dotyk"}
KONTA = {"warsztat": "konto warsztatu — ceny mówione netto",
         "klient": "konto klienta indywidualnego — ceny mówione brutto"}


# ---------------------------------------------------------------- wczytywanie

def wczytaj_intencje() -> dict:
    return json.loads(INTENCJE.read_text(encoding="utf-8"))


def wczytaj_scenariusze() -> list[dict]:
    tekst = SCENARIUSZE.read_text(encoding="utf-8")
    znacznik = "window.SCENARIUSZE ="
    poczatek = tekst.index(znacznik) + len(znacznik)
    koniec = tekst.rindex(";")
    return json.loads(tekst[poczatek:koniec])


def _rozwin(schemat, typy: dict):
    """Zamienia {"$typ": nazwa} na kopię typu z sekcji 'typy' (rekurencyjnie)."""
    if isinstance(schemat, dict):
        if "$typ" in schemat:
            return _rozwin(copy.deepcopy(typy[schemat["$typ"]]), typy)
        return {k: _rozwin(v, typy) for k, v in schemat.items()}
    if isinstance(schemat, list):
        return [_rozwin(v, typy) for v in schemat]
    return schemat


def zbuduj_deklaracje(intencje: dict, z_emocja: bool = True) -> dict[str, dict]:
    """Deklaracje funkcji gotowe do przekazania Gemini (parameters_json_schema)."""
    wynik = {}
    for f in intencje["funkcje"]:
        params = _rozwin(copy.deepcopy(f["parameters"]), intencje["typy"])
        if z_emocja:
            params.setdefault("properties", {})["emocja"] = copy.deepcopy(intencje["wspolne"]["emocja"])
            params["required"] = list(params.get("required", [])) + ["emocja"]
        wynik[f["name"]] = {"name": f["name"], "description": f["description"], "parameters": params}
    return wynik


# ---------------------------------------------------------------- walidacja schematu

def waliduj(schemat: dict, wartosc, sciezka: str) -> list[str]:
    bledy = []
    typ = schemat.get("type")
    zgodny = {
        "object": isinstance(wartosc, dict),
        "array": isinstance(wartosc, list),
        "string": isinstance(wartosc, str),
        "integer": isinstance(wartosc, int) and not isinstance(wartosc, bool),
        "number": isinstance(wartosc, (int, float)) and not isinstance(wartosc, bool),
        "boolean": isinstance(wartosc, bool),
        None: True,
    }[typ]
    if not zgodny:
        return [f"{sciezka}: oczekiwano typu {typ}, jest {type(wartosc).__name__}"]
    if "enum" in schemat and wartosc not in schemat["enum"]:
        bledy.append(f"{sciezka}: wartość {wartosc!r} spoza listy {schemat['enum']}")
    if "pattern" in schemat and isinstance(wartosc, str) and not re.fullmatch(schemat["pattern"], wartosc):
        bledy.append(f"{sciezka}: {wartosc!r} nie pasuje do wzorca {schemat['pattern']}")
    if "minimum" in schemat and wartosc < schemat["minimum"]:
        bledy.append(f"{sciezka}: {wartosc} < {schemat['minimum']}")
    if "maximum" in schemat and wartosc > schemat["maximum"]:
        bledy.append(f"{sciezka}: {wartosc} > {schemat['maximum']}")
    if typ == "object":
        wlasciwosci = schemat.get("properties", {})
        for klucz in schemat.get("required", []):
            if klucz not in wartosc:
                bledy.append(f"{sciezka}: brak wymaganego pola '{klucz}'")
        for klucz, v in wartosc.items():
            if klucz not in wlasciwosci:
                bledy.append(f"{sciezka}: nieznane pole '{klucz}'")
            else:
                bledy += waliduj(wlasciwosci[klucz], v, f"{sciezka}.{klucz}")
    if typ == "array":
        if len(wartosc) < schemat.get("minItems", 0):
            bledy.append(f"{sciezka}: za mało elementów ({len(wartosc)})")
        if len(wartosc) > schemat.get("maxItems", 10**6):
            bledy.append(f"{sciezka}: za dużo elementów ({len(wartosc)})")
        for i, v in enumerate(wartosc):
            bledy += waliduj(schemat.get("items", {}), v, f"{sciezka}[{i}]")
    return bledy


# ---------------------------------------------------------------- reguły projektu

def _brutto(netto) -> Decimal:
    return (Decimal(str(netto)) * VAT).quantize(Decimal("0.01"), ROUND_HALF_UP)


def liczba_slow(tekst: str) -> int:
    return len([t for t in tekst.split() if re.search(r"\w", t)])


def sprawdz_odpowiedz(a: dict, gdzie: str) -> list[str]:
    bledy = []
    mowa = a.get("mowa", "")
    if not mowa:
        bledy.append(f"{gdzie}: brak tekstu do syntezy mowy")
    if re.search(r"\d", mowa):
        bledy.append(f"{gdzie}: cyfry w mowie (WF-16): {mowa!r}")
    if SKROTY.search(mowa):
        bledy.append(f"{gdzie}: skrót w mowie (WF-16): {SKROTY.search(mowa).group(0)!r}")
    if liczba_slow(mowa) > LIMIT_SLOW:
        bledy.append(f"{gdzie}: mowa ma {liczba_slow(mowa)} słów (WN-06, limit {LIMIT_SLOW})")
    if mowa.count("?") > 1:
        bledy.append(f"{gdzie}: więcej niż jedno pytanie (WF-04)")
    for pole in ("mowa", "tekst"):
        for m in FORMA_RODZAJOWA.finditer(a.get(pole, "")):
            if m.group(0).lower() not in NIE_CZASOWNIKI:
                bledy.append(f"{gdzie}: forma rodzajowa asystenta w polu {pole}: {m.group(0)!r}")
    if len(a.get("karty", [])) > 3:
        bledy.append(f"{gdzie}: więcej niż 3 karty (WF-07)")
    if len(a.get("chipy", [])) > 5:
        bledy.append(f"{gdzie}: więcej niż 5 podpowiedzi")
    for i, k in enumerate(a.get("karty", []), 1):
        if _brutto(k["netto"]) != Decimal(str(k["brutto"])).quantize(Decimal("0.01")):
            bledy.append(f"{gdzie}, karta {i}: brutto {k['brutto']} ≠ netto {k['netto']} × 1,23")
    ark = a.get("arkusz")
    if ark:
        suma = sum(Decimal(str(p["netto"])) * p["ilosc_n"] for p in ark["pozycje"])
        if suma != Decimal(str(ark["suma_netto"])):
            bledy.append(f"{gdzie}: suma netto {ark['suma_netto']} ≠ {suma}")
        if _brutto(ark["suma_netto"]) != Decimal(str(ark["suma_brutto"])).quantize(Decimal("0.01")):
            bledy.append(f"{gdzie}: suma brutto niezgodna z netto × 1,23")
    return bledy


def sprawdz(scenariusze: list[dict], deklaracje: dict, bez_emocji: dict) -> list[str]:
    bledy = []
    for s in scenariusze:
        if s.get("konto") not in KONTA:
            bledy.append(f"{s['id']}: nieznany typ konta {s.get('konto')!r}")
        for nr, krok in enumerate(s["kroki"], 1):
            gdzie = f"{s['id']} krok {nr}"
            u = krok.get("u")
            if u and not u.get("oczekuje") and not krok.get("nlu"):
                bledy.append(f"{gdzie}: wypowiedź użytkownika bez interpretacji (nlu)")
            for wywolanie in krok.get("nlu", []):
                nazwa = wywolanie["funkcja"]
                if nazwa not in deklaracje:
                    bledy.append(f"{gdzie}: nieznana funkcja {nazwa!r}")
                    continue
                zrodlo = wywolanie.get("zrodlo")
                schemat = (bez_emocji if zrodlo in ZRODLA_BEZ_EMOCJI else deklaracje)[nazwa]["parameters"]
                bledy += waliduj(schemat, wywolanie["argumenty"], f"{gdzie} {nazwa}")
            if "a" in krok:
                bledy += sprawdz_odpowiedz(krok["a"], gdzie)
    return bledy


# ---------------------------------------------------------------- dokument

def _argumenty(arg: dict) -> str:
    bez = {k: v for k, v in arg.items() if k != "emocja"}
    return ", ".join(f"{k}={json.dumps(v, ensure_ascii=False)}" for k, v in bez.items())


def _emocja(arg: dict) -> str:
    e = arg.get("emocja")
    return f"{e['sentyment']} / {e['emocja']} ({e['pewnosc']})" if e else "—"


def _zl(x) -> str:
    return f"{Decimal(str(x)):.2f}".replace(".", ",") + " zł"


def _ekran(a: dict) -> list[str]:
    linie = []
    for k in a.get("karty", []):
        oryg = " (oryginał)" if k.get("oryginal") else ""
        linie.append(f"karta: {k['producent']} {k['numer']}{oryg} — {_zl(k['netto'])} netto / "
                     f"{_zl(k['brutto'])} brutto, {k['dostepnosc']}, {k['termin']}")
    if a.get("wiecej"):
        linie.append(f"przycisk „Pokaż jeszcze {a['wiecej']}”")
    if a.get("porownanie"):
        p = a["porownanie"]
        linie.append("tabela porównania: " + "; ".join(
            f"{w[0]}: {w[1]} / {w[2]}" for w in p["wiersze"]))
    if a.get("arkusz"):
        ark = a["arkusz"]
        linie.append(f"arkusz „{ark['tytul']}”: " + "; ".join(
            f"{p['nazwa']} × {p['ilosc']}" for p in ark["pozycje"])
            + f"; {ark['odbior']}; razem {_zl(ark['suma_netto'])} netto / {_zl(ark['suma_brutto'])} brutto;"
            " przyciski „Zamawiam” i „Zmień”")
    if a.get("zgloszenie"):
        z = a["zgloszenie"]
        linie.append(f"karta zgłoszenia {z['numer']}: " + "; ".join(f"{k}: {v}" for k, v in z["pola"]))
    if a.get("chipy"):
        linie.append("podpowiedzi: " + ", ".join(f"[{c}]" for c in a["chipy"]))
    return linie


def generuj_markdown(scenariusze: list[dict]) -> str:
    out = [
        "# Scenariusze rozmów — projekt dialogu (etap 2)",
        "",
        "**Projekt:** głosowy asystent hurtowni części samochodowych Toyota/Lexus  ",
        "**Powiązane:** [etap-2-projekt-dialogu.md](etap-2-projekt-dialogu.md) (zasady), "
        "[scenariusze-uzycia.md](scenariusze-uzycia.md) (SU-01…SU-12), "
        "[makieta/index.html](makieta/index.html) (te same rozmowy w makiecie aplikacji)",
        "",
        "> Plik generowany poleceniem `python dialog/sprawdz.py --markdown` z `makieta/scenariusze.js` — "
        "zmiany wprowadzaj w scenariuszach, nie tutaj. Dane (ceny, stany, numery, VIN) są ilustracyjne.",
        "",
        "Każdy krok pokazuje cały cykl przetwarzania: wypowiedź (z kanałem i pewnością rozpoznania), "
        "interpretację Gemini (funkcja, argumenty, emocja), zapytanie do bazy, decyzję menedżera dialogu "
        "(akt systemu) oraz odpowiedź — tekst dla syntezy mowy i to, co pojawia się na ekranie.",
        "",
        "| Rozmowa | Scenariusze użycia | Kroki | Co pokazuje |",
        "| --- | --- | --- | --- |",
    ]
    for s in scenariusze:
        out.append(f"| [{s['id']}](#{s['id'].lower()}) | {', '.join(s['su'])} | {len(s['kroki'])} | {s['tytul']} |")
    out.append("")
    for s in scenariusze:
        out += ["---", "", f"## {s['id']}", "", f"### {s['tytul']}", "",
                f"*{', '.join(s['su'])} · {KONTA[s['konto']]}*", "", s["opis"], ""]
        for nr, krok in enumerate(s["kroki"], 1):
            u = krok.get("u")
            naglowek = f"**{nr}.**"
            if u:
                info = [KANALY.get(u.get("kanal"), u.get("kanal"))]
                if "asr_pewnosc" in u:
                    info.append(f"pewność {str(u['asr_pewnosc']).replace('.', ',')}")
                if u.get("halas"):
                    info.append("hałas")
                if u.get("oczekuje"):
                    info.append("w kolejce — brak połączenia")
                out.append(f"{naglowek} **Użytkownik** ({', '.join(info)}): „{u['tekst']}”")
            elif krok.get("ui", {}).get("stan") == "slucha":
                out.append(f"{naglowek} *Nasłuchiwanie — wynik częściowy:* „{krok['ui']['czesciowy']}”")
            else:
                out.append(f"{naglowek} *Zdarzenie systemowe*")
            out.append("")
            for w in krok.get("nlu", []):
                zr = " — bez Gemini (" + ("reguła" if w.get("zrodlo") == "regula" else "dane z aplikacji") + ")" \
                    if w.get("zrodlo") else ""
                out.append(f"- Rozumienie: `{w['funkcja']}({_argumenty(w['argumenty'])})`"
                           f"{zr}; emocja: {_emocja(w['argumenty'])}")
            if krok.get("baza") and krok["baza"] != "—":
                out.append(f"- Baza: {krok['baza']}")
            if krok.get("dm"):
                out.append(f"- Decyzja: {krok['dm']}")
            ui = krok.get("ui", {})
            if ui.get("baner"):
                out.append(f"- Ekran: baner „{ui['baner']}”")
            if ui.get("baner_ok"):
                out.append(f"- Ekran: baner „{ui['baner_ok']}”")
            a = krok.get("a")
            if a:
                out.append(f"- **Asystent (mowa):** „{a['mowa']}”")
                if a.get("tekst") and a["tekst"] != a["mowa"]:
                    out.append(f"- Ekran (tekst): „{a['tekst']}”")
                for linia in _ekran(a):
                    out.append(f"- Ekran: {linia}")
            if krok.get("kontekst"):
                out.append(f"- Kontekst w nagłówku: {krok['kontekst']}")
            out.append("")
    return "\n".join(out).rstrip() + "\n"


# ---------------------------------------------------------------- główna

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--markdown", action="store_true", help="zapisz scenariusze-rozmow.md")
    parser.add_argument("--deklaracje", action="store_true", help="zapisz dialog/deklaracje-gemini.json")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")

    intencje = wczytaj_intencje()
    deklaracje = zbuduj_deklaracje(intencje)
    bez_emocji = zbuduj_deklaracje(intencje, z_emocja=False)
    scenariusze = wczytaj_scenariusze()

    bledy = sprawdz(scenariusze, deklaracje, bez_emocji)
    kroki = sum(len(s["kroki"]) for s in scenariusze)
    uzyte = {w["funkcja"] for s in scenariusze for k in s["kroki"] for w in k.get("nlu", [])}
    print(f"Intencje: {len(deklaracje)}, scenariusze: {len(scenariusze)}, kroki: {kroki}, "
          f"intencje użyte w scenariuszach: {len(uzyte)}")
    if bledy:
        print(f"Błędy ({len(bledy)}):")
        for b in bledy:
            print("  -", b)
    else:
        print("OK — brak błędów.")

    if args.markdown:
        DOKUMENT.write_text(generuj_markdown(scenariusze), encoding="utf-8")
        print(f"Zapisano {DOKUMENT.relative_to(PROJEKT)}")
    if args.deklaracje:
        DEKLARACJE.write_text(json.dumps(list(deklaracje.values()), ensure_ascii=False, indent=2) + "\n",
                              encoding="utf-8")
        print(f"Zapisano {DEKLARACJE.relative_to(PROJEKT)}")
    return 1 if bledy else 0


if __name__ == "__main__":
    sys.exit(main())
