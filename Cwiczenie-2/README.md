# Ćwiczenie 2 — ocena porównawcza syntezy mowy polskiej (TTS)

Porównanie dwóch systemów TTS pod kątem asystenta hurtowni części Toyota/Lexus (projekt grupy:
Mateusz Gawłowski 264463, Igor Wojtun 272652):

| System | Implementacja | Głos | Uruchomienie |
| --- | --- | --- | --- |
| Piper TTS | `piper-tts` (VITS, ONNX) | `pl_PL-gosia-medium` (żeński) | lokalnie, CPU, 4 wątki |
| **Chirp 3 HD** (Google) | model Chirp 3 HD z Google Cloud Text-to-Speech | `pl-PL-Chirp3-HD-Kore` (żeński) | API, tryb strumieniowy |

Badany jest model **Chirp 3 HD**, nie „Google TTS” ogólnie: usługa Google Cloud Text-to-Speech ma
dla polskiego także starsze głosy Standard i WaveNet, których wyniki nie dotyczą. W kodzie i folderach
wyników system ma identyfikator `google` (np. `wyniki/google/`).
Pomocnicza miara zrozumiałości używa osobnego modelu ASR — Google Speech-to-Text `chirp_3` —
który jest modelem rozpoznawania mowy, a nie syntezy.

Wspólne parametry: język polski, głos żeński, tempo domyślne (1,0), cały tekst w jednym wywołaniu
(bez SSML), wynik WAV PCM 16 bit mono 22,05 kHz.

Zbiór tekstów: wspólna baza roku `../teksty-testowe` (164 teksty od 33 osób, 5 kategorii) —
bez dodatkowych tekstów. Do odsłuchu: 10 tekstów grupy + 20 tekstów wspólnej bazy (po 4 z każdej
kategorii, losowanie deterministyczne), każdy w wersji obu systemów = 60 nagrań.

## Instalacja

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m piper.download_voices --download-dir modele/piper pl_PL-gosia-medium
gcloud auth application-default login          # Chirp 3 HD (TTS) i chirp_3 (ASR), projekt jak w ćw. 1
gcloud services enable texttospeech.googleapis.com
```

## Przebieg

```powershell
.venv\Scripts\python -m tts_bench validate                    # zbiór tekstów, podzbiór do odsłuchu
.venv\Scripts\python -m tts_bench synthesize --system piper    # mowa + czas (kryterium 7)
.venv\Scripts\python -m tts_bench synthesize --system google
.venv\Scripts\python -m tts_bench prepare-test                 # zanonimizowany zestaw odsłuchowy
.venv\Scripts\python -m tts_bench asr-check                    # pomocnicza zrozumiałość (ASR)
# odsłuch: wyniki/odsluch/formularz.html → eksport CSV → wyniki/oceny/
.venv\Scripts\python -m tts_bench evaluate --pdf               # raport, tabele LaTeX, PDF
```

`evaluate` tworzy `wyniki/raport.md`, `wyniki/podsumowanie.json` i `wyniki/latex/`
(makra i tabele wczytywane przez `sprawozdanie/sprawozdanie.tex`).

## Ocena odsłuchowa (kryteria 1–6 i 8)

1. Folder `wyniki/odsluch/` (bez podfolderu `klucz/`) przekazujemy oceniającym — np. jako ZIP.
2. Każdy otwiera `formularz.html` w przeglądarce (Chrome/Edge/Firefox), wpisuje swój identyfikator
   i ocenia 60 nagrań w losowej kolejności:
   - kryteria 2, 3, 4, 5 i 8 w skali Likerta 1–5,
   - kryterium 1: liczba błędów wymowy w kategoriach (liczby/daty/godziny, skróty, nazwy własne,
     wyrazy obce, akcent i inne słowa) oraz krótki opis.
3. Po ocenie wszystkich nagrań odblokowuje się część 2 — stabilność (kryterium 6) dla
   „Syntezatora A” i „Syntezatora B” (pseudonimy; po jednym tekście z każdej kategorii).
4. „Eksportuj CSV” → plik `oceny-<id>.csv` → `wyniki/oceny/`. Postęp zapisuje się w przeglądarce
   (jedna osoba na przeglądarkę).
5. `python -m tts_bench evaluate --pdf` — raport i sprawozdanie uzupełniają się o wyniki odsłuchu.

Klucz anonimizacji (`wyniki/odsluch/klucz/klucz.csv`) czyta tylko analiza — nie otwierać przed
zakończeniem ocen. Nagrania nie trafiają do repozytorium (`.gitignore`); odtwarza je
`synthesize` + `prepare-test` (te same kody dzięki stałemu ziarnu; ani Piper, ani Chirp 3 HD nie
są w pełni deterministyczne, więc nagrania mogą się nieznacznie różnić).

## Wyniki

Oceny odsłuchowe obu członków grupy: `wyniki/oceny/oceny-Igor.csv`, `wyniki/oceny/oceny-Mateusz.csv`
(część 2 — stabilność — wypełnił tylko Igor). Najważniejsze liczby (szczegóły: `wyniki/raport.md`):

| | Piper | Chirp 3 HD |
| --- | --- | --- |
| mediana czasu syntezy / do pierwszego dźwięku | 0,36 s / 0,16 s | 1,62 s / 0,19 s |
| przydatność w dialogu (Likert 1–5) | 3,77 | 4,85 |
| naturalność brzmienia | 3,22 | 4,13 |
| błędy wymowy na nagranie (odsłuch) | 2,03 | 0,47 |
| WER transkrypcji ASR | 2,8% | 2,2% |

Dokumenty: `sprawozdanie/Gawlowski_Wojtun_Interfejsy_Konwersacyjne_Cwiczenie_2_Sprawozdanie.pdf`
oraz prezentacja `prezentacja/Gawlowski_Wojtun_Interfejsy_Konwersacyjne_Cwiczenie_2_Prezentacja.pdf`
(źródło `prezentacja/prezentacja.tex`, kompilacja `pdflatex` ×2 w folderze `prezentacja/`; liczby
z `wyniki/latex/makra.tex`).

## Testy

```powershell
.venv\Scripts\python -m pytest
```

Testy działają wyłącznie na wspólnym zbiorze tekstów i wygenerowanych nagraniach.
