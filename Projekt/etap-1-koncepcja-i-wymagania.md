# Etap 1. Analiza problemu i określenie wymagań

**Projekt:** głosowy asystent hurtowni części samochodowych Toyota/Lexus
**Zespół:** Mateusz Gawłowski (264463), Igor Wojtun (272652)

Dokument zamyka analizę problemu: określa cel interfejsu, użytkowników, dostępne technologie (z wynikami naszych pomiarów z ćwiczeń 1–3), zakres funkcjonalny, wymagania oraz budżet i harmonogram (p. 11). Scenariusze użycia z przykładowymi dialogami są w osobnym pliku: [scenariusze-uzycia.md](scenariusze-uzycia.md).

---

## 1. Tematyka i cel interfejsu

### 1.1. Problem

Hurtownia części Toyota/Lexus obsługuje głównie warsztaty samochodowe i (w mniejszym stopniu) klientów indywidualnych. Typowe zapytanie brzmi: *„Poproś o listę zamienników filtra kabinowego do Lexusa IS z 2003 roku”*. Żeby na nie odpowiedzieć, sprzedawca musi:

1. ustalić dokładnie pojazd (model, rocznik, wersja silnika — części dla tego samego modelu różnią się między generacjami i wersjami),
2. znaleźć część oryginalną i jej numer katalogowy,
3. znaleźć zamienniki innych producentów i sprawdzić ich stan w magazynie, cenę i termin dostawy,
4. przekazać wynik klientowi i ewentualnie przyjąć zamówienie.

Dziś odbywa się to telefonicznie lub przy ladzie: klient dyktuje dane, sprzedawca przeszukuje katalog i system magazynowy. Mechanik dzwoni w trakcie pracy (brudne ręce, hałas warsztatu), a w godzinach szczytu czeka na połączenie. Pytania powtarzają się: dostępność, cena netto/brutto, termin odbioru, status zamówienia.

### 1.2. Cel projektu

Zaprojektować i zbudować **aplikację mobilną na Androida z asystentem głosowym** — z możliwością pisania — opartym na modelach Google dostępnych przez API, który w języku polskim:

- **przyjmuje zapytanie o część** wypowiedziane naturalnie, z nazwą modelu, rocznikiem i nazwą części,
- **ustala brakujące parametry dialogiem** (np. oś, strona, wersja silnika), zamiast zgadywać,
- **proponuje część oryginalną i zamienniki** z bazy hurtowni — z ceną, stanem magazynu i terminem odbioru,
- **przyjmuje rezerwację / zamówienie** i odpowiada na pytania o status zamówienia,
- **dostosowuje sposób rozmowy do stanu użytkownika** (złość, frustracja, niepewność) i w razie potrzeby przekazuje rozmowę konsultantowi.

Cel mierzalny: obsłużyć bez udziału sprzedawcy typowe zapytania o dostępność i zamienniki, z czasem reakcji porównywalnym z rozmową z człowiekiem (p. 6.2).

### 1.3. Uzasadnienie formy konwersacyjnej

| Cecha sytuacji | Dlaczego dialog głosowy pomaga |
| --- | --- |
| Mechanik ma zajęte lub brudne ręce, stoi przy aucie | obsługa bez klawiatury i ekranu |
| Zapytanie ma kilka parametrów, z których część klient zna dopiero po pytaniu | dialog dopytuje tylko o brakujące parametry |
| Nazwy modeli i części są odmieniane („do Toyoty Corolli”, „klocków na przednią oś”) | NLU rozumie język naturalny, nie wymaga formularza |
| Powtarzalne pytania (dostępność, cena, status) | automatyzacja odciąża sprzedawców |
| Mechanik i tak ma przy sobie telefon | aplikacja mobilna jest zawsze pod ręką; mikrofon, słuchawki Bluetooth i ekran do pokazania listy części |
| Kanał telefoniczny i tak jest głosowy | ten sam asystent może w przyszłości obsłużyć infolinię |

---

## 2. Grupa docelowa i potrzeby użytkowników

### 2.1. Użytkownicy

| Grupa | Kontekst użycia | Najważniejsze potrzeby | Charakter wypowiedzi |
| --- | --- | --- | --- |
| **Mechanik warsztatu niezależnego** (główny użytkownik, B2B) | warsztat, hałas, w trakcie naprawy; aplikacja na telefonie, często ze słuchawką Bluetooth | szybko: czy jest, ile kosztuje, kiedy odbiór; zamiennik tańszy od oryginału; zamówienie „na wczoraj” | krótkie, potoczne, z kodami (numery katalogowe, VIN, oznaczenia silników); często zniecierpliwione |
| **Kierownik / zaopatrzeniowiec warsztatu** | biuro; aplikacja na telefonie lub tablecie | kilka pozycji naraz, ceny netto, status zamówień, historia | dłuższe, rzeczowe; więcej liczb i numerów zamówień |
| **Klient indywidualny** (majsterkowicz, właściciel auta) | dom, telefon | dowiedzieć się, *która* część pasuje; porównać oryginał z zamiennikiem; poczucie bezpieczeństwa | niepewne, z pytaniami doprecyzowującymi, mniej fachowe słownictwo |
| **Sprzedawca / konsultant hurtowni** (użytkownik wtórny) | stanowisko sprzedaży | przejąć rozmowę z pełnym kontekstem, gdy asystent nie poradzi sobie lub klient o to prosi | — |

### 2.2. Potrzeby i wnioski dla projektu

- **Poprawność parametrów jest ważniejsza od elokwencji.** Pomyłka w modelu, roczniku lub numerze katalogowym oznacza złą część — koszt zwrotu, przestój auta w warsztacie. Asystent musi potwierdzać parametry przed wyszukaniem i zamówieniem.
- **Czas.** Mechanik nie będzie czekał kilku sekund na każdą odpowiedź; odpowiedź musi zaczynać się szybko i być krótka (lista 2–3 propozycji, nie cały katalog).
- **Liczby i kody mówione poprawnie.** Ceny, numery katalogowe, daty i godziny odbioru muszą być wypowiedziane jednoznacznie (ćwiczenie 2: syntezatory mylą się na skrótach i liczbach — p. 4.2).
- **Język potoczny i emocje.** W zbiorze wypowiedzi roku i naszych tekstach pojawiają się złość („Ile jeszcze mam czekać?!”), ironia („Brawo, trzeci raz dostaję lewe lusterko”) i niepewność („boję się, że podałem zły adres”) — asystent musi je rozpoznać i odpowiednio zareagować (ćwiczenie 3).
- **Zaufanie.** Klient indywidualny chce wiedzieć, *dlaczego* zamiennik pasuje (ten sam numer OE, zgodność z wersją silnika) — odpowiedź powinna to krótko uzasadniać.
- **Dane klientów.** Rozmowy zawierają dane zamówień, adresy, numery telefonów i VIN — przetwarzanie u dostawców chmurowych wymaga umowy powierzenia danych.

---

## 3. Analiza przykładowych rozwiązań

| Rozwiązanie | Co oferuje | Czego brakuje względem naszego celu |
| --- | --- | --- |
| **Katalogi elektroniczne producenta (EPC Toyota/Lexus)** | dokładne numery części oryginalnych według VIN/modelu, schematy | narzędzie dla specjalisty; brak zamienników innych producentów, brak dialogu |
| **Katalogi rynku wtórnego (np. TecDoc) i katalogi internetowe dużych dystrybutorów** | wyszukiwanie zamienników po pojeździe lub numerze OE, stany i ceny | formularze i filtry; trzeba znać strukturę katalogu; obsługa tekstowa, nie głosowa |
| **Chatboty sklepów internetowych** (reguły / FAQ) | odpowiedzi na pytania o dostawę, zwroty, status zamówienia | zwykle nie rozumieją parametrów technicznych pojazdu ani odmiany nazw modeli |
| **Asystenci ogólni** (Google Assistant / Gemini, Alexa) | dobre ASR/TTS, sterowanie głosem, obecni na telefonach | brak wiedzy o katalogu i stanach hurtowni; brak integracji z systemem magazynowym |
| **Aplikacje mobilne dystrybutorów i sklepów z częściami** | wyszukiwarka po pojeździe, skaner kodów, koszyk | obsługa ekranem i formularzami; o ile wiemy, bez dialogu głosowego w języku polskim |
| **Telefoniczne systemy IVR** | kolejkowanie, proste menu („wybierz 1”) | menu zamiast rozmowy; nie zbierają parametrów części |
| **Platformy do budowy botów** (Dialogflow CX, Amazon Lex, Rasa) | zarządzanie intencjami i slotami, integracje | trzeba dostarczyć model dziedziny, słownictwo i logikę katalogu; jakość ASR dla polskiego zależy od wybranego silnika |

**Wniosek.** Wiedza o częściach istnieje w katalogach, a technologie mowy są dojrzałe — brakuje warstwy, która łączy jedno z drugim: rozumie polskie, potoczne zapytanie o część, dopytuje o brakujące parametry, korzysta z katalogu i stanów hurtowni i odpowiada głosem w sposób zrozumiały dla mechanika — w aplikacji, którą ma w telefonie. To jest zakres naszego projektu. Katalog rynku wtórnego (TecDoc i podobne) jest licencjonowany — prototyp będzie korzystał z własnej, demonstracyjnej bazy części (decyzja D4, p. 9).

---

## 4. Dostępne technologie i wyniki naszych pomiarów

Wybór komponentów opieramy na badaniach z ćwiczeń 1–3, wykonanych na wspólnych zbiorach roku (w tym na naszych wypowiedziach z dziedziny hurtowni). **Założenie projektu: wszystkie modele to usługi Google dostępne przez API** — w każdym z trzech badań usługa Google była najlepsza w kryteriach jakości i mieściła się w wymaganiach czasu dialogu. Modele lokalne (Whisper, Piper, Bielik) podajemy w tabelach tylko jako punkt odniesienia z pomiarów; nie wchodzą do architektury.

### 4.1. Rozpoznawanie mowy (ćwiczenie 1)

| System | WER (cały zbiór) | WER (nagrania motoryzacyjne) | Zapytanie kompletne* | Opóźnienie (mediana) | Uruchomienie |
| --- | --- | --- | --- | --- | --- |
| **Google Chirp 3** | **4,8%** | **2,9%** | **84%** | **1,11 s** | API (region UE) |
| Whisper large-v3 | 7,6% | 5,6% | 60% | 7,38 s (CPU) | lokalnie |
| Amazon Transcribe | 10,6% | 9,4% | 40% | 1,83 s | API |
| Parakeet-TDT-0.6b-v3 | 13,4% | 10,2% | 28% | 0,48 s (CPU) | lokalnie |

\* intencja i wszystkie parametry poprawne — asystent nie musi dopytywać.

Wnioski dla projektu: **Chirp 3** jako ASR; **adaptacja mowy** z listą modeli Toyota/Lexus i kategorii części (w ćwiczeniu 1 podniosła trafność nazw własnych w Chirp 3 z 80,8% do 88,5%); **dopasowanie rozmyte** do katalogu (błędy pojedynczych liter, np. „Lexus GS” zamiast „Lexus IS”); **potwierdzanie parametrów**. W aplikacji rozpoznawanie będzie **strumieniowe** (`StreamingRecognize`): tekst jest gotowy chwilę po końcu wypowiedzi, a wyniki częściowe można pokazywać na ekranie w trakcie mówienia. Rozpoznawania wbudowanego w Androida nie wybieramy: nie było przez nas badane, a jego jakość i możliwości podpowiadania słownictwa zależą od producenta telefonu i wersji systemu, a modele uruchamiane na urządzeniu (jak Whisper) były za wolne nawet na komputerze (CPU 7,4 s, GPU GTX 1650 Ti 3,2 s).

### 4.2. Synteza mowy (ćwiczenie 2)

| Miara | Piper (lokalnie) | Chirp 3 HD (API) |
| --- | --- | --- |
| Przydatność w dialogu (odsłuch, 1–5) | 3,77 | **4,85** |
| Błędy wymowy na nagranie | 2,03 | **0,47** |
| Czas do pierwszego dźwięku (strumieniowo) | 0,16 s | 0,19 s |
| Synteza całej wypowiedzi (mediana) | **0,36 s** | 1,62 s |

Wnioski: **Chirp 3 HD** jako TTS, odtwarzany w aplikacji **strumieniowo** (pierwszy fragment dźwięku po ok. 0,2 s); **tekst do syntezy przygotowuje asystent** w postaci mówionej („czternaście sztuk”, „do godziny piętnastej trzydzieści”, numer katalogowy grupami cyfr) — oba syntezatory myliły się na skrótach („nr kat.”, „szt.”, „godz.”) i liczbach; słownik wymowy marek (AISIN, KYB, GR, C-HR). Syntezatory wbudowane w Androida nie są brane pod uwagę: nie były badane, a Chirp 3 HD został w odsłuchu oceniony bardzo wysoko.

### 4.3. Sentyment i emocje (ćwiczenie 3)

| Miara | Bielik 11B (lokalnie, CPU) | Gemini 3.5 Flash-Lite (API) |
| --- | --- | --- |
| Accuracy — sentyment | 89,7% | 91,4% |
| Accuracy — emocja (6 klas z ironią) | 81,1% | **89,7%** |
| Ironia rozpoznana | 12/28 | **27/28** |
| Złość: precyzja / czułość | 0,66 / 1,00 | **0,93 / 0,97** |
| Czas (mediana) | 18,8 s | **0,69 s** |

Wnioski: analiza emocji **Gemini** (ten sam model pełni rolę NLU — p. 4.4), z uwzględnieniem kilku poprzednich wypowiedzi; reakcje łagodne i odwracalne (zmiana tonu, propozycja konsultanta), decyzje kosztowne tylko przy deklarowanej pewności ≥ 90. Wariant Flash-Lite odpowiadał w 0,7 s; pełny Flash może być dokładniejszy, ale wolniejszy — wybór wariantu potwierdzimy pomiarem w prototypie.

### 4.4. Rozumienie wypowiedzi i zarządzanie dialogiem

| Podejście | Zalety | Wady | Decyzja |
| --- | --- | --- | --- |
| Reguły / gramatyki (wyrażenia regularne, słowniki) | przewidywalne, szybkie | słabo radzą sobie z odmianą i językiem potocznym | tylko pomocniczo (normalizacja kodów, liczb, VIN) |
| Klasyczne NLU (Rasa, Dialogflow) | intencje i sloty, gotowe zarządzanie dialogiem | wymagają danych treningowych w dziedzinie, których nie mamy | nie |
| **Model językowy z wywołaniami funkcji** (Gemini, *function calling*) | rozumie odmianę i potoczny język bez trenowania, sam dopytuje o brakujące argumenty, zwraca JSON | niedeterminizm, koszt, dane u dostawcy; ryzyko „zmyślania” | **tak** — model tylko wybiera funkcję i parametry, **dane o częściach pochodzą wyłącznie z bazy** |
| Gemini Live API (mowa ↔ mowa w jednym modelu) | najkrótsza droga dźwięku, naturalne przerywanie wypowiedzi | brak osobnej adaptacji mowy do katalogu i kontroli wymowy liczb; tego wariantu nie mierzyliśmy | **do oceny w etapie 2** jako alternatywa dla łańcucha ASR → Gemini → TTS |

Dostęp do Gemini: przez **Vertex AI** w projekcie Google Cloud z rozliczeniami (te same modele co w Gemini API z ćwiczenia 3). Vertex AI rozlicza się z tego samego konta co pozostałe usługi, więc mieści się w budżecie projektu (p. 11). Nie ma też limitów dziennych planu bezpłatnego, a dane nie są wykorzystywane do ulepszania modeli.

Zarządzanie dialogiem: stan rozmowy (zebrane parametry pojazdu, koszyk, historia emocji) przechowuje serwer dialogu (p. 8, zasada 2); model dostaje stan i ostatnie wypowiedzi, a zwraca akcję (funkcja + argumenty) i treść odpowiedzi. Odpowiedź z liczbami jest składana z danych bazy przez szablony, nie generowana swobodnie.

### 4.5. Aplikacja mobilna (Android)

Aplikacja jest budowana wyłącznie na Androida, który jest najpopularniejszym systemem telefonów w Polsce, także wśród głównej grupy użytkowników (mechaników). Instalowanie i testowanie aplikacji na Androidzie nie wymaga opłat ani dodatkowego sprzętu.

| Technologia | Zalety | Wady | Decyzja |
| --- | --- | --- | --- |
| **Kotlin + Jetpack Compose** (natywnie) | zalecany przez Google sposób tworzenia aplikacji na Androida; bezpośredni dostęp do nagrywania i odtwarzania strumieniowego (`AudioRecord`, `AudioTrack`), sesji audio i przycisków słuchawki Bluetooth (`MediaSession`); oficjalne biblioteki Firebase i gRPC; Android Studio za darmo | — | **tak (propozycja)** |
| Flutter (Dart) | szybkie tworzenie interfejsu, gotowe wtyczki Firebase | strumieniowe audio i obsługa słuchawki przez wtyczki zewnętrzne lub kod natywny; zaletą Fluttera jest wieloplatformowość, której nie potrzebujemy | nie |
| React Native | ekosystem JavaScript | obsługa strumieniowego audio przez moduły zewnętrzne; dodatkowa warstwa nad Androidem | nie |

Funkcje aplikacji: przycisk *naciśnij i mów* (duży, obsługiwany kciukiem lub przyciskiem słuchawki), wyniki częściowe rozpoznawania na ekranie, odtwarzanie odpowiedzi strumieniowo, pole tekstowe, lista części jako karty, koszyk i zamówienia, historia rozmowy.

### 4.6. Serwer aplikacji i dostęp do API Google

Aplikacja **nie łączy się z API Google bezpośrednio kluczem zapisanym w aplikacji** — klucz można z niej wydobyć. Pośredniczy serwer w Google Cloud:

- **Cloud Run** (region `europe-central2`, Warszawa): logika dialogu, wywołania Speech-to-Text, Gemini (Vertex AI) i Text-to-Speech z konta serwisowego, dostęp do bazy;
- **Firebase Authentication** — logowanie warsztatu / klienta; **Firebase App Check** — tylko prawdziwa aplikacja może wołać serwer;
- **połączenie aplikacja ↔ serwer**: WebSocket lub gRPC, strumień audio w obie strony (16 kHz mono w górę, PCM/Opus w dół).

### 4.7. Pozostałe komponenty

- **Baza części:** relacyjna, Cloud SQL dla PostgreSQL (najmniejsza instancja, ok. 40 zł miesięcznie, mieści się w budżecie z p. 11; lokalnie do testów może być SQLite): pojazdy (marka, model, generacja, lata, silnik), części (kategoria, numer OE), zamienniki (producent, numer, powiązanie z OE), stany i ceny, zamówienia.
- **Dopasowanie rozmyte:** odległość edycyjna na nazwach modeli i numerach katalogowych (np. biblioteka `rapidfuzz`).
- **Identyfikacja po VIN:** walidacja formatu (17 znaków, bez I/O/Q, cyfra kontrolna) i dekodowanie producenta/roku modelowego; pełna identyfikacja wersji — z bazy. W aplikacji dodatkowo możliwość zeskanowania VIN aparatem (C).

---

## 5. Zakres funkcjonalny

### 5.1. W zakresie (prototyp)

1. Wyszukiwanie części oryginalnej i zamienników dla pojazdu Toyota/Lexus (model + rocznik, opcjonalnie silnik lub VIN) i kategorii części.
2. Dopytywanie o brakujące lub niejednoznaczne parametry (generacja, silnik, oś, strona).
3. Podanie ceny (netto/brutto), stanu magazynowego i terminu odbioru/dostawy.
4. Porównanie oryginału z zamiennikiem (cena, producent, dostępność).
5. Rezerwacja / złożenie zamówienia z potwierdzeniem pozycji.
6. Sprawdzenie statusu zamówienia po numerze.
7. Rozpoznawanie emocji i dostosowanie odpowiedzi; przekazanie konsultantowi.
8. Obsługa głosowa i tekstowa w tej samej rozmowie, w aplikacji mobilnej na Androida.

### 5.2. Poza zakresem (świadome ograniczenia)

- Marki inne niż Toyota i Lexus (asystent grzecznie odmawia).
- Płatności, faktury, reklamacje i zwroty (tylko przekazanie konsultantowi).
- Diagnostyka usterek („co mi stuka w zawieszeniu”) — asystent nie doradza naprawy.
- Integracja z rzeczywistym systemem ERP hurtowni i licencjonowanym katalogiem — prototyp działa na bazie demonstracyjnej z tym samym schematem.
- Kanał telefoniczny (infolinia), wersja webowa i aktywacja słowem-kluczem („Hej, asystencie”) — architektura ich nie wyklucza, ale nie są budowane w prototypie.
- Działanie bez dostępu do internetu — wszystkie modele działają przez API.
- Inne systemy mobilne niż Android.
- Publikacja w Google Play — prototyp instalowany testowo z pliku APK.
- Języki inne niż polski.

---

## 6. Wymagania

Priorytety według MoSCoW: **M** — musi, **S** — powinien, **C** — może (jeśli starczy czasu).

### 6.1. Wymagania funkcjonalne

| ID | Wymaganie | Priorytet |
| --- | --- | --- |
| WF-01 | Aplikacja mobilna na Androida przyjmuje wypowiedź głosową (naciśnij i mów, także przyciskiem słuchawki Bluetooth) i tekstową w tej samej rozmowie; w trakcie mówienia pokazuje wyniki częściowe rozpoznawania. | M |
| WF-02 | System rozpoznaje intencje: wyszukanie części/zamiennika, dostępność, cena, porównanie, rezerwacja/zamówienie, status zamówienia, prośba o konsultanta, potwierdzenie/zaprzeczenie/korekta, temat spoza zakresu. | M |
| WF-03 | System wydobywa parametry: marka, model, rocznik lub generacja, silnik, kategoria części, oś, strona, numer katalogowy, ilość, numer zamówienia, VIN — także z form odmienionych („do Toyoty Corolli”). | M |
| WF-04 | Gdy brakuje parametru potrzebnego do jednoznacznego wyszukania, system zadaje jedno pytanie doprecyzowujące naraz. | M |
| WF-05 | Przed wyszukaniem i przed złożeniem zamówienia system potwierdza rozpoznane parametry; użytkownik może poprawić pojedynczy parametr („nie, z 2005 roku”). | M |
| WF-06 | Nazwy modeli i numery katalogowe są dopasowywane do bazy z tolerancją błędów rozpoznawania; przy kilku bliskich kandydatach system pyta, o który chodzi. | M |
| WF-07 | System podaje część oryginalną i do 3 zamienników: producent, cena netto i brutto, stan magazynu, termin odbioru; pozostałe na prośbę. | M |
| WF-08 | System porównuje wskazane pozycje (cena, producent, dostępność) i krótko uzasadnia dopasowanie (zgodny numer OE / wersja silnika). | S |
| WF-09 | System przyjmuje rezerwację / zamówienie: pozycje, ilość, sposób odbioru; podsumowuje i wymaga wyraźnego potwierdzenia; zwraca numer zamówienia. | M |
| WF-10 | System podaje status zamówienia po numerze (przyjęte, w realizacji, gotowe do odbioru, wysłane) i przewidywany termin. | S |
| WF-11 | System identyfikuje pojazd po numerze VIN (walidacja formatu, rok modelowy, model z bazy). | C |
| WF-12 | System analizuje sentyment i emocję każdej wypowiedzi z uwzględnieniem poprzednich; przy złości skraca i konkretyzuje odpowiedź, przy niepokoju dodaje wyjaśnienie. | S |
| WF-13 | System proponuje konsultanta przy powtarzającej się frustracji lub na prośbę użytkownika i przekazuje mu podsumowanie rozmowy (pojazd, część, koszyk, problem). | M |
| WF-14 | Pytania spoza zakresu (inne marki, diagnostyka, reklamacje) system rozpoznaje i odpowiada, co może zrobić zamiast tego. | M |
| WF-15 | Odpowiedź jest wypowiadana głosem i wyświetlana jako tekst; lista części dodatkowo jako karty na ekranie telefonu (producent, cena, stan, termin), z możliwością wyboru dotykiem. | M |
| WF-16 | Liczby, ceny, daty, godziny, skróty i numery katalogowe są zamieniane na postać mówioną przed syntezą mowy. | M |
| WF-17 | Użytkownik może przerwać odpowiedź głosową (barge-in) i od razu mówić dalej. | C |
| WF-18 | System zapisuje przebieg rozmowy (transkrypcje, rozpoznane parametry, akcje, czasy) do analizy jakości — bez nagrań audio. | S |
| WF-19 | Użytkownik loguje się w aplikacji (konto warsztatu lub klienta); zamówienia i ich statusy są przypisane do konta. | M |
| WF-20 | Aplikacja pokazuje historię rozmów, koszyk i listę zamówień także poza dialogiem (ekrany). | S |

### 6.2. Wymagania niefunkcjonalne

| ID | Wymaganie | Miara / uzasadnienie |
| --- | --- | --- |
| WN-01 | **Czas reakcji:** od końca wypowiedzi do początku odpowiedzi głosowej w aplikacji | mediana ≤ 2,5 s, 90. percentyl ≤ 4 s przy połączeniu LTE/Wi-Fi. Budżet z pomiarów: ASR ok. 1,1 s (strumieniowo krócej), NLU ok. 0,7–1,0 s, baza < 0,1 s, TTS do pierwszego dźwięku ok. 0,2 s, sieć komórkowa ok. 0,1–0,3 s |
| WN-02 | **Poprawność parametrów** | ≥ 85% zapytań testowych z kompletem poprawnych parametrów po rozpoznaniu (ćwiczenie 1: 84% dla Chirp 3 bez dialogu); 100% zamówień z parametrami potwierdzonymi przez użytkownika |
| WN-03 | **Brak zmyślonych danych** | każda cena, numer, stan i termin w odpowiedzi pochodzi z bazy; testy porównują odpowiedzi z bazą |
| WN-04 | **Język** | polski, w tym formy odmienione nazw modeli i potoczne słownictwo |
| WN-05 | **Hałas** | działanie w warunkach warsztatu (ćwiczenie 1: kategoria „w hałasie”); przy niskiej pewności rozpoznania — prośba o powtórzenie zamiast zgadywania |
| WN-06 | **Zrozumiałość odpowiedzi** | odpowiedzi głosowe ≤ ok. 25 słów lub lista ≤ 3 pozycji; liczby w postaci mówionej (WF-16) |
| WN-07 | **Prywatność i bezpieczeństwo** | dane osobowe i dane zamówień przetwarzane u Google na podstawie umowy powierzenia (warunki Google Cloud); region UE; brak zapisu audio; Speech-to-Text bez zgody na zapis danych przez Google (*data logging*), Gemini przez Vertex AI (dane nie są używane do ulepszania modeli); klucze i konto serwisowe tylko na serwerze, nigdy w aplikacji; logowanie (Firebase Auth) i App Check |
| WN-08 | **Wymienność modeli** | Speech-to-Text, Gemini i Text-to-Speech za wspólnym interfejsem na serwerze — zmiana modelu (np. Flash-Lite → Flash, nowsza wersja Chirp) bez zmian w aplikacji i logice dialogu |
| WN-09 | **Platforma i dostępność** | aplikacja na Androida (≥ 10) — wersja minimalna do potwierdzenia; pełna obsługa także tekstem (brak mikrofonu, hałas); duże elementy dotykowe, praca jedną ręką |
| WN-10 | **Koszt** | wszystkie usługi Google w jednym projekcie z rozliczeniami, pokrywane ze środków na koncie (p. 11); koszt usług w całym projekcie ≤ 300 zł, alert budżetowy przy 50/90/100% tej kwoty; koszt na rozmowę mierzony i raportowany (szacunek: ok. 0,1–0,3 zł bez bazy danych) |
| WN-11 | **Odporność na sieć i awarie usług** | utrata zasięgu lub błąd API → komunikat, ponowienie, przejście na tekst, bez utraty stanu rozmowy (stan na serwerze) |
| WN-12 | **Zużycie danych i baterii** | audio do serwera w 16 kHz mono (ok. 0,5 MB na minutę mowy w PCM, mniej w kompresji); mikrofon aktywny tylko w trakcie naciśnięcia |

---

## 7. Główne scenariusze użycia (lista wstępna)

Szczegóły (przebieg główny, przebiegi alternatywne, przykładowe dialogi) — [scenariusze-uzycia.md](scenariusze-uzycia.md).

| ID | Scenariusz | Aktor | Wymagania |
| --- | --- | --- | --- |
| SU-01 | Wyszukanie zamienników części dla pojazdu | mechanik, klient | WF-02…07, WF-15, WF-16 |
| SU-02 | Doprecyzowanie pojazdu i części (brakujący lub niejednoznaczny parametr) | mechanik, klient | WF-04, WF-06 |
| SU-03 | Sprawdzenie ceny i dostępności znanej części (numer katalogowy) | mechanik, zaopatrzeniowiec | WF-03, WF-06, WF-07 |
| SU-04 | Porównanie oryginału z zamiennikiem | klient indywidualny | WF-08 |
| SU-05 | Rezerwacja / złożenie zamówienia | mechanik, zaopatrzeniowiec | WF-05, WF-09 |
| SU-06 | Sprawdzenie statusu zamówienia | mechanik, zaopatrzeniowiec | WF-10 |
| SU-07 | Identyfikacja pojazdu po VIN | mechanik | WF-11 |
| SU-08 | Korekta błędnie rozpoznanego parametru | wszyscy | WF-05, WF-06 |
| SU-09 | Złość / frustracja — zmiana tonu i przekazanie konsultantowi | wszyscy, konsultant | WF-12, WF-13 |
| SU-10 | Niepewność klienta — dodatkowe wyjaśnienia | klient indywidualny | WF-12, WF-08 |
| SU-11 | Zapytanie spoza zakresu (inna marka, diagnostyka, reklamacja) | wszyscy | WF-14 |
| SU-12 | Przejście z głosu na tekst (hałas, niska pewność rozpoznania) | mechanik | WF-01, WN-05, WN-09 |

---

## 8. Koncepcja architektury

```mermaid
flowchart LR
    subgraph TEL[Telefon z Androidem]
        APP([Aplikacja Kotlin / Compose<br/>naciśnij i mów, tekst,<br/>karty części, koszyk])
    end
    subgraph GCP[Google Cloud — region UE]
        GW[Serwer dialogu<br/>Cloud Run<br/>WebSocket / gRPC]
        ASR[Speech-to-Text<br/>Chirp 3, strumieniowo<br/>+ adaptacja mowy]
        LLM[Gemini — Vertex AI<br/>NLU + emocje<br/>function calling]
        TTS[Text-to-Speech<br/>Chirp 3 HD<br/>strumieniowo]
        DB[(Baza części<br/>Cloud SQL)]
        AUTH[Firebase Auth<br/>+ App Check]
    end
    APP -- audio / tekst --> GW
    APP -. token .-> AUTH
    GW -- audio --> ASR
    ASR -- tekst --> GW
    GW -- wypowiedź + stan --> LLM
    LLM -- akcja + parametry + emocja --> GW
    GW -- zapytanie --> DB
    DB -- wyniki --> GW
    GW -- odpowiedź w postaci mówionej --> TTS
    TTS -- audio --> GW
    GW -- audio + tekst + karty --> APP
    GW -. podsumowanie .-> K([Konsultant])
```

Zasady:

1. **Model językowy nie jest źródłem danych.** Wybiera akcję i parametry; dane o częściach, cenach i stanach pochodzą wyłącznie z bazy, a odpowiedzi z liczbami powstają z szablonów i są normalizowane do postaci mówionej przed syntezą.
2. **Stan rozmowy na serwerze**, nie w modelu ani w telefonie: zebrane parametry pojazdu, ostatnie wyniki, koszyk, historia emocji — pozwala na korektę jednego parametru, wznowienie po utracie zasięgu i przekazanie konsultantowi.
3. **Aplikacja jest „cienka”**: nagrywa, odtwarza i wyświetla; nie ma w niej kluczy ani logiki dialogu — zmiana modelu lub logiki nie wymaga aktualizacji aplikacji w sklepach.
4. **Wymienne adaptery** modeli Google na serwerze (WN-08) — ten sam wzorzec co w narzędziach `asr_bench`, `tts_bench`, `sent_bench` z ćwiczeń.

---

## 9. Decyzje projektowe

| ID | Decyzja | Propozycja | Uzasadnienie |
| --- | --- | --- | --- |
| D1 | Rozpoznawanie mowy | Google Speech-to-Text, model Chirp 3 (UE), strumieniowo, z adaptacją mowy | ćw. 1: najniższy WER, 84% zapytań kompletnych, 1,1 s |
| D2 | Synteza mowy | Google Text-to-Speech, Chirp 3 HD, strumieniowo | ćw. 2: najwyżej oceniony w dialogu, 4× mniej błędów wymowy |
| D3 | NLU i emocje | Gemini (function calling) przez Vertex AI — jeden model do intencji, parametrów i emocji; wariant (Flash-Lite / Flash) potwierdzony pomiarem w prototypie | ćw. 3: najlepsze rozpoznanie emocji i ironii, < 1 s; Vertex AI rozliczany ze środków projektu (p. 11) |
| D4 | Dane | własna demonstracyjna baza części Toyota/Lexus o schemacie zgodnym z katalogiem (OE + zamienniki + stany) | katalogi rynku wtórnego są licencjonowane; prototyp nie może udawać rzeczywistej oferty |
| D5 | Kanał | **aplikacja mobilna na Androida** (Kotlin + Jetpack Compose): naciśnij i mów + tekst | wymaganie zespołu; telefon jest zawsze przy mechaniku; Android dominuje wśród użytkowników; natywny dostęp do audio i słuchawki Bluetooth; testy bez opłat |
| D6 | Zakres marek | wyłącznie Toyota i Lexus | spójne z tematem; łatwiejsza adaptacja mowy i baza |
| D7 | Serwer i bezpieczeństwo | Cloud Run (UE) jako pośrednik do API Google, Firebase Auth + App Check, Cloud SQL | klucze nie trafiają do aplikacji; wszystkie usługi u jednego dostawcy i w jednym regionie |
| D8 | Gemini Live API | ocenić w etapie 2 jako alternatywę dla łańcucha ASR → Gemini → TTS | potencjalnie krótszy czas reakcji; brak adaptacji mowy i kontroli wymowy liczb — wymaga pomiaru; koszt (tokeny audio) do policzenia przed wyborem |
| D9 | Budżet i rozliczenia | wszystkie usługi w jednym projekcie Google Cloud rozliczanym ze środków na koncie; limit 300 zł z alertami | środki (1145 zł, ważne do 3.02.2027) to ok. 4-krotność limitu i 5–8-krotność szacowanego kosztu (p. 11) |

## 10. Ryzyka

| Ryzyko | Wpływ | Ograniczenie |
| --- | --- | --- |
| Błędne rozpoznanie modelu lub numeru części | zła część, koszt zwrotu | adaptacja mowy, dopasowanie rozmyte, potwierdzenie przed zamówieniem (WF-05, WF-06) |
| Model językowy „zmyśli” cenę lub dostępność | utrata zaufania | dane tylko z bazy, odpowiedzi z szablonów, testy WN-03 |
| Opóźnienia usług API, obciążenie modeli, limity zapytań | wolna lub przerwana rozmowa | strumieniowanie ASR i TTS, krótkie odpowiedzi, ponowienia, model zapasowy (np. Flash-Lite), pomiar czasu w logach, projekt z rozliczeniami |
| Słaby zasięg w warsztacie / hali | opóźnienia, przerwana rozmowa | stan na serwerze, wznowienie rozmowy, tekst zamiast głosu, wskaźnik połączenia w aplikacji |
| Hałas warsztatu | brak lub błędna transkrypcja | prośba o powtórzenie, przejście na tekst (SU-12), zalecenie słuchawki z mikrofonem |
| Różnice audio między telefonami z Androidem (producenci, wersje systemu, słuchawki Bluetooth) | błędy nagrywania lub odtwarzania na części urządzeń | wczesny prototyp „naciśnij i mów” testowany na telefonach obu członków zespołu (etap 2) |
| Błędne rozpoznanie emocji | zbędne przeprosiny lub przekazanie | reakcje łagodne, próg pewności, kilka sygnałów (ćw. 3) |
| Dane klientów u dostawcy chmurowego | ryzyko prawne | umowa powierzenia, region UE, brak zapisu audio, minimalizacja danych w poleceniach do Gemini |
| Uzależnienie od jednego dostawcy (Google) | zmiany cen i wersji modeli | adaptery modeli na serwerze (WN-08), testy regresji przy zmianie wersji |
| Wyczerpanie lub wygaśnięcie środków na koncie Google (ważne do 3.02.2027) | wstrzymanie usług przed końcem projektu | limit i alerty budżetowe (D9), koniec projektu przed terminem ważności; przy przesunięciu terminu — wcześniejsze przełączenie konta na pełne płatne |
| Środki nie obejmują którejś usługi albo limity konta próbnego okażą się za niskie | nieplanowany koszt, wolniejsze testy | na początku etapu 2 testowe wywołanie każdej usługi i sprawdzenie w raporcie rozliczeń, że koszt jest pokrywany ze środków |
| Wzrost ceny pełnego Gemini Flash od 1.01.2027 (2×) | wyższy koszt testów w styczniu | domyślnie Flash-Lite; Flash tylko jeśli pomiar wykaże wyraźnie lepsze rozumienie |
| Krótki czas projektu (2 miesiące, okres świąteczny) | niedokończony prototyp | priorytety MoSCoW: najpierw wymagania **M**, wymagania **C** tylko przy zapasie czasu |

## 11. Budżet i harmonogram

### 11.1. Ograniczenia

- **Czas:** maksymalnie 2 miesiące, zakończenie projektu do **31 stycznia 2027** (przed sesją).
- **Środki:** środki próbne na koncie rozliczeniowym Google Cloud — **1145,38 zł** (z 1186,26 zł, stan na 9.12.2026), **ważne do 3 lutego 2027**, przeznaczone na określone usługi Google Cloud (zakres do potwierdzenia testowym wywołaniem). Termin ważności obejmuje cały projekt z zapasem kilku dni.
- **Poza środkami Google:** brak kosztów — Android Studio jest bezpłatne, aplikacja instalowana z pliku APK (bez konta Google Play), urządzenia testowe to własne telefony zespołu.

### 11.2. Szacunek kosztów

Założenia: ok. 400 rozmów testowych miesięcznie (rozwój, zestaw testów uruchamiany wielokrotnie, testy z użytkownikami), rozmowa = 6 wymian, ok. 0,5 min mowy użytkownika, ok. 900 znaków odpowiedzi, ok. 3000 tokenów wejściowych i 300 wyjściowych na wywołanie Gemini. Ceny netto według cenników Google z grudnia 2026, przeliczone po ok. 4 zł/USD.

| Usługa | Cennik | Grudzień 2026 | Styczeń 2027 | Razem |
| --- | --- | --- | --- | --- |
| Speech-to-Text, Chirp 3 (bez *data logging*) | 60 min/mies. bezpłatnie, potem 0,024 USD/min | ok. 14 zł | ok. 14 zł | ok. 28 zł |
| Text-to-Speech, Chirp 3 HD | 1 mln znaków/mies. bezpłatnie, potem 30 USD / 1 mln | 0 zł | 0 zł | 0 zł |
| Gemini 3.5 Flash-Lite (wariant domyślny) | 0,30 / 2,50 USD za 1 mln tokenów (wejście / wyjście) | ok. 16 zł | ok. 16 zł | ok. 32 zł |
| *Gemini 3.6 Flash (wariant alternatywny)* | *0,75 / 3,75 USD, od 1.01.2027 1,50 / 7,50 USD* | *ok. 32 zł* | *ok. 64 zł* | *ok. 96 zł* |
| Cloud SQL (najmniejsza instancja + dysk) | ok. 0,0105 USD/h + dysk | ok. 40 zł | ok. 40 zł | ok. 80 zł |
| Cloud Run, Firebase Auth / App Check, logi | w ramach bezpłatnych limitów | 0 zł | 0 zł | 0 zł |
| **Razem — Flash-Lite** | | | | **ok. 140 zł** |
| **Razem — Flash** | | | | **ok. 205 zł** |

Ocena Gemini Live API (D8) jest rozliczana za tokeny audio i nie jest ujęta w tabeli — jej koszt policzymy w etapie 2 na małej próbie, zanim wariant zostanie wybrany.

**Wniosek:** szacowany koszt to ok. 12–18% dostępnych środków. Przyjmujemy **limit 300 zł** na usługi Google (zapas ok. 1,5–2× na dodatkowe testy i pomyłki szacunku), z alertami budżetowymi przy 150, 270 i 300 zł. Pozostała część środków (ok. 845 zł) jest rezerwą.

### 11.3. Zasady korzystania z usług

1. Wszystkie usługi (Speech-to-Text, Text-to-Speech, Gemini przez Vertex AI, Cloud Run, Cloud SQL) w jednym projekcie Google Cloud, rozliczanym ze środków na koncie.
2. Na początku etapu 2 jedno testowe wywołanie każdej usługi i sprawdzenie w raporcie rozliczeń, że koszt jest pokrywany ze środków.
3. Testy logiki dialogu prowadzone w miarę możliwości tekstem (bez Speech-to-Text i Text-to-Speech); pełny łańcuch głosowy — w testach końcowych i z użytkownikami.
4. Instancja Cloud SQL zatrzymywana, gdy nie jest używana (np. w przerwie świątecznej); po zakończeniu projektu zasoby usuwane.
5. Koszt na rozmowę zapisywany w logach (WF-18, WN-10) i raportowany w etapie testów.
