# Ćwiczenie 3 — rozpoznawanie sentymentu i emocji

Ocena narzędzi dla asystenta hurtowni części Toyota/Lexus. Główne porównanie obejmuje 175 wypowiedzi ze wspólnego zbioru roku; na podzbiorze 50 wypowiedzi porównano dodatkowo niezależne oceny dwóch osób. Etykiety referencyjne pochodzą z nazw oryginalnych plików. Priorytetem jest sentyment, a emocje służą doprecyzowaniu reakcji asystenta.

| Narzędzie | Typ | Dostęp |
| --- | --- | --- |
| TabularisAI | dedykowane klasyfikatory | lokalnie, CPU |
| Emotagger | dedykowany klasyfikator | CLARIN-PL, API |
| Bielik 11B v2.3 Instruct | LLM, punkt odniesienia | lokalnie, CPU |
| Gemini 3.5 Flash-Lite | LLM, punkt odniesienia | API |

## Dokumenty

- [Prezentacja (PDF)](prezentacja/Gawlowski_Wojtun_Interfejsy_Konwersacyjne_Cwiczenie_3_Prezentacja.pdf)
- [Sprawozdanie (PDF)](sprawozdanie/Gawlowski_Wojtun_Interfejsy_Konwersacyjne_Cwiczenie_3_Sprawozdanie.pdf)
- [Metodologia obliczeń](etap1/README_ANALIZA.md)

## Dane i kod

- `sent_bench/` — pierwotny eksperyment Bielika i Gemini.
- `etap1/` — skrypty dedykowanych klasyfikatorów, formularz, zbiory 175 i 50 tekstów oraz mapowanie referencji.
- `etap1/dane/` — dwie niezależne oceny ręczne.
- `etap1/wyniki/` — pełne wyniki TabularisAI i Emotagger API (po 175 rekordów), metadane oraz eksport przeglądarkowy Emotaggera dla 50 tekstów.
- `wyniki/bielik/`, `wyniki/gemini/` — wyniki LLM-ów.
- `wyniki/rozszerzone/` — metryki, macierze, porównania, diagnostyka i tabele LaTeX dla wszystkich narzędzi.
- `wyniki/latex/` oraz pozostałe pliki w `wyniki/` — pierwotna analiza dwóch LLM-ów, zachowana ze względu na odtwarzalność.

## Odtworzenie analizy bez uruchamiania modeli

Z katalogu `Cwiczenie-3`, w PowerShell (Python 3.11):

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install numpy scipy pytest
.\.venv\Scripts\python.exe etap1/analiza.py
.\.venv\Scripts\python.exe etap1/analiza_dodatkowa.py
.\.venv\Scripts\python.exe -m pytest -q
```

Wyniki są już zapisane. Do przeliczenia metryk nie potrzeba kluczy API ani modeli. Dane wejściowe analizy są jednocześnie plikami wyjściowymi pełnych benchmarków (bez osobnych kopii).

## Ponowne uruchomienie klasyfikacji

Instrukcja dla dedykowanych narzędzi: [etap1/README.md](etap1/README.md). Pierwotne LLM-y można uruchomić przez `python -m sent_bench classify --system bielik` lub `--system gemini` po instalacji zależności z głównego `requirements.txt` i skonfigurowaniu modeli/API. Szczegóły konfiguracji: `config.toml`. Klasyfikatory wznawiają zapisane przebiegi; nowe pomiary należy prowadzić oddzielnie od opublikowanego eksperymentu.

Źródła LaTeX w `prezentacja/` (pdfLaTeX, dwa przebiegi) i `sprawozdanie/` (LuaLaTeX, dwa przebiegi). Kompilację należy wykonywać w odpowiednim katalogu. Nie publikować kluczy API, konfiguracji logowania ani środowisk wirtualnych.
