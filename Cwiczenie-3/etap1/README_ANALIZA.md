# Ewaluacja rozszerzona – ćwiczenie 3

Zbiory i mapowanie referencji znajdują się w `etap1/`, oceny ręczne w `etap1/dane/`, a pełne wyniki klasyfikatorów w `etap1/wyniki/`. Pierwotne wyniki Bielika i Gemini pozostają w `wyniki/`.

Uruchom z katalogu `Cwiczenie-3`:

```powershell
.\etap1\.venv\Scripts\python.exe -m pip install numpy scipy
.\etap1\.venv\Scripts\python.exe etap1/analiza.py
```

Można użyć również innego środowiska z numpy i scipy. Nie potrzeba uruchamiać modeli ani korzystać z API. Wyniki już obliczone znajdują się w `wyniki/rozszerzone/`.

## Dane i metodologia

- Referencja: `wyniki/zbior_referencyjny.csv` Mateusza (etykiety z nazw plików), powiązana z identyfikatorami nowego zbioru. Skrypt kontroluje identyfikatory, unikalność i zgodność tekstów (normalizuje białe znaki w porównaniach ze starym CSV).
- 175 wypowiedzi: cztery modele; 50 identycznych wypowiedzi: cztery modele i dwie niezależne oceny ręczne. Wykorzystano 175 rekordów każdego modelu i 50 rekordów każdego człowieka.
- Sentyment: positive, negative, neutral oraz undetermined (niestwierdzono = mieszany lub niejednoznaczny). TabularisAI: bardzo pozytywny/negatywny → odpowiednio pozytywny/negatywny; mapowanie najwyższej natywnej etykiety, nie sumowanie punktacji. W referencji nie ma klasy niestwierdzono. Taka predykcja pozostaje w mianowniku Accuracy i jest niezgodna z referencją, nie jest błędem technicznym.
- Emocje: joy, sadness, anger, fear, irony, none — sześć klas referencyjnych, z dodatkową kolumną other dla etykiet spoza schematu. Neutral w klasyfikatorze emocji TabularisAI i „brak emocji” w formularzu mapowane do none. Brak etykiety none w Emotaggerze nie jest kompensowany arbitralnym progiem. Zachowujemy dominujące etykiety zapisane w wynikach modeli (argmax na oryginalnym słowniku), nie wymuszamy wyboru spośród czterech wspólnych emocji. Wariant ścisły: frustracja pozostaje poza schematem. Wariant mapowany: frustracja → złość (pragmatyczne uproszczenie pod reakcje asystenta, nie pełna równoważność). Pozostałe dodatkowe kategorie nie są utożsamiane z brakiem emocji. Żaden przypadek nie jest usuwany z głównej analizy z powodu różnicy słowników. Wariant mapowany jest podstawą głównego porównania w prezentacji i sprawozdaniu; wyniki ścisłe zachowano do analizy wpływu mapowania.
- Ironia jest figurą pragmatyczną, nie emocją podstawową; zachowujemy ją jako kategorię referencyjną. Ani oba dedykowane narzędzia, ani formularz ludzki nie mają osobnej etykiety ironii, a Emotagger nie ma etykiety braku emocji. Ocena sześcioklasowa mierzy dopasowanie do wymaganego zadania, nie izolowaną zdolność rozpoznawania emocji. Dodatkowo podajemy wyniki na referencyjnych joy, sadness, anger, fear (109/175 oraz 36/50), bez ponownego wyboru etykiet i bez usuwania predykcji spoza schematu. Osobno oceniamy sentyment wypowiedzi ironicznych.
- Macro P/R/F1: istniejąca implementacja Mateusza `sent_bench.metrics.summary`; średnia po klasach obecnych w referencji; nieokreślona precyzja = 0 w średniej makro, pusta wartość w tabeli klasy. Accuracy uwzględnia wszystkie wypowiedzi. Macierze: wiersze referencja, kolumny predykcja; osobna kolumna brak odpowiedzi technicznej, odróżniona od other/undetermined. Kappa Cohena oraz dokładny test McNemara (p bez korekty wielokrotnych porównań, eksploracyjny), przedział Wilsona dla Accuracy.
- Zgodność ocen ludzkich na oryginalnych etykietach: 76% sentyment, 52% emocje. W tabeli zgodności mapowanej wszystkie etykiety spoza schematu tworzą wspólną kategorię other, więc zgodność może wzrosnąć bez rzeczywistej zgodności etykiet natywnych. Wariant native jest preferowany dla porównania dwóch ludzi. Dla porównania różnych systemów raportujemy wyraźnie, który wariant stosujemy.
- Czas: zapisane pomiary z poszczególnych eksperymentów; różne środowiska i protokoły. Czas Emotagger API obejmuje kolejkę/sieć/pobranie i nie obejmuje przerw związanych z limitami API. Nie interpretujemy go jako czystej prędkości inferencji. Pewności deklarowanej przez LLM nie utożsamiamy z punktacją klasyfikatora.
- Cechy tekstu (negacja, emotikony, ironia, mieszane itd.) przejęte z pierwotnego zbioru Mateusza; są to częściowo heurystyczne oznaczenia, nie ręczne anotacje każdej cechy.

## Pliki

`metryki.csv`, `klasy.csv`, `macierze.csv`, `zgodnosc.csv`, `cechy.csv`, `czas.csv`, `etykiety_natywne.csv`, `porownanie.csv`, `emocje_wspolne.csv`, `ironia.csv`, `podsumowanie.json` oraz `latex/`.

Nowe tabele LaTeX generowane są istniejącą funkcją `_tabular` z `sent_bench.latex`. Makra do PGFPlots znajdują się w `wyniki/rozszerzone/latex/makra_rozszerzone.tex`. Przykład w prezentacji:

```latex
\input{../wyniki/rozszerzone/latex/makra_rozszerzone.tex}
% Accuracy sentymentu w procentach (liczba bez znaku %):
\nowywynik{175}{tabularis}{sentiment_mapped_accuracy}
% F1 emocji mapowanych:
\nowywynik{50}{igor}{emotion_mapped_macro_f1}
```

Wyniki generowane niezależnie od pierwotnych makr. Rozszerzone tabele i makra są wykorzystywane przez końcową prezentację i sprawozdanie.

## Weryfikacja

Skrypt wykonano na rzeczywistych plikach. Testy repozytorium: 15 zaliczonych. Dodatkowo sprawdzono sumy wszystkich macierzy i zgodność ich przekątnych z Accuracy. Archiwum nie zawiera konfiguracji logowania ani kluczy API.
