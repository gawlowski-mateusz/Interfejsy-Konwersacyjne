# Projekt — głosowy asystent hurtowni części samochodowych Toyota/Lexus

**Zespół:** Mateusz Gawłowski (264463), Igor Wojtun (272652)

Aplikacja mobilna na Androida z asystentem głosowym w języku polskim. Asystent:

- przyjmuje zapytanie o część głosem lub tekstem,
- ustala pojazd i brakujące parametry dialogiem,
- proponuje część oryginalną i zamienniki z bazy hurtowni (cena, stan, termin),
- przyjmuje rezerwację i odpowiada na pytania o status zamówienia,
- rozpoznaje emocje rozmówcy i w razie potrzeby przekazuje rozmowę konsultantowi.

Asystent korzysta z modeli Google dostępnych przez API. Ich wybór opiera się na badaniach z ćwiczeń 1–3 (`../Cwiczenie-1`, `../Cwiczenie-2`, `../Cwiczenie-3`).

## Etap 1 w skrócie

- **Użytkownicy:** mechanicy warsztatów (główna grupa), zaopatrzeniowcy, klienci indywidualni; konsultant hurtowni jako odbiorca przekazanych rozmów.
- **Kanał:** aplikacja mobilna wyłącznie na Androida (Kotlin + Jetpack Compose); tryb *naciśnij i mów* (także przyciskiem słuchawki Bluetooth), pole tekstowe, lista części jako karty.
- **Modele Google przez API (wybrane na podstawie pomiarów):**
  - Speech-to-Text, model Chirp 3, strumieniowo, z adaptacją mowy (ćw. 1: WER 4,8%, 84% zapytań kompletnych, 1,1 s),
  - Text-to-Speech, głos Chirp 3 HD, strumieniowo (ćw. 2: 4,85/5 w dialogu, ok. 0,2 s do pierwszego dźwięku),
  - Gemini z wywołaniami funkcji do rozumienia wypowiedzi i emocji (ćw. 3: 89,7% trafnych emocji, ironia 27/28, 0,7 s).
- **Serwer:** Cloud Run (UE) jako pośrednik między aplikacją a API, Firebase Auth i App Check, Cloud SQL. Klucze nie trafiają do aplikacji.
- **Zasada:** model językowy wybiera akcję i parametry, a dane o częściach pochodzą wyłącznie z bazy.
- **Wymagania:** 20 funkcjonalnych (WF-01…20) i 12 niefunkcjonalnych (WN-01…12). Kluczowe są czas reakcji (mediana ≤ 2,5 s) i potwierdzanie parametrów przed zamówieniem.
- **Scenariusze:** 12 (SU-01…12), z przykładowymi dialogami i tabelą pokrycia wymagań.
- **Budżet i czas:** projekt do 31.01.2027 (maks. 2 miesiące). Usługi Google są pokrywane ze środków na koncie Google Cloud: 1145 zł, ważne do 3.02.2027. Szacowany koszt to ok. 140–205 zł, a limit z alertami wynosi 300 zł. Gemini jest wywoływany przez Vertex AI, żeby rozliczał się z tych samych środków.
- **Decyzje do zatwierdzenia:** D1–D9 w p. 9 dokumentu koncepcji.

## Etap 2 w skrócie

Projekt interakcji i dialogu: [etap-2-projekt-dialogu.md](etap-2-projekt-dialogu.md).

- **Model interakcji:** inicjatywa mieszana; głos, tekst, dotyk i skan VIN w jednej rozmowie. Zasada: *mowa niesie decyzję, ekran niesie dane*. Cykl tury z budżetem czasu (mediana ≤ 2,5 s) i stany interfejsu (słucha, mówi, przerwanie, tryb tekstowy, offline).
- **Intencje:** 19 funkcji dla Gemini (*function calling*). Do każdej dołączany jest parametr emocji z klasami z ćw. 3. Gemini wybiera tylko funkcję i parametry, a odpowiedź składa menedżer dialogu z szablonów i danych z bazy.
- **Przebieg dialogu:**
  - pytania doprecyzowujące o parametr, który najmocniej dzieli wyniki (najwyżej 3);
  - potwierdzenie niejawne przy pewnych parametrach, jawne przy niepewnych i zawsze przy zamówieniu;
  - stos zadań przy zmianie tematu.
- **Wypowiedzi:**
  - osobny tekst ekranowy i mówiony, normalizacja liczb i słownik wymowy;
  - do ok. 25 słów i jedno pytanie na turę;
  - formy bez rodzaju gramatycznego;
  - ceny w mowie netto dla warsztatu, brutto dla klienta indywidualnego.
- **Błędy i emocje:**
  - drabina eskalacji: powtórzenie, zmiana kanału, konsultant;
  - katalog 24 sytuacji wyjątkowych;
  - reakcje na emocje, licznik frustracji i przekazanie konsultantowi.
- **Scenariusze rozmów:** 6 rozmów (23 kroki) obejmujących SU-01…SU-12, w pliku [scenariusze-rozmow.md](scenariusze-rozmow.md).
- **Makieta:** [makieta/index.html](makieta/index.html) — otwiera się w przeglądarce bez instalacji i odtwarza rozmowy krok po kroku, razem z wywołaniem Gemini, decyzją menedżera i tekstem dla syntezy mowy. Zrzuty ekranu są w `makieta/zrzuty/`.
- **Prezentacja:** [prezentacja/Gawlowski_Wojtun_Interfejsy_Konwersacyjne_Projekt_Etap_2_Prezentacja.pdf](prezentacja/Gawlowski_Wojtun_Interfejsy_Konwersacyjne_Projekt_Etap_2_Prezentacja.pdf).

Pliki etapu 2:

| Plik | Zawartość |
| --- | --- |
| `etap-2-projekt-dialogu.md` | projekt dialogu |
| `scenariusze-rozmow.md` | scenariusze rozmów (plik generowany) |
| `dialog/intencje.json` | intencje i parametry (źródło) |
| `dialog/deklaracje-gemini.json` | deklaracje funkcji gotowe dla Gemini (plik generowany) |
| `dialog/sprawdz.py` | walidator scenariuszy i generator obu plików powyżej |
| `makieta/` | makieta aplikacji (`index.html`, `styl.css`, `aplikacja.js`, dane rozmów `scenariusze.js`) |
| `prezentacja/` | prezentacja (Beamer, motyw `minimal`) |

Polecenia (Python 3, bez dodatkowych pakietów):

```bash
python dialog/sprawdz.py                          # sprawdzenie scenariuszy
python dialog/sprawdz.py --markdown --deklaracje  # + scenariusze-rozmow.md i deklaracje-gemini.json
```
