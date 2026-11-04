# Raport z badania porównawczego systemów rozpoznawania mowy

Wygenerowano automatycznie: 2026-11-04 23:16. Opis metodyki i reguł oceny: `sprawozdanie/sprawozdanie.pdf`.

## 1. Zbiór testowy

| Wielkość | Wartość |
| --- | --- |
| Liczba wypowiedzi | 186 |
| Liczba mówców | 38 |
| Liczba słów (transkrypcje źródłowe) | 4115 |
| Liczba słów po normalizacji (N do WER) | 4026 |
| Łączny czas nagrań | 38.2 min |
| Średni czas wypowiedzi | 12.3 s |
| Wypowiedzi na mówcę (min–max) | 2–5 |

| Kategoria | Opis | Wypowiedzi |
| --- | --- | --- |
| POL | polecenia i pytania typowe dla interfejsu | 74 |
| SPO | wypowiedzi spontaniczne (wahania, powtórzenia, wykrzyknienia, urwane) | 37 |
| ENT | nazwy własne, liczby, daty, terminy specjalistyczne | 37 |
| HAL | trudne warunki akustyczne (szum w tle) | 38 |
| OGL | ogólne nagrania mowy | 0 |

| Oznaczenie | Liczba fragmentów |
| --- | --- |
| ne | 146 |
| czas | 80 |
| liczba | 139 |
| intencja | 361 |
| kod | 36 |
| wykrz | 15 |

> **Uwaga — niespełnione wymagania ćwiczenia:** liczba wypowiedzi 186 < 200

Wyłączone z oceny (4): 276263-2, 276263-3, 276263-4, 276264-2 — transkrypcja referencyjna niezgodna z nagraniem.

## 2. Ocena ważona

Ocena cząstkowa każdego kryterium w skali 0–1 (1 = najlepiej), ocena końcowa = Σ waga × ocena, w punktach 0–100.

| Kryterium | Waga | whisper | parakeet | google | amazon |
| --- | --- | --- | --- | --- | --- |
| Poprawność transkrypcji (WER) | 0.25 | 0.924 | 0.866 | 0.952 | 0.894 |
| Poprawność rozpoznawania nazw własnych | 0.05 | 0.767 | 0.507 | 0.911 | 0.623 |
| Poprawność rozpoznawania dat, określeń czasu, liczb | 0.10 | 0.963 | 0.895 | 0.950 | 0.927 |
| Krótkie, spontaniczne wypowiedzi (WER w podzbiorze SPO) | 0.10 | 0.916 | 0.882 | 0.922 | 0.903 |
| Odporność na warunki akustyczne (ΔWER) | 0.10 | 0.633 | 0.619 | 0.812 | 0.661 |
| Poprawność rozpoznawania wypowiedzi istotnych dla intencji | 0.15 | 0.855 | 0.715 | 0.919 | 0.753 |
| Szybkość działania (opóźnienie, RTF) | 0.10 | 0.194 | 0.946 | 0.806 | 0.639 |
| Stabilność i kompletność wyników | 0.05 | 0.995 | 1.000 | 1.000 | 1.000 |
| Możliwość integracji z interfejsem | 0.10 | 0.650 | 0.750 | 0.750 | 0.700 |
| **Ocena końcowa** | **1.00** | **78.3** | **80.8** | **89.6** | **80.1** |

Ranking: **google** (89.6) > **parakeet** (80.8) > **amazon** (80.1) > **whisper** (78.3)

## 3. Poprawność transkrypcji (WER, CER)

| System | WER | CER | S | D | I | N |
| --- | --- | --- | --- | --- | --- | --- |
| whisper | 7.6% | 3.7% | 181 | 101 | 25 | 4026 |
| parakeet | 13.4% | 5.5% | 381 | 132 | 26 | 4026 |
| google | 4.8% | 2.8% | 109 | 59 | 25 | 4026 |
| amazon | 10.6% | 4.5% | 273 | 93 | 59 | 4026 |

WER w kategoriach wypowiedzi:

| Kategoria | Wypowiedzi | whisper | parakeet | google | amazon |
| --- | --- | --- | --- | --- | --- |
| POL | 74 | 3.8% | 9.8% | 1.8% | 6.7% |
| SPO | 37 | 8.4% | 11.8% | 7.8% | 9.7% |
| ENT | 37 | 6.1% | 13.8% | 3.7% | 10.6% |
| HAL | 38 | 14.5% | 20.3% | 7.7% | 17.6% |
| OGL | 0 | — | — | — | — |

WER według warunków akustycznych:

| Warunki | Wypowiedzi | whisper | parakeet | google | amazon |
| --- | --- | --- | --- | --- | --- |
| czyste | 156 | 5.9% | 11.5% | 4.0% | 8.9% |
| zaklocone | 30 | 16.7% | 22.9% | 8.8% | 18.9% |

## 4. Informacje kluczowe i intencje

| System | Nazwy własne | Daty i czas | Liczby | Daty+czas+liczby | Kody alfanumeryczne | Intencja | Intencja + encje |
| --- | --- | --- | --- | --- | --- | --- | --- |
| whisper | 76.7% (112/146) | 100.0% (80/80) | 94.2% (131/139) | 96.3% (211/219) | 80.6% (29/36) | 85.5% (159/186) | 72.6% (135/186) |
| parakeet | 50.7% (74/146) | 90.0% (72/80) | 89.2% (124/139) | 89.5% (196/219) | 38.9% (14/36) | 71.5% (133/186) | 45.7% (85/186) |
| google | 91.1% (133/146) | 97.5% (78/80) | 93.5% (130/139) | 95.0% (208/219) | 86.1% (31/36) | 91.9% (171/186) | 82.8% (154/186) |
| amazon | 62.3% (91/146) | 95.0% (76/80) | 91.4% (127/139) | 92.7% (203/219) | 50.0% (18/36) | 75.3% (140/186) | 55.4% (103/186) |

### Podzbiór dziedzinowy: motoryzacja

nagrania o samochodach: części, serwis, zakup auta: 25 wypowiedzi mówców 264463, 272648, 272726, 272974, 272995.

| System | WER | Nazwy własne | Daty+czas+liczby | Kody | Intencja | Intencja + encje |
| --- | --- | --- | --- | --- | --- | --- |
| whisper | 5.6% | 65.4% (17/26) | 97.4% (38/39) | 81.8% (9/11) | 84.0% (21/25) | 60.0% (15/25) |
| parakeet | 10.2% | 42.3% (11/26) | 94.9% (37/39) | 63.6% (7/11) | 68.0% (17/25) | 28.0% (7/25) |
| google | 2.9% | 80.8% (21/26) | 100.0% (39/39) | 81.8% (9/11) | 96.0% (24/25) | 84.0% (21/25) |
| amazon | 9.4% | 42.3% (11/26) | 97.4% (38/39) | 63.6% (7/11) | 68.0% (17/25) | 40.0% (10/25) |

Wpływ podpowiedzi słownictwa (te same nagrania, wariant `base` vs `hints`):

| System | Miara | Bez podpowiedzi | Z podpowiedziami |
| --- | --- | --- | --- |
| whisper | named_entities | 65.4% | 73.1% |
| whisper | dates_numbers | 97.4% | 100.0% |
| whisper | codes | 81.8% | 90.9% |
| whisper | intent | 84.0% | 88.0% |
| whisper | intent_strict | 60.0% | 72.0% |
| whisper | WER | 5.6% | 4.6% |
| google | named_entities | 80.8% | 88.5% |
| google | dates_numbers | 100.0% | 100.0% |
| google | codes | 81.8% | 81.8% |
| google | intent | 96.0% | 96.0% |
| google | intent_strict | 84.0% | 84.0% |
| google | WER | 2.9% | 2.7% |
| amazon | named_entities | 42.3% | 42.3% |
| amazon | dates_numbers | 97.4% | 97.4% |
| amazon | codes | 63.6% | 63.6% |
| amazon | intent | 68.0% | 68.0% |
| amazon | intent_strict | 40.0% | 44.0% |
| amazon | WER | 9.4% | 9.8% |

Fragmenty, których poprawność zmieniły podpowiedzi:

| System | Nagranie | Fragment | Bez podpowiedzi | Z podpowiedziami | Zmiana |
| --- | --- | --- | --- | --- | --- |
| whisper | 264463-5 | ASO Toyota | asset toyota | aso toyota | naprawione |
| whisper | 264463-5 | filtra kabinowego | filtra kabinowego | filtr kabinowego | zepsute |
| whisper | 272648-3 | 100–110 tysięcy | 110000 | 100110000 | naprawione |
| whisper | 272726-5 | SUV-y z napędem elektrycznym | suwy z napędem elektrycznym | suvy z napędem elektrycznym | naprawione |
| whisper | 272974-4 | Golf 7 | 7 | golf 7 | naprawione |
| google | 264463-5 | ASO Toyota | ase toyota | aso toyota | naprawione |
| google | 264463-5 | Lexus IS | lexus gs | lexus is | naprawione |
| amazon | 272974-5 | DSG | dsg | nap | zepsute |
| amazon | 272995-2 | Toyoty Corolli | toyoty colli | toyoty corolli | naprawione |

## 5. Wypowiedzi spontaniczne i dźwięki pozawerbalne

| System | WER (SPO) | S | D | I | Wykrzyknienia rozpoznane |
| --- | --- | --- | --- | --- | --- |
| whisper | 8.4% | 24 | 43 | 8 | 86.7% (13/15) |
| parakeet | 11.8% | 56 | 42 | 7 | 80.0% (12/15) |
| google | 7.8% | 25 | 27 | 17 | 80.0% (12/15) |
| amazon | 9.7% | 42 | 12 | 32 | 80.0% (12/15) |

- **whisper** — najczęstsze pominięcia: „nie” ×8, „no” ×6, „w” ×3, „do” ×2, „na” ×2; wstawienia: „a” ×1, „w” ×1, „chyba” ×1, „100” ×1, „by” ×1; zamiany: „molly → moly” ×1, „gupiki → głupiki” ×1, „myslovitz → myslowic” ×1, „lady → ladybug” ×1, „flac → flag” ×1
- **parakeet** — najczęstsze pominięcia: „nie” ×6, „no” ×5, „na” ×3, „to” ×2, „coś” ×2; wstawienia: „to” ×2, „nie” ×1, „a” ×1, „chyba” ×1, „by” ×1; zamiany: „nią → diem” ×2, „jakiejś → jakieś” ×1, „liqui → liquid” ×1, „molly → moli” ×1, „bilet → bierać” ×1
- **google** — najczęstsze pominięcia: „usuwaj” ×3, „tej” ×2, „warstwy” ×2, „nie” ×2, „jest” ×2; wstawienia: „nie” ×4, „to” ×3, „a” ×2, „chciał” ×1, „chyba” ×1; zamiany: „molly → moly” ×1, „popojutrze → pojutrze” ×1, „utytułowanego → tytułowanego” ×1, „myslovitz → mysłowic” ×1, „chciałam → chciałem” ×1
- **amazon** — najczęstsze pominięcia: „nią” ×2, „to” ×1, „pank” ×1, „bo” ×1, „czy” ×1; wstawienia: „po” ×4, „a” ×3, „ku” ×3, „to” ×3, „nie” ×2; zamiany: „pod → podniem” ×2, „liqui → liquid” ×1, „molly → moli” ×1, „popojutrze → pojutrze” ×1, „zielonej → zimnej” ×1

## 6. Odporność na warunki akustyczne

Nagrania zakłócone: 30, od 30 mówców.

| System | WER zakłócone | WER czyste (wszyscy) | ΔWER | WER czyste (ci sami mówcy) | ΔWER dopasowane | Użyte do oceny |
| --- | --- | --- | --- | --- | --- | --- |
| whisper | 16.7% | 5.9% | +10.8 pp | 5.6% | +11.0 pp | dopasowane |
| parakeet | 22.9% | 11.5% | +11.4 pp | 11.4% | +11.4 pp | dopasowane |
| google | 8.8% | 4.0% | +4.8 pp | 3.2% | +5.6 pp | dopasowane |
| amazon | 18.9% | 8.9% | +10.0 pp | 8.8% | +10.2 pp | dopasowane |

ΔWER dopasowane porównuje nagrania w hałasie z nagraniami w ciszy **tych samych osób**, co ogranicza wpływ różnic między mówcami i urządzeniami. Treść wypowiedzi w obu grupach jest różna, więc ΔWER obejmuje też różnicę trudności treści.

## 7. Szybkość działania

Pomiar na próbce 60 nagrań (po równo z każdej kategorii), po rozgrzewce modelu; czas od wczytania pliku do otrzymania tekstu, dla usług chmurowych łącznie z przesłaniem danych.

| System | Zmierzone | Opóźnienie mediana | p90 | Średnio | RTF (Σt/Σd) | RTF mediana | Wczytanie modelu | Sprzęt |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| whisper | 60 | 7.38 s | 11.95 s | 8.40 s | 0.611 | 0.659 | 4.9 s | AMD Ryzen 7 7700 8-Core Processor |
| parakeet | 60 | 0.48 s | 0.92 s | 0.56 s | 0.041 | 0.040 | 5.9 s | AMD Ryzen 7 7700 8-Core Processor |
| google | 60 | 1.11 s | 1.71 s | 1.19 s | 0.086 | 0.090 | 0.4 s | AMD Ryzen 7 7700 8-Core Processor |
| amazon | 60 | 1.83 s | 3.35 s | 2.12 s | 0.154 | 0.155 | 0.0 s | AMD Ryzen 7 7700 8-Core Processor |

### Pomiar na GPU (drugi scenariusz sprzętowy)

Wyniki wariantu `gpu`: te same nagrania, ta sama próbka pomiaru czasu i te same reguły oceny; zmienia się sprzęt (i typ obliczeń).

| System | Scenariusz | Sprzęt | Obliczenia | Opóźnienie mediana | p90 | RTF | Wczytanie | WER | Nazwy własne | Intencja + encje | Ocena szybkości | Ocena ważona |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| whisper | CPU | AMD Ryzen 7 7700 8-Core Processor | cpu int8 | 7.38 s | 11.95 s | 0.611 | 4.9 s | 7.6% | 76.7% | 72.6% | 0.194 | 78.3 |
| whisper | GPU | NVIDIA GeForce GTX 1650 Ti with Max-Q Design | cuda int8_float16 | 3.19 s | 5.01 s | 0.258 | 8.1 s | 7.7% | 76.0% | 71.5% | 0.371 | 80.0 |
| parakeet | CPU | AMD Ryzen 7 7700 8-Core Processor | CPU | 0.48 s | 0.92 s | 0.041 | 5.9 s | 13.4% | 50.7% | 45.7% | 0.946 | 80.8 |
| parakeet | GPU | NVIDIA GeForce GTX 1650 Ti with Max-Q Design | CUDA | 0.23 s | 0.42 s | 0.019 | 12.5 s | 13.4% | 50.7% | 45.7% | 0.991 | 81.3 |

- whisper: identyczny tekst po normalizacji w 170/186 nagraniach

- parakeet: identyczny tekst po normalizacji w 186/186 nagraniach

## 8. Stabilność i kompletność

| System | Poprawne | Błąd wywołania | Brak wyniku | Pusta transkrypcja | Podejrzenie halucynacji | Odsetek poprawnych |
| --- | --- | --- | --- | --- | --- | --- |
| whisper | 185 | 0 | 0 | 1 | 0 | 99.5% |
| parakeet | 186 | 0 | 0 | 0 | 0 | 100.0% |
| google | 186 | 0 | 0 | 0 | 0 | 100.0% |
| amazon | 186 | 0 | 0 | 0 | 0 | 100.0% |

Halucynacja: hipoteza dłuższa niż 2 × liczba słów referencji + 3.

## 9. Możliwość integracji (ocena ekspercka 1–5)

| Aspekt | whisper | parakeet | google | amazon |
| --- | --- | --- | --- | --- |
| dostępność API / SDK | 3 | 3 | 5 | 4 |
| format wyników | 4 | 4 | 5 | 5 |
| wymagania sprzętowe | 2 | 4 | 5 | 5 |
| koszty | 4 | 4 | 3 | 3 |
| przetwarzanie danych / prywatność | 5 | 5 | 2 | 2 |

Uzasadnienie ocen: `sprawozdanie/sprawozdanie.pdf`, rozdz. 5.

## 10. Porównanie sparowane

ΔWER = WER(A) − WER(B) na tych samych nagraniach; ujemna wartość oznacza, że A jest lepszy. Przedział ufności 95% z bootstrapu po wypowiedziach; p-wartość testu Wilcoxona dla WER poszczególnych wypowiedzi.

### whisper (A) vs parakeet (B)

| Podzbiór | Wypowiedzi | ΔWER | 95% CI | p (bootstrap) | p (Wilcoxon) | A lepszy | B lepszy | Remis |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| wszystkie | 186 | -5.8 pp | [-7.3 pp; -4.3 pp] | <0.001 | <0.001 | 111 | 15 | 60 |
| POL | 74 | -6.0 pp | [-8.8 pp; -3.8 pp] | <0.001 | <0.001 | 39 | 3 | 32 |
| SPO | 37 | -3.4 pp | [-5.6 pp; -1.2 pp] | 0.003 | 0.042 | 17 | 6 | 14 |
| ENT | 37 | -7.6 pp | [-10.0 pp; -5.2 pp] | <0.001 | <0.001 | 29 | 2 | 6 |
| HAL | 38 | -5.8 pp | [-10.0 pp; -1.4 pp] | 0.011 | <0.001 | 26 | 4 | 8 |
| domena | 25 | -4.6 pp | [-6.7 pp; -2.5 pp] | <0.001 | <0.001 | 19 | 1 | 5 |

### whisper (A) vs google (B)

| Podzbiór | Wypowiedzi | ΔWER | 95% CI | p (bootstrap) | p (Wilcoxon) | A lepszy | B lepszy | Remis |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| wszystkie | 186 | +2.8 pp | [+1.4 pp; +4.3 pp] | <0.001 | <0.001 | 19 | 66 | 101 |
| POL | 74 | +2.0 pp | [+0.8 pp; +3.4 pp] | <0.001 | 0.003 | 4 | 19 | 51 |
| SPO | 37 | +0.7 pp | [-3.2 pp; +3.9 pp] | 0.683 | 0.306 | 8 | 17 | 12 |
| ENT | 37 | +2.4 pp | [+0.9 pp; +4.1 pp] | 0.002 | 0.067 | 4 | 14 | 19 |
| HAL | 38 | +6.8 pp | [+2.4 pp; +11.7 pp] | 0.003 | 0.030 | 3 | 16 | 19 |
| domena | 25 | +2.7 pp | [+0.9 pp; +4.9 pp] | 0.006 | 0.014 | 3 | 13 | 9 |

### whisper (A) vs amazon (B)

| Podzbiór | Wypowiedzi | ΔWER | 95% CI | p (bootstrap) | p (Wilcoxon) | A lepszy | B lepszy | Remis |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| wszystkie | 186 | -2.9 pp | [-4.3 pp; -1.7 pp] | <0.001 | <0.001 | 84 | 34 | 68 |
| POL | 74 | -2.9 pp | [-4.2 pp; -1.4 pp] | <0.001 | 0.002 | 32 | 9 | 33 |
| SPO | 37 | -1.2 pp | [-5.3 pp; +2.1 pp] | 0.577 | 0.889 | 10 | 11 | 16 |
| ENT | 37 | -4.4 pp | [-6.9 pp; -2.2 pp] | <0.001 | <0.001 | 21 | 5 | 11 |
| HAL | 38 | -3.1 pp | [-6.1 pp; +0.2 pp] | 0.069 | 0.035 | 21 | 9 | 8 |
| domena | 25 | -3.8 pp | [-6.2 pp; -1.2 pp] | 0.006 | 0.022 | 13 | 5 | 7 |

### parakeet (A) vs google (B)

| Podzbiór | Wypowiedzi | ΔWER | 95% CI | p (bootstrap) | p (Wilcoxon) | A lepszy | B lepszy | Remis |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| wszystkie | 186 | +8.6 pp | [+6.8 pp; +10.3 pp] | <0.001 | <0.001 | 15 | 125 | 46 |
| POL | 74 | +8.0 pp | [+5.7 pp; +10.9 pp] | <0.001 | <0.001 | 2 | 44 | 28 |
| SPO | 37 | +4.1 pp | [-0.7 pp; +7.9 pp] | 0.095 | 0.010 | 6 | 21 | 10 |
| ENT | 37 | +10.1 pp | [+7.2 pp; +12.9 pp] | <0.001 | <0.001 | 4 | 29 | 4 |
| HAL | 38 | +12.6 pp | [+9.3 pp; +16.4 pp] | <0.001 | <0.001 | 3 | 31 | 4 |
| domena | 25 | +7.4 pp | [+4.6 pp; +10.5 pp] | <0.001 | <0.001 | 2 | 20 | 3 |

### parakeet (A) vs amazon (B)

| Podzbiór | Wypowiedzi | ΔWER | 95% CI | p (bootstrap) | p (Wilcoxon) | A lepszy | B lepszy | Remis |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| wszystkie | 186 | +2.8 pp | [+1.4 pp; +4.3 pp] | <0.001 | <0.001 | 43 | 81 | 62 |
| POL | 74 | +3.1 pp | [+0.9 pp; +5.8 pp] | 0.003 | 0.005 | 14 | 25 | 35 |
| SPO | 37 | +2.1 pp | [-1.1 pp; +5.0 pp] | 0.198 | 0.106 | 7 | 18 | 12 |
| ENT | 37 | +3.2 pp | [+0.5 pp; +5.7 pp] | 0.022 | 0.067 | 11 | 21 | 5 |
| HAL | 38 | +2.7 pp | [-0.6 pp; +6.4 pp] | 0.124 | 0.068 | 11 | 17 | 10 |
| domena | 25 | +0.9 pp | [-1.4 pp; +3.8 pp] | 0.536 | 0.206 | 8 | 10 | 7 |

### google (A) vs amazon (B)

| Podzbiór | Wypowiedzi | ΔWER | 95% CI | p (bootstrap) | p (Wilcoxon) | A lepszy | B lepszy | Remis |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| wszystkie | 186 | -5.8 pp | [-7.4 pp; -4.0 pp] | <0.001 | <0.001 | 110 | 13 | 63 |
| POL | 74 | -4.9 pp | [-6.5 pp; -3.4 pp] | <0.001 | <0.001 | 38 | 3 | 33 |
| SPO | 37 | -1.9 pp | [-7.1 pp; +3.7 pp] | 0.478 | 0.079 | 16 | 5 | 16 |
| ENT | 37 | -6.9 pp | [-9.9 pp; -4.2 pp] | <0.001 | <0.001 | 27 | 1 | 9 |
| HAL | 38 | -9.9 pp | [-13.2 pp; -6.5 pp] | <0.001 | <0.001 | 29 | 4 | 5 |
| domena | 25 | -6.5 pp | [-8.7 pp; -4.2 pp] | <0.001 | <0.001 | 19 | 0 | 6 |

## 11. Analiza błędów

### whisper

- Zamiany: „i → przecinek” ×3, „jeśli → jeżeli” ×3, „myslovitz → myslowic” ×2, „a → ale” ×2, „pół → 5” ×2, „zarezerwować → zrezerwować” ×2, „jasnoszary → szary” ×2, „pizzę → pizze” ×2, „omiń → omień” ×1, „molly → moly” ×1
- Pominięcia: „nie” ×8, „no” ×6, „i” ×5, „w” ×5, „do” ×4, „z” ×3, „na” ×3, „a” ×2, „którego” ×1, „peronu” ×1
- Wstawienia: „jasno” ×3, „i” ×3, „z” ×2, „aqua” ×1, „przez” ×1, „a” ×1, „w” ×1, „chyba” ×1, „100” ×1, „na” ×1
- Mówcy z najwyższym WER: 276263 (38.8%), 266539 (17.3%), 276264 (16.9%), 272326 (15.9%), 272652 (15.6%)

| Nagranie | Kat. | WER | Referencja (znorm.) | Hipoteza (znorm.) |
| --- | --- | --- | --- | --- |
| 266539-5 | HAL | 100.0% | z którego peronu odjeżdża pociąg do opola i czy będzie na czas | ∅ |
| 276263-5 | HAL | 67.9% | dzień dobry potrzebuję 3 przedłużaczy elektrycznych o długości 5 m najlepiej z zabezpieczeniem przeciwprzepięciowym szukam również lampy warsztatowej led do garażu ponieważ obecne oświetlenie jest za słabe czy możesz sprawdzić dostępność tych produktów podać ich orientacyjne ceny i wskazać w której alejce sklepu mogę je znaleźć chciałbym zmieścić się w budżecie 400 zł | dzień dobry potrzebuję 3 przedłużaczy elektrycznych do 5 m i za 5 rozprzestrzeniem przeciwpięciowym szukam również lampy warsztatowej do garażu ponieważ obecność jeszcze nie jest za słaba nie jest w stanie się dostąpić |
| 272326-5 | HAL | 42.9% | opowiedz mi jak wyglądała oryginalna okładka albumu miłość w czasach popkultury polskiego zespołu myslovitz | a powiedzmy jak wyglądała oryginalna okładka albumu miłość czasach popkultury przez tego zespołu niestalicy |
| 266877-5 | HAL | 35.7% | mam przesiadkę w łodzi fabrycznej czy zdążę jeśli 1 pociąg spóźni się 20 minut | mam przesiadkę woli fabrycznej czy zdążę jeść 1 pociąg z późniejszych 20 minut |
| 272650-5 | HAL | 34.7% | proszę wyłączyć klimatyzację w głównym gabinecie na 1 piętrze zamknąć automatyczne rolety antywłamaniowe oraz ustawić domowy system alarmowy w tryb pełnej ochrony nocnej na godz 2215 upewnij się również że całe oświetlenie zewnętrzne wokół budynku pozostanie włączone aż do godz 6 rano i wyślij mi powiadomienie sms z potwierdzeniem | proszę wyłączyć klimatyzację w głównym gabinecie na 1 piętrze zapnąć automatyczne blety antychomaniowe oraz ustawić domowy system darmowy w trybie pełnej odpowiedniej oceny na godz 2215 upewnijcie również że całość ekranów zewnętrznych w obu budynkach zostanie włączona aż do godz 6 rano i wyślij mi powiadomienie sms z potwierdzeniem |
| 264463-5 | HAL | 33.3% | napisz wiadomość email do serwisu aso toyota i poproś o listę zamienników filtra kabinowego w modelu lexus is z 2003 roku | napisz wiadomość mailu do serwisu asset toyota i popiś o liście zamówników filtra kabinowego z modelu lexus ps z 2003 roku |
| 272652-5 | HAL | 31.2% | witam chciałbym przykleić lustro w łazience ale nie wiem jakiej taśmy użyć możecie mi coś polecić | witam chciałem przykleić lustro w łazience ale nie wiem jak jej taśmę uczyć możecie mi coś polecić |
| 294863-5 | HAL | 30.0% | przy parkingu jest wysoki krawężnik i trudno tu przejechać wózkiem | przeparkingu jest wysoki praweźnik i trudno tu przejechać wózkiem |

Błędnie rozpoznane encje: „Liqui Molly” → „liqui moly”; „ASO Toyota” → „asset toyota”; „Lexus IS” → „lexus ps”; „Opola” → „∅”; „Aquael” → „l”; „sześć i osiem dziesiątych” → „6 przecinek 8”; „Neocaridina” → „neokardina”; „Łodzi Fabrycznej” → „fabrycznej”; „Myslovitz” → „myslowic”; „Z rozmyślań przy śniadaniu” → „zrozmyślen przy śniadaniu”; „Myslovitz” → „myslowic”; „Lady Pank” → „ladybug”

### parakeet

- Zamiany: „w → z” ×3, „6 → 680” ×2, „przeczytaj → przyczytaj” ×2, „suva → suwa” ×2, „w → o” ×2, „potrzebuję → potrzebuje” ×2, „zarezerwować → zrezerwować” ×2, „nią → diem” ×2, „na → на” ×2, „po → popołudniu” ×1
- Pominięcia: „i” ×6, „w” ×6, „nie” ×6, „no” ×5, „na” ×4, „a” ×3, „do” ×3, „to” ×2, „o” ×2, „coś” ×2
- Wstawienia: „to” ×3, „jasno” ×2, „i” ×2, „aby” ×1, „nie” ×1, „7” ×1, „akwum” ×1, „wy” ×1, „zdąży” ×1, „new” ×1
- Mówcy z najwyższym WER: 276263 (37.8%), 294862 (29.0%), 294692 (26.8%), 275748 (22.4%), 272652 (21.1%)

| Nagranie | Kat. | WER | Referencja (znorm.) | Hipoteza (znorm.) |
| --- | --- | --- | --- | --- |
| 294862-1 | POL | 100.0% | zapisz nowy problem drzwi na korytarz są zbyt wąskie i ciężko je otworzyć | запиш новии проблем джві на коритаж соус бытвонське і ченшко є отвожить |
| 276263-5 | HAL | 64.2% | dzień dobry potrzebuję 3 przedłużaczy elektrycznych o długości 5 m najlepiej z zabezpieczeniem przeciwprzepięciowym szukam również lampy warsztatowej led do garażu ponieważ obecne oświetlenie jest za słabe czy możesz sprawdzić dostępność tych produktów podać ich orientacyjne ceny i wskazać w której alejce sklepu mogę je znaleźć chciałbym zmieścić się w budżecie 400 zł | dzień dobry potrzebuję 3 przedłużać elektrycznych 25 m najlepiej za rozpoczeniem trzeciowym szukam również lampy warsztatowej led do garażu ponieważ obecność jest nie jest za słaba co można sprawdzić dostępnych organizacji ustaliśmy tutaj systemu modejny zaraz chciałby możliwości 3 lat 400 zł |
| 272326-5 | HAL | 57.1% | opowiedz mi jak wyglądała oryginalna okładka albumu miłość w czasach popkultury polskiego zespołu myslovitz | opowiedz miet wyglądała orygnała okładka obłamą miłość w czasach popkultu europskiego zespołu new stolic |
| 275748-5 | HAL | 57.1% | poproszę etui i szkło hartowane do xiaomi redmi note 14 ile to będzie kosztowało | poproszę tu iż kuhartowany dosiało mired minut 14 ile to będzie kosztowało |
| 264463-5 | HAL | 47.6% | napisz wiadomość email do serwisu aso toyota i poproś o listę zamienników filtra kabinowego w modelu lexus is z 2003 roku | napisz wiadomość mail do serwisu asi toyota i poprasz liczbę zamienników filtra aby nawegać z modelu xxps z 2003 roku |
| 272652-2 | POL | 43.5% | potrzebuję wiertarki bosch professional i 3 wierteł o średnicy 6 8 i 10 mm najlepiej jakbym mógł odebrać przed 12 listopada do 1630 | potrzebuje wiertarki morfional i 3 wiarteł o średnicy 680 najlepiej jakby mógł odebrać przed 12 listopada do 1630 |
| 294863-5 | HAL | 40.0% | przy parkingu jest wysoki krawężnik i trudno tu przejechać wózkiem | zczepartingu jest wysoki prawężnik i trudno tu przejechać złózkiem |
| 272648-2 | POL | 37.5% | porównaj toyotę corollę kię sportage i hyundaia tucsona pod względem spalania przestrzeni bagażowej i kosztów serwisowania | porównaj toyote corole kije sportecz i hyda pod względem spalania przestrzeni bagażowej i kosztów serwisowania |

Błędnie rozpoznane encje: „w przyszłym tygodniu po południu” → „w przyszłym tygodniu popołudniu”; „Shell” → „szell”; „Liqui Molly” → „liquid moli”; „Exedy” → „excedi”; „ASO Toyota” → „asi toyota”; „Lexus IS” → „xxps”; „Wrocławia Głównego” → „wrocławia głnego”; „na popojutrze” → „nie popojutrze”; „siódmej pięćdziesiąt pięć” → „55”; „Dwunastego listopada” → „dwunast listopada”; „Aquael” → „l”; „sześć i osiem dziesiątych” → „680”

### google

- Zamiany: „i → przecinek” ×3, „jeśli → jeżeli” ×3, „tę → tą” ×2, „jedne → 1” ×2, „pół → 5” ×2, „molly → moly” ×1, „terminie → terminy” ×1, „ulica → ul” ×1, „email → mail” ×1, „aso → ase” ×1
- Pominięcia: „i” ×3, „w” ×3, „usuwaj” ×3, „a” ×2, „tej” ×2, „warstwy” ×2, „nie” ×2, „jest” ×2, „pod” ×2, „nią” ×2
- Wstawienia: „nie” ×4, „to” ×3, „a” ×2, „chciał” ×1, „aqua” ×1, „czy” ×1, „mogę” ×1, „chyba” ×1, „te” ×1, „20” ×1
- Mówcy z najwyższym WER: 276264 (36.6%), 276263 (26.5%), 266853 (11.8%), 272652 (10.0%), 294863 (9.3%)

| Nagranie | Kat. | WER | Referencja (znorm.) | Hipoteza (znorm.) |
| --- | --- | --- | --- | --- |
| 276264-3 | SPO | 60.5% | usuń całą warstwę na której na której pracuję albo nie nie nie nie nie nie usuwaj tej warstwy nie usuwaj zostaw jaka jest usuń warstwę która jest pod nią od razu pod nią ale tej warstwy nie usuwaj | usuń całą warstwę na której na której pracuję albo nie nie nie nie nie nie |
| 294863-5 | HAL | 50.0% | przy parkingu jest wysoki krawężnik i trudno tu przejechać wózkiem | ten parking jest wysokiej krawędzi i trudno jest przejechać wózkiem |
| 276263-5 | HAL | 49.1% | dzień dobry potrzebuję 3 przedłużaczy elektrycznych o długości 5 m najlepiej z zabezpieczeniem przeciwprzepięciowym szukam również lampy warsztatowej led do garażu ponieważ obecne oświetlenie jest za słabe czy możesz sprawdzić dostępność tych produktów podać ich orientacyjne ceny i wskazać w której alejce sklepu mogę je znaleźć chciałbym zmieścić się w budżecie 400 zł | dzień dobry potrzebuję 3 przedłużaczy elektrycznych 25 m najlepiej z uziemieniem przeciwbryzgowym szukam również lampy warsztatowej led do garażu ponieważ obecna jest za słaba czy możesz sprawdzić dostępność w sklepach w pobliżu ponieważ nie mogę ich znaleźć chciałbym 23 24 |
| 266853-5 | HAL | 42.9% | ile wody mam podmieniać co tydzień i jaką temperaturę powinna mieć ta nowa woda | ile wody mam podgrzać żeby w jakiej temperaturze powinna mieć ta nowa woda |
| 272652-3 | SPO | 35.3% | dzień dobry potrzebuję przedłużacza do ogrodu co najmniej dwudziestometrowego takiego aby nadawał się do podłączenia kosiarki elektrycznej | dzień dobry potrzebuję przedłużacza do ogrodu co najmniej 20 m taki kabel to by się do podłączenia kosiarki elektrycznej |
| 266539-3 | SPO | 31.6% | no dobra to ja bym chciał chciałbym bilet na jutro nie na popojutrze do do gdańska no chyba że | no dobra to ja bym chciał chciał chciałbym bilet na jutro nie nie nie nie nie na pojutrze do do gdańska no chyba że |
| 275748-3 | SPO | 25.0% | szukam ładowarki do do telefonu takiej szybkiej albo nie w sumie powerbanka | szukam ładowarki do do telefonu takiej szybkiej albo albo w sumie power banka |
| 276264-5 | HAL | 25.0% | zmień krycie warstwy na 75 procent i przesuń ją pod warstwę kolory | odkrycie warstwy na 75 procent i przesuń ją pod warstwę koloru |

Błędnie rozpoznane encje: „Liqui Molly” → „liqui moly”; „ASO Toyota” → „ase toyota”; „Lexus IS” → „lexus gs”; „na popojutrze” → „na pojutrze”; „Aquael” → „l”; „sześć i osiem dziesiątych” → „6 przecinek 8”; „co tydzień” → „żeby w”; „Myslovitz” → „mysłowic”; „Urkę” → „uciekę”; „Canona EOS R50” → „canon eos roku 50”; „Lee Childa” → „leigh childa”; „pierwszym” → „∅”

### amazon

- Zamiany: „i → przecinek” ×3, „myslovitz → mowic” ×2, „suva → suwa” ×2, „pół → 5” ×2, „chcę → chce” ×2, „tdi → i” ×2, „jasnoszary → szary” ×2, „pod → podniem” ×2, „omiń → oień” ×1, „oponach → opłonach” ×1
- Pominięcia: „i” ×5, „do” ×4, „z” ×3, „czy” ×3, „w” ×3, „na” ×2, „się” ×2, „o” ×2, „a” ×2, „jeśli” ×2
- Wstawienia: „a” ×7, „po” ×5, „nie” ×3, „ku” ×3, „to” ×3, „by” ×2, „z” ×2, „w” ×2, „t” ×2, „jasno” ×2
- Mówcy z najwyższym WER: 276263 (38.8%), 272523 (19.5%), 272652 (17.8%), 266539 (17.3%), 294692 (16.1%)

| Nagranie | Kat. | WER | Referencja (znorm.) | Hipoteza (znorm.) |
| --- | --- | --- | --- | --- |
| 276263-5 | HAL | 60.4% | dzień dobry potrzebuję 3 przedłużaczy elektrycznych o długości 5 m najlepiej z zabezpieczeniem przeciwprzepięciowym szukam również lampy warsztatowej led do garażu ponieważ obecne oświetlenie jest za słabe czy możesz sprawdzić dostępność tych produktów podać ich orientacyjne ceny i wskazać w której alejce sklepu mogę je znaleźć chciałbym zmieścić się w budżecie 400 zł | dzień dobry potrzebuję 3 przedłużaczy elektrycznych do 5 meczów najlepiej za rozpoczeniem przeciwęciowym szukam również lampy warsztatowej ledwo do garażu ponieważ obecność jest za słabe czy możesz sprawdzić dostęp orientacji mjm ścić ś doy 4 |
| 266539-5 | HAL | 58.3% | z którego peronu odjeżdża pociąg do opola i czy będzie na czas | per zjeżdża i czy będzie na czas |
| 272999-4 | ENT | 40.9% | zamów stelaż podtynkowy grohe rapid sl miskę villeroy boch subway 20 oraz baterię hansgrohe metris 110 na dostawę 14 maja 2026 roku | zamów stelaz podtynkowy grue rapid sque vois eoc subway 20 oraz baterię hans groe met 110 na dostawę 14 maja 2026 roku |
| 272649-3 | SPO | 39.1% | chciałbym kupić tą książkę o historii polski tylko nie tę popularnonaukową którą widziałem ostatnio ale taką bardziej dla początkujących chyba miała czerwoną okładkę albo nie może bordową autor kurcze zapomniałem nazwiska była gdzieś przy wejściu na tej półce z nowościami możesz mi pomóc ją znaleźć proszę | chciałbym ku ku ku kupić tą książkę o historii polskiej tylko nie tą popularnonaukową którą widziałem ostatnio ale taką ba bardziej dla p początkujących chy chyba miała czerwoną okładkę albo albo nie może bordową a autor kurczę zapomniałem nazwiska by by była gdzieś przy wejściu na tej półce z z nowościami mam możesz mi po po po pomóc ją znaleźć proszę |
| 272523-2 | POL | 35.7% | czy mogę przedłużyć gwarancję na laptopa o dodatkowe 2 lata i ile to kosztuje | czy mogę przedłużyć gwarancję naop podatka 2 lata ile to kosztuje |
| 272663-5 | HAL | 35.7% | dzień dobry poprosiłbym hamburgera z dodatkowym mięsem małe frytki z batatów oraz dużą colę | dzień dobry poprosiłbym hamburger z dodatkowym mięsem małe frytki z batatu a prostu wąkołę |
| 272652-3 | SPO | 35.3% | dzień dobry potrzebuję przedłużacza do ogrodu co najmniej dwudziestometrowego takiego aby nadawał się do podłączenia kosiarki elektrycznej | dzień dobry potrzebuje przedłużacza do ogrodu co najmniej 20 metrowego takie kawy nadawało się do podłączenia kosiarki elektrycznej |
| 272644-4 | ENT | 33.3% | wybieram płytę asrock b 650 m i zasilacz corsair rm 850 x | wybieram płytę a s rok b 650 m i zasilacz corsar rm 850 x |

Błędnie rozpoznane encje: „Liqui Molly” → „liquid moli”; „Exedy” → „ed”; „ASO Toyota” → „ac toyota”; „Lexus IS” → „lexus ps”; „na popojutrze” → „na pojutrze”; „Opola” → „∅”; „Aquael” → „al”; „sześć i osiem dziesiątych” → „6 przecinek 80”; „Neocaridina” → „neocardina”; „Jeleniej Góry” → „jelniej góry”; „Zielonej Góry” → „zimnej góry”; „Łodzi Fabrycznej” → „fabrycznej”

### Kontrola transkrypcji referencyjnych

Wypowiedzi, w których oba systemy mają WER > 50%, a ich transkrypcje różnią się między sobą o mniej niż 25% — wskazuje to na niezgodność referencji z nagraniem.

Brak takich wypowiedzi.

## 12. Zestawienie pomocnicze do wniosków

**1. Który system dokładniej rozpoznaje wypowiedzi typowe dla interfejsu?**

- Najniższy WER w poleceniach i pytaniach (POL): **google** (1.8%)
- Najwyższy odsetek poprawnie rozpoznanych intencji: **google** (91.9%)
- Najlepsze rozpoznawanie dat, czasu i liczb: **whisper** (96.3%)
- Najlepsze rozpoznawanie nazw własnych: **google** (91.1%)

**2. Gdzie różnice są największe?**

- HAL (trudne warunki akustyczne (szum w tle)): rozrzut WER między systemami 12.6 pp
- ENT (nazwy własne, liczby, daty, terminy specjalistyczne): rozrzut WER między systemami 10.1 pp
- POL (polecenia i pytania typowe dla interfejsu): rozrzut WER między systemami 8.0 pp
- Wzrost WER w hałasie: whisper +11.0 pp, parakeet +11.4 pp, google +5.6 pp, amazon +10.2 pp

**3. Czy jakość przekłada się na czas przetwarzania?**

- google: WER 4.8%, opóźnienie 1.11 s, RTF 0.086
- whisper: WER 7.6%, opóźnienie 7.38 s, RTF 0.611
- amazon: WER 10.6%, opóźnienie 1.83 s, RTF 0.154
- parakeet: WER 13.4%, opóźnienie 0.48 s, RTF 0.041

**4. Który system jest korzystniejszy do wdrożenia?**

- google: 89.6 pkt (integracja: 0.75)
- parakeet: 80.8 pkt (integracja: 0.75)
- amazon: 80.1 pkt (integracja: 0.70)
- whisper: 78.3 pkt (integracja: 0.65)

Interpretacja i rekomendacja: `sprawozdanie/sprawozdanie.pdf`, rozdz. 7.

