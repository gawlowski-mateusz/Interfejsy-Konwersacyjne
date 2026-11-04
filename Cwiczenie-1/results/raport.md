# Raport z badania porównawczego systemów rozpoznawania mowy

Wygenerowano automatycznie: 2026-11-04 21:02. Opis metodyki i reguł oceny: `sprawozdanie/sprawozdanie.pdf`.

## 1. Zbiór testowy

| Wielkość | Wartość |
| --- | --- |
| Liczba wypowiedzi | 186 |
| Liczba mówców | 38 |
| Liczba słów (transkrypcje źródłowe) | 4115 |
| Liczba słów po normalizacji (N do WER) | 4025 |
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

| Kryterium | Waga | whisper | parakeet |
| --- | --- | --- | --- |
| Poprawność transkrypcji (WER) | 0.25 | 0.923 | 0.866 |
| Poprawność rozpoznawania nazw własnych | 0.05 | 0.767 | 0.507 |
| Poprawność rozpoznawania dat, określeń czasu, liczb | 0.10 | 0.963 | 0.895 |
| Krótkie, spontaniczne wypowiedzi (WER w podzbiorze SPO) | 0.10 | 0.916 | 0.882 |
| Odporność na warunki akustyczne (ΔWER) | 0.10 | 0.635 | 0.621 |
| Poprawność rozpoznawania wypowiedzi istotnych dla intencji | 0.15 | 0.855 | 0.715 |
| Szybkość działania (opóźnienie, RTF) | 0.10 | 0.194 | 0.946 |
| Stabilność i kompletność wyników | 0.05 | 0.995 | 1.000 |
| Możliwość integracji z interfejsem | 0.10 | 0.650 | 0.750 |
| **Ocena końcowa** | **1.00** | **78.3** | **80.8** |

Ranking: **parakeet** (80.8) > **whisper** (78.3)

## 3. Poprawność transkrypcji (WER, CER)

| System | WER | CER | S | D | I | N |
| --- | --- | --- | --- | --- | --- | --- |
| whisper | 7.7% | 3.7% | 181 | 101 | 27 | 4025 |
| parakeet | 13.4% | 5.5% | 382 | 131 | 27 | 4025 |

WER w kategoriach wypowiedzi:

| Kategoria | Wypowiedzi | whisper | parakeet |
| --- | --- | --- | --- |
| POL | 74 | 3.9% | 9.9% |
| SPO | 37 | 8.4% | 11.8% |
| ENT | 37 | 6.1% | 13.8% |
| HAL | 38 | 14.5% | 20.3% |
| OGL | 0 | — | — |

WER według warunków akustycznych:

| Warunki | Wypowiedzi | whisper | parakeet |
| --- | --- | --- | --- |
| czyste | 156 | 5.9% | 11.6% |
| zaklocone | 30 | 16.7% | 22.9% |

## 4. Informacje kluczowe i intencje

| System | Nazwy własne | Daty i czas | Liczby | Daty+czas+liczby | Kody alfanumeryczne | Intencja | Intencja + encje |
| --- | --- | --- | --- | --- | --- | --- | --- |
| whisper | 76.7% (112/146) | 100.0% (80/80) | 94.2% (131/139) | 96.3% (211/219) | 80.6% (29/36) | 85.5% (159/186) | 72.6% (135/186) |
| parakeet | 50.7% (74/146) | 90.0% (72/80) | 89.2% (124/139) | 89.5% (196/219) | 38.9% (14/36) | 71.5% (133/186) | 45.7% (85/186) |

### Podzbiór dziedzinowy: motoryzacja

nagrania o samochodach: części, serwis, zakup auta: 25 wypowiedzi mówców 264463, 272648, 272726, 272974, 272995.

| System | WER | Nazwy własne | Daty+czas+liczby | Kody | Intencja | Intencja + encje |
| --- | --- | --- | --- | --- | --- | --- |
| whisper | 5.6% | 65.4% (17/26) | 97.4% (38/39) | 81.8% (9/11) | 84.0% (21/25) | 60.0% (15/25) |
| parakeet | 10.2% | 42.3% (11/26) | 94.9% (37/39) | 63.6% (7/11) | 68.0% (17/25) | 28.0% (7/25) |

Wpływ podpowiedzi słownictwa (te same nagrania, wariant `base` vs `hints`):

| System | Miara | Bez podpowiedzi | Z podpowiedziami |
| --- | --- | --- | --- |
| whisper | named_entities | 65.4% | 73.1% |
| whisper | dates_numbers | 97.4% | 100.0% |
| whisper | codes | 81.8% | 90.9% |
| whisper | intent | 84.0% | 88.0% |
| whisper | intent_strict | 60.0% | 72.0% |
| whisper | WER | 5.6% | 4.6% |

Fragmenty, których poprawność zmieniły podpowiedzi:

| System | Nagranie | Fragment | Bez podpowiedzi | Z podpowiedziami | Zmiana |
| --- | --- | --- | --- | --- | --- |
| whisper | 264463-5 | ASO Toyota | asset toyota | aso toyota | naprawione |
| whisper | 264463-5 | filtra kabinowego | filtra kabinowego | filtr kabinowego | zepsute |
| whisper | 272648-3 | 100–110 tysięcy | 110000 | 100110000 | naprawione |
| whisper | 272726-5 | SUV-y z napędem elektrycznym | suwy z napędem elektrycznym | suvy z napędem elektrycznym | naprawione |
| whisper | 272974-4 | Golf 7 | 7 | golf 7 | naprawione |

## 5. Wypowiedzi spontaniczne i dźwięki pozawerbalne

| System | WER (SPO) | S | D | I | Wykrzyknienia rozpoznane |
| --- | --- | --- | --- | --- | --- |
| whisper | 8.4% | 24 | 43 | 8 | 86.7% (13/15) |
| parakeet | 11.8% | 56 | 42 | 7 | 80.0% (12/15) |

- **whisper** — najczęstsze pominięcia: „nie” ×8, „no” ×6, „w” ×3, „do” ×2, „na” ×2; wstawienia: „a” ×1, „w” ×1, „chyba” ×1, „100” ×1, „by” ×1; zamiany: „molly → moly” ×1, „gupiki → głupiki” ×1, „myslovitz → myslowic” ×1, „lady → ladybug” ×1, „flac → flag” ×1
- **parakeet** — najczęstsze pominięcia: „nie” ×6, „no” ×5, „na” ×3, „to” ×2, „coś” ×2; wstawienia: „to” ×2, „nie” ×1, „a” ×1, „chyba” ×1, „by” ×1; zamiany: „nią → diem” ×2, „jakiejś → jakieś” ×1, „liqui → liquid” ×1, „molly → moli” ×1, „bilet → bierać” ×1

## 6. Odporność na warunki akustyczne

Nagrania zakłócone: 30, od 30 mówców.

| System | WER zakłócone | WER czyste (wszyscy) | ΔWER | WER czyste (ci sami mówcy) | ΔWER dopasowane | Użyte do oceny |
| --- | --- | --- | --- | --- | --- | --- |
| whisper | 16.7% | 5.9% | +10.8 pp | 5.7% | +10.9 pp | dopasowane |
| parakeet | 22.9% | 11.6% | +11.3 pp | 11.5% | +11.4 pp | dopasowane |

ΔWER dopasowane porównuje nagrania w hałasie z nagraniami w ciszy **tych samych osób**, co ogranicza wpływ różnic między mówcami i urządzeniami. Treść wypowiedzi w obu grupach jest różna, więc ΔWER obejmuje też różnicę trudności treści.

## 7. Szybkość działania

Pomiar na próbce 60 nagrań (po równo z każdej kategorii), po rozgrzewce modelu; czas od wczytania pliku do otrzymania tekstu, dla usług chmurowych łącznie z przesłaniem danych.

| System | Zmierzone | Opóźnienie mediana | p90 | Średnio | RTF (Σt/Σd) | RTF mediana | Wczytanie modelu | Sprzęt |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| whisper | 60 | 7.38 s | 11.95 s | 8.40 s | 0.611 | 0.659 | 4.9 s | AMD Ryzen 7 7700 8-Core Processor |
| parakeet | 60 | 0.48 s | 0.92 s | 0.56 s | 0.041 | 0.040 | 5.9 s | AMD Ryzen 7 7700 8-Core Processor |

### Pomiar na GPU (drugi scenariusz sprzętowy)

Wyniki wariantu `gpu`: te same nagrania, ta sama próbka pomiaru czasu i te same reguły oceny; zmienia się sprzęt (i typ obliczeń).

| System | Scenariusz | Sprzęt | Obliczenia | Opóźnienie mediana | p90 | RTF | Wczytanie | WER | Nazwy własne | Intencja + encje | Ocena szybkości | Ocena ważona |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| whisper | CPU | AMD Ryzen 7 7700 8-Core Processor | cpu int8 | 7.38 s | 11.95 s | 0.611 | 4.9 s | 7.7% | 76.7% | 72.6% | 0.194 | 78.3 |
| whisper | GPU | NVIDIA GeForce GTX 1650 Ti with Max-Q Design | cuda int8_float16 | 3.19 s | 5.01 s | 0.258 | 8.1 s | 7.8% | 76.0% | 71.5% | 0.371 | 80.0 |
| parakeet | CPU | AMD Ryzen 7 7700 8-Core Processor | CPU | 0.48 s | 0.92 s | 0.041 | 5.9 s | 13.4% | 50.7% | 45.7% | 0.946 | 80.8 |
| parakeet | GPU | NVIDIA GeForce GTX 1650 Ti with Max-Q Design | CUDA | 0.23 s | 0.42 s | 0.019 | 12.5 s | 13.4% | 50.7% | 45.7% | 0.991 | 81.3 |

- whisper: identyczny tekst po normalizacji w 170/186 nagraniach

- parakeet: identyczny tekst po normalizacji w 186/186 nagraniach

## 8. Stabilność i kompletność

| System | Poprawne | Błąd wywołania | Brak wyniku | Pusta transkrypcja | Podejrzenie halucynacji | Odsetek poprawnych |
| --- | --- | --- | --- | --- | --- | --- |
| whisper | 185 | 0 | 0 | 1 | 0 | 99.5% |
| parakeet | 186 | 0 | 0 | 0 | 0 | 100.0% |

Halucynacja: hipoteza dłuższa niż 2 × liczba słów referencji + 3.

## 9. Możliwość integracji (ocena ekspercka 1–5)

| Aspekt | whisper | parakeet |
| --- | --- | --- |
| dostępność API / SDK | 3 | 3 |
| format wyników | 4 | 4 |
| wymagania sprzętowe | 2 | 4 |
| koszty | 4 | 4 |
| przetwarzanie danych / prywatność | 5 | 5 |

Uzasadnienie ocen: `sprawozdanie/sprawozdanie.pdf`, rozdz. 5.

## 10. Porównanie sparowane

ΔWER = WER(A) − WER(B) na tych samych nagraniach; ujemna wartość oznacza, że A jest lepszy. Przedział ufności 95% z bootstrapu po wypowiedziach; p-wartość testu Wilcoxona dla WER poszczególnych wypowiedzi.

### whisper (A) vs parakeet (B)

| Podzbiór | Wypowiedzi | ΔWER | 95% CI | p (bootstrap) | p (Wilcoxon) | A lepszy | B lepszy | Remis |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| wszystkie | 186 | -5.7 pp | [-7.2 pp; -4.3 pp] | <0.001 | <0.001 | 111 | 15 | 60 |
| POL | 74 | -5.9 pp | [-8.7 pp; -3.7 pp] | <0.001 | <0.001 | 39 | 3 | 32 |
| SPO | 37 | -3.4 pp | [-5.6 pp; -1.2 pp] | 0.003 | 0.042 | 17 | 6 | 14 |
| ENT | 37 | -7.6 pp | [-10.0 pp; -5.2 pp] | <0.001 | <0.001 | 29 | 2 | 6 |
| HAL | 38 | -5.8 pp | [-10.0 pp; -1.4 pp] | 0.011 | <0.001 | 26 | 4 | 8 |
| domena | 25 | -4.6 pp | [-6.7 pp; -2.5 pp] | <0.001 | <0.001 | 19 | 1 | 5 |

## 11. Analiza błędów

### whisper

- Zamiany: „i → przecinek” ×3, „jeśli → jeżeli” ×3, „myslovitz → myslowic” ×2, „a → ale” ×2, „pół → 5” ×2, „zarezerwować → zrezerwować” ×2, „jasnoszary → szary” ×2, „pizzę → pizze” ×2, „omiń → omień” ×1, „molly → moly” ×1
- Pominięcia: „nie” ×8, „no” ×6, „i” ×5, „w” ×5, „do” ×4, „z” ×3, „na” ×3, „a” ×2, „którego” ×1, „peronu” ×1
- Wstawienia: „jasno” ×3, „i” ×3, „przez” ×2, „z” ×2, „aqua” ×1, „a” ×1, „w” ×1, „chyba” ×1, „100” ×1, „na” ×1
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
- Pominięcia: „i” ×6, „w” ×6, „nie” ×6, „no” ×5, „na” ×3, „a” ×3, „do” ×3, „to” ×2, „o” ×2, „coś” ×2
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

### Kontrola transkrypcji referencyjnych

Wypowiedzi, w których oba systemy mają WER > 50%, a ich transkrypcje różnią się między sobą o mniej niż 25% — wskazuje to na niezgodność referencji z nagraniem.

Brak takich wypowiedzi.

## 12. Zestawienie pomocnicze do wniosków

**1. Który system dokładniej rozpoznaje wypowiedzi typowe dla interfejsu?**

- Najniższy WER w poleceniach i pytaniach (POL): **whisper** (3.9%)
- Najwyższy odsetek poprawnie rozpoznanych intencji: **whisper** (85.5%)
- Najlepsze rozpoznawanie dat, czasu i liczb: **whisper** (96.3%)
- Najlepsze rozpoznawanie nazw własnych: **whisper** (76.7%)

**2. Gdzie różnice są największe?**

- ENT (nazwy własne, liczby, daty, terminy specjalistyczne): rozrzut WER między systemami 7.6 pp
- POL (polecenia i pytania typowe dla interfejsu): rozrzut WER między systemami 5.9 pp
- HAL (trudne warunki akustyczne (szum w tle)): rozrzut WER między systemami 5.8 pp
- Wzrost WER w hałasie: whisper +10.9 pp, parakeet +11.4 pp

**3. Czy jakość przekłada się na czas przetwarzania?**

- whisper: WER 7.7%, opóźnienie 7.38 s, RTF 0.611
- parakeet: WER 13.4%, opóźnienie 0.48 s, RTF 0.041

**4. Który system jest korzystniejszy do wdrożenia?**

- parakeet: 80.8 pkt (integracja: 0.75)
- whisper: 78.3 pkt (integracja: 0.65)

Interpretacja i rekomendacja: `sprawozdanie/sprawozdanie.pdf`, rozdz. 7.

