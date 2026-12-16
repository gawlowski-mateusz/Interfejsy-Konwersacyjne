# Scenariusze użycia — lista wstępna

**Projekt:** głosowy asystent hurtowni części samochodowych Toyota/Lexus
**Powiązany dokument:** [etap-1-koncepcja-i-wymagania.md](etap-1-koncepcja-i-wymagania.md) (wymagania WF/WN)

Dane w przykładowych dialogach (producenci, ceny, stany, terminy, numery) są **ilustracyjne** — pokazują przebieg rozmowy, nie rzeczywistą ofertę. Wypowiedzi użytkownika są wzorowane na naszych tekstach i nagraniach z ćwiczeń 1–3.

Oznaczenia: **U** — użytkownik, **A** — asystent, *[…]* — działanie systemu.

---

## SU-01. Wyszukanie zamienników części dla pojazdu

| | |
| --- | --- |
| **Cel** | otrzymać część oryginalną i zamienniki pasujące do pojazdu |
| **Aktor** | mechanik, klient indywidualny |
| **Warunki początkowe** | rozmowa rozpoczęta; pojazd i część obecne w bazie |
| **Wymagania** | WF-02, WF-03, WF-05, WF-06, WF-07, WF-15, WF-16 |

#### Przebieg główny

1. U podaje część i pojazd (model, rocznik, ewentualnie silnik).
2. A rozpoznaje intencję *wyszukaj zamiennik* i parametry; dopasowuje model do bazy.
3. A potwierdza parametry jednym zdaniem.
4. U potwierdza.
5. A wyszukuje w bazie: część OE, zamienniki, stany, ceny, terminy.
6. A wypowiada najwyżej 3 propozycje (producent, cena brutto, dostępność) i wyświetla wszystkie jako karty na ekranie telefonu.
7. U wybiera pozycję albo prosi o szczegóły / porównanie (→ SU-04) / rezerwację (→ SU-05).

#### Przebiegi alternatywne

- 2a. Brakuje parametru potrzebnego do jednoznacznego wyszukania → SU-02.
- 4a. U poprawia parametr → SU-08.
- 5a. Brak części w magazynie → A podaje najbliższy termin dostawy lub zamiennik dostępny od ręki.
- 5b. Brak pojazdu lub części w bazie → A mówi, czego nie znalazł, i proponuje konsultanta.

#### Przykładowy dialog

> **U:** Poproś o listę zamienników filtra kabinowego do Lexusa IS z dwa tysiące trzeciego roku.
> **A:** Szukam filtra kabinowego do Lexusa IS z 2003 roku — zgadza się?
> **U:** Tak.
> *[wyszukanie w bazie]*
> **A:** Mam oryginał Toyoty i dwa zamienniki. Najtańszy jest filtr firmy X za trzydzieści dziewięć złotych brutto, dostępny od ręki we Wrocławiu. Pełna lista jest na ekranie. Który wybierasz?

---

## SU-02. Doprecyzowanie pojazdu i części

| | |
| --- | --- |
| **Cel** | uzupełnić brakujące lub niejednoznaczne parametry |
| **Aktor** | mechanik, klient indywidualny |
| **Wymagania** | WF-04, WF-06 |

#### Przebieg główny

1. U podaje zapytanie bez części parametrów (np. bez osi, rocznika, wersji silnika).
2. A sprawdza w bazie, które parametry różnicują wynik dla tego pojazdu i części.
3. A zadaje **jedno** pytanie naraz, zaczynając od parametru, który najbardziej zawęża wynik.
4. U odpowiada (pełnym zdaniem lub jednym słowem: „przednią”, „dwa tysiące szesnasty”).
5. Kroki 3–4 powtarzają się, aż wynik jest jednoznaczny; dalej jak SU-01 od kroku 3.

#### Przebiegi alternatywne

- 3a. Model ma kilka bliskich dopasowań („Lexus IS” / „Lexus GS” po błędzie rozpoznania) → A pyta, o który chodzi (WF-06).
- 4a. U nie zna parametru (np. kodu silnika) → A proponuje inny sposób identyfikacji: pojemność i rodzaj paliwa albo VIN (→ SU-07).

#### Przykładowy dialog

> **U:** Szukam klocków hamulcowych do Toyoty Corolli.
> **A:** Na przednią czy na tylną oś?
> **U:** Na przednią.
> **A:** Z którego roku jest Corolla? W 2016 roku zmienia się średnica tarcz.
> **U:** Z szesnastego.

---

## SU-03. Cena i dostępność znanej części

| | |
| --- | --- |
| **Cel** | sprawdzić cenę, stan i termin odbioru części o znanym numerze katalogowym |
| **Aktor** | mechanik, zaopatrzeniowiec |
| **Wymagania** | WF-03, WF-06, WF-07, WF-16 |

#### Przebieg główny

1. U podaje numer katalogowy (OE lub producenta zamiennika) i pyta o cenę / dostępność.
2. A normalizuje numer (cyfry wypowiedziane słownie, myślniki, grupy) i dopasowuje go do bazy z tolerancją pojedynczych błędów.
3. A powtarza numer w postaci mówionej (grupami cyfr) i podaje: cenę netto i brutto, stan, termin odbioru.

#### Przebiegi alternatywne

- 2a. Numer nie pasuje dokładnie, ale istnieje bliski → A pyta: „Czy chodzi o numer …?”.
- 2b. Numer nie istnieje → A prosi o powtórzenie lub podanie pojazdu i części (→ SU-01).

#### Przykładowy dialog

> **U:** Ile kosztuje osiem siedem jeden trzy dziewięć, pięćdziesiąt sto?
> **A:** Numer osiem-siedem-jeden-trzy-dziewięć, pięć-zero-jeden-zero-zero: filtr kabinowy, osiemdziesiąt dziewięć złotych dziewięćdziesiąt groszy netto, sto dziesięć złotych pięćdziesiąt osiem groszy brutto. Na stanie czternaście sztuk, odbiór jeszcze dziś.

---

## SU-04. Porównanie oryginału z zamiennikiem

| | |
| --- | --- |
| **Cel** | zdecydować między częścią oryginalną a zamiennikiem |
| **Aktor** | klient indywidualny |
| **Wymagania** | WF-08 |

#### Przebieg główny

1. Po SU-01 U pyta o różnicę między pozycjami („czy zamiennik jest gorszy?”).
2. A porównuje dane z bazy: producent, cena, dostępność, zgodny numer OE / wersja silnika.
3. A krótko uzasadnia dopasowanie, bez ocen jakości, których nie ma w danych.

#### Przykładowy dialog

> **U:** A czym się różni ten tańszy od oryginału?
> **A:** Oba pasują do twojego auta — zamiennik ma ten sam numer referencyjny co oryginał. Zamiennik jest o pięćdziesiąt złotych tańszy i dostępny od ręki, oryginał będzie jutro.

---

## SU-05. Rezerwacja / złożenie zamówienia

| | |
| --- | --- |
| **Cel** | zarezerwować lub zamówić wybrane części |
| **Aktor** | mechanik, zaopatrzeniowiec |
| **Warunki początkowe** | użytkownik zidentyfikowany (konto warsztatu / numer klienta) |
| **Wymagania** | WF-05, WF-09, WF-16 |

#### Przebieg główny

1. U prosi o rezerwację / zamówienie wybranej pozycji (z SU-01/SU-03).
2. A pyta o ilość i sposób odbioru, jeśli nie zostały podane.
3. A podsumowuje zamówienie: pozycje, ilości, kwotę, termin i miejsce odbioru.
4. U wyraźnie potwierdza („tak, zamawiam”).
5. A zapisuje zamówienie i podaje jego numer.

#### Przebiegi alternatywne

- 4a. U zmienia ilość lub pozycję → A aktualizuje i ponownie podsumowuje.
- 4b. Brak wyraźnego potwierdzenia lub niska pewność rozpoznania → A nie składa zamówienia i pyta ponownie.

#### Przykładowy dialog

> **U:** Zamawiam cztery świece do Avensisa, odbiór osobisty.
> **A:** Cztery świece zapłonowe do Toyoty Avensis, razem dwieście dziewięćdziesiąt dziewięć złotych sześćdziesiąt groszy brutto, odbiór osobisty jutro po czternastej czterdzieści pięć. Potwierdzasz?
> **U:** Tak.
> **A:** Zamówienie przyjęte, numer cztery-osiem-dwa-jeden-sześć.

---

## SU-06. Status zamówienia

| | |
| --- | --- |
| **Cel** | dowiedzieć się, na jakim etapie jest zamówienie |
| **Aktor** | mechanik, zaopatrzeniowiec |
| **Wymagania** | WF-10 |

#### Przebieg główny

1. U pyta o status, podając numer zamówienia (lub „moje ostatnie zamówienie”).
2. A odczytuje status i przewidywany termin z bazy.
3. A podaje status jednym zdaniem; przy opóźnieniu — nowy termin.

#### Przebiegi alternatywne

- 3a. Zamówienie opóźnione, a U jest zdenerwowany → SU-09.

#### Przykładowy dialog

> **U:** Co z zamówieniem na amortyzatory KYB? Miały być wczoraj.
> **A:** Zamówienie cztery-osiem-dwa-jeden-sześć jest w drodze z magazynu centralnego, będzie gotowe do odbioru jutro do dwunastej.

---

## SU-07. Identyfikacja pojazdu po VIN

| | |
| --- | --- |
| **Cel** | jednoznacznie ustalić pojazd, gdy użytkownik nie zna wersji |
| **Aktor** | mechanik |
| **Wymagania** | WF-11 |

#### Przebieg główny

1. U podaje VIN (głosem — znak po znaku —, tekstem lub skanując go aparatem telefonu).
2. A sprawdza format (17 znaków, bez I/O/Q, cyfra kontrolna).
3. A ustala z bazy model, rok modelowy i wersję i potwierdza je.
4. Dalej jak SU-01.

#### Przebiegi alternatywne

- 1a. VIN podyktowany głosem jest niepełny lub niepoprawny → A prosi o podanie tekstem albo powtórzenie końcówki.

---

## SU-08. Korekta błędnie rozpoznanego parametru

| | |
| --- | --- |
| **Cel** | poprawić jeden parametr bez powtarzania całego zapytania |
| **Aktor** | wszyscy |
| **Wymagania** | WF-05, WF-06 |

#### Przebieg główny

1. A potwierdza parametry (krok 3 SU-01).
2. U poprawia jeden z nich („nie, z dwa tysiące piątego”, „IS, nie GS”).
3. A zmienia tylko ten parametr, zachowując pozostałe, i ponownie potwierdza.

#### Przykładowy dialog

> **A:** Szukam filtra kabinowego do Lexusa GS z 2003 roku — zgadza się?
> **U:** Nie, IS.
> **A:** Lexus IS z 2003 roku, filtr kabinowy — szukam.

---

## SU-09. Złość lub frustracja — zmiana tonu i konsultant

| | |
| --- | --- |
| **Cel** | nie pogłębiać frustracji; przekazać rozmowę człowiekowi, gdy to potrzebne |
| **Aktor** | wszyscy; konsultant hurtowni |
| **Wymagania** | WF-12, WF-13 |

#### Przebieg główny

1. A rozpoznaje złość lub ironię (frustrację) w wypowiedzi.
2. A skraca odpowiedź, podaje konkret (status, termin, rozwiązanie), nie nazywa emocji wprost.
3. Jeśli frustracja się powtarza albo dotyczy tego samego problemu kolejny raz, A **proponuje** konsultanta.
4. U się zgadza → A przekazuje konsultantowi podsumowanie: pojazd, część, numer zamówienia, problem.

#### Przebiegi alternatywne

- 1a. U wprost prosi o człowieka („połącz mnie z konsultantem”) → A przekazuje od razu, bez dodatkowych pytań.
- 1b. Pewność rozpoznania emocji jest niska → A tylko zmienia ton, bez propozycji konsultanta.

#### Przykładowy dialog (wypowiedzi z naszego zbioru do ćwiczenia 3)

> **U:** Ile jeszcze mam czekać?! Amortyzatory KYB miały być wczoraj, a status od tygodnia stoi na „w realizacji”.
> **A:** Amortyzatory są w drodze, będą gotowe jutro do dwunastej. Przepraszam za opóźnienie.
> **U:** Brawo, trzeci raz to samo słyszę.
> **A:** Rozumiem. Mogę przekazać sprawę konsultantowi, który sprawdzi dostawę — przekazać?

---

## SU-10. Niepewność klienta — dodatkowe wyjaśnienia

| | |
| --- | --- |
| **Cel** | upewnić klienta, że wybiera właściwą część |
| **Aktor** | klient indywidualny |
| **Wymagania** | WF-12, WF-08 |

#### Przebieg główny

1. A rozpoznaje niepokój / niepewność („boję się, że to nie będzie pasować”).
2. A dodaje krótkie wyjaśnienie: na jakiej podstawie część pasuje (model, rocznik, silnik, numer OE) i jakie są zasady zwrotu.
3. A proponuje identyfikację po VIN, jeśli pojazd nie jest jednoznaczny (→ SU-07).

#### Przykładowy dialog

> **U:** Nie wiem, czy ta pompa wody będzie pasować do mojej Toyoty…
> **A:** Pasuje do Avensisa z 2016 roku z silnikiem dwulitrowym. Jeśli podasz VIN, sprawdzę to jednoznacznie.

---

## SU-11. Zapytanie spoza zakresu

| | |
| --- | --- |
| **Cel** | jasno powiedzieć, czego asystent nie robi, i zaproponować alternatywę |
| **Aktor** | wszyscy |
| **Wymagania** | WF-14 |

#### Przebieg główny

1. U pyta o inną markę, diagnostykę usterki, reklamację lub płatność.
2. A rozpoznaje temat spoza zakresu.
3. A mówi, czym się zajmuje, i proponuje: konsultanta (reklamacje, płatności) albo wyszukanie części Toyota/Lexus.

#### Przykładowy dialog

> **U:** A macie klocki do Kii Sportage?
> **A:** Obsługuję tylko części do Toyoty i Lexusa. W innych sprawach mogę połączyć cię z konsultantem.

---

## SU-12. Przejście z głosu na tekst

| | |
| --- | --- |
| **Cel** | dokończyć rozmowę, gdy rozpoznawanie mowy zawodzi (hałas, kody) |
| **Aktor** | mechanik |
| **Wymagania** | WF-01, WN-05, WN-09 |

#### Przebieg główny

1. Rozpoznanie jest puste lub ma niską pewność (hałas warsztatu, długi kod).
2. A prosi o powtórzenie; za drugim razem proponuje wpisanie tekstem.
3. U wpisuje (np. numer katalogowy lub VIN); rozmowa toczy się dalej z zachowanym stanem.

---

## Pokrycie wymagań przez scenariusze

| Wymaganie | Scenariusze |
| --- | --- |
| WF-01 wejście głosowe i tekstowe | SU-12, wszystkie |
| WF-02 intencje | SU-01, 03, 05, 06, 09, 11 |
| WF-03 parametry | SU-01, 02, 03 |
| WF-04 dopytywanie | SU-02 |
| WF-05 potwierdzanie i korekta | SU-01, 05, 08 |
| WF-06 dopasowanie rozmyte | SU-02, 03, 08 |
| WF-07 oferta (OE + zamienniki) | SU-01, 03 |
| WF-08 porównanie | SU-04, 10 |
| WF-09 zamówienie | SU-05 |
| WF-10 status | SU-06 |
| WF-11 VIN | SU-07 |
| WF-12 emocje | SU-09, 10 |
| WF-13 konsultant | SU-09, 11 |
| WF-14 spoza zakresu | SU-11 |
| WF-15, WF-16 odpowiedź głosowa i tekstowa, postać mówiona | SU-01, 03, 05 |
