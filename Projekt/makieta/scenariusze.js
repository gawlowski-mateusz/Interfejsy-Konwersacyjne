// Scenariusze rozmów — jedno źródło dla makiety (index.html), walidatora (../dialog/sprawdz.py)
// i dokumentu ../scenariusze-rozmow.md. Po znaku „=” musi stać czysty JSON.
// Dane (ceny, stany, numery, VIN) są ilustracyjne. Ceny: brutto = netto × 1,23.
window.SCENARIUSZE = [
  {
    "id": "R1",
    "tytul": "Klocki do Corolli: doprecyzowanie, porównanie i zamówienie",
    "su": ["SU-01", "SU-02", "SU-04", "SU-05"],
    "konto": "warsztat",
    "opis": "Ścieżka główna: wyszukanie z jednym pytaniem doprecyzowującym, odpowiedź z nadmiarem informacji, przerwanie odpowiedzi, porównanie i zamówienie z jawnym potwierdzeniem.",
    "kroki": [
      {
        "a": {
          "tekst": "Cześć! Powiedz, jakiej części szukasz i do jakiego auta.",
          "mowa": "Cześć! Powiedz, jakiej części szukasz i do jakiego auta.",
          "chipy": ["Status zamówienia", "Szukaj po numerze", "Co potrafisz?"]
        },
        "dm": "POWITANIE — jedno zdanie zachęty z przykładem zadania; podpowiedzi pokazują inne możliwości.",
        "ui": {"stan": "bezczynny"}
      },
      {
        "ui": {"stan": "slucha", "czesciowy": "Szukam klocków hamulcowych do Toyoty Coro…"},
        "dm": "Użytkownik dotknął mikrofonu. Wyniki częściowe rozpoznawania są wyświetlane na bieżąco (WF-01); koniec wypowiedzi wykrywa Speech-to-Text."
      },
      {
        "u": {"tekst": "Szukam klocków hamulcowych do Toyoty Corolli z 2017.", "kanal": "glos", "asr_pewnosc": 0.94},
        "nlu": [{"funkcja": "szukaj_czesci", "argumenty": {"kategoria": "klocki hamulcowe", "pojazd": {"marka": "Toyota", "model": "Corolla", "rocznik": 2017}, "emocja": {"sentyment": "neutralny", "emocja": "brak", "pewnosc": 90}}}],
        "baza": "Corolla 2017 → generacja E18 (jedyna). Klocki hamulcowe: 9 pozycji; dzielą je oś (przód/tył), a na osi przedniej także silnik.",
        "dm": "DOPYTAJ(oś) — oś dzieli wyniki najmocniej. Jedno pytanie, odpowiedzi jako podpowiedzi (tylko wartości obecne w bazie).",
        "a": {
          "tekst": "Na przednią czy na tylną oś?",
          "mowa": "Na przednią czy na tylną oś?",
          "chipy": ["Przednia", "Tylna", "Obie osie"]
        },
        "kontekst": "Toyota Corolla 2017 (E18)"
      },
      {
        "u": {"tekst": "Na przód. Silnik jeden sześć benzyna.", "kanal": "glos", "asr_pewnosc": 0.91},
        "nlu": [{"funkcja": "uzupelnij_parametry", "argumenty": {"os": "przednia", "pojazd": {"silnik": "1.6 benzyna"}, "emocja": {"sentyment": "neutralny", "emocja": "brak", "pewnosc": 92}}}],
        "baza": "Corolla E18 1.6 Valvematic, oś przednia: oryginał + 4 zamienniki; od ręki: TRW, Bosch, Febi.",
        "dm": "Odpowiedź z nadmiarem (oś + silnik) — pytanie o silnik pominięte. Parametry pewne → potwierdzenie niejawne (powtórzone w odpowiedzi) + OFERTA: oryginał i 2 zamienniki na ekranie, w mowie tylko najtańszy dostępny.",
        "a": {
          "tekst": "Klocki na przednią oś do Corolli 1.6 benzyna — oryginał i 4 zamienniki. Najtańszy od ręki: TRW, 121,87 zł netto. Który bierzesz?",
          "mowa": "Klocki na przód do Corolli jeden sześć: oryginał i cztery zamienniki. Najtańszy od ręki — te-er-wu, sto dwadzieścia jeden złotych osiemdziesiąt siedem groszy netto. Który bierzesz?",
          "karty": [
            {"producent": "TRW", "nazwa": "Klocki hamulcowe przód", "numer": "GDB4176", "netto": 121.87, "brutto": 149.90, "dostepnosc": "od ręki · 6 kpl.", "termin": "odbiór dziś po 15:00", "znacznik": "najtańszy"},
            {"producent": "Bosch", "nazwa": "Klocki hamulcowe przód", "numer": "0 986 494 863", "netto": 154.39, "brutto": 189.90, "dostepnosc": "od ręki · 3 kpl.", "termin": "odbiór dziś po 15:00"},
            {"producent": "Toyota", "nazwa": "Klocki hamulcowe przód (oryginał)", "numer": "04465-02220", "netto": 186.91, "brutto": 229.90, "dostepnosc": "magazyn centralny", "termin": "jutro do 12:00", "oryginal": true}
          ],
          "wiecej": 2
        },
        "kontekst": "Toyota Corolla 2017 · 1.6 benzyna"
      },
      {
        "u": {"tekst": "Czym się różni TRW od oryginału?", "kanal": "glos", "asr_pewnosc": 0.93},
        "nlu": [{"funkcja": "porownaj", "argumenty": {"pozycje": [{"typ": "producent", "wartosc": "TRW"}, {"typ": "oryginal"}], "emocja": {"sentyment": "neutralny", "emocja": "brak", "pewnosc": 88}}}],
        "baza": "Porównanie z bazy: cena, dostępność, zgodność numeru OE (TRW GDB4176 ↔ 04465-02220).",
        "dm": "Przerwanie odpowiedzi (barge-in, WF-17): dotknięcie mikrofonu zatrzymuje syntezę. POROWNANIE — tylko atrybuty z bazy; bez ocen jakości, których baza nie zawiera. Różnica ceny w mowie zaokrąglona w dół ze słowem „ponad”.",
        "a": {
          "tekst": "Oba pasują do twojej Corolli — TRW ma numer zgodny z oryginałem. Jest tańszy o 65,04 zł netto i jest od ręki; oryginał będzie jutro.",
          "mowa": "Oba pasują do twojej Corolli — te-er-wu ma numer zgodny z oryginałem. Jest tańszy o ponad sześćdziesiąt pięć złotych i jest od ręki, oryginał jutro.",
          "porownanie": {
            "kolumny": ["TRW GDB4176", "Toyota 04465-02220"],
            "wiersze": [
              ["Cena netto", "121,87 zł", "186,91 zł"],
              ["Cena brutto", "149,90 zł", "229,90 zł"],
              ["Dostępność", "od ręki, 6 kpl.", "jutro do 12:00"],
              ["Dopasowanie", "numer zgodny z OE", "oryginał"]
            ]
          }
        },
        "ui": {"przerwanie": true}
      },
      {
        "u": {"tekst": "To biorę TRW, jeden komplet, odbiór osobisty.", "kanal": "glos", "asr_pewnosc": 0.95},
        "nlu": [{"funkcja": "zamow", "argumenty": {"pozycja": {"typ": "producent", "wartosc": "TRW"}, "ilosc": 1, "jednostka": "komplet", "sposob_odbioru": "odbior_osobisty", "emocja": {"sentyment": "neutralny", "emocja": "brak", "pewnosc": 90}}}],
        "baza": "Rezerwacja wstępna 1 kpl. TRW GDB4176 (magazyn Wrocław) na 10 minut.",
        "dm": "PODSUMUJ_ZAMOWIENIE — zamówienie zawsze potwierdzane jawnie: głosem („tak”, „zamawiam”) albo przyciskiem w arkuszu.",
        "a": {
          "tekst": "Komplet klocków TRW do Corolli, 121,87 zł netto, odbiór osobisty dziś po 15:00 we Wrocławiu. Zamawiam?",
          "mowa": "Komplet klocków te-er-wu do Corolli, sto dwadzieścia jeden złotych osiemdziesiąt siedem groszy netto, odbiór dziś po piętnastej we Wrocławiu. Zamawiam?",
          "arkusz": {
            "tytul": "Potwierdź zamówienie",
            "pozycje": [{"nazwa": "TRW GDB4176 — klocki hamulcowe przód", "ilosc": "1 kpl.", "ilosc_n": 1, "netto": 121.87, "brutto": 149.90}],
            "odbior": "Odbiór osobisty · magazyn Wrocław · dziś po 15:00",
            "suma_netto": 121.87,
            "suma_brutto": 149.90
          }
        }
      },
      {
        "u": {"tekst": "Tak, zamawiam.", "kanal": "glos", "asr_pewnosc": 0.96},
        "nlu": [{"funkcja": "potwierdz", "argumenty": {"emocja": {"sentyment": "neutralny", "emocja": "brak", "pewnosc": 85}}}],
        "baza": "Zapis zamówienia 51302 (status: przyjęte).",
        "dm": "ZAMOWIENIE_PRZYJETE — numer zamówienia czytany cyfra po cyfrze; powiadomienie o gotowości do odbioru.",
        "a": {
          "tekst": "Zamówienie przyjęte, numer 51302. Dam znać powiadomieniem, gdy będzie gotowe do odbioru.",
          "mowa": "Zamówienie przyjęte, numer pięć-jeden-trzy-zero-dwa. Dam znać powiadomieniem, gdy będzie gotowe do odbioru."
        },
        "ui": {"zamowienia": 1}
      }
    ]
  },
  {
    "id": "R2",
    "tytul": "Numer katalogowy w hałasie: powtórzenie i przejście na tekst",
    "su": ["SU-03", "SU-12"],
    "konto": "warsztat",
    "opis": "Rozpoznanie kodu w hałasie warsztatu zawodzi dwa razy; za drugim razem asystent otwiera klawiaturę, a rozmowa toczy się dalej z zachowanym stanem.",
    "kroki": [
      {
        "u": {"tekst": "Ile kosztuje 87 13… 50…", "kanal": "glos", "asr_pewnosc": 0.41, "halas": true},
        "nlu": [{"funkcja": "sprawdz_numer", "argumenty": {"numer_katalogowy": "871350", "numer_niepelny": true, "emocja": {"sentyment": "neutralny", "emocja": "brak", "pewnosc": 70}}}],
        "baza": "Nie szukano — numer niezgodny z formatem OE Toyoty (5 + 5 cyfr).",
        "dm": "POPROS_O_POWTORZENIE z instrukcją, jak mówić kod. Licznik niezrozumień dla kodu = 1.",
        "a": {
          "tekst": "Nie słyszę całego numeru. Powtórz go powoli, grupami cyfr.",
          "mowa": "Nie słyszę całego numeru. Powtórz go powoli, grupami cyfr."
        }
      },
      {
        "u": {"tekst": "87139 5010", "kanal": "glos", "asr_pewnosc": 0.58, "halas": true},
        "nlu": [{"funkcja": "sprawdz_numer", "argumenty": {"numer_katalogowy": "87139-5010", "numer_niepelny": true, "emocja": {"sentyment": "neutralny", "emocja": "brak", "pewnosc": 70}}}],
        "baza": "Brak dokładnego dopasowania; trzy numery w odległości 1 znaku — system nie zgaduje.",
        "dm": "Druga nieudana próba dla kodu → PROPONUJ_TEKST: klawiatura otwiera się automatycznie, stan rozmowy bez zmian (SU-12).",
        "a": {
          "tekst": "Numer wciąż jest niepełny. Wpisz go, proszę — klawiatura jest już otwarta.",
          "mowa": "Numer wciąż jest niepełny. Wpisz go, proszę — klawiatura jest już otwarta."
        },
        "ui": {"stan": "tekst", "pole": "87139-501"}
      },
      {
        "u": {"tekst": "87139-50100", "kanal": "tekst"},
        "nlu": [{"funkcja": "sprawdz_numer", "argumenty": {"numer_katalogowy": "87139-50100"}, "zrodlo": "regula"}],
        "baza": "87139-50100: filtr kabinowy, oryginał Toyota; magazyn Wrocław 14 szt.; odbiór dziś.",
        "dm": "Sam numer wpisany tekstem rozpoznaje reguła (wyrażenie regularne) — bez wywołania Gemini. OFERTA dla jednej pozycji: numer czytany grupami cyfr, cena netto (konto warsztatu).",
        "a": {
          "tekst": "87139-50100 — filtr kabinowy, oryginał Toyota: 89,90 zł netto (110,58 zł brutto). Na stanie 14 szt., odbiór jeszcze dziś. Dodać do koszyka?",
          "mowa": "Numer osiem-siedem-jeden-trzy-dziewięć, pięć-zero-jeden-zero-zero: filtr kabinowy, osiemdziesiąt dziewięć złotych dziewięćdziesiąt groszy netto. Na stanie czternaście sztuk, odbiór jeszcze dziś. Dodać do koszyka?",
          "karty": [
            {"producent": "Toyota", "nazwa": "Filtr kabinowy (oryginał)", "numer": "87139-50100", "netto": 89.90, "brutto": 110.58, "dostepnosc": "od ręki · 14 szt.", "termin": "odbiór dziś", "oryginal": true}
          ]
        }
      },
      {
        "u": {"tekst": "Dwie sztuki do koszyka.", "kanal": "glos", "asr_pewnosc": 0.9},
        "nlu": [{"funkcja": "dodaj_do_koszyka", "argumenty": {"pozycja": {"typ": "ostatnio_omawiana"}, "ilosc": 2, "jednostka": "sztuka", "emocja": {"sentyment": "neutralny", "emocja": "brak", "pewnosc": 90}}}],
        "baza": "Koszyk: 2 × 87139-50100 = 179,80 zł netto.",
        "dm": "INFORMUJ(koszyk) — dodanie do koszyka jest odwracalne, więc bez pytania o potwierdzenie.",
        "a": {
          "tekst": "Dodane: 2 filtry kabinowe. W koszyku 179,80 zł netto. Coś jeszcze?",
          "mowa": "Dodane: dwa filtry kabinowe. W koszyku sto siedemdziesiąt dziewięć złotych osiemdziesiąt groszy netto. Coś jeszcze?"
        },
        "ui": {"koszyk": 1}
      }
    ]
  },
  {
    "id": "R3",
    "tytul": "Lexus IS czy GS: jawne potwierdzenie i korekta jednego parametru",
    "su": ["SU-01", "SU-08"],
    "konto": "warsztat",
    "opis": "Wypowiedź z nagrania 264463-5 (ćwiczenie 1). Rozpoznawanie myli modele IS i GS, więc asystent potwierdza model jawnie; użytkownik poprawia tylko model.",
    "kroki": [
      {
        "u": {"tekst": "Poproszę listę zamienników filtra kabinowego do Lexusa GS z 2003 roku.", "kanal": "glos", "asr_pewnosc": 0.79},
        "nlu": [{"funkcja": "szukaj_czesci", "argumenty": {"kategoria": "filtr kabinowy", "pojazd": {"marka": "Lexus", "model": "GS", "rocznik": 2003}, "rodzaj": "zamienniki", "emocja": {"sentyment": "neutralny", "emocja": "brak", "pewnosc": 92}}}],
        "baza": "W bazie są oba modele: GS 2003 (S160) i IS 2003 (XE10).",
        "dm": "Model z listy par mylonych przez rozpoznawanie mowy (IS / GS / ES — ćwiczenie 1), podany głosem → POTWIERDZ_JAWNIE przed wyszukaniem.",
        "a": {
          "tekst": "Filtr kabinowy do Lexusa GS z 2003 roku — zgadza się?",
          "mowa": "Filtr kabinowy do Lexusa gie-es z dwa tysiące trzeciego roku — zgadza się?",
          "chipy": ["Tak", "Nie, inny model"]
        },
        "kontekst": "Lexus GS 2003 (do potwierdzenia)"
      },
      {
        "u": {"tekst": "Nie, IS.", "kanal": "glos", "asr_pewnosc": 0.88},
        "nlu": [{"funkcja": "odrzuc", "argumenty": {"poprawki": {"pojazd": {"model": "IS"}}, "emocja": {"sentyment": "neutralny", "emocja": "brak", "pewnosc": 85}}}],
        "baza": "Lexus IS 2003 → XE10; filtr kabinowy: oryginał + 3 zamienniki.",
        "dm": "Zmiana tylko modelu — kategoria, rocznik i rodzaj zostają. Wartość z poprawki jest pewna → wyszukanie z potwierdzeniem niejawnym.",
        "a": {
          "tekst": "Lexus IS z 2003, filtr kabinowy: 3 zamienniki i oryginał. Najtańszy od ręki: MANN-FILTER, 30,00 zł netto. Który bierzesz?",
          "mowa": "Lexus i-es z dwa tysiące trzeciego, filtr kabinowy: trzy zamienniki i oryginał. Najtańszy od ręki — Mann Filter, trzydzieści złotych netto. Który bierzesz?",
          "karty": [
            {"producent": "MANN-FILTER", "nazwa": "Filtr kabinowy", "numer": "CU 2034", "netto": 30.00, "brutto": 36.90, "dostepnosc": "od ręki · 9 szt.", "termin": "odbiór dziś", "znacznik": "najtańszy"},
            {"producent": "Denso", "nazwa": "Filtr kabinowy", "numer": "DCF105P", "netto": 40.57, "brutto": 49.90, "dostepnosc": "od ręki · 4 szt.", "termin": "odbiór dziś"},
            {"producent": "Bosch", "nazwa": "Filtr kabinowy z węglem aktywnym", "numer": "1 987 432 039", "netto": 81.22, "brutto": 99.90, "dostepnosc": "magazyn centralny", "termin": "jutro do 12:00"}
          ],
          "wiecej": 1
        },
        "kontekst": "Lexus IS 2003 (XE10)"
      }
    ]
  },
  {
    "id": "R4",
    "tytul": "Status zamówienia, złość i ironia: konsultant",
    "su": ["SU-06", "SU-09"],
    "konto": "warsztat",
    "opis": "Wypowiedzi z naszego zbioru do ćwiczenia 3 (264463: złość i ironia). Asystent odpowiada krótko i konkretnie, a po drugiej negatywnej wypowiedzi o tym samym problemie proponuje konsultanta.",
    "kroki": [
      {
        "u": {"tekst": "Ile jeszcze mam czekać?! Amortyzatory KYB miały być wczoraj, a status od tygodnia stoi na „w realizacji”.", "kanal": "glos", "asr_pewnosc": 0.92},
        "nlu": [{"funkcja": "status_zamowienia", "argumenty": {"opis_zawartosci": "amortyzatory KYB", "emocja": {"sentyment": "negatywny", "emocja": "złość", "pewnosc": 95}}}],
        "baza": "Zamówienia konta z „KYB” → 48216: 2 × amortyzator przód KYB Excel-G; status: w drodze z magazynu centralnego; nowy termin: jutro do 12:00.",
        "dm": "STATUS z modyfikatorem złości: konkret na początku, najwyżej jedno krótkie przeproszenie (opóźnienie po stronie hurtowni), bez nazywania emocji. Licznik frustracji = 1.",
        "a": {
          "tekst": "Zamówienie 48216 z amortyzatorami KYB jest w drodze z magazynu centralnego — gotowe jutro do 12:00. Przepraszam za opóźnienie.",
          "mowa": "Zamówienie cztery-osiem-dwa-jeden-sześć z amortyzatorami ka-y-be jest w drodze z magazynu centralnego, gotowe jutro do dwunastej. Przepraszam za opóźnienie."
        },
        "emocja_ui": "złość"
      },
      {
        "u": {"tekst": "Brawo. Trzeci raz słyszę, że jutro.", "kanal": "glos", "asr_pewnosc": 0.9},
        "nlu": [{"funkcja": "komentarz", "argumenty": {"dotyczy": "zamowienie", "emocja": {"sentyment": "negatywny", "emocja": "ironia", "pewnosc": 90}}}],
        "baza": "—",
        "dm": "Ironia = skarga, nie pochwała. Druga negatywna wypowiedź o tym samym problemie (licznik frustracji = 2) → PROPONUJ_KONSULTANTA (pytanie, nie automatyczne przekazanie).",
        "a": {
          "tekst": "Rozumiem. Mogę przekazać sprawę konsultantowi — sprawdzi dostawę i oddzwoni. Przekazać?",
          "mowa": "Rozumiem. Mogę przekazać sprawę konsultantowi — sprawdzi dostawę i oddzwoni. Przekazać?",
          "chipy": ["Tak, przekaż", "Nie trzeba"]
        },
        "emocja_ui": "ironia"
      },
      {
        "u": {"tekst": "Dawaj.", "kanal": "glos", "asr_pewnosc": 0.87},
        "nlu": [{"funkcja": "potwierdz", "argumenty": {"emocja": {"sentyment": "negatywny", "emocja": "złość", "pewnosc": 60}}}],
        "baza": "Zgłoszenie K-0193 w kolejce konsultantów (godziny pracy: oddzwonienie do 15 min).",
        "dm": "PRZEKAZANIE — zgłoszenie z podsumowaniem: konto, zamówienie, problem, transkrypcja oraz (tylko dla konsultanta) przebieg emocji: złość → ironia. Rozmowa z asystentem pozostaje otwarta.",
        "a": {
          "tekst": "Przekazane. Konsultant oddzwoni w ciągu 15 minut.",
          "mowa": "Przekazane. Konsultant oddzwoni w ciągu piętnastu minut.",
          "zgloszenie": {
            "numer": "K-0193",
            "pola": [
              ["Zamówienie", "48216 — amortyzator przód KYB Excel-G, 2 szt."],
              ["Problem", "opóźnienie; według klienta termin przesuwany trzeci raz"],
              ["Załączone", "streszczenie i zapis tej rozmowy"],
              ["Kontakt", "oddzwonienie na numer z konta, do 15 min"]
            ]
          }
        }
      }
    ]
  },
  {
    "id": "R5",
    "tytul": "Niepewny klient i identyfikacja po VIN",
    "su": ["SU-10", "SU-07"],
    "konto": "klient",
    "opis": "Klient indywidualny boi się kupić złą część. Asystent uspokaja konkretem: dobiera część po VIN-ie, uzasadnia dopasowanie i mówi o zwrocie. Ceny mówione brutto.",
    "kroki": [
      {
        "u": {"tekst": "Mam Avensisa z 2016 i potrzebuję pompy wody, ale boję się, że kupię złą.", "kanal": "glos", "asr_pewnosc": 0.93},
        "nlu": [{"funkcja": "szukaj_czesci", "argumenty": {"kategoria": "pompa wody", "pojazd": {"marka": "Toyota", "model": "Avensis", "rocznik": 2016}, "emocja": {"sentyment": "negatywny", "emocja": "strach", "pewnosc": 85}}}],
        "baza": "Avensis 2016 → T27; pompa wody zależy od silnika (4 warianty w bazie).",
        "dm": "DOPYTAJ(silnik) z modyfikatorem niepokoju: zapewnienie, że dobór będzie jednoznaczny, i prostsza alternatywa — VIN.",
        "a": {
          "tekst": "Dobierzemy ją dokładnie. Avensis z 2016 miał kilka silników — wiesz, jaki masz? Jeśli nie, wystarczy VIN z dowodu rejestracyjnego.",
          "mowa": "Dobierzemy ją dokładnie. Avensis z dwa tysiące szesnastego miał kilka silników — wiesz, jaki masz? Jeśli nie, wystarczy VIN z dowodu rejestracyjnego.",
          "chipy": ["1.6 D-4D", "2.0 D-4D", "1.8 benzyna", "2.0 benzyna", "Skanuj VIN"]
        },
        "kontekst": "Toyota Avensis 2016 (T27)",
        "emocja_ui": "strach"
      },
      {
        "u": {"tekst": "VIN ze skanu: SB1BD3JE30E512345", "kanal": "skan"},
        "nlu": [{"funkcja": "identyfikuj_vin", "argumenty": {"vin": "SB1BD3JE30E512345"}, "zrodlo": "aplikacja"}],
        "baza": "VIN poprawny formalnie (17 znaków, bez I/O/Q); w bazie: Toyota Avensis T27, 1.8 Valvematic benzyna, 2016. Pompa wody: AISIN (numer zgodny z OE) i oryginał.",
        "dm": "Skan VIN-u przychodzi z aplikacji jako dane strukturalne — bez Gemini. Pojazd jednoznaczny → OFERTA z modyfikatorem niepokoju: uzasadnienie dopasowania i informacja o zwrocie; cena brutto (konto klienta).",
        "a": {
          "tekst": "To Avensis 1.8 benzyna (2016). Pasuje pompa AISIN — numer zgodny z oryginałem Toyoty: 289,90 zł, od ręki. Zwrot możliwy do 14 dni.",
          "mowa": "To Avensis jeden osiem benzyna. Pasuje pompa ajsin, zgodna z oryginałem: dwieście osiemdziesiąt dziewięć złotych dziewięćdziesiąt groszy, od ręki. Zwrot możliwy do czternastu dni.",
          "karty": [
            {"producent": "AISIN", "nazwa": "Pompa wody", "numer": "WPT-190", "netto": 235.69, "brutto": 289.90, "dostepnosc": "od ręki · 3 szt.", "termin": "odbiór dziś", "znacznik": "zgodna z OE"},
            {"producent": "Toyota", "nazwa": "Pompa wody (oryginał)", "numer": "16100-09F20", "netto": 373.90, "brutto": 459.90, "dostepnosc": "magazyn centralny", "termin": "2–3 dni robocze", "oryginal": true}
          ]
        },
        "kontekst": "Toyota Avensis 2016 · 1.8 benzyna (z VIN)"
      },
      {
        "u": {"tekst": "Uff, dzięki. Dodaj do koszyka.", "kanal": "glos", "asr_pewnosc": 0.92},
        "nlu": [{"funkcja": "dodaj_do_koszyka", "argumenty": {"pozycja": {"typ": "ostatnio_omawiana"}, "ilosc": 1, "jednostka": "sztuka", "emocja": {"sentyment": "pozytywny", "emocja": "radość", "pewnosc": 80}}}],
        "baza": "Koszyk: 1 × AISIN WPT-190 = 289,90 zł brutto.",
        "dm": "INFORMUJ(koszyk) i propozycja kolejnego kroku w kontekście tego samego pojazdu.",
        "a": {
          "tekst": "Dodane do koszyka. Coś jeszcze do Avensisa?",
          "mowa": "Dodane do koszyka. Coś jeszcze do Avensisa?"
        },
        "ui": {"koszyk": 1}
      }
    ]
  },
  {
    "id": "R6",
    "tytul": "Spoza zakresu, dwie intencje naraz i utrata połączenia",
    "su": ["SU-11", "SU-12"],
    "konto": "warsztat",
    "opis": "Inna marka i zmiana adresu (wypowiedź 272652 z ćwiczenia 3) są poza zakresem. Potem użytkownik pisze bez zasięgu: wiadomość czeka w kolejce, a po wznowieniu system obsługuje dwie intencje po kolei.",
    "kroki": [
      {
        "u": {"tekst": "A macie klocki do Kii Sportage?", "kanal": "glos", "asr_pewnosc": 0.9},
        "nlu": [{"funkcja": "poza_zakresem", "argumenty": {"temat": "inna_marka", "marka": "Kia", "emocja": {"sentyment": "neutralny", "emocja": "brak", "pewnosc": 90}}}],
        "baza": "—",
        "dm": "ODMOWA_ZAKRES — co asystent robi zamiast tego; bez przepraszania za ograniczenie.",
        "a": {
          "tekst": "Obsługuję tylko części do Toyoty i Lexusa. Szukasz czegoś do takiego auta?",
          "mowa": "Obsługuję tylko części do Toyoty i Lexusa. Szukasz czegoś do takiego auta?"
        }
      },
      {
        "u": {"tekst": "Czy mogę zmienić adres dostawy po złożeniu zamówienia?", "kanal": "glos", "asr_pewnosc": 0.94},
        "nlu": [{"funkcja": "poza_zakresem", "argumenty": {"temat": "zmiana_zamowienia", "emocja": {"sentyment": "neutralny", "emocja": "brak", "pewnosc": 90}}}],
        "baza": "—",
        "dm": "ODMOWA_ZAKRES z przekierowaniem: zmiany złożonych zamówień wprowadza konsultant → propozycja przekazania.",
        "a": {
          "tekst": "Zmianę adresu wprowadza konsultant. Przekazać mu sprawę?",
          "mowa": "Zmianę adresu wprowadza konsultant. Przekazać mu sprawę?",
          "chipy": ["Tak, przekaż", "Nie teraz"]
        }
      },
      {
        "u": {"tekst": "Nie, później. Sprawdź świece do Yarisa z 2019.", "kanal": "tekst", "oczekuje": true},
        "dm": "Brak zasięgu: wiadomość tekstowa trafia do kolejki w telefonie (ikona zegara), mikrofon jest wyłączony — rozpoznawanie mowy działa tylko przez serwer. Stan rozmowy zostaje na serwerze (WN-11).",
        "ui": {"stan": "offline", "baner": "Brak połączenia. Wiadomość zostanie wysłana po odzyskaniu sieci."}
      },
      {
        "nlu": [
          {"funkcja": "odrzuc", "argumenty": {"emocja": {"sentyment": "neutralny", "emocja": "brak", "pewnosc": 85}}},
          {"funkcja": "szukaj_czesci", "argumenty": {"kategoria": "świece zapłonowe", "pojazd": {"marka": "Toyota", "model": "Yaris", "rocznik": 2019}, "emocja": {"sentyment": "neutralny", "emocja": "brak", "pewnosc": 85}}}
        ],
        "baza": "Yaris 2019 → XP13; świece zależą od silnika: 1.0, 1.5, 1.5 hybryda.",
        "dm": "Po wznowieniu wiadomość z kolejki trafia na serwer. Dwie funkcje w jednej odpowiedzi Gemini są wykonywane po kolei: „nie, później” zamyka propozycję konsultanta, drugie polecenie otwiera nowe zadanie → DOPYTAJ(silnik).",
        "a": {
          "tekst": "Świece do Yarisa z 2019 — jaki silnik: 1.0, 1.5 czy 1.5 hybryda?",
          "mowa": "Świece do Yarisa z dwa tysiące dziewiętnastego — jaki silnik: jeden zero, jeden pięć czy jeden pięć hybryda?",
          "chipy": ["1.0", "1.5", "1.5 hybryda"]
        },
        "kontekst": "Toyota Yaris 2019 (XP13)",
        "ui": {"baner_ok": "Połączenie przywrócone."}
      }
    ]
  }
];
