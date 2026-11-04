"""Normalizacja na danych ze zbioru nagrania-testowe.

Lewa strona par to fragment transkrypcji referencyjnej, prawa — ten sam fragment
w zapisie zwróconym przez Whispera albo Parakeeta (wyniki w results/*/base.jsonl).
W komentarzu: identyfikator nagrania.
"""

import pytest

from asr_bench.normalize import Normalizer
from asr_bench.numbers_pl import words_to_digits

norm = Normalizer()


@pytest.mark.parametrize("words, expected", [
    ("sto czterdzieści osiem", "148"),                         # 266539-4
    ("dwóch tysięcy trzystu pięćdziesięciu", "2350"),          # 272650-4
    ("tysiąc dziewięćset osiemdziesiątego pierwszego", "1981"),  # 272326-3
    ("dwa tysiące dwudziestego szóstego", "2026"),             # 272664-4
    ("dwudziestego ósmego", "28"),                             # 266877-4
    ("stu dwudziestu", "120"),                                 # 272649-4
    ("sto dwanaście", "112"),                                  # 266853-4
    ("sześćdziesięciu", "60"),                                 # 272649-1
    ("dwustu", "200"),                                         # 272683-5
    ("piętnastego", "15"),                                     # 266539-4
    ("dziesiątej", "10"),                                      # 272649-5
])
def test_single_numbers(words, expected):
    assert words_to_digits(words.split()) == [expected]


@pytest.mark.parametrize("words, expected", [
    # 272650-5: porządkowy + główny to godzina 22:15, a nie jedna liczba
    ("dwudziestą drugą piętnaście", ["22", "15"]),
    # 266853-4: „zero przecinek pięć” to dwie liczby rozdzielone słowem
    ("zero przecinek pięć", ["0", "przecinek", "5"]),
])
def test_number_boundaries(words, expected):
    assert words_to_digits(words.split()) == expected


@pytest.mark.parametrize("word", ["piątek", "piątku", "sobotę", "dwuosobowy"])
def test_ordinary_words_untouched(word):
    # 272650-3, 272649-2, 272691-3 — słowa podobne do liczebników
    assert words_to_digits([word]) == [word]


@pytest.mark.parametrize("ref, hyp", [
    ("o szesnastej dwadzieścia", "o 16.20"),                       # 266539-2 Whisper
    ("o szesnastej dwadzieścia", "o 16:20"),                       # 266539-2 Parakeet
    ("numer sto czterdzieści osiem", "nr 148"),                    # 266539-4
    ("piętnastego listopada", "15 listopada"),                     # 266539-4
    ("odjazd o siódmej pięćdziesiąt pięć", "odjazd o 7.55"),       # 266539-4 Whisper
    ("miejsca czterdzieści dwa i czterdzieści trzy", "miejsca 42 i 43"),  # 266539-4
    ("na kwotę dwóch tysięcy trzystu pięćdziesięciu złotych i czterdziestu groszy",
     "na kwotę 2350,40 zł"),                                       # 272650-4 Whisper
    ("na dzień dwudziesty piąty maja dwa tysiące dwudziestego szóstego roku",
     "na dzień 25 maja 2026 roku"),                                # 272650-4
    ("faktury VAT siedemnaście łamane przez dwa tysiące dwadzieścia sześć",
     "faktury VAT 17, łamane przez 2026"),                         # 272650-4 Whisper
    ("około godziny szesnastej trzydzieści pięć", "około godziny 16.35"),  # 272649-4 Whisper
    ("o wartości stu dwudziestu złotych", "o wartości 120 zł"),    # 272649-4
    ("dopłacić BLIK-iem?", "dopłacić blikiem."),                   # 272649-4
    ("dysk SSD dwa terabajty", "dysk SSD 2 TB"),                   # 272644-1
    ("32 gigabajty", "32 GB"),                                     # 272644-1 Whisper
    ("RAM-u", "RAMu"),                                             # 272644-1 Parakeet
    ("emisja CO₂", "emisja CO2"),                                  # 272648-4
    ("Budżet to 165 000 zł", "Budżet to 165 tys. zł"),             # 272648-4 Whisper
    ("w wersji 2.0 TDI", "w wersji 20 TDI"),                       # 272648-4 Parakeet
    ("na godzinę 18:30", "na godz. 18:30"),                        # 272678-4 Parakeet
    ("na godzinę 18:30", "na godzinę 18.30"),                      # 272678-4 Whisper
    ("na godzinę 20:00", "na godzinę 20.00"),                      # 272678-5
    ("o godzinie 22:45", "o godzinie 22.45"),                      # 272691-5 Whisper
    ("godzina dwudziesta trzecia piętnaście", "godz. 23:15"),      # 266877-4 Parakeet
    ("z Kędzierzyna-Koźla", "z Kędzierzyna Koźla"),                # 266877-4 Whisper
    ("na najbliższą sobotę naaaaaaa dwudziestą.", "na najbliższą sobotę na 20."),  # 272650-3
    ("Aha, no więc, yyyyym, chciałbym zarezerwować, yyy, stolik",
     "Aha, no więc chciałbym zarezerwować stolik"),               # 272650-3
    ("em... te drzwi... yyy... bardzo ciężkie y.... no nie",
     "Te drzwi bardzo ciężkie no nie."),                           # 294863-3 Parakeet
    ("Škoda Octavia dwa przecinek zero TDI", "Skoda Octavia 2,0TDI"),  # 272726-4
    ("z napędem 4x4", "z napędem 4 na 4"),                         # 272726-4 Parakeet
    ("rozmiar dwieście piętnaście na sześćdziesiąt pięć na szesnaście",
     "rozmiar 215 na 65x16"),                                      # 272995-3 Parakeet
    ("rozmiar dwieście piętnaście na sześćdziesiąt pięć na szesnaście",
     "Rozmiar 215/65/16"),                                         # 272995-3 Google
    ("faktury VAT siedemnaście łamane przez dwa tysiące dwadzieścia sześć",
     "faktury VAT 17/2026"),                                       # 272650-4 Google
    ("o pojemności trzynastu kilowatogodzin", "o pojemności 13 kWh"),  # 272995-5
    ("do stu pięćdziesięciu tysięcy złotych", "do 150 000 zł"),    # 272648-1
    ("krzywe Béziera", "krzywe Beziera"),                          # 272669-5
    ("Czy dwudziestego października dwa tysiące dwudziestego szóstego roku, we Wrocławiu "
     "porywy wiatru nie przekraczały dziesięciu metrów na sekundę?",
     "Czy 20 października 2026 roku we Wrocławiu porywy wiatru nie przekraczały "
     "10 metrów na sekundę?"),                                     # 272664-4 Whisper
])
def test_reference_and_system_forms_match(ref, hyp):
    assert norm(ref) == norm(hyp)


@pytest.mark.parametrize("ref, hyp", [
    ("Wybieram płytę ASUS B760, 32 gigabajty", "Wybieram płytę Asus B7632 GB"),  # 272644-1 Parakeet
    ("na godzinę dwudziestą drugą piętnaście", "na godzinę 22.16"),              # 272650-5 Parakeet
    ("32 gigabajty RAM-u", "32 GB RAM"),                                         # 272644-1 Whisper (bez końcówki)
    ("Octavia dwa przecinek zero TDI", "Octavia 2,0TI"),                         # 272726-4 Parakeet
    ("w modelu Lexus IS", "z modelu XXPS"),                                      # 264463-5 Parakeet
    ("do Toyoty Corolli", "do Toyoty Koroli"),                                   # 272995-2 Parakeet
])
def test_real_recognition_errors_stay_errors(ref, hyp):
    # normalizacja nie może „naprawiać” prawdziwych błędów rozpoznania
    assert norm(ref) != norm(hyp)


def test_punctuation_blocks_number_joining():
    # 266853-3: „na pięćdziesiąt, nie, przepraszam, na sześćdziesiąt litrów”
    assert norm("na pięćdziesiąt, nie, przepraszam, na sześćdziesiąt litrów") == \
        ["na", "50", "nie", "przepraszam", "na", "60", "l"]


def test_diacritics_preserved():
    # 272753-3: „źle, źle mówię”
    assert norm("źle, źle mówię") == ["źle", "źle", "mówię"]


def test_nonverbal_and_hesitation_removed():
    # 272683-3: „Yyy, ojej, no znaczy potrzebuję...”
    assert norm("Yyy, ojej, no znaczy potrzebuję...") == ["ojej", "no", "znaczy", "potrzebuję"]
