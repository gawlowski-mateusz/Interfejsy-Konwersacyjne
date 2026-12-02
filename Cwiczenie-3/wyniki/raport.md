# Ocena narzędzi do rozpoznawania sentymentu i emocji (język polski)

Wygenerowano automatycznie: 2026-12-02 14:30. Opis metodyki: `sprawozdanie/Gawlowski_Wojtun_Interfejsy_Konwersacyjne_Cwiczenie_3_Sprawozdanie.pdf`.

## 1. Zbiór

175 wypowiedzi od 35 autorów, 3311 słów (mediana 17, od 5 do 75). Wyłączone: 272688-positive-surprise (wyłączony w config.toml).

- uwaga: literówka w nazwie 273185-postive-joy.txt: „postive” → „positive”

| Sentyment \ emocja | joy | sadness | anger | fear | irony | none | razem |
| --- | --- | --- | --- | --- | --- | --- | --- |
| positive | 34 | 3 | 0 | 0 | 0 | 6 | 43 |
| negative | 0 | 13 | 28 | 23 | 26 | 1 | 91 |
| neutral | 2 | 0 | 1 | 5 | 2 | 31 | 41 |

| Cecha | Wypowiedzi |
| --- | --- |
| z negacją | 70 |
| z emotikonami | 58 |
| ironia / sarkazm (ocena referencyjna) | 28 |
| mieszane lub niejednoznaczne | 42 |
| potoczne, nieformalne | 28 |
| krótkie (≤ 10 słów) | 39 |
| rozbudowane (≥ 30 słów) | 24 |
| teksty naszej grupy | 10 |

## 2. Wyniki ogólne

| Miara | Bielik 11B v2.3 | Gemini (gemini-3.5-flash-lite) |
| --- | --- | --- |
| sentyment: accuracy | 89.7% [85.1%; 93.7%] | 91.4% [86.9%; 95.4%] |
| sentyment: precision (makro) | 88.0% | 90.5% |
| sentyment: recall (makro) | 89.4% | 90.5% |
| sentyment: F1 (makro) | 88.7% [83.4%; 93.3%] | 90.5% [85.4%; 94.7%] |
| sentyment: F1 (ważone) | 89.7% | 91.4% |
| sentyment: kappa Cohena | 0.83 | 0.86 |
| emocja: accuracy | 81.1% [75.4%; 86.9%] | 89.7% [85.1%; 94.3%] |
| emocja: precision (makro) | 84.1% | 91.2% |
| emocja: recall (makro) | 81.0% | 90.3% |
| emocja: F1 (makro) | 79.8% [73.2%; 85.5%] | 90.1% [85.3%; 94.2%] |
| emocja: F1 (ważone) | 80.4% | 89.6% |
| emocja: kappa Cohena | 0.77 | 0.88 |
| sentyment i emocja jednocześnie | 74.9% | 83.4% |
| niepoprawne odpowiedzi | 0 | 0 |

## 3. Sentyment — wyniki dla klas

| Klasa | liczność | Bielik 11B v2.3: P / R / F1 | Gemini (gemini-3.5-flash-lite): P / R / F1 |
| --- | --- | --- | --- |
| positive | 43 | 0.91 / 0.98 / 0.94 | 0.93 / 0.98 / 0.95 |
| negative | 91 | 0.94 / 0.90 / 0.92 | 0.93 / 0.93 / 0.93 |
| neutral | 41 | 0.79 / 0.80 / 0.80 | 0.85 / 0.80 / 0.83 |

Macierz pomyłek — Bielik 11B v2.3 (wiersze: ocena referencyjna, kolumny: wynik narzędzia):

| ref \ wynik | positive | negative | neutral | brak |
| --- | --- | --- | --- | --- |
| positive | 42 | 1 | 0 | 0 |
| negative | 0 | 82 | 9 | 0 |
| neutral | 4 | 4 | 33 | 0 |

Macierz pomyłek — Gemini (gemini-3.5-flash-lite) (wiersze: ocena referencyjna, kolumny: wynik narzędzia):

| ref \ wynik | positive | negative | neutral | brak |
| --- | --- | --- | --- | --- |
| positive | 42 | 1 | 0 | 0 |
| negative | 0 | 85 | 6 | 0 |
| neutral | 3 | 5 | 33 | 0 |

## 3. Emocja — wyniki dla klas

| Klasa | liczność | Bielik 11B v2.3: P / R / F1 | Gemini (gemini-3.5-flash-lite): P / R / F1 |
| --- | --- | --- | --- |
| joy | 36 | 0.76 / 0.97 / 0.85 | 0.80 / 0.97 / 0.88 |
| sadness | 16 | 0.74 / 0.88 / 0.80 | 0.93 / 0.88 / 0.90 |
| anger | 29 | 0.66 / 1.00 / 0.79 | 0.93 / 0.97 / 0.95 |
| fear | 28 | 1.00 / 0.82 / 0.90 | 1.00 / 0.93 / 0.96 |
| irony | 28 | 0.92 / 0.43 / 0.59 | 0.84 / 0.96 / 0.90 |
| none | 38 | 0.97 / 0.76 / 0.85 | 0.96 / 0.71 / 0.82 |

Macierz pomyłek — Bielik 11B v2.3 (wiersze: ocena referencyjna, kolumny: wynik narzędzia):

| ref \ wynik | joy | sadness | anger | fear | irony | none | brak |
| --- | --- | --- | --- | --- | --- | --- | --- |
| joy | 35 | 0 | 1 | 0 | 0 | 0 | 0 |
| sadness | 2 | 14 | 0 | 0 | 0 | 0 | 0 |
| anger | 0 | 0 | 29 | 0 | 0 | 0 | 0 |
| fear | 0 | 3 | 0 | 23 | 1 | 1 | 0 |
| irony | 2 | 0 | 14 | 0 | 12 | 0 | 0 |
| none | 7 | 2 | 0 | 0 | 0 | 29 | 0 |

Macierz pomyłek — Gemini (gemini-3.5-flash-lite) (wiersze: ocena referencyjna, kolumny: wynik narzędzia):

| ref \ wynik | joy | sadness | anger | fear | irony | none | brak |
| --- | --- | --- | --- | --- | --- | --- | --- |
| joy | 35 | 0 | 1 | 0 | 0 | 0 | 0 |
| sadness | 1 | 14 | 1 | 0 | 0 | 0 | 0 |
| anger | 0 | 0 | 28 | 0 | 1 | 0 | 0 |
| fear | 0 | 1 | 0 | 26 | 0 | 1 | 0 |
| irony | 1 | 0 | 0 | 0 | 27 | 0 | 0 |
| none | 7 | 0 | 0 | 0 | 4 | 27 | 0 |

## 4. Odporność: wyniki według cech wypowiedzi (accuracy)

| Cecha | n | Bielik 11B v2.3: sentyment / emocja | Gemini (gemini-3.5-flash-lite): sentyment / emocja |
| --- | --- | --- | --- |
| z negacją: tak | 70 | 89% / 84% | 90% / 90% |
| z negacją: nie | 105 | 90% / 79% | 92% / 90% |
| z emotikonami: tak | 58 | 95% / 78% | 91% / 93% |
| z emotikonami: nie | 117 | 87% / 83% | 91% / 88% |
| ironia / sarkazm (ocena referencyjna): tak | 28 | 89% / 43% | 93% / 96% |
| ironia / sarkazm (ocena referencyjna): nie | 147 | 90% / 88% | 91% / 88% |
| mieszane lub niejednoznaczne: tak | 42 | 67% / 74% | 69% / 86% |
| mieszane lub niejednoznaczne: nie | 133 | 97% / 83% | 98% / 91% |
| potoczne, nieformalne: tak | 28 | 93% / 93% | 89% / 86% |
| potoczne, nieformalne: nie | 147 | 89% / 79% | 92% / 90% |
| krótkie (≤ 10 słów): tak | 39 | 85% / 79% | 90% / 82% |
| krótkie (≤ 10 słów): nie | 136 | 91% / 82% | 92% / 92% |
| rozbudowane (≥ 30 słów): tak | 24 | 79% / 79% | 79% / 92% |
| rozbudowane (≥ 30 słów): nie | 151 | 91% / 81% | 93% / 89% |
| teksty naszej grupy: tak | 10 | 90% / 90% | 90% / 100% |
| teksty naszej grupy: nie | 165 | 90% / 81% | 92% / 89% |

Ironia (n=28) rozpoznana przez Bielik 11B v2.3 jako: anger ×14, irony ×12, joy ×2
Ironia (n=28) rozpoznana przez Gemini (gemini-3.5-flash-lite) jako: irony ×27, joy ×1

## 5. Porównanie narzędzi

| Para | Zadanie | zgodność | kappa | tylko A / tylko B dobrze | p (McNemar) | którekolwiek dobrze |
| --- | --- | --- | --- | --- | --- | --- |
| Bielik 11B v2.3 vs Gemini (gemini-3.5-flash-lite) | sentyment | 93.1% | 0.89 | 4/7 | 0.549 | 93.7% |
| Bielik 11B v2.3 vs Gemini (gemini-3.5-flash-lite) | emocja | 84.0% | 0.81 | 5/20 | 0.004 | 92.6% |

## 6. Czas klasyfikacji (jedna wypowiedź)

| Miara | Bielik 11B v2.3 | Gemini (gemini-3.5-flash-lite) |
| --- | --- | --- |
| mediana | 18.77 s | 0.69 s |
| 90. percentyl | 25.75 s | 0.99 s |
| maksimum | 41.27 s | 2.15 s |
| wypowiedzi na minutę | 3.1 | 79.7 |
| tokeny odpowiedzi (mediana) | 77 | 63 |
| wczytanie modelu / klienta | 1.6 s | 0.6 s |
| uruchomienie | lokalnie, AMD Ryzen 7 7700 8-Core Processor | API Google (przez internet) |

## 7. Sygnały dla dialogu

| Sygnał | Bielik 11B v2.3 | Gemini (gemini-3.5-flash-lite) |
| --- | --- | --- |
| złość | P 0.66, R 1.00, fałszywe alarmy 15 | P 0.93, R 0.97, fałszywe alarmy 2 |
| frustracja (złość lub ironia) | P 0.96, R 0.96, fałszywe alarmy 2 | P 0.90, R 0.98, fałszywe alarmy 6 |
| niepokój | P 1.00, R 0.82, fałszywe alarmy 0 | P 1.00, R 0.93, fałszywe alarmy 0 |
| smutek | P 0.74, R 0.88, fałszywe alarmy 5 | P 0.93, R 0.88, fałszywe alarmy 1 |
| negatywna uznana za pozytywną | 0 | 0 |
| odwrócony wydźwięk (poz. ↔ neg.) | 1 | 1 |

## 8. Pewność deklarowana przez model

| Pewność | Bielik 11B v2.3: n / trafność obu etykiet | Gemini (gemini-3.5-flash-lite): n / trafność obu etykiet |
| --- | --- | --- |
| < 70 | 2 / 50% | 0 / — |
| 70–89 | 41 / 51% | 19 / 26% |
| ≥ 90 | 132 / 83% | 156 / 90% |

## 9. Wypowiedzi błędnie sklasyfikowane przez wszystkie narzędzia

**sentyment** (11):

- `272652-negative-fear` — ref. negative; Bielik 11B v2.3: neutral, Gemini (gemini-3.5-flash-lite): neutral — „Fajnie, że udało mi się złożyć zamówienie, ale trochę się boję, że podałem zły adres i paczka do mnie nie dotrze.”
- `273213-negative-sadness` — ref. negative; Bielik 11B v2.3: neutral, Gemini (gemini-3.5-flash-lite): neutral — „Dziś ostatni dzień w starej pracy. Niby się cieszę, że idę dalej, ale jak oddawałem klucze i zobaczyłem puste biurko, to coś mnie ścisnęło w gardle. Będzie mi b”
- `272648-negative-fear` — ref. negative; Bielik 11B v2.3: neutral, Gemini (gemini-3.5-flash-lite): neutral — „Niby ta propozycja z leasingiem wygląda nieźle i cieszę się, że w końcu coś mieści się w ratach, ale sam nie wiem… Pierwszy raz kupuję auto sam i boję się, że n”
- `272636-neutral-fear` — ref. neutral; Bielik 11B v2.3: negative, Gemini (gemini-3.5-flash-lite): negative — „Przepraszam bardzo! Szybko, tam na zewnątrz chyba ktoś zasłabł!”
- `272636-neutral-irony` — ref. neutral; Bielik 11B v2.3: positive, Gemini (gemini-3.5-flash-lite): negative — „Ta, jak wiadomo w burgerowni zawsze sprzedaje się kebaby ;p”
- `272636-neutral-joy` — ref. neutral; Bielik 11B v2.3: positive, Gemini (gemini-3.5-flash-lite): positive — „Dzień dobry! Piękny mamy dzisiaj dzionek! A z okazji tak dobrej pogody, pomyślałam sobię, żeby spróbować nową miejscówkę! Jakie tam macie dobre buły do poleceni”
- `273185-neutral-fear` — ref. neutral; Bielik 11B v2.3: negative, Gemini (gemini-3.5-flash-lite): negative — „Nie udało mi się zarezerwować pokoju w Państwa hotelu na naszą rocznicę :( Mamy już kupione bilety lotnicze, a Państwa hotel jest jedynym w okolicy, który by na”
- `272743-neutral-irony` — ref. neutral; Bielik 11B v2.3: positive, Gemini (gemini-3.5-flash-lite): positive — „oh, jaki piękny dziś dzień”
- `294696-negative-fear` — ref. negative; Bielik 11B v2.3: neutral, Gemini (gemini-3.5-flash-lite): neutral — „Bardzo zależy mi na tej ofercie i strasznie się jaram technologiami w Waszym stacku, ale nie ukrywam, że mam lekki stres przed live codingiem, bo dawno nie rozw”
- `266539-negative-none` — ref. negative; Bielik 11B v2.3: neutral, Gemini (gemini-3.5-flash-lite): neutral — „Pociąg był wygodny i czysty, ale klimatyzacja nie działała przez całą drogę, więc było strasznie duszno.”
- `272726-negative-fear` — ref. negative; Bielik 11B v2.3: neutral, Gemini (gemini-3.5-flash-lite): neutral — „Ucieszyłem się, że w końcu znalazłem kombi z automatem w moim budżecie, ale trochę się boję, że wpakuję się w kosztowną naprawę. Sprzedawca nie ma faktur z osta”

**emocja** (13):

- `272722-positive-none` — ref. none; Bielik 11B v2.3: joy, Gemini (gemini-3.5-flash-lite): joy — „Podoba mi się sposób, w jaki przedstawiasz prognozę pogody. Nie mam żadnych zastrzeżeń.”
- `272646-neutral-fear` — ref. fear; Bielik 11B v2.3: irony, Gemini (gemini-3.5-flash-lite): none — „Fajnie, że poleciłeś mi ten zbiór esejów, bo klimat jest naprawdę super, ale nie jestem pewien, czy nie jest za trudny na wieczorny relaks, a cena też nie należ”
- `272649-positive-none` — ref. none; Bielik 11B v2.3: joy, Gemini (gemini-3.5-flash-lite): joy — „Nie jest źle, książka ma w porządku opinie i jest nawet tania.”
- `272663-positive-none` — ref. none; Bielik 11B v2.3: joy, Gemini (gemini-3.5-flash-lite): joy — „Obiad był bardzo dobry, dziękujemy za miłą obsługę, z chęcią przyjdziemy ponownie.”
- `272636-positive-sadness` — ref. sadness; Bielik 11B v2.3: joy, Gemini (gemini-3.5-flash-lite): joy — „Spotkało mnie dzisiaj parę przykrych wydarzeń, ale wasza restauracja zawsze poprawia mi humor w trudnych momentach :)”
- `276263-neutral-joy` — ref. joy; Bielik 11B v2.3: anger, Gemini (gemini-3.5-flash-lite): anger — „Sama wyszukiwarka śmiga teraz błyskawicznie i za to wielki plus, ale ten nowy układ menu jest tak nieintuicyjny, że momentami można dostać szału.”
- `272974-neutral-none` — ref. none; Bielik 11B v2.3: sadness, Gemini (gemini-3.5-flash-lite): irony — „To dość odważny kolor jak na rodzinne auto…”
- `273185-neutral-fear` — ref. fear; Bielik 11B v2.3: sadness, Gemini (gemini-3.5-flash-lite): sadness — „Nie udało mi się zarezerwować pokoju w Państwa hotelu na naszą rocznicę :( Mamy już kupione bilety lotnicze, a Państwa hotel jest jedynym w okolicy, który by na”
- `272743-neutral-irony` — ref. irony; Bielik 11B v2.3: joy, Gemini (gemini-3.5-flash-lite): joy — „oh, jaki piękny dziś dzień”
- `272688-neutral-none` — ref. none; Bielik 11B v2.3: joy, Gemini (gemini-3.5-flash-lite): joy — „Hmm, ciekawy ten nowy konfigurator zestawów… zobaczymy, jak się sprawdzi w praktyce.”
- `272688-positive-none` — ref. none; Bielik 11B v2.3: joy, Gemini (gemini-3.5-flash-lite): joy — „Nie mogę powiedzieć, żebym był niezadowolony – montaż zestawu zrobiony porządnie, a kable ładnie poprowadzone.”
- `266539-positive-none` — ref. none; Bielik 11B v2.3: sadness, Gemini (gemini-3.5-flash-lite): joy — „Nie powiem, żeby obsługa w pociągu była niemiła.”
- `294861-positive-none` — ref. none; Bielik 11B v2.3: joy, Gemini (gemini-3.5-flash-lite): joy — „Spoko, dzięki za info, lecę na zajęcia 👍”

