# Etap 2. Projektowanie interakcji i dialogu

**Projekt:** głosowy asystent hurtowni części samochodowych Toyota/Lexus
**Zespół:** Mateusz Gawłowski (264463), Igor Wojtun (272652)

Dokument opisuje, jak przebiega rozmowa z asystentem: model interakcji, intencje i wymagane informacje, stan dialogu, przebieg i strukturę wypowiedzi, obsługę błędów, niejednoznaczności i emocji. Opiera się na wymaganiach i scenariuszach użycia z etapu 1 ([etap-1-koncepcja-i-wymagania.md](etap-1-koncepcja-i-wymagania.md), [scenariusze-uzycia.md](scenariusze-uzycia.md)).

Rezultaty etapu:

| Rezultat | Plik |
| --- | --- |
| Projekt dialogu (ten dokument) | [etap-2-projekt-dialogu.md](etap-2-projekt-dialogu.md) |
| Intencje i parametry jako deklaracje funkcji Gemini | [dialog/intencje.json](dialog/intencje.json) → wygenerowane [dialog/deklaracje-gemini.json](dialog/deklaracje-gemini.json) |
| Scenariusze rozmów (6 rozmów, 23 kroki, pełny cykl przetwarzania) | [scenariusze-rozmow.md](scenariusze-rozmow.md), dane: [makieta/scenariusze.js](makieta/scenariusze.js) |
| Makieta interfejsu aplikacji (klikalna, odtwarza rozmowy) | [makieta/index.html](makieta/index.html), zrzuty: [makieta/zrzuty/](makieta/zrzuty/) |
| Walidator spójności scenariuszy z intencjami i zasadami wypowiedzi | [dialog/sprawdz.py](dialog/sprawdz.py) |
| Prezentacja | [prezentacja/](prezentacja/) |

---

## 1. Model interakcji użytkownik–system

### 1.1. Role i kanały

Rozmowa ma **inicjatywę mieszaną**: zadanie zawsze rozpoczyna użytkownik, a asystent przejmuje inicjatywę tylko wtedy, gdy brakuje informacji, wynik jest niepewny albo akcja jest nieodwracalna. Asystent nigdy nie wykonuje zamówienia ani przekazania do konsultanta bez zgody użytkownika.

| Kierunek | Kanał | Kiedy |
| --- | --- | --- |
| Użytkownik → system | **głos** (dotknij i mów, przycisk słuchawki Bluetooth) | domyślnie: ręce zajęte, warsztat |
| | **tekst** (pole tekstowe, klawiatura) | hałas, długie kody, brak mikrofonu, brak sieci (kolejka) |
| | **dotyk** (podpowiedzi, karty, arkusz zamówienia) | wybór z listy, potwierdzenie zamówienia |
| | **skan VIN** aparatem | identyfikacja pojazdu bez dyktowania 17 znaków |
| System → użytkownik | **mowa** (Chirp 3 HD, głos Kore) | krótka odpowiedź: najważniejszy konkret i jedno pytanie |
| | **tekst w dymku** | ta sama treść z cyframi i skrótami |
| | **karty, tabela, arkusz** | pełne dane: do 3 pozycji, porównanie, podsumowanie zamówienia |
| | **podpowiedzi** (chipy) | możliwe odpowiedzi na pytanie — tylko wartości istniejące w bazie |

Zasada podziału: **mowa niesie decyzję, ekran niesie dane.** W mowie pojawia się tylko to, co potrzebne do następnego kroku (np. najtańsza pozycja dostępna od ręki), a ekran pokazuje komplet (oryginał i zamienniki, netto i brutto, stany, terminy).

### 1.2. Cykl jednej tury

```mermaid
sequenceDiagram
    autonumber
    actor U as Użytkownik
    participant A as Aplikacja Android
    participant S as Serwer dialogu
    participant ASR as Speech-to-Text Chirp 3
    participant G as Gemini (Vertex AI)
    participant DB as Baza części
    participant TTS as Text-to-Speech Chirp 3 HD
    U->>A: dotknięcie mikrofonu i wypowiedź
    A->>S: strumień audio 16 kHz
    S->>ASR: audio + adaptacja mowy (modele, producenci, kody)
    ASR-->>A: wyniki częściowe (przez serwer)
    ASR-->>S: wynik końcowy po wykryciu końca mowy
    S->>S: normalizacja wstępna (numery, VIN, liczby)
    S->>G: wypowiedź + stan rozmowy + deklaracje funkcji
    G-->>S: wywołanie funkcji (intencja, parametry, emocja)
    S->>S: walidacja argumentów i aktualizacja ramy
    S->>DB: zapytanie
    DB-->>S: wyniki
    S->>S: polityka dialogu, akt systemu, szablon (ekran i mowa)
    S-->>A: tekst, karty, podpowiedzi
    S->>TTS: tekst w postaci mówionej
    TTS-->>A: audio strumieniowo (przez serwer)
    A->>U: odpowiedź głosowa i ekran
```

Budżet czasu (WN-01: mediana ≤ 2,5 s od końca wypowiedzi do początku odpowiedzi głosowej):

| Etap | Czas (z pomiarów ćw. 1–3) | Co widzi użytkownik |
| --- | --- | --- |
| Koniec mowy → wynik końcowy ASR | ≤ 1,1 s (pomiar całych wypowiedzi; strumieniowo krócej) | wynik częściowy w panelu „Słucham” |
| Gemini (wywołanie funkcji) | 0,7–1,0 s | dymek użytkownika + wskaźnik pracy (do 300 ms po końcu mowy) |
| Walidacja, baza, szablon | < 0,1 s | — |
| TTS do pierwszego dźwięku | ok. 0,2 s | tekst i karty pojawiają się przed dźwiękiem |
| Sieć komórkowa | 0,1–0,3 s | — |

Tekst i karty są wysyłane do aplikacji przed audio, więc ekran odpowiada szybciej niż głos. Ścieżki bez Gemini (numer wpisany tekstem, skan VIN, przyciski) skracają turę o ok. 1 s (p. 3.4).

### 1.3. Stany interfejsu

```mermaid
stateDiagram-v2
    state "Bezczynny" as Idle
    state "Słucha" as Listen
    state "Przetwarza" as Proc
    state "Mówi" as Speak
    state "Tryb tekstowy" as Text
    state "Offline" as Off
    [*] --> Idle
    Idle --> Listen: dotknięcie mikrofonu lub przycisk słuchawki
    Idle --> Proc: tekst, podpowiedź, karta, skan VIN
    Listen --> Proc: koniec mowy wykryty przez ASR lub drugie dotknięcie
    Listen --> Idle: cisza 8 s lub anulowanie
    Proc --> Speak: odpowiedź gotowa
    Speak --> Listen: przerwanie (barge-in)
    Speak --> Idle: koniec odpowiedzi
    Proc --> Text: druga nieudana próba dla kodu lub błąd ASR
    Text --> Proc: wysłanie tekstu
    Idle --> Off: utrata sieci
    Off --> Proc: powrót sieci, wysłanie kolejki
```

- **Słucha:** panel z falą dźwięku i wynikiem częściowym (WF-01), przycisk stop; mikrofon jest aktywny tylko w tym stanie (WN-12).
- **Mówi:** przycisk mikrofonu zmienia się w obramowany — dotknięcie zatrzymuje syntezę i od razu otwiera nasłuch (WF-17). Tekst przerwanej odpowiedzi zostaje na ekranie.
- **Offline:** baner, mikrofon wyłączony (rozpoznawanie działa tylko przez serwer), wiadomości tekstowe trafiają do kolejki z ikoną zegara. Stan rozmowy jest na serwerze, więc nic nie ginie (WN-11).

---

## 2. Persona i styl wypowiedzi

| Cecha | Zasada | Uzasadnienie |
| --- | --- | --- |
| Rola | „Asystent części” hurtowni — rzeczowy pracownik działu sprzedaży, nie rozmówca towarzyski | użytkownicy to głównie mechanicy w pracy |
| Forma zwracania się | **na „ty”** („Który bierzesz?”, „do twojej Corolli”) | zwyczaj w kontaktach warsztat–hurtownia; krótsze zdania |
| Rodzaj gramatyczny | **bez form z rodzajem** w wypowiedziach asystenta: czas teraźniejszy lub formy bezosobowe („Obsługuję…”, „Zamówienie przyjęte”, „Przekazane”), nigdy „sprawdziłem/sprawdziłam” | głos syntezy jest żeński (Kore), a nazwa asystenta nie ma rodzaju; walidator to sprawdza |
| Długość | mowa ≤ ok. 25 słów (walidator: 28), **jedno pytanie na turę, na końcu** | WN-06; pytanie na końcu wyznacza moment odpowiedzi |
| Liczby | w mowie wyłącznie postać słowna (p. 7.2) | WF-16; ćwiczenie 2: błędy wymowy liczb i skrótów |
| Emocje | reakcja przez treść i formę, **nigdy przez nazwanie emocji** („widzę, że jesteś zły”) | p. 9 |
| Ograniczenia | mówi, co może zrobić zamiast tego; nie przeprasza za to, że czegoś nie obsługuje | WF-14 |
| Dane | każda cena, stan, termin i numer pochodzi z bazy | WN-03 |

### 2.1. Struktura wypowiedzi

Odpowiedź merytoryczna składa się z trzech części, w tej kolejności:

1. **Kontekst (potwierdzenie niejawne)** — powtórzenie parametrów, na podstawie których system działa: „Klocki na przód do Corolli jeden sześć…”. Użytkownik słyszy, co zrozumiał system, i może od razu poprawić.
2. **Konkret** — wynik: liczba pozycji, najlepsza propozycja, cena, dostępność.
3. **Jedno pytanie lub propozycja następnego kroku** — „Który bierzesz?”, „Dodać do koszyka?”.

Przy złości część 2 przechodzi na początek (p. 9). Odpowiedzi bez nowej informacji (potwierdzenie dodania do koszyka) mają tylko części 2 i 3: „Dodane: dwa filtry kabinowe. … Coś jeszcze?”.

---

## 3. Intencje i wymagane informacje

### 3.1. Intencje

Każda intencja to jedna funkcja w deklaracjach dla Gemini (*function calling*, tryb ANY: model musi wywołać co najmniej jedną funkcję i nie odpowiada wolnym tekstem). Pełne definicje parametrów z opisami: [dialog/intencje.json](dialog/intencje.json).

| Funkcja (intencja) | Przykład | Wymagane do wykonania | Skąd brane, gdy brak | WF |
| --- | --- | --- | --- | --- |
| `szukaj_czesci` | „Szukam klocków hamulcowych do Toyoty Corolli z 2017.” | kategoria, model, rocznik lub generacja; dalej tylko te parametry, które dzielą wyniki (oś, strona, silnik) | rama rozmowy (pojazd z poprzedniego zadania), pytanie doprecyzowujące, VIN | WF-02, 03, 04, 07 |
| `uzupelnij_parametry` | „Na przód. Silnik jeden sześć benzyna.” | odpowiedź na zadane pytanie (dowolny podzbiór parametrów) | — | WF-04 |
| `sprawdz_numer` | „Ile kosztuje 87139-50100?” | pełny numer katalogowy | powtórzenie, tryb tekstowy | WF-03, 06 |
| `szczegoly_pozycji` | „A ten od Boscha jest od ręki?” | odwołanie do pozycji z ostatnich wyników | pytanie „Który?” z kartami | WF-07 |
| `porownaj` | „Czym się różni TRW od oryginału?” | 2–3 pozycje z wyników | — | WF-08 |
| `pokaz_wiecej` | „Jakie jeszcze?” | ostatnie wyniki | — | WF-07 |
| `dodaj_do_koszyka` | „Dwie sztuki do koszyka.” | pozycja, ilość (domyślnie 1 lub 1 kpl.) | ostatnio omawiana pozycja | WF-09 |
| `zamow` | „To biorę TRW, jeden komplet, odbiór osobisty.” | pozycja lub koszyk, ilość, sposób odbioru | sposób odbioru: domyślny z konta (pokazany w arkuszu) | WF-09 |
| `status_zamowienia` | „Co z zamówieniem na amortyzatory KYB?” | numer albo opis zawartości albo „ostatnie” | lista zamówień konta | WF-10 |
| `identyfikuj_vin` | „VIN SB1BD3JE30E512345” / skan | 17 znaków VIN | skan aparatem, tekst | WF-11 |
| `potwierdz` | „Tak, zamawiam.”, „Dawaj.” | otwarte pytanie systemu | — | WF-05, 09 |
| `odrzuc` | „Nie, IS.”, „Nie, później.” | otwarte pytanie systemu; opcjonalnie poprawki | — | WF-05 |
| `anuluj` | „Zostaw to.”, „Zacznijmy od nowa.” | zakres: zadanie / koszyk / rozmowa | — | — |
| `powtorz` | „Co?”, „Powtórz.” | ostatnia odpowiedź | — | — |
| `konsultant` | „Połącz mnie z konsultantem.” | — | — | WF-13 |
| `poza_zakresem` | „A macie klocki do Kii Sportage?” | temat | — | WF-14 |
| `komentarz` | „Brawo. Trzeci raz słyszę, że jutro.” | czego dotyczy | — | WF-12 |
| `pomoc` | „Co potrafisz?” | — | — | — |
| `grzecznosc` | „Dzięki.”, „Cześć.” | typ | — | — |

Funkcja `komentarz` istnieje po to, żeby wypowiedzi bez prośby (skarga, ironia, pochwała) nie były na siłę dopasowywane do innej intencji. Ironia „Brawo…” trafia tu z emocją `ironia`, a nie do `potwierdz`.

### 3.2. Parametry, normalizacja i walidacja

| Parametr | Wartości | Normalizacja | Walidacja i niepewność |
| --- | --- | --- | --- |
| marka | Toyota, Lexus | z modelu, jeśli nie padła („do Corolli” → Toyota) | inna marka → `poza_zakresem` |
| model | nazwa w mianowniku | odmiana: „do Toyoty Corolli” → Corolla, „Avensisa” → Avensis (robi to Gemini) | dopasowanie do listy modeli w bazie; **pary mylone przez ASR** (Lexus IS / GS / ES — ćwiczenie 1) podane głosem → potwierdzenie jawne; dopasowanie przybliżone (odległość edycyjna) → pytanie z wyborem |
| rocznik | 1980–2027 | „z szesnastego” → 2016, „z dziewięćdziesiątego ósmego” → 1998, „z 2017” → 2017 | rocznik spoza produkcji modelu → informacja o zakresie i pytanie |
| generacja | E18, T27, XE10… | z rocznika, jeśli jednoznaczna (Corolla 2017 → E18) | dwie generacje w danym roku → pytanie doprecyzowujące |
| silnik | „1.6 benzyna”, „2.0 D-4D”, kod | „jeden sześć benzyna” → 1.6 benzyna | dopasowanie do silników generacji z bazy; „nie wiem” → propozycja VIN |
| kategoria | słownik 20 kategorii + „inna” | potoczne → słownikowe: „amorki” → amortyzatory, „filtr pyłkowy” → filtr kabinowy | „inna” → wyszukiwanie pełnotekstowe po opisie |
| oś, strona | przednia/tylna/obie, lewa/prawa/obie | „na przód” → przednia, „od strony kierowcy” → lewa | pytane tylko, gdy dzielą wyniki |
| numer katalogowy | cyfry i litery | reguła przed Gemini: cyfry słowne → cyfry, usunięcie spacji, myślnik zgodnie z formatem OE (5+5) | format OE: `^\d{5}-?\w{5}$`; numer urwany → `numer_niepelny`, prośba o powtórzenie |
| VIN | 17 znaków | wielkie litery, bez spacji; litery I, O, Q niedozwolone | WMI (pierwsze 3 znaki) musi należeć do Toyoty/Lexusa (np. JT…, SB1, VNK, NMT); cyfra kontrolna (9. znak) i rok modelowy (10. znak) **nie są obowiązkowe w UE** → niezgodność daje tylko ostrzeżenie, a model i silnik ustala baza po prefiksie VIN |
| numer zamówienia | 5 cyfr | cyfry słowne → cyfry | brak w koncie → „Nie widzę takiego zamówienia na twoim koncie” + lista ostatnich |
| ilość, jednostka | 1–999; sztuka, komplet, para, litr | „dwie sztuki” → 2 szt. | ilość ponad stan → propozycja dostępnej ilości i terminu reszty |
| sposób odbioru | odbiór osobisty, kurier | — | domyślny z konta, zawsze widoczny w arkuszu |
| autokorekta | — | „5W30, to znaczy 5W40” → wartość ostatnia | opis parametru w deklaracji funkcji |

Wartości, które użytkownik podał jako **poprawkę** (`odrzuc` z poprawkami), są traktowane jako pewne i nie są ponownie potwierdzane (R3).

### 3.3. Emocja jako parametr wspólny

Do każdej funkcji program ładujący dodaje wymagany parametr `emocja` = {sentyment, emocja, pewność 0–100}. Klasy są te same co w ćwiczeniu 3 (radość, smutek, złość, strach, ironia, brak), a frustrację zalicza się do złości. Dzięki temu jedno wywołanie Gemini daje jednocześnie intencję, parametry i emocję, bez drugiego zapytania (ćwiczenie 3: 89,7% trafnych emocji, ironia 27/28, ok. 0,7 s).

### 3.4. Wywołanie Gemini i ścieżki bez modelu

- **Wejście:** krótka instrukcja systemowa (rola, zasada „zawsze wywołaj funkcję, nie zgaduj brakujących danych”, słownik kategorii), skrót stanu rozmowy (pojazd, bieżące zadanie, otwarte pytanie systemu, ostatnie wyniki ponumerowane jak na ekranie: „1. TRW, 2. Bosch, 3. Toyota — oryginał”), 3 ostatnie tury i bieżąca wypowiedź.
- **Wyjście:** tylko wywołania funkcji (temperatura 0). Gemini **nie pisze treści odpowiedzi** — tę składa menedżer dialogu z szablonów i danych z bazy (p. 7).
- **Walidacja:** argumenty są sprawdzane schematem z `intencje.json` (typy, wartości, wzorce). Niepoprawne wywołanie → jedno ponowienie z opisem błędu, potem obsługa jak niezrozumienie (p. 8).
- **Bez Gemini** (deterministycznie, szybciej i taniej):
  - wpisany tekst, który jest samym numerem katalogowym, numerem zamówienia albo VIN-em (wyrażenia regularne) — R2, krok 3;
  - skan VIN z aplikacji (dane strukturalne) — R5, krok 2;
  - dotknięcie podpowiedzi, karty lub przycisku w arkuszu — znana akcja.

---

## 4. Stan dialogu (rama)

Stan jest przechowywany na serwerze (etap 1, p. 8, zasada 2) jako rama rozmowy. Przykład po kroku 4 rozmowy R1:

```json
{
  "konto": {"typ": "warsztat", "ceny_w_mowie": "netto", "magazyn": "Wrocław", "odbior_domyslny": "odbior_osobisty"},
  "pojazd": {
    "marka": "Toyota", "model": "Corolla", "rocznik": 2017, "generacja": "E18", "silnik": "1.6 benzyna",
    "pewnosc": {"model": "pewny", "rocznik": "pewny", "silnik": "pewny"}, "zrodlo": "rozmowa"
  },
  "zadanie": {
    "typ": "szukaj_czesci", "kategoria": "klocki hamulcowe", "os": "przednia",
    "pytania_zadane": ["os"], "etap": "wyniki"
  },
  "stos_zadan": [],
  "wyniki": {
    "pozycje": [
      {"nr": 1, "producent": "TRW", "numer": "GDB4176", "netto": 121.87, "dostepnosc": "od_reki"},
      {"nr": 2, "producent": "Bosch", "numer": "0 986 494 863", "netto": 154.39, "dostepnosc": "od_reki"},
      {"nr": 3, "producent": "Toyota", "numer": "04465-02220", "netto": 186.91, "oryginal": true}
    ],
    "pokazane": 3, "wszystkich": 5
  },
  "otwarte_pytanie": {"typ": "wybor_pozycji", "akt": "OFERTA"},
  "koszyk": [],
  "liczniki": {"niezrozumienia": {}, "frustracja": 0},
  "emocje": [{"tura": 3, "emocja": "brak", "pewnosc": 90}, {"tura": 4, "emocja": "brak", "pewnosc": 92}],
  "ostatnia_odpowiedz": {"akt": "OFERTA", "przerwana": false}
}
```

Zasady:

- **Pojazd przechodzi między zadaniami** („a tarcze?” po klockach dotyczy tej samej Corolli) i jest widoczny w nagłówku rozmowy jako chip z ołówkiem do edycji. Nowy pojazd w wypowiedzi zastępuje poprzedni i zeruje zadanie.
- **Stos zadań:** nowe zadanie w trakcie zbierania parametrów odkłada bieżące; po jego zakończeniu asystent proponuje powrót („Wracamy do klocków do Corolli?”).
- **Odwołania** („ten drugi”, „ten od Boscha”, „najtańszy”, „oryginał”) są rozwiązywane po liście `wyniki` w kolejności z ekranu.
- **Otwarte pytanie** określa, jak interpretować krótkie odpowiedzi („tak”, „nie”, „przednia”). Bez otwartego pytania samo „tak” prowadzi do pytania „Co mam zrobić?” zamiast zgadywania.
- **Ważność:** rama bieżącego zadania wygasa po 2 godzinach bezczynności; historia rozmów (transkrypcje bez audio) jest przechowywana 30 dni.
- **Dziennik tury (WF-18)** ma tę samą strukturę co kroki w scenariuszach: wypowiedź (kanał, pewność), wywołanie funkcji z emocją, zapytanie do bazy, decyzja menedżera, odpowiedź (ekran i mowa) oraz czasy etapów z p. 1.2.

---

## 5. Akty dialogowe systemu

Menedżer dialogu wybiera jeden akt główny na turę (czasem z modyfikatorem emocji, p. 9). Każdy akt ma szablon w dwóch postaciach: ekranowej i mówionej.

| Akt | Kiedy | Przykład (mowa) | Ekran | Scenariusz |
| --- | --- | --- | --- | --- |
| POWITANIE | początek rozmowy | „Cześć! Powiedz, jakiej części szukasz i do jakiego auta.” | podpowiedzi z innymi zadaniami | R1 |
| DOPYTAJ(parametr) | brak parametru dzielącego wyniki | „Na przednią czy na tylną oś?” | podpowiedzi: wartości z bazy | R1, R5, R6 |
| POTWIERDZ_JAWNIE | parametr niepewny (p. 6.3) | „Filtr kabinowy do Lexusa gie-es z dwa tysiące trzeciego roku — zgadza się?” | chip pojazdu „(do potwierdzenia)”, Tak / Nie | R3 |
| OFERTA | komplet parametrów, są wyniki | „…oryginał i cztery zamienniki. Najtańszy od ręki — te-er-wu, … Który bierzesz?” | do 3 kart + „Pokaż jeszcze N” | R1, R2, R3, R5 |
| BRAK_WYNIKOW | 0 pozycji | „Do Corolli z tego rocznika nie ma tego filtra w ofercie. Mogę przekazać zapytanie konsultantowi — przekazać?” | wskazówka, co zmienić | — |
| SZCZEGOLY | pytanie o jedną pozycję | „Bosch jest od ręki, trzy komplety.” | karta wyróżniona | — |
| POROWNANIE | 2–3 pozycje | „Oba pasują do twojej Corolli — te-er-wu ma numer zgodny z oryginałem…” | tabela porównania | R1 |
| INFORMUJ(koszyk) | dodanie do koszyka | „Dodane: dwa filtry kabinowe. W koszyku … Coś jeszcze?” | plakietka koszyka | R2, R5 |
| PODSUMUJ_ZAMOWIENIE | `zamow` | „Komplet klocków te-er-wu do Corolli, … odbiór dziś po piętnastej we Wrocławiu. Zamawiam?” | arkusz „Potwierdź zamówienie” | R1 |
| ZAMOWIENIE_PRZYJETE | potwierdzenie zamówienia | „Zamówienie przyjęte, numer pięć-jeden-trzy-zero-dwa.” | plakietka zamówień | R1 |
| STATUS | `status_zamowienia` | „Zamówienie cztery-osiem-dwa-jeden-sześć … jest w drodze, gotowe jutro do dwunastej.” | — | R4 |
| POPROS_O_POWTORZENIE | niezrozumienie, numer niepełny | „Nie słyszę całego numeru. Powtórz go powoli, grupami cyfr.” | — | R2 |
| PROPONUJ_TEKST | druga nieudana próba dla kodu | „Numer wciąż jest niepełny. Wpisz go, proszę — klawiatura jest już otwarta.” | klawiatura, pole z rozpoznanym fragmentem | R2 |
| ODMOWA_ZAKRES | `poza_zakresem` | „Obsługuję tylko części do Toyoty i Lexusa. Szukasz czegoś do takiego auta?” | — | R6 |
| PROPONUJ_KONSULTANTA | frustracja ≥ 2, sprawa poza zakresem | „Mogę przekazać sprawę konsultantowi — sprawdzi dostawę i oddzwoni. Przekazać?” | Tak / Nie | R4, R6 |
| PRZEKAZANIE | zgoda lub wyraźna prośba | „Przekazane. Konsultant oddzwoni w ciągu piętnastu minut.” | karta zgłoszenia | R4 |
| POMOC | `pomoc` | „Szukam części do Toyoty i Lexusa, sprawdzam ceny, stany i zamówienia. Powiedz na przykład: klocki do Yarisa z dwa tysiące dziewiętnastego.” | podpowiedzi | — |
| BLAD_USLUGI | awaria usługi (p. 8) | „Nie mogę teraz sprawdzić stanów. Spróbuj za chwilę.” | baner | — |
| POZEGNANIE | `grzecznosc` | „Dzięki, do usłyszenia.” | — | — |

---

## 6. Przebieg dialogu

### 6.1. Diagram przebiegu zadania

```mermaid
stateDiagram-v2
    state "Otwarta rozmowa" as Open
    state "Zbieranie parametrów" as Collect
    state "Potwierdzenie jawne" as Confirm
    state "Wyniki na ekranie" as Results
    state "Koszyk" as Cart
    state "Podsumowanie zamówienia" as Summary
    state "Zamówienie przyjęte" as Placed
    state "Propozycja konsultanta" as Offer
    state "Przekazanie" as Handoff
    [*] --> Open
    Open --> Collect: szukaj_czesci, sprawdz_numer, identyfikuj_vin
    Collect --> Collect: DOPYTAJ, najwyżej 3 pytania
    Collect --> Confirm: parametr niepewny
    Confirm --> Collect: odrzuc z poprawką
    Confirm --> Results: potwierdz
    Collect --> Results: komplet parametrów
    Results --> Results: szczegoly, porownaj, pokaz_wiecej
    Results --> Cart: dodaj_do_koszyka
    Results --> Summary: zamow
    Cart --> Summary: zamow koszyk
    Summary --> Placed: potwierdz głosem lub przyciskiem
    Summary --> Results: odrzuc lub Zmień
    Placed --> Open
    Cart --> Open
    Open --> Open: status_zamowienia, pomoc, grzecznosc
    Open --> Offer: frustracja 2 lub sprawa poza zakresem
    Results --> Offer: frustracja 2
    Offer --> Handoff: potwierdz
    Offer --> Open: odrzuc
    Open --> Handoff: konsultant
    Handoff --> Open
```

W każdym stanie działają też `anuluj` (powrót do otwartej rozmowy lub poprzedniego zadania ze stosu), `powtorz` (ostatnia odpowiedź, w mowie bez zmian) i `poza_zakresem`.

### 6.2. Polityka doprecyzowania (WF-04)

1. Argumenty z wywołania funkcji są łączone z ramą (poprawka nadpisuje wartość).
2. Baza zwraca kandydatów dla znanych parametrów.
3. Jeśli kandydatów jest 0 → BRAK_WYNIKOW. Jeśli wszystkie pasują jednakowo albo jest ich ≤ 3 → OFERTA.
4. W przeciwnym razie system pyta o **parametr, który najmocniej dzieli kandydatów**, a przy remisie stosuje kolejność: **oś → strona → rocznik/generacja → silnik**. Najpierw są parametry, które użytkownik zna na pewno (patrzy na auto), na końcu silnik, którego klient indywidualny często nie zna.
5. Podpowiedzi pokazują **tylko wartości obecne w bazie** dla tych kandydatów (R6: „1.0 / 1.5 / 1.5 hybryda”), co skraca odpowiedź i wyklucza wartości bez wyników.
6. Odpowiedź z nadmiarem informacji jest przyjmowana: „Na przód. Silnik jeden sześć benzyna.” wypełnia oba parametry i pytanie o silnik odpada (R1).
7. „Nie wiem” → propozycja VIN (skan) albo pokazanie wyników z podpowiedziami-filtrami.
8. **Najwyżej 3 pytania** w jednym zadaniu — potem wyniki z filtrami zamiast kolejnych pytań.

### 6.3. Polityka potwierdzeń (WF-05)

| Sytuacja | Potwierdzenie | Przykład |
| --- | --- | --- |
| parametry pewne (dokładne dopasowanie, wysoka pewność rozpoznania) | **niejawne** — parametry powtórzone w odpowiedzi | „Klocki na przód do Corolli jeden sześć: …” (R1) |
| model z listy par mylonych przez ASR (IS / GS / ES), podany głosem | **jawne, przed wyszukaniem** | „…do Lexusa gie-es z dwa tysiące trzeciego roku — zgadza się?” (R3) |
| dopasowanie przybliżone nazwy lub numeru | **jawne z wyborem** | „Chodzi o Corollę czy o Corollę Verso?” |
| numer katalogowy podany głosem i znaleziony | niejawne — numer przeczytany w odpowiedzi | R2, krok 3 |
| wartość podana jako poprawka | brak — wartość pewna | R3, krok 2 |
| dodanie do koszyka, porównanie, szczegóły | brak — akcje odwracalne | R2, krok 4 |
| **zamówienie** | **zawsze jawne**: arkusz z pozycjami, sumą netto/brutto i odbiorem + „tak, zamawiam” albo przycisk | R1, kroki 6–7 |
| przekazanie konsultantowi | pytanie, chyba że użytkownik sam o to prosi | R4 |
| wyczyszczenie koszyka, „zacznijmy od nowa” | jawne | „Wyczyścić koszyk z dwóch pozycji?” |

Zamówienie wymaga potwierdzenia w turze bezpośrednio po podsumowaniu. Jeśli w międzyczasie zmieni się cena lub stan, arkusz pokazuje nową wartość i pyta ponownie. Pozycja jest wstępnie rezerwowana na 10 minut.

### 6.4. Wiele intencji i zmiana tematu

- Kilka próśb w jednej wypowiedzi daje kilka wywołań funkcji, które są wykonywane **po kolei**. „Nie, później. Sprawdź świece do Yarisa z 2019.” najpierw zamyka propozycję konsultanta (`odrzuc`), a potem otwiera nowe zadanie (`szukaj_czesci`) — R6, krok 4.
- Jeśli pierwsze zadanie wymaga pytania, drugie trafia na stos i asystent wraca do niego po zakończeniu pierwszego.
- Zmiana tematu w trakcie zbierania parametrów odkłada bieżące zadanie na stos; nie trzeba go anulować.

---

## 7. Postać wypowiedzi: ekran i mowa

### 7.1. Szablony

Ten sam akt ma dwa teksty: **ekranowy** (cyfry, skróty, numery) i **mówiony** (wszystko słownie, bez cyfr i skrótów — WF-16). Przykład dla OFERTY (R1, krok 4):

| | Treść |
| --- | --- |
| Szablon | `{kategoria} na {os} do {model} {silnik}: {liczba_opis}. Najtańszy od ręki — {producent}, {cena}. {pytanie_wyboru}` |
| Ekran | Klocki na przednią oś do Corolli 1.6 benzyna — oryginał i 4 zamienniki. Najtańszy od ręki: TRW, 121,87 zł netto. Który bierzesz? |
| Mowa | Klocki na przód do Corolli jeden sześć: oryginał i cztery zamienniki. Najtańszy od ręki — te-er-wu, sto dwadzieścia jeden złotych osiemdziesiąt siedem groszy netto. Który bierzesz? |

Zasady treści:

- W mowie podaje się **jedną pozycję** (najtańszą dostępną od ręki albo jedyną pasującą) i liczbę pozostałych. Karty pokazują do 3 pozycji: oryginał i zamienniki (WF-07), a reszta jest pod „Pokaż jeszcze N”.
- **Ceny w mowie** zależą od konta: **netto dla warsztatu, brutto dla klienta indywidualnego** (R5). Na ekranie zawsze widać obie.
- Różnice cen w mowie są zaokrąglane w dół ze słowem „ponad” („tańszy o ponad sześćdziesiąt pięć złotych”), a na ekranie są dokładne.
- Numery zamienników (np. GDB4176) są tylko na ekranie — w mowie pada nazwa producenta. Numery OE i numery zamówień są czytane, gdy użytkownik je podał lub gdy są potrzebne do potwierdzenia.
- Szablony mają w miejscach na liczby **przypadek gramatyczny** (np. `{rok:dopełniacz}` → „z dwa tysiące trzeciego roku”, `{dni:dopełniacz}` → „do czternastu dni”).

### 7.2. Normalizacja do postaci mówionej (WF-16)

| Typ | Ekran | Mowa |
| --- | --- | --- |
| cena | 121,87 zł | sto dwadzieścia jeden złotych osiemdziesiąt siedem groszy |
| cena okrągła | 30,00 zł | trzydzieści złotych |
| różnica cen | 65,04 zł | ponad sześćdziesiąt pięć złotych |
| numer OE | 87139-50100 | osiem-siedem-jeden-trzy-dziewięć, pięć-zero-jeden-zero-zero (grupami jak na ekranie) |
| numer zamówienia | 51302 | pięć-jeden-trzy-zero-dwa |
| godzina | 15:00, do 12:00 | po piętnastej, do dwunastej |
| rok | z 2003 roku | z dwa tysiące trzeciego roku |
| data | 2.12 | drugiego grudnia |
| silnik | 1.6 benzyna | jeden sześć benzyna |
| ilość i jednostka | 2 szt., 1 kpl. | dwie sztuki, komplet |
| lepkość oleju | 5W40 | pięć wu czterdzieści |
| skróty | zł, szt., kpl., nr, godz., ul. | złotych, sztuk, komplet, numer, godzina, ulica |
| okres | 14 dni | czternastu dni |

### 7.3. Słownik wymowy

Nazwy, które synteza mowy czyta niepoprawnie albo niejednoznacznie (ćwiczenie 2: najwięcej błędów w skrótach i nazwach własnych), są zamieniane według słownika przed wysłaniem do TTS:

| Zapis | Mowa | | Zapis | Mowa |
| --- | --- | --- | --- | --- |
| TRW | te-er-wu | | IS / GS / ES | i-es / gie-es / e-es |
| KYB | ka-y-be | | C-HR | ce-ha-er |
| AISIN | ajsin | | D-4D | de cztery de |
| MANN-FILTER | man filter | | VVT-i | wu-wu-te-i |
| Bosch | bosz | | VIN | win |
| Lexus | leksus | | OE | o-e |

Słownik zostanie sprawdzony odsłuchem w etapie 3 (metodą z ćwiczenia 2) i będzie uzupełniany na podstawie dziennika rozmów.

### 7.4. Walidacja wypowiedzi

Program [dialog/sprawdz.py](dialog/sprawdz.py) sprawdza każdy krok scenariuszy:

- wywołania funkcji są zgodne ze schematem z `intencje.json` (typy, wartości, wzorce, wymagane pola, nieznane pola), a emocja jest obecna wszędzie poza ścieżkami bez Gemini;
- tekst mówiony nie zawiera cyfr ani skrótów, ma ≤ 28 słów, najwyżej jeden znak zapytania i żadnych form czasownika z rodzajem („-łem”, „-łam”);
- na ekranie są najwyżej 3 karty i 5 podpowiedzi;
- brutto = netto × 1,23 (zaokrąglenie do grosza), a sumy w arkuszu zgadzają się z pozycjami.

Ten sam zestaw reguł posłuży w etapie 3 do testów automatycznych szablonów odpowiedzi.

---

## 8. Błędy, niejednoznaczności i sytuacje wyjątkowe

### 8.1. Drabina eskalacji

Dla każdego elementu (kod, model, wybór pozycji) system liczy nieudane próby. Licznik zeruje się po udanym kroku.

| Próba | Reakcja | Przykład |
| --- | --- | --- |
| 1. nieudana | prośba o powtórzenie **z instrukcją**, jak mówić | „Nie słyszę całego numeru. Powtórz go powoli, grupami cyfr.” |
| 2. nieudana | **zmiana kanału**: klawiatura (kody, VIN), skaner VIN, wybór dotykiem z podpowiedzi lub kart | „Numer wciąż jest niepełny. Wpisz go, proszę — klawiatura jest już otwarta.” |
| 3. nieudana lub frustracja ≥ 2 | **propozycja konsultanta** | „Mogę przekazać sprawę konsultantowi. Przekazać?” |

Ta sama prośba nie jest powtarzana dwa razy tymi samymi słowami. Fragment rozpoznany przy poprzednich próbach jest wstawiany do pola tekstowego (R2: „87139-501”), żeby użytkownik tylko go dokończył.

### 8.2. Katalog sytuacji

| # | Sytuacja | Jak wykrywana | Reakcja systemu |
| --- | --- | --- | --- |
| 1 | Cisza po dotknięciu mikrofonu | brak mowy przez 8 s | nasłuch zamyka się bez komunikatu głosowego; na ekranie: „Nic nie słychać — dotknij i mów albo napisz.” |
| 2 | Niezrozumiała wypowiedź, hałas | niska pewność ASR, wynik niespójny (p. 8.3), Gemini zwraca `numer_niepelny` | drabina eskalacji (p. 8.1); WN-05 |
| 3 | Numer katalogowy, VIN lub numer zamówienia urwany albo w złym formacie | reguła formatu przed Gemini | drabina eskalacji; po 2. próbie klawiatura (R2) |
| 4 | Model niejednoznaczny lub mylony przez ASR | lista par mylonych, dopasowanie przybliżone | potwierdzenie jawne lub wybór z podpowiedzi (R3) |
| 5 | Inna marka | `poza_zakresem(inna_marka)` | ODMOWA_ZAKRES z tym, co asystent może zrobić (R6) |
| 6 | Parametry sprzeczne (rocznik spoza produkcji modelu, silnik niewystępujący w generacji) | walidacja w bazie | informacja o zakresie z bazy + pytanie: „Corolla E18 była produkowana w latach 2013–2019. Z którego roku jest auto?” — na ekranie, w mowie słownie |
| 7 | Brak wyników | 0 pozycji w bazie | BRAK_WYNIKOW: powód + propozycja (inna kategoria, zapytanie do konsultanta) |
| 8 | Brak na stanie | stan = 0 | termin z magazynu centralnego lub od dostawcy + zamiennik dostępny od ręki, jeśli jest |
| 9 | Ilość ponad stan | ilość > stan | „Od ręki są trzy komplety, pozostałe dwa jutro. Zamówić tak?” |
| 10 | Odwołanie bez wyników na ekranie („ten drugi”) | brak listy `wyniki` lub numer poza listą | „Którą część masz na myśli?” + ostatnie karty |
| 11 | Samo „tak” lub „nie” bez otwartego pytania | `potwierdz`/`odrzuc` bez `otwarte_pytanie` | „Co mam zrobić?” + podpowiedzi |
| 12 | Kilka intencji naraz, zmiana tematu | kilka wywołań funkcji, nowe zadanie w trakcie | kolejne wykonanie, stos zadań (p. 6.4, R6) |
| 13 | Autokorekta w wypowiedzi („5W30, to znaczy 5W40”) | opis parametru w deklaracji | brana jest wartość ostatnia |
| 14 | Przerwanie odpowiedzi (barge-in) | dotknięcie mikrofonu lub przycisku słuchawki w trakcie mowy | synteza zatrzymana od razu, tekst zostaje na ekranie, nowa wypowiedź interpretowana w kontekście przerwanej (R1, krok 5) |
| 15 | Użytkownik odchodzi w trakcie zadania | brak tury | rama ważna 2 godziny; po powrocie chip pojazdu i ostatnie karty są na ekranie |
| 16 | Utrata sieci | brak połączenia z serwerem | baner, mikrofon wyłączony, tekst do kolejki, wysłanie po powrocie (R6, kroki 3–4); WN-11 |
| 17 | Błąd lub przekroczenie czasu Speech-to-Text | błąd API, > 3 s bez wyniku | jedno ponowienie, potem komunikat i klawiatura |
| 18 | Błąd lub przekroczenie czasu Gemini, niepoprawne wywołanie funkcji | błąd API, > 3 s, walidacja schematu | jedno ponowienie z opisem błędu; potem reguły (numer, VIN, „tak/nie”) albo „Nie rozumiem — powiedz inaczej albo wybierz:” + podpowiedzi |
| 19 | Błąd Text-to-Speech | błąd API | odpowiedź tylko tekstem, ikona „bez dźwięku” w dymku |
| 20 | Błąd bazy | błąd zapytania | BLAD_USLUGI — bez żadnych liczb z pamięci modelu (WN-03) |
| 21 | Zmiana ceny lub stanu przed potwierdzeniem zamówienia | ponowne sprawdzenie w chwili potwierdzenia | arkusz z nową wartością i ponowne pytanie |
| 22 | Prośba o konsultanta poza godzinami pracy | kalendarz konsultantów | zgłoszenie z oddzwonieniem następnego dnia roboczego, termin podany w odpowiedzi |
| 23 | Wulgaryzmy, obraźliwe słowa | emocja `złość` | jak przy złości (p. 9); bez pouczania |
| 24 | Pytanie o zmianę złożonego zamówienia, reklamację, płatności | `poza_zakresem` | ODMOWA_ZAKRES z propozycją konsultanta (R6, krok 2) |

### 8.3. Sygnały pewności

O tym, czy wypowiedź jest pewna, decyduje kilka sygnałów, a nie jeden:

1. **pewność rozpoznania** z Speech-to-Text, jeśli model ją zwraca (do sprawdzenia dla Chirp 3 — p. 14);
2. **zgodność z formatem** (numer OE, VIN, numer zamówienia);
3. **dopasowanie do bazy** (dokładne / przybliżone / brak);
4. **lista par mylonych** (z ćwiczenia 1, uzupełniana z dziennika rozmów);
5. flaga `numer_niepelny` z Gemini.

Wartość jest pewna, gdy żaden sygnał nie wskazuje problemu. W przeciwnym razie system stosuje potwierdzenie jawne albo drabinę eskalacji.

---

## 9. Reakcja na emocje (WF-12)

| Emocja (ćw. 3) | Jak zmienia się odpowiedź | Czego unikać | Scenariusz |
| --- | --- | --- | --- |
| **złość** (w tym frustracja) | konkret na początku, krócej; najwyżej jedno krótkie przeproszenie, gdy przyczyna leży po stronie hurtowni; licznik frustracji +1 | nazywania emocji, tłumaczenia się, żartów | R4, krok 1 |
| **ironia** | traktowana jak skarga, nie pochwała; licznik frustracji +1 | dosłownego odczytania („Dziękuję!”) | R4, krok 2 |
| **strach** (niepewność) | zapewnienie, że dobór będzie jednoznaczny, uzasadnienie dopasowania (zgodny numer OE, wersja silnika), propozycja VIN, informacja o zwrocie | bagatelizowania („spokojnie”) | R5 |
| **smutek** | krótkie zrozumienie i konkret, np. najszybszy termin | rozbudowanego współczucia | — |
| **radość** | bez zmian, krótkie domknięcie i następny krok | przesadnego entuzjazmu | R5, krok 3 |
| **brak** | bez zmian | — | — |

Zasady:

- Emocja **nie jest pokazywana użytkownikowi** — trafia tylko do ramy, dziennika i zgłoszenia dla konsultanta.
- Przy pewności emocji < 60 zmienia się tylko ton, a licznik frustracji nie rośnie (SU-09, przebieg 1b).
- **Licznik frustracji = 2 dla tego samego problemu → propozycja konsultanta** (pytanie, nigdy automatyczne przekazanie). Licznik zeruje się po zakończonym zadaniu.
- Emocja jest oceniana z uwzględnieniem kilku poprzednich wypowiedzi (opis parametru `emocja`), bo ironia i frustracja często wynikają z kontekstu.

---

## 10. Przekazanie konsultantowi (WF-13)

- **Kiedy:** wyraźna prośba (`konsultant`) → od razu; frustracja = 2 lub temat obsługiwany tylko przez człowieka (zmiana złożonego zamówienia, reklamacja) → propozycja i przekazanie po zgodzie.
- **Zgłoszenie** zawiera: konto, pojazd, części i koszyk, numer zamówienia, streszczenie problemu (generowane przez Gemini i oznaczone jako automatyczne), pełną transkrypcję oraz przebieg emocji. Przebieg emocji widzi tylko konsultant.
- **Użytkownik** dostaje kartę zgłoszenia z numerem i terminem oddzwonienia (R4, krok 3). Rozmowa z asystentem pozostaje otwarta.
- Poza godzinami pracy konsultantów: oddzwonienie następnego dnia roboczego, z terminem podanym w odpowiedzi.

---

## 11. Makieta interfejsu

Makieta to strona HTML bez zależności i bez połączenia z modelami — wystarczy otworzyć [makieta/index.html](makieta/index.html) w przeglądarce. Rozmowy są odtwarzane krok po kroku z danych w [makieta/scenariusze.js](makieta/scenariusze.js) (prototyp „Czarnoksiężnik z Oz”). Te same dane generują [scenariusze-rozmow.md](scenariusze-rozmow.md), więc makieta i dokument są zawsze zgodne.

Układ strony: po lewej lista rozmów R1–R6 i ekranów, w środku telefon z aplikacją, po prawej szczegóły bieżącego kroku (wypowiedź, wywołanie funkcji Gemini z emocją, baza, decyzja menedżera dialogu, tekst dla syntezy mowy). Sterowanie: przyciski lub strzałki ← → (kroki) i ↑ ↓ (rozmowy). Adres z parametrami (np. `index.html?s=R1&k=4`) otwiera konkretny krok.

![Makieta — widok całości](makieta/zrzuty/makieta-pelna.png)

### 11.1. Ekrany i stany

<table>
<tr>
<td align="center"><img src="makieta/zrzuty/r1-1-powitanie.png" width="200"><br>Powitanie i podpowiedzi</td>
<td align="center"><img src="makieta/zrzuty/r1-2-slucha.png" width="200"><br>Nasłuch z wynikiem częściowym</td>
<td align="center"><img src="makieta/zrzuty/r1-4-oferta.png" width="200"><br>Oferta: 3 karty i chip pojazdu</td>
<td align="center"><img src="makieta/zrzuty/r1-5-porownanie.png" width="200"><br>Przerwanie i porównanie</td>
</tr>
<tr>
<td align="center"><img src="makieta/zrzuty/r1-6-potwierdzenie.png" width="200"><br>Arkusz potwierdzenia zamówienia</td>
<td align="center"><img src="makieta/zrzuty/r2-2-tryb-tekstowy.png" width="200"><br>Przejście na tekst po 2 próbach</td>
<td align="center"><img src="makieta/zrzuty/r3-1-potwierdzenie-modelu.png" width="200"><br>Potwierdzenie jawne modelu</td>
<td align="center"><img src="makieta/zrzuty/r4-3-konsultant.png" width="200"><br>Przekazanie konsultantowi</td>
</tr>
<tr>
<td align="center"><img src="makieta/zrzuty/r5-2-vin.png" width="200"><br>Skan VIN, konto klienta (brutto)</td>
<td align="center"><img src="makieta/zrzuty/r6-3-offline.png" width="200"><br>Brak sieci: kolejka</td>
<td align="center"><img src="makieta/zrzuty/ekran-zamowienia.png" width="200"><br>Zamówienia (WF-20)</td>
<td align="center"><img src="makieta/zrzuty/ekran-konto.png" width="200"><br>Konto i ustawienia</td>
</tr>
</table>

### 11.2. Elementy interfejsu

| Element | Rola | Wymaganie |
| --- | --- | --- |
| Przycisk mikrofonu (64 px, prawy dolny róg) | dotknij i mów; w trakcie mowy asystenta obramowany = „przerwij”; offline wyłączony | WF-01, WF-17, WN-09 (praca jedną ręką) |
| Panel „Słucham” | fala dźwięku, wynik częściowy, przycisk stop | WF-01 |
| Pole tekstowe | ten sam dialog tekstem; w trybie kodu otwiera się z rozpoznanym fragmentem | WF-01, SU-12 |
| Chip pojazdu w nagłówku | bieżący pojazd z ramy, „(do potwierdzenia)” przy niepewności, ołówek = edycja | WF-05 |
| Dymki z metadanymi | kanał (głos, tekst, skan), hałas, przerwanie, „czeka na połączenie”; u asystenta „mówię…” / „odpowiedź głosowa” | WF-15 |
| Karty części | producent, oryginał/zamiennik, numer, netto i brutto, dostępność (kolor), termin, „+ Koszyk” | WF-07, WF-15 |
| „Pokaż jeszcze N” | dalsze wyniki bez wydłużania mowy | WF-07 |
| Tabela porównania | atrybuty z bazy obok siebie | WF-08 |
| Podpowiedzi (chipy) | odpowiedzi na bieżące pytanie, tylko wartości z bazy | WF-04 |
| Arkusz „Potwierdź zamówienie” | pozycje, suma netto/brutto, odbiór, „Zmień” / „Zamawiam”, „albo powiedz…” | WF-09 |
| Karta zgłoszenia | numer i termin oddzwonienia | WF-13 |
| Banery | brak sieci / połączenie przywrócone | WN-11 |
| Dolna nawigacja | Rozmowa, Koszyk, Zamówienia, Konto (z plakietkami) | WF-19, WF-20 |
| Ustawienia konta | ceny w mowie (netto/brutto), tryb mikrofonu, przycisk słuchawki, odpowiedzi głosowe, głos, historia | WF-19, WN-07 |

Ceny, stany, numery i VIN-y w makiecie są ilustracyjne (D4: własna baza demonstracyjna).

---

## 12. Scenariusze rozmów

Sześć rozmów obejmuje wszystkie scenariusze użycia SU-01…SU-12 z etapu 1. Pełny zapis każdego kroku (wypowiedź, wywołanie funkcji, baza, decyzja, mowa i ekran) jest w [scenariusze-rozmow.md](scenariusze-rozmow.md).

| Rozmowa | Scenariusze użycia | Co sprawdza w projekcie dialogu |
| --- | --- | --- |
| R1. Klocki do Corolli | SU-01, 02, 04, 05 | doprecyzowanie, odpowiedź z nadmiarem, potwierdzenie niejawne, przerwanie, porównanie, zamówienie z potwierdzeniem jawnym |
| R2. Numer w hałasie | SU-03, 12 | drabina eskalacji dla kodu, tryb tekstowy, ścieżka bez Gemini, koszyk |
| R3. Lexus IS czy GS | SU-01, 08 | para mylona przez ASR, potwierdzenie jawne, korekta jednego parametru |
| R4. Status, złość i ironia | SU-06, 09 | modyfikator złości, ironia jako skarga, licznik frustracji, przekazanie |
| R5. Niepewny klient, VIN | SU-10, 07 | modyfikator niepokoju, skan VIN, ceny brutto dla konta klienta |
| R6. Spoza zakresu, offline | SU-11, 12 | inna marka, temat tylko dla konsultanta, kolejka offline, dwie intencje w jednej wypowiedzi |

Wypowiedzi użytkownika pochodzą częściowo z naszych zbiorów z ćwiczeń 1–3 (np. Lexus IS z 2003 roku, złość o amortyzatory KYB, ironia „Brawo…”, pytanie o zmianę adresu dostawy). Walidator (p. 7.4) przechodzi bez błędów: 19 intencji, 6 rozmów, 23 kroki, 12 intencji użytych w scenariuszach.

---

## 13. Pokrycie wymagań

| Wymaganie | Gdzie w projekcie | Rozmowy |
| --- | --- | --- |
| WF-01 głos i tekst, wyniki częściowe | 1.1, 1.3, 11.2 | R1, R2 |
| WF-02 intencje | 3.1 | wszystkie |
| WF-03 parametry z form odmienionych | 3.2 | R1, R3, R5 |
| WF-04 jedno pytanie doprecyzowujące | 6.2 | R1, R5, R6 |
| WF-05 potwierdzenie i korekta | 6.3 | R1, R3 |
| WF-06 dopasowanie z tolerancją błędów | 3.2, 8.3 | R2, R3 |
| WF-07 oryginał i do 3 zamienników | 7.1 | R1, R3, R5 |
| WF-08 porównanie | 5 | R1 |
| WF-09 zamówienie z potwierdzeniem | 6.3 | R1 |
| WF-10 status zamówienia | 5 | R4 |
| WF-11 VIN | 3.2, 3.4 | R5 |
| WF-12 emocje | 3.3, 9 | R4, R5 |
| WF-13 konsultant | 10 | R4, R6 |
| WF-14 spoza zakresu | 8.2 | R6 |
| WF-15 mowa, tekst i karty | 1.1, 7.1, 11.2 | wszystkie |
| WF-16 postać mówiona | 7.2, 7.3, 7.4 | wszystkie (walidator) |
| WF-17 przerwanie odpowiedzi | 1.3, 8.2 | R1 |
| WF-18 dziennik rozmowy | 4 | struktura kroków scenariuszy |
| WF-19 konta | 7.1 (ceny wg konta), 11.2 | R5 (klient), pozostałe (warsztat) |
| WF-20 ekrany poza dialogiem | 11.1 | ekrany Koszyk, Zamówienia, Konto |

---

## 14. Doprecyzowania względem etapu 1 i kwestie otwarte

Doprecyzowania wynikające z projektu dialogu:

1. **WF-05:** potwierdzenie przed wyszukaniem jest **niejawne** (parametry powtórzone w odpowiedzi), gdy parametry są pewne. Jawne potwierdzenie dotyczy tylko par mylonych, dopasowań przybliżonych i — zawsze — zamówień. Jawne potwierdzanie każdego wyszukania podwoiłoby liczbę tur i czas (WN-01).
2. **Rola Gemini:** model zwraca tylko wywołania funkcji (intencja, parametry, emocja). Treść odpowiedzi składa menedżer dialogu z szablonów (w etapie 1, p. 4.4, model miał też zwracać treść odpowiedzi). To jedno wywołanie modelu na turę i pełna kontrola nad liczbami (WN-03, WF-16).
3. **WF-11:** cyfra kontrolna i rok modelowy w VIN nie są obowiązkowe w UE — ich niezgodność daje ostrzeżenie, a nie odrzucenie; model i silnik ustala baza po prefiksie VIN.
4. **Ceny w mowie:** netto dla konta warsztatu, brutto dla klienta indywidualnego; na ekranie zawsze obie (WF-07).
5. **Formy bez rodzaju** w wypowiedziach asystenta (głos żeński, nazwa bez rodzaju) — reguła w walidatorze. Przykład w SU-09 został odpowiednio poprawiony.
6. **Emocje nie są pokazywane użytkownikowi** — tylko konsultantowi w zgłoszeniu.

Kwestie otwarte, do wykonania na początku etapu 3:

| Kwestia | Dlaczego ważna | Jak rozstrzygnąć |
| --- | --- | --- |
| Gemini Live API (D8) | alternatywa dla łańcucha ASR → Gemini → TTS; projekt dialogu zakłada łańcuch | pomiar czasu reakcji i kontroli wymowy liczb na wypowiedziach ze scenariuszy; porównanie kosztu |
| Pewność rozpoznania w Chirp 3 | sygnał nr 1 w p. 8.3 | sprawdzenie, czy API zwraca pewność dla Chirp 3; jeśli nie — pozostałe sygnały |
| Rozliczanie usług ze środków na koncie (etap 1, p. 11.3) | każda usługa musi korzystać ze środków projektu | jedno wywołanie każdej usługi i sprawdzenie w raporcie rozliczeń |
| Trafność wywołań funkcji i wariant modelu (D3) | jakość rozumienia na naszych intencjach | test deklaracji z `intencje.json` na wypowiedziach z ćwiczeń 1–3 i ze scenariuszy |
| Dotknij i mów na Androidzie | czas do aktywnego mikrofonu, przycisk słuchawki Bluetooth, przerwanie syntezy | prototyp aplikacji i pomiar na telefonie |
| Słownik wymowy | poprawność nazw producentów i modeli | odsłuch jak w ćwiczeniu 2 |
