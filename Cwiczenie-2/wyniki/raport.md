# Ocena porównawcza syntezy mowy polskiej (TTS)

Wygenerowano automatycznie: 2026-11-18 14:27. Opis metodyki: `sprawozdanie/Gawlowski_Wojtun_Interfejsy_Konwersacyjne_Cwiczenie_2_Sprawozdanie.pdf`.

## 1. Zbiór tekstów

| Wielkość | Wartość |
| --- | --- |
| teksty | 164 |
| autorzy | 33 |
| słowa | 4561 |
| znaki | 30638 |
| teksty z „?” lub „!” | 64 |
| podzbiór odsłuchowy | 30 tekstów × 2 systemy = 60 nagrań |

| Kategoria | Opis | Teksty | Śr. liczba słów |
| --- | --- | --- | --- |
| info | krótkie komunikaty informacyjne | 32 | 16.0 |
| qna | pytania i odpowiedzi | 33 | 20.8 |
| numbers | liczby, daty, godziny i skróty | 33 | 27.5 |
| long | zdania złożone i dłuższe wypowiedzi | 33 | 45.5 |
| unique-foreign | nazwy własne i wyrazy obcojęzyczne | 33 | 28.9 |

## 2. Systemy

| System | Parametry |
| --- | --- |
| Piper (pl_PL-gosia-medium) | adapter=piper, voice=pl_PL-gosia-medium, models_dir=modele/piper, length_scale=1.0, cpu_threads=4 |
| Chirp 3 HD (Google Cloud TTS) (pl-PL-Chirp3-HD-Kore) | adapter=google, voice=pl-PL-Chirp3-HD-Kore, language=pl-PL, speaking_rate=1.0, streaming=True |

## 3. Szybkość generowania (kryterium 7)

Czas od przekazania tekstu do syntezatora do otrzymania całego dźwięku, po rozgrzewce; „pierwszy dźwięk” — do otrzymania pierwszego fragmentu (Piper: pierwsze zdanie, Chirp 3 HD: pierwsza porcja strumienia). Chirp 3 HD: łącznie z przesłaniem przez internet.

| Miara | Piper (pl_PL-gosia-medium) | Chirp 3 HD (Google Cloud TTS) (pl-PL-Chirp3-HD-Kore) |
| --- | --- | --- |
| udane syntezy | 164/164 | 164/164 |
| mediana czasu syntezy | 0.36 s | 1.62 s |
| 90. percentyl | 0.66 s | 3.03 s |
| maksimum | 1.81 s | 7.74 s |
| mediana do pierwszego dźwięku | 0.16 s | 0.19 s |
| RTF (Σ czas / Σ długość dźwięku) | 0.029 | 0.130 |
| wczytanie modelu / klienta | 0.6 s | 1.0 s |
| sprzęt | AMD Ryzen 7 7700 8-Core Processor | AMD Ryzen 7 7700 8-Core Processor |

Mediana czasu syntezy według kategorii:

| Kategoria | Piper (pl_PL-gosia-medium) | Chirp 3 HD (Google Cloud TTS) (pl-PL-Chirp3-HD-Kore) |
| --- | --- | --- |
| info | 0.20 s (pierwszy dźwięk 0.09 s) | 1.07 s (pierwszy dźwięk 0.18 s) |
| qna | 0.27 s (pierwszy dźwięk 0.10 s) | 1.37 s (pierwszy dźwięk 0.19 s) |
| numbers | 0.46 s (pierwszy dźwięk 0.18 s) | 2.22 s (pierwszy dźwięk 0.20 s) |
| long | 0.50 s (pierwszy dźwięk 0.38 s) | 2.02 s (pierwszy dźwięk 0.20 s) |
| unique-foreign | 0.37 s (pierwszy dźwięk 0.19 s) | 1.65 s (pierwszy dźwięk 0.20 s) |

## 4. Miary obiektywne nagrań

| Miara | Piper (pl_PL-gosia-medium) | Chirp 3 HD (Google Cloud TTS) (pl-PL-Chirp3-HD-Kore) |
| --- | --- | --- |
| tempo (słowa/min, bez ciszy na brzegach) | 122 | 121 |
| pauzy ≥ 250 ms na 10 słów | 0.71 | 0.73 |
| udział pauz w czasie mowy | 6.6% | 8.0% |
| najdłuższa pauza | 0.64 s | 1.34 s |
| cisza przed mową (mediana) | 0.24 s | 0.44 s |
| nagrania z przesterowaniem | 0 | 0 |

Stosunek czasu mowy Chirp 3 HD (Google Cloud TTS) (pl-PL-Chirp3-HD-Kore) / Piper (pl_PL-gosia-medium) dla tych samych tekstów: mediana 0.99 (10.–90. percentyl 0.92–1.09).

### Zrozumiałość dla ASR (pomocniczo)

Transkrypcja nagrań przez Google Speech-to-Text, model ASR `chirp_3` (inny model niż syntezator Chirp 3 HD), WER względem tekstu po normalizacji z ćwiczenia 1. Rozbieżności wskazują kandydatów na błędy wymowy; nie zastępują odsłuchu.

| Kategoria | Piper (pl_PL-gosia-medium) | Chirp 3 HD (Google Cloud TTS) (pl-PL-Chirp3-HD-Kore) |
| --- | --- | --- |
| wszystkie | WER 2.8%, bezbłędnie 109/164 | WER 2.2%, bezbłędnie 132/164 |
| info | WER 1.2% | WER 1.9% |
| qna | WER 0.7% | WER 0.9% |
| numbers | WER 6.3% | WER 3.6% |
| long | WER 0.9% | WER 1.0% |
| unique-foreign | WER 4.6% | WER 3.8% |

Najczęstsze rozbieżności — Piper (pl_PL-gosia-medium) (tekst → ASR): „celsjusza” → „c” ×5, „godz” → „∅” ×4, „gł” → „g” ×3, „express” → „ekspres” ×2, „w” → „∅” ×2, „zsynchronizuje” → „synchronizuje” ×1, „active” → „aktywnego” ×1, „∅” → „acer” ×1, „rog” → „lg” ×1, „technologie” → „technologię” ×1, „0930” → „930” ×1, „48216” → „48016” ×1

Najczęstsze rozbieżności — Chirp 3 HD (Google Cloud TTS) (pl-PL-Chirp3-HD-Kore) (tekst → ASR): „2” → „∅” ×3, „3” → „∅” ×2, „technologie” → „technologię” ×1, „0930” → „930” ×1, „podgrzewane” → „podgrzewany” ×1, „wyposażone” → „wyposażony” ×1, „witaj” → „witamy” ×1, „bookuś” → „bukus” ×1, „∅” → „harper” ×1, „harpercollins” → „collins” ×1, „w” → „we” ×1, „∅” → „od 4 do” ×1

## 5. Oceny odsłuchowe

Oceniający: Igor, Mateusz; ocen nagrań: 120.

| Kryterium | Piper (pl_PL-gosia-medium) | Chirp 3 HD (Google Cloud TTS) (pl-PL-Chirp3-HD-Kore) |
| --- | --- | --- |
| Zrozumiałość wypowiedzi | 4.03 [3.68; 4.37] | 4.92 [4.85; 4.98] |
| Naturalność brzmienia | 3.22 [2.93; 3.48] | 4.13 [3.95; 4.30] |
| Intonacja i prozodia | 3.58 [3.42; 3.75] | 4.67 [4.40; 4.88] |
| Płynność wypowiedzi | 3.83 [3.62; 4.03] | 4.77 [4.63; 4.88] |
| Przydatność w dialogu | 3.77 [3.38; 4.10] | 4.85 [4.72; 4.95] |
| Stabilność syntezy (Likert) | 3.00 | 5.00 |
| Poprawność wymowy — błędy na nagranie | 2.03 | 0.47 |

Średnia ocen (kryteria 2–5, 8) według kategorii:

| Kategoria | Piper (pl_PL-gosia-medium) | Chirp 3 HD (Google Cloud TTS) (pl-PL-Chirp3-HD-Kore) |
| --- | --- | --- |
| info | 4.12 | 4.42 |
| qna | 4.12 | 4.80 |
| numbers | 2.92 | 4.53 |
| long | 3.82 | 4.88 |
| unique-foreign | 3.47 | 4.70 |

Błędy wymowy (liczba wskazań):

| Typ błędu | Piper (pl_PL-gosia-medium) | Chirp 3 HD (Google Cloud TTS) (pl-PL-Chirp3-HD-Kore) |
| --- | --- | --- |
| liczby, daty, godziny | 31 | 8 |
| skróty i symbole | 32 | 10 |
| nazwy własne | 38 | 7 |
| wyrazy obce i spolszczone | 17 | 1 |
| akcent i wymowa innych słów | 4 | 2 |

Porównanie sparowane (Piper (pl_PL-gosia-medium) − Chirp 3 HD (Google Cloud TTS) (pl-PL-Chirp3-HD-Kore), średnia po oceniających dla tekstu):

| Kryterium | Teksty | Różnica | 95% CI | p (Wilcoxon) | lepszy A/B/remis |
| --- | --- | --- | --- | --- | --- |
| Zrozumiałość wypowiedzi | 30 | -0.88 | [-1.22; -0.60] | <0.001 | 0/22/8 |
| Naturalność brzmienia | 30 | -0.92 | [-1.23; -0.60] | <0.001 | 3/24/3 |
| Intonacja i prozodia | 30 | -1.08 | [-1.37; -0.77] | <0.001 | 2/27/1 |
| Płynność wypowiedzi | 30 | -0.93 | [-1.13; -0.73] | <0.001 | 0/25/5 |
| Przydatność w dialogu | 30 | -1.08 | [-1.48; -0.72] | <0.001 | 2/25/3 |
| Błędy wymowy na nagranie | 30 | 1.57 | [0.83; 2.43] | <0.001 | 17/0/13 |

Każdy oceniający osobno (średnia kryteriów 2–5 i 8; błędy na nagranie; teksty, w których lepszy był dany system):

| Oceniający | Piper (pl_PL-gosia-medium): średnia / błędy | Chirp 3 HD (Google Cloud TTS) (pl-PL-Chirp3-HD-Kore): średnia / błędy | lepszy A/B/remis |
| --- | --- | --- | --- |
| Igor | 4.72 / 1.83 | 4.90 / 0.50 | 4/9/17 |
| Mateusz | 2.65 / 2.23 | 4.43 / 0.43 | 2/28/0 |

Stabilność (kryterium 6) ocenili: Piper (pl_PL-gosia-medium) — Igor, Chirp 3 HD (Google Cloud TTS) (pl-PL-Chirp3-HD-Kore) — Igor


Zgodność oceniających:

| Kryterium | Spearman | różnica ≤ 1 | średnia |różnica| |
| --- | --- | --- | --- |
| Zrozumiałość | 0.55 | 82% | 0.68 |
| Naturalność brzmienia | 0.37 | 43% | 1.95 |
| Intonacja i prozodia | 0.10 | 52% | 1.55 |
| Płynność | 0.13 | 57% | 1.27 |
| Przydatność w dialogu | 0.35 | 70% | 0.98 |

Uwagi oceniających — Piper (pl_PL-gosia-medium):

- 273185-5 (Igor): shuttle, Ryanair, pick-up
- 272652-2 (Igor): C-HR
- 264463-3 (Igor): W sumie każda liczba/data/skrót
- 272652-5 (Igor): Nietypowo czyta "AISIN", "KYB", "GR", "Michelin"
- 272650-1 (Igor): Wydaje się ignorować wykrzyknik
- 272726-3 (Igor): W sumie każda liczba/data/skrót
- 272688-4 (Igor): DDR
- 272678-5 (Igor): check-in, wykrzyknik
- 294696-3 (Igor): 8:00,16:00
- 272691-4 (Igor): All Inclusive
- 275748-5 (Igor): ROG, ThinkPad, Apple MacBook Air
- 264463-5 (Igor): Genuine, Xtra, ATE PowerDisc, Bosch. Pickup
- 276264-5 (Igor): Medicover
- 264463-2 (Igor): Toyocie Corolli
- 272652-3 (Igor): nr; 48216; szt.; r. ;godz. ; 18.11.2026; r. ;14:45
- 272652-4 (Igor): VIN; podzespoły

Uwagi oceniających — Chirp 3 HD (Google Cloud TTS) (pl-PL-Chirp3-HD-Kore):

- 264463-1 (Igor): Lekko zbyt długa przerwa po pierwszym zdaniu
- 272688-1 (Igor): Wydaje się ignorować wykrzykniki
- 273185-5 (Igor): Jedna lekko zbyt długa przerwa po "hotelu" i "Ryanair"
- 272691-4 (Igor): Pierwsze zdanie brzmi jakby było na jednym oddechu robione. Nienaturalny brak przerw
- 264463-3 (Igor): "kat. " jako "katolicki" 
"szt." jako "sztuki" (zamiast "sztuk")
 "godz." jako "godzina" (zamiast "godziny")
15:30 jako "piętnasta trzydzieści" zamiast" piętnastej trzydzieści"
Lekko zbyt długie przerwy w cenach
- 272652-3 (Igor): Źle odmienione:
szt.
18.11
godz.
- 272726-3 (Igor): 1.8; Hybrid; "/"; 15.12; 52
- 272652-2 (Igor): Zignorowany jeden znak zapytania
- 294696-2 (Igor): Pierwszy znak zapytania zignorowany
- 272652-5 (Igor): 350h; GR
- 264463-5 (Igor): RAV4

