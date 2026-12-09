# Dedykowane klasyfikatory — eksperyment

Pełny zbiór: `zbior_pelny.json` (175 tekstów). Podzbiór ręczny: `zbior_do_oceny.json` (50). `etykiety_referencyjne.json` łączy identyfikatory z pierwotnym zbiorem.

Wyniki końcowe znajdują się w `wyniki/tabularis.jsonl` oraz `wyniki/emotagger_api.jsonl`. Skrypty `benchmark_pelny.py` i `benchmark_emotagger_pelny.py` uzupełniają brakujące rekordy. `benchmark.py` pozostaje skryptem wcześniejszego pilotażu na 50 tekstach; przy ponownym pilotażu należy wskazać inny katalog wynikowy.

## Zależności i uruchomienie

Polecenia PowerShell w katalogu `etap1`:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --extra-index-url https://pypi.clarin-pl.eu/simple/ -r requirements.txt
.\.venv\Scripts\python.exe benchmark_pelny.py tabularis
.\.venv\Scripts\python.exe benchmark_emotagger_pelny.py
```

TabularisAI pobiera dwa modele Hugging Face we wskazanych w kodzie wersjach. Emotagger wymaga lokalnego `config.yml` z kluczem API (`API_TOKEN`) i `BASE_URL: https://services.clarin-pl.eu/api/v1`. Nie należy publikować tego pliku. Klient używa `lpmn_client_biz` i potoku `any2txt`, `emotagger`; uwzględnia ograniczenia HTTP 429.

Powyższe polecenia wznawiają przebieg, nie są potrzebne do odtworzenia metryk. Metadane zapisane przy rozpoczęciu eksperymentu zachowano bez zmian: w przypadku Emotaggera identyfikator w metadanych pochodzi z pierwszych 50 tekstów, a kompletność 175 rekordów potwierdzana jest przez skrypt analityczny.

Eksport WWW dla podzbioru 50 znajduje się w `wyniki/emotagger_www_50.*`; wyniki API są podstawą głównego porównania. Czas API obejmuje sieć, kolejkę i pobranie odpowiedzi. Wyniki punktowe zachowano bez wymuszania wyboru klasy referencyjnej.

Źródła: [Emotagger](https://wiki.clarin-pl.eu/pl/nlpservices/list/emotagger), [TabularisAI — sentyment](https://huggingface.co/tabularisai/multilingual-sentiment-analysis), [TabularisAI — emocje](https://huggingface.co/tabularisai/multilingual-emotion-classification).
