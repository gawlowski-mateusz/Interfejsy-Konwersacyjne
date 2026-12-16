# Scenariusze rozmów — projekt dialogu (etap 2)

**Projekt:** głosowy asystent hurtowni części samochodowych Toyota/Lexus  
**Powiązane:** [etap-2-projekt-dialogu.md](etap-2-projekt-dialogu.md) (zasady), [scenariusze-uzycia.md](scenariusze-uzycia.md) (SU-01…SU-12), [makieta/index.html](makieta/index.html) (te same rozmowy w makiecie aplikacji)

> Plik generowany poleceniem `python dialog/sprawdz.py --markdown` z `makieta/scenariusze.js` — zmiany wprowadzaj w scenariuszach, nie tutaj. Dane (ceny, stany, numery, VIN) są ilustracyjne.

Każdy krok pokazuje cały cykl przetwarzania: wypowiedź (z kanałem i pewnością rozpoznania), interpretację Gemini (funkcja, argumenty, emocja), zapytanie do bazy, decyzję menedżera dialogu (akt systemu) oraz odpowiedź — tekst dla syntezy mowy i to, co pojawia się na ekranie.

| Rozmowa | Scenariusze użycia | Kroki | Co pokazuje |
| --- | --- | --- | --- |
| [R1](#r1) | SU-01, SU-02, SU-04, SU-05 | 7 | Klocki do Corolli: doprecyzowanie, porównanie i zamówienie |
| [R2](#r2) | SU-03, SU-12 | 4 | Numer katalogowy w hałasie: powtórzenie i przejście na tekst |
| [R3](#r3) | SU-01, SU-08 | 2 | Lexus IS czy GS: jawne potwierdzenie i korekta jednego parametru |
| [R4](#r4) | SU-06, SU-09 | 3 | Status zamówienia, złość i ironia: konsultant |
| [R5](#r5) | SU-10, SU-07 | 3 | Niepewny klient i identyfikacja po VIN |
| [R6](#r6) | SU-11, SU-12 | 4 | Spoza zakresu, dwie intencje naraz i utrata połączenia |

---

## R1

### Klocki do Corolli: doprecyzowanie, porównanie i zamówienie

*SU-01, SU-02, SU-04, SU-05 · konto warsztatu — ceny mówione netto*

Ścieżka główna: wyszukanie z jednym pytaniem doprecyzowującym, odpowiedź z nadmiarem informacji, przerwanie odpowiedzi, porównanie i zamówienie z jawnym potwierdzeniem.

**1.** *Zdarzenie systemowe*

- Decyzja: POWITANIE — jedno zdanie zachęty z przykładem zadania; podpowiedzi pokazują inne możliwości.
- **Asystent (mowa):** „Cześć! Powiedz, jakiej części szukasz i do jakiego auta.”
- Ekran: podpowiedzi: [Status zamówienia], [Szukaj po numerze], [Co potrafisz?]

**2.** *Nasłuchiwanie — wynik częściowy:* „Szukam klocków hamulcowych do Toyoty Coro…”

- Decyzja: Użytkownik dotknął mikrofonu. Wyniki częściowe rozpoznawania są wyświetlane na bieżąco (WF-01); koniec wypowiedzi wykrywa Speech-to-Text.

**3.** **Użytkownik** (głos, pewność 0,94): „Szukam klocków hamulcowych do Toyoty Corolli z 2017.”

- Rozumienie: `szukaj_czesci(kategoria="klocki hamulcowe", pojazd={"marka": "Toyota", "model": "Corolla", "rocznik": 2017})`; emocja: neutralny / brak (90)
- Baza: Corolla 2017 → generacja E18 (jedyna). Klocki hamulcowe: 9 pozycji; dzielą je oś (przód/tył), a na osi przedniej także silnik.
- Decyzja: DOPYTAJ(oś) — oś dzieli wyniki najmocniej. Jedno pytanie, odpowiedzi jako podpowiedzi (tylko wartości obecne w bazie).
- **Asystent (mowa):** „Na przednią czy na tylną oś?”
- Ekran: podpowiedzi: [Przednia], [Tylna], [Obie osie]
- Kontekst w nagłówku: Toyota Corolla 2017 (E18)

**4.** **Użytkownik** (głos, pewność 0,91): „Na przód. Silnik jeden sześć benzyna.”

- Rozumienie: `uzupelnij_parametry(os="przednia", pojazd={"silnik": "1.6 benzyna"})`; emocja: neutralny / brak (92)
- Baza: Corolla E18 1.6 Valvematic, oś przednia: oryginał + 4 zamienniki; od ręki: TRW, Bosch, Febi.
- Decyzja: Odpowiedź z nadmiarem (oś + silnik) — pytanie o silnik pominięte. Parametry pewne → potwierdzenie niejawne (powtórzone w odpowiedzi) + OFERTA: oryginał i 2 zamienniki na ekranie, w mowie tylko najtańszy dostępny.
- **Asystent (mowa):** „Klocki na przód do Corolli jeden sześć: oryginał i cztery zamienniki. Najtańszy od ręki — te-er-wu, sto dwadzieścia jeden złotych osiemdziesiąt siedem groszy netto. Który bierzesz?”
- Ekran (tekst): „Klocki na przednią oś do Corolli 1.6 benzyna — oryginał i 4 zamienniki. Najtańszy od ręki: TRW, 121,87 zł netto. Który bierzesz?”
- Ekran: karta: TRW GDB4176 — 121,87 zł netto / 149,90 zł brutto, od ręki · 6 kpl., odbiór dziś po 15:00
- Ekran: karta: Bosch 0 986 494 863 — 154,39 zł netto / 189,90 zł brutto, od ręki · 3 kpl., odbiór dziś po 15:00
- Ekran: karta: Toyota 04465-02220 (oryginał) — 186,91 zł netto / 229,90 zł brutto, magazyn centralny, jutro do 12:00
- Ekran: przycisk „Pokaż jeszcze 2”
- Kontekst w nagłówku: Toyota Corolla 2017 · 1.6 benzyna

**5.** **Użytkownik** (głos, pewność 0,93): „Czym się różni TRW od oryginału?”

- Rozumienie: `porownaj(pozycje=[{"typ": "producent", "wartosc": "TRW"}, {"typ": "oryginal"}])`; emocja: neutralny / brak (88)
- Baza: Porównanie z bazy: cena, dostępność, zgodność numeru OE (TRW GDB4176 ↔ 04465-02220).
- Decyzja: Przerwanie odpowiedzi (barge-in, WF-17): dotknięcie mikrofonu zatrzymuje syntezę. POROWNANIE — tylko atrybuty z bazy; bez ocen jakości, których baza nie zawiera. Różnica ceny w mowie zaokrąglona w dół ze słowem „ponad”.
- **Asystent (mowa):** „Oba pasują do twojej Corolli — te-er-wu ma numer zgodny z oryginałem. Jest tańszy o ponad sześćdziesiąt pięć złotych i jest od ręki, oryginał jutro.”
- Ekran (tekst): „Oba pasują do twojej Corolli — TRW ma numer zgodny z oryginałem. Jest tańszy o 65,04 zł netto i jest od ręki; oryginał będzie jutro.”
- Ekran: tabela porównania: Cena netto: 121,87 zł / 186,91 zł; Cena brutto: 149,90 zł / 229,90 zł; Dostępność: od ręki, 6 kpl. / jutro do 12:00; Dopasowanie: numer zgodny z OE / oryginał

**6.** **Użytkownik** (głos, pewność 0,95): „To biorę TRW, jeden komplet, odbiór osobisty.”

- Rozumienie: `zamow(pozycja={"typ": "producent", "wartosc": "TRW"}, ilosc=1, jednostka="komplet", sposob_odbioru="odbior_osobisty")`; emocja: neutralny / brak (90)
- Baza: Rezerwacja wstępna 1 kpl. TRW GDB4176 (magazyn Wrocław) na 10 minut.
- Decyzja: PODSUMUJ_ZAMOWIENIE — zamówienie zawsze potwierdzane jawnie: głosem („tak”, „zamawiam”) albo przyciskiem w arkuszu.
- **Asystent (mowa):** „Komplet klocków te-er-wu do Corolli, sto dwadzieścia jeden złotych osiemdziesiąt siedem groszy netto, odbiór dziś po piętnastej we Wrocławiu. Zamawiam?”
- Ekran (tekst): „Komplet klocków TRW do Corolli, 121,87 zł netto, odbiór osobisty dziś po 15:00 we Wrocławiu. Zamawiam?”
- Ekran: arkusz „Potwierdź zamówienie”: TRW GDB4176 — klocki hamulcowe przód × 1 kpl.; Odbiór osobisty · magazyn Wrocław · dziś po 15:00; razem 121,87 zł netto / 149,90 zł brutto; przyciski „Zamawiam” i „Zmień”

**7.** **Użytkownik** (głos, pewność 0,96): „Tak, zamawiam.”

- Rozumienie: `potwierdz()`; emocja: neutralny / brak (85)
- Baza: Zapis zamówienia 51302 (status: przyjęte).
- Decyzja: ZAMOWIENIE_PRZYJETE — numer zamówienia czytany cyfra po cyfrze; powiadomienie o gotowości do odbioru.
- **Asystent (mowa):** „Zamówienie przyjęte, numer pięć-jeden-trzy-zero-dwa. Dam znać powiadomieniem, gdy będzie gotowe do odbioru.”
- Ekran (tekst): „Zamówienie przyjęte, numer 51302. Dam znać powiadomieniem, gdy będzie gotowe do odbioru.”

---

## R2

### Numer katalogowy w hałasie: powtórzenie i przejście na tekst

*SU-03, SU-12 · konto warsztatu — ceny mówione netto*

Rozpoznanie kodu w hałasie warsztatu zawodzi dwa razy; za drugim razem asystent otwiera klawiaturę, a rozmowa toczy się dalej z zachowanym stanem.

**1.** **Użytkownik** (głos, pewność 0,41, hałas): „Ile kosztuje 87 13… 50…”

- Rozumienie: `sprawdz_numer(numer_katalogowy="871350", numer_niepelny=true)`; emocja: neutralny / brak (70)
- Baza: Nie szukano — numer niezgodny z formatem OE Toyoty (5 + 5 cyfr).
- Decyzja: POPROS_O_POWTORZENIE z instrukcją, jak mówić kod. Licznik niezrozumień dla kodu = 1.
- **Asystent (mowa):** „Nie słyszę całego numeru. Powtórz go powoli, grupami cyfr.”

**2.** **Użytkownik** (głos, pewność 0,58, hałas): „87139 5010”

- Rozumienie: `sprawdz_numer(numer_katalogowy="87139-5010", numer_niepelny=true)`; emocja: neutralny / brak (70)
- Baza: Brak dokładnego dopasowania; trzy numery w odległości 1 znaku — system nie zgaduje.
- Decyzja: Druga nieudana próba dla kodu → PROPONUJ_TEKST: klawiatura otwiera się automatycznie, stan rozmowy bez zmian (SU-12).
- **Asystent (mowa):** „Numer wciąż jest niepełny. Wpisz go, proszę — klawiatura jest już otwarta.”

**3.** **Użytkownik** (tekst): „87139-50100”

- Rozumienie: `sprawdz_numer(numer_katalogowy="87139-50100")` — bez Gemini (reguła); emocja: —
- Baza: 87139-50100: filtr kabinowy, oryginał Toyota; magazyn Wrocław 14 szt.; odbiór dziś.
- Decyzja: Sam numer wpisany tekstem rozpoznaje reguła (wyrażenie regularne) — bez wywołania Gemini. OFERTA dla jednej pozycji: numer czytany grupami cyfr, cena netto (konto warsztatu).
- **Asystent (mowa):** „Numer osiem-siedem-jeden-trzy-dziewięć, pięć-zero-jeden-zero-zero: filtr kabinowy, osiemdziesiąt dziewięć złotych dziewięćdziesiąt groszy netto. Na stanie czternaście sztuk, odbiór jeszcze dziś. Dodać do koszyka?”
- Ekran (tekst): „87139-50100 — filtr kabinowy, oryginał Toyota: 89,90 zł netto (110,58 zł brutto). Na stanie 14 szt., odbiór jeszcze dziś. Dodać do koszyka?”
- Ekran: karta: Toyota 87139-50100 (oryginał) — 89,90 zł netto / 110,58 zł brutto, od ręki · 14 szt., odbiór dziś

**4.** **Użytkownik** (głos, pewność 0,9): „Dwie sztuki do koszyka.”

- Rozumienie: `dodaj_do_koszyka(pozycja={"typ": "ostatnio_omawiana"}, ilosc=2, jednostka="sztuka")`; emocja: neutralny / brak (90)
- Baza: Koszyk: 2 × 87139-50100 = 179,80 zł netto.
- Decyzja: INFORMUJ(koszyk) — dodanie do koszyka jest odwracalne, więc bez pytania o potwierdzenie.
- **Asystent (mowa):** „Dodane: dwa filtry kabinowe. W koszyku sto siedemdziesiąt dziewięć złotych osiemdziesiąt groszy netto. Coś jeszcze?”
- Ekran (tekst): „Dodane: 2 filtry kabinowe. W koszyku 179,80 zł netto. Coś jeszcze?”

---

## R3

### Lexus IS czy GS: jawne potwierdzenie i korekta jednego parametru

*SU-01, SU-08 · konto warsztatu — ceny mówione netto*

Wypowiedź z nagrania 264463-5 (ćwiczenie 1). Rozpoznawanie myli modele IS i GS, więc asystent potwierdza model jawnie; użytkownik poprawia tylko model.

**1.** **Użytkownik** (głos, pewność 0,79): „Poproszę listę zamienników filtra kabinowego do Lexusa GS z 2003 roku.”

- Rozumienie: `szukaj_czesci(kategoria="filtr kabinowy", pojazd={"marka": "Lexus", "model": "GS", "rocznik": 2003}, rodzaj="zamienniki")`; emocja: neutralny / brak (92)
- Baza: W bazie są oba modele: GS 2003 (S160) i IS 2003 (XE10).
- Decyzja: Model z listy par mylonych przez rozpoznawanie mowy (IS / GS / ES — ćwiczenie 1), podany głosem → POTWIERDZ_JAWNIE przed wyszukaniem.
- **Asystent (mowa):** „Filtr kabinowy do Lexusa gie-es z dwa tysiące trzeciego roku — zgadza się?”
- Ekran (tekst): „Filtr kabinowy do Lexusa GS z 2003 roku — zgadza się?”
- Ekran: podpowiedzi: [Tak], [Nie, inny model]
- Kontekst w nagłówku: Lexus GS 2003 (do potwierdzenia)

**2.** **Użytkownik** (głos, pewność 0,88): „Nie, IS.”

- Rozumienie: `odrzuc(poprawki={"pojazd": {"model": "IS"}})`; emocja: neutralny / brak (85)
- Baza: Lexus IS 2003 → XE10; filtr kabinowy: oryginał + 3 zamienniki.
- Decyzja: Zmiana tylko modelu — kategoria, rocznik i rodzaj zostają. Wartość z poprawki jest pewna → wyszukanie z potwierdzeniem niejawnym.
- **Asystent (mowa):** „Lexus i-es z dwa tysiące trzeciego, filtr kabinowy: trzy zamienniki i oryginał. Najtańszy od ręki — Mann Filter, trzydzieści złotych netto. Który bierzesz?”
- Ekran (tekst): „Lexus IS z 2003, filtr kabinowy: 3 zamienniki i oryginał. Najtańszy od ręki: MANN-FILTER, 30,00 zł netto. Który bierzesz?”
- Ekran: karta: MANN-FILTER CU 2034 — 30,00 zł netto / 36,90 zł brutto, od ręki · 9 szt., odbiór dziś
- Ekran: karta: Denso DCF105P — 40,57 zł netto / 49,90 zł brutto, od ręki · 4 szt., odbiór dziś
- Ekran: karta: Bosch 1 987 432 039 — 81,22 zł netto / 99,90 zł brutto, magazyn centralny, jutro do 12:00
- Ekran: przycisk „Pokaż jeszcze 1”
- Kontekst w nagłówku: Lexus IS 2003 (XE10)

---

## R4

### Status zamówienia, złość i ironia: konsultant

*SU-06, SU-09 · konto warsztatu — ceny mówione netto*

Wypowiedzi z naszego zbioru do ćwiczenia 3 (264463: złość i ironia). Asystent odpowiada krótko i konkretnie, a po drugiej negatywnej wypowiedzi o tym samym problemie proponuje konsultanta.

**1.** **Użytkownik** (głos, pewność 0,92): „Ile jeszcze mam czekać?! Amortyzatory KYB miały być wczoraj, a status od tygodnia stoi na „w realizacji”.”

- Rozumienie: `status_zamowienia(opis_zawartosci="amortyzatory KYB")`; emocja: negatywny / złość (95)
- Baza: Zamówienia konta z „KYB” → 48216: 2 × amortyzator przód KYB Excel-G; status: w drodze z magazynu centralnego; nowy termin: jutro do 12:00.
- Decyzja: STATUS z modyfikatorem złości: konkret na początku, najwyżej jedno krótkie przeproszenie (opóźnienie po stronie hurtowni), bez nazywania emocji. Licznik frustracji = 1.
- **Asystent (mowa):** „Zamówienie cztery-osiem-dwa-jeden-sześć z amortyzatorami ka-y-be jest w drodze z magazynu centralnego, gotowe jutro do dwunastej. Przepraszam za opóźnienie.”
- Ekran (tekst): „Zamówienie 48216 z amortyzatorami KYB jest w drodze z magazynu centralnego — gotowe jutro do 12:00. Przepraszam za opóźnienie.”

**2.** **Użytkownik** (głos, pewność 0,9): „Brawo. Trzeci raz słyszę, że jutro.”

- Rozumienie: `komentarz(dotyczy="zamowienie")`; emocja: negatywny / ironia (90)
- Decyzja: Ironia = skarga, nie pochwała. Druga negatywna wypowiedź o tym samym problemie (licznik frustracji = 2) → PROPONUJ_KONSULTANTA (pytanie, nie automatyczne przekazanie).
- **Asystent (mowa):** „Rozumiem. Mogę przekazać sprawę konsultantowi — sprawdzi dostawę i oddzwoni. Przekazać?”
- Ekran: podpowiedzi: [Tak, przekaż], [Nie trzeba]

**3.** **Użytkownik** (głos, pewność 0,87): „Dawaj.”

- Rozumienie: `potwierdz()`; emocja: negatywny / złość (60)
- Baza: Zgłoszenie K-0193 w kolejce konsultantów (godziny pracy: oddzwonienie do 15 min).
- Decyzja: PRZEKAZANIE — zgłoszenie z podsumowaniem: konto, zamówienie, problem, transkrypcja oraz (tylko dla konsultanta) przebieg emocji: złość → ironia. Rozmowa z asystentem pozostaje otwarta.
- **Asystent (mowa):** „Przekazane. Konsultant oddzwoni w ciągu piętnastu minut.”
- Ekran (tekst): „Przekazane. Konsultant oddzwoni w ciągu 15 minut.”
- Ekran: karta zgłoszenia K-0193: Zamówienie: 48216 — amortyzator przód KYB Excel-G, 2 szt.; Problem: opóźnienie; według klienta termin przesuwany trzeci raz; Załączone: streszczenie i zapis tej rozmowy; Kontakt: oddzwonienie na numer z konta, do 15 min

---

## R5

### Niepewny klient i identyfikacja po VIN

*SU-10, SU-07 · konto klienta indywidualnego — ceny mówione brutto*

Klient indywidualny boi się kupić złą część. Asystent uspokaja konkretem: dobiera część po VIN-ie, uzasadnia dopasowanie i mówi o zwrocie. Ceny mówione brutto.

**1.** **Użytkownik** (głos, pewność 0,93): „Mam Avensisa z 2016 i potrzebuję pompy wody, ale boję się, że kupię złą.”

- Rozumienie: `szukaj_czesci(kategoria="pompa wody", pojazd={"marka": "Toyota", "model": "Avensis", "rocznik": 2016})`; emocja: negatywny / strach (85)
- Baza: Avensis 2016 → T27; pompa wody zależy od silnika (4 warianty w bazie).
- Decyzja: DOPYTAJ(silnik) z modyfikatorem niepokoju: zapewnienie, że dobór będzie jednoznaczny, i prostsza alternatywa — VIN.
- **Asystent (mowa):** „Dobierzemy ją dokładnie. Avensis z dwa tysiące szesnastego miał kilka silników — wiesz, jaki masz? Jeśli nie, wystarczy VIN z dowodu rejestracyjnego.”
- Ekran (tekst): „Dobierzemy ją dokładnie. Avensis z 2016 miał kilka silników — wiesz, jaki masz? Jeśli nie, wystarczy VIN z dowodu rejestracyjnego.”
- Ekran: podpowiedzi: [1.6 D-4D], [2.0 D-4D], [1.8 benzyna], [2.0 benzyna], [Skanuj VIN]
- Kontekst w nagłówku: Toyota Avensis 2016 (T27)

**2.** **Użytkownik** (skan VIN): „VIN ze skanu: SB1BD3JE30E512345”

- Rozumienie: `identyfikuj_vin(vin="SB1BD3JE30E512345")` — bez Gemini (dane z aplikacji); emocja: —
- Baza: VIN poprawny formalnie (17 znaków, bez I/O/Q); w bazie: Toyota Avensis T27, 1.8 Valvematic benzyna, 2016. Pompa wody: AISIN (numer zgodny z OE) i oryginał.
- Decyzja: Skan VIN-u przychodzi z aplikacji jako dane strukturalne — bez Gemini. Pojazd jednoznaczny → OFERTA z modyfikatorem niepokoju: uzasadnienie dopasowania i informacja o zwrocie; cena brutto (konto klienta).
- **Asystent (mowa):** „To Avensis jeden osiem benzyna. Pasuje pompa ajsin, zgodna z oryginałem: dwieście osiemdziesiąt dziewięć złotych dziewięćdziesiąt groszy, od ręki. Zwrot możliwy do czternastu dni.”
- Ekran (tekst): „To Avensis 1.8 benzyna (2016). Pasuje pompa AISIN — numer zgodny z oryginałem Toyoty: 289,90 zł, od ręki. Zwrot możliwy do 14 dni.”
- Ekran: karta: AISIN WPT-190 — 235,69 zł netto / 289,90 zł brutto, od ręki · 3 szt., odbiór dziś
- Ekran: karta: Toyota 16100-09F20 (oryginał) — 373,90 zł netto / 459,90 zł brutto, magazyn centralny, 2–3 dni robocze
- Kontekst w nagłówku: Toyota Avensis 2016 · 1.8 benzyna (z VIN)

**3.** **Użytkownik** (głos, pewność 0,92): „Uff, dzięki. Dodaj do koszyka.”

- Rozumienie: `dodaj_do_koszyka(pozycja={"typ": "ostatnio_omawiana"}, ilosc=1, jednostka="sztuka")`; emocja: pozytywny / radość (80)
- Baza: Koszyk: 1 × AISIN WPT-190 = 289,90 zł brutto.
- Decyzja: INFORMUJ(koszyk) i propozycja kolejnego kroku w kontekście tego samego pojazdu.
- **Asystent (mowa):** „Dodane do koszyka. Coś jeszcze do Avensisa?”

---

## R6

### Spoza zakresu, dwie intencje naraz i utrata połączenia

*SU-11, SU-12 · konto warsztatu — ceny mówione netto*

Inna marka i zmiana adresu (wypowiedź 272652 z ćwiczenia 3) są poza zakresem. Potem użytkownik pisze bez zasięgu: wiadomość czeka w kolejce, a po wznowieniu system obsługuje dwie intencje po kolei.

**1.** **Użytkownik** (głos, pewność 0,9): „A macie klocki do Kii Sportage?”

- Rozumienie: `poza_zakresem(temat="inna_marka", marka="Kia")`; emocja: neutralny / brak (90)
- Decyzja: ODMOWA_ZAKRES — co asystent robi zamiast tego; bez przepraszania za ograniczenie.
- **Asystent (mowa):** „Obsługuję tylko części do Toyoty i Lexusa. Szukasz czegoś do takiego auta?”

**2.** **Użytkownik** (głos, pewność 0,94): „Czy mogę zmienić adres dostawy po złożeniu zamówienia?”

- Rozumienie: `poza_zakresem(temat="zmiana_zamowienia")`; emocja: neutralny / brak (90)
- Decyzja: ODMOWA_ZAKRES z przekierowaniem: zmiany złożonych zamówień wprowadza konsultant → propozycja przekazania.
- **Asystent (mowa):** „Zmianę adresu wprowadza konsultant. Przekazać mu sprawę?”
- Ekran: podpowiedzi: [Tak, przekaż], [Nie teraz]

**3.** **Użytkownik** (tekst, w kolejce — brak połączenia): „Nie, później. Sprawdź świece do Yarisa z 2019.”

- Decyzja: Brak zasięgu: wiadomość tekstowa trafia do kolejki w telefonie (ikona zegara), mikrofon jest wyłączony — rozpoznawanie mowy działa tylko przez serwer. Stan rozmowy zostaje na serwerze (WN-11).
- Ekran: baner „Brak połączenia. Wiadomość zostanie wysłana po odzyskaniu sieci.”

**4.** *Zdarzenie systemowe*

- Rozumienie: `odrzuc()`; emocja: neutralny / brak (85)
- Rozumienie: `szukaj_czesci(kategoria="świece zapłonowe", pojazd={"marka": "Toyota", "model": "Yaris", "rocznik": 2019})`; emocja: neutralny / brak (85)
- Baza: Yaris 2019 → XP13; świece zależą od silnika: 1.0, 1.5, 1.5 hybryda.
- Decyzja: Po wznowieniu wiadomość z kolejki trafia na serwer. Dwie funkcje w jednej odpowiedzi Gemini są wykonywane po kolei: „nie, później” zamyka propozycję konsultanta, drugie polecenie otwiera nowe zadanie → DOPYTAJ(silnik).
- Ekran: baner „Połączenie przywrócone.”
- **Asystent (mowa):** „Świece do Yarisa z dwa tysiące dziewiętnastego — jaki silnik: jeden zero, jeden pięć czy jeden pięć hybryda?”
- Ekran (tekst): „Świece do Yarisa z 2019 — jaki silnik: 1.0, 1.5 czy 1.5 hybryda?”
- Ekran: podpowiedzi: [1.0], [1.5], [1.5 hybryda]
- Kontekst w nagłówku: Toyota Yaris 2019 (XP13)
