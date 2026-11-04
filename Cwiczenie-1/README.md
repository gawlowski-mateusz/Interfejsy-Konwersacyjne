# Ćwiczenie 1 — badanie porównawcze systemów ASR

Rozwiązanie ćwiczenia „Badanie porównawcze systemów rozpoznawania mowy (ASR) na potrzeby projektowanych interfejsów konwersacyjnych” dla projektu **asystenta hurtowni części samochodowych Toyota/Lexus** — asystent na podstawie modelu samochodu i nazwy części proponuje pasujące części zamienne z magazynu.

| Plik | Zawartość |
| --- | --- |
| [sprawozdanie/sprawozdanie.pdf](sprawozdanie/sprawozdanie.pdf) | sprawozdanie: metodyka, 9 kryteriów, ocena ważona, wyniki i wnioski dla projektu (źródło: [sprawozdanie.tex](sprawozdanie/sprawozdanie.tex)) |
| [results/raport.md](results/raport.md) | pełne tabele wyników wygenerowane przez `evaluate` |
| [config.toml](config.toml) | wagi kryteriów, progi ocen, parametry systemów, oceny integracji |
| [asr_bench/](asr_bench/) | pakiet wykonujący badanie |
| [data/](data/) | transkrypcje z oznaczeniami encji (`transkrypcje/`), metadane nagrań (warunki akustyczne, dziedzina interfejsu); nagrania WAV po `prepare` (`audio/`, poza repozytorium) |
| [tests/](tests/) | testy normalizacji, metryk i całego przepływu — wyłącznie na danych z `../nagrania-testowe` |

Jedynym źródłem danych jest wspólna baza nagrań roku w katalogu `../nagrania-testowe`.

## Instalacja

Python 3.11+.

```bash
pip install -r requirements.txt          # rdzeń: ewaluacja, raport, przygotowanie audio
```

Zależności systemów ASR instaluje się tylko tam, gdzie dany system będzie uruchamiany:

| System | Pakiety | Wymagania |
| --- | --- | --- |
| Whisper large-v3 | `pip install faster-whisper` | GPU NVIDIA (CUDA 12, cuDNN 9) albo CPU: `device = "cpu"`, `compute_type = "float32"` lub `"int8"` |
| Parakeet-TDT-0.6b-v3 | `pip install "onnx-asr[cpu,hub]"` (`backend = "onnx"`) albo `pip install "nemo_toolkit[asr]"` (`backend = "nemo"`) | ONNX: dowolny CPU; NeMo: GPU NVIDIA, najlepiej Linux |
| Google Chirp | `pip install google-cloud-speech` | projekt GCP z włączonym Speech-to-Text API, `gcloud auth application-default login` |
| Amazon Transcribe | `pip install amazon-transcribe boto3` | konto AWS, poświadczenia w `~/.aws` lub zmiennych środowiskowych |

Formaty WAV, FLAC, OGG i MP3 obsługuje pakiet `soundfile`, M4A — PyAV (instalowany razem z `faster-whisper`) albo `ffmpeg` w `PATH`.

Do kompilacji sprawozdania potrzebna jest dystrybucja LaTeX z LuaLaTeX (np. MiKTeX). `latexmk` jest opcjonalny — to skrypt Perla, więc bez zainstalowanego Perla (np. Strawberry Perl) kompilacja wywołuje LuaLaTeX bezpośrednio, dwa razy.

**Bez karty NVIDIA** (tak przeprowadzono badanie główne) oba modele lokalne działają na CPU: Whisper przez `faster-whisper` z `device = "cpu"`, a Parakeet przez `onnx-asr`. Żaden z nich nie używa wtedy karty graficznej. Czasy przetwarzania całego zbioru podaje sprawozdanie (rozdz. 7). Pomiar na karcie NVIDIA (wykonany na laptopie z GeForce GTX 1650 Ti Max-Q, wyniki w `results/*/gpu.*`) opisuje sekcja „Pomiar na GPU” niżej; oba modele trzeba wtedy uruchomić na tym samym GPU, bo inaczej pomiar czasu nie będzie porównywalny.

**Długie obciążenie CPU.** Komputer badawczy wyłączał się przy wielominutowym pełnym obciążeniu 8 wątków przez Whispera w `float32`, dlatego `config.toml` ogranicza oba systemy do `cpu_threads = 4`, Whisper używa `compute_type = "int8"` (ok. 2× mniej obliczeń; na próbce transkrypcje identyczne jak w `float32`), a między nagraniami jest przerwa `pause_s = 1` (nie wlicza się do pomiaru czasu). Przerwany przebieg wznawia się tym samym poleceniem.

## Przebieg badania

```bash
# 1. Nagrania roku (podfoldery osób, nazwy <nr albumu>-<nr>.wav/.mp3/.m4a)
python -m asr_bench prepare --input ../nagrania-testowe   # WAV 16 kHz mono -> data/audio/, poziomy,
                                                          # SNR i warunki akustyczne -> data/metadata.csv
#    transkrypcje z oznaczeniami encji: data/transkrypcje/<nr albumu>-<nr>.txt
python -m asr_bench validate                              # błędy nazw/oznaczeń, statystyki zbioru

# 2. Transkrypcja (systemy kolejno, nie równolegle — pomiar czasu)
python -m asr_bench transcribe --system parakeet
python -m asr_bench transcribe --system whisper
python -m asr_bench transcribe --system google            # gcloud auth application-default login
python -m asr_bench transcribe --system amazon            # klucze IAM w ~/.aws

# 2a. Podpowiedzi słownictwa na podzbiorze motoryzacyjnym ([domain] w config.toml)
python -m asr_bench aws-vocab                             # słownik w AWS; poczekać na status READY
python -m asr_bench transcribe --system whisper --hints --domain
python -m asr_bench transcribe --system google --hints --domain
python -m asr_bench transcribe --system amazon --hints --domain

# 3. Ewaluacja, raport i PDF sprawozdania
python -m asr_bench evaluate --pdf
```

`evaluate` tworzy w `results/`:

- `raport.md` — wszystkie tabele: zbiór, ocena ważona, WER/CER w kategoriach, encje i intencje, odporność, szybkość, stabilność, integracja, porównania sparowane, analiza błędów,
- `podsumowanie.json` — te same dane w formie maszynowej,
- `wyniki_wypowiedzi.csv` — wynik każdej wypowiedzi dla każdego systemu (do własnych analiz w arkuszu),
- `latex/` — tabele (`tab_*.tex`) i makra z liczbami (`makra.tex`) wczytywane przez sprawozdanie.

### Sprawozdanie (LaTeX → PDF)

Źródłem jest `sprawozdanie/sprawozdanie.tex`; nie zawiera ono wpisanych ręcznie wyników pomiarów — tabele i liczby w tekście pochodzą z `results/latex/`, więc po każdym `evaluate` PDF odpowiada ostatniemu przebiegowi badania. PDF powstaje automatycznie:

- `python -m asr_bench evaluate --pdf` (ewaluacja + kompilacja) albo `python -m asr_bench pdf` (sama kompilacja),
- w VS Code z rozszerzeniem LaTeX Workshop — przy każdym zapisie pliku `.tex` (ustawienia w `../.vscode/settings.json`),
- ręcznie: `latexmk` w katalogu `sprawozdanie/` (konfiguracja w `sprawozdanie/latexmkrc`: LuaLaTeX, pliki pomocnicze w `build/`).

### Pomiar na GPU (drugi komputer z kartą NVIDIA)

Wyniki główne pochodzą z CPU. Pomiar na GPU jest drugim scenariuszem sprzętowym: te same nagrania, ustawienia dekodowania i reguły oceny, inny sprzęt. Ustawienia GPU są w profilach `[systems.whisper.profiles.gpu]` i `[systems.parakeet.profiles.gpu]` w `config.toml`. Whisper działa w trybie `int8_float16` (wagi int8 jak na CPU, mieści się w 4 GB VRAM), Parakeet w pełnej precyzji przez CUDA.

Na komputerze z kartą NVIDIA (Windows, sterownik z obsługą CUDA 12, Python 3.11 lub 3.12):

1. Skopiuj cały folder `Cwiczenie-1` razem z `data/audio` (ok. 75 MB). Folder `nagrania-testowe` nie jest potrzebny.
2. W folderze `Cwiczenie-1` uruchom `powershell -ExecutionPolicy Bypass -File .\pomiar-gpu.ps1`. Skrypt:
   - tworzy środowisko `.venv` z `faster-whisper`, `onnx-asr` i `onnxruntime-gpu[cuda,cudnn]==1.26.*` (biblioteki CUDA 12 i cuDNN 9 instalują się jako pakiety pip, bez CUDA Toolkit; nowsze onnxruntime-gpu przechodzą na CUDA 13, z którą CTranslate2 4.x nie działa — Whisper zgłasza wtedy brak `cublas64_12.dll`),
   - sprawdza kartę poleceniem `python -m asr_bench gpu-check`,
   - uruchamia po kolei `transcribe --system parakeet --profile gpu` i `transcribe --system whisper --profile gpu`.

   Przy pierwszym uruchomieniu modele pobierają się z Hugging Face (ok. 3 GB Whisper i 2,5 GB Parakeet).
3. Skopiuj z powrotem cztery pliki: `results/whisper/gpu.jsonl`, `results/whisper/gpu.meta.json`, `results/parakeet/gpu.jsonl`, `results/parakeet/gpu.meta.json`.
4. Na komputerze badawczym uruchom `python -m asr_bench evaluate --pdf`. Raport dostaje sekcję „Pomiar na GPU”, a sprawozdanie akapit i tabelę CPU/GPU. Bez tych plików obie sekcje są pomijane.

Jeśli Parakeet nie załaduje dostawcy CUDA, przebieg przerywa się z komunikatem, zamiast po cichu liczyć na CPU. Metadane przebiegu zapisują kartę, sterownik, wersje bibliotek i faktycznie użyte urządzenie.

### Podzbiór dziedzinowy

Sekcja `[domain]` w `config.toml` wskazuje mówców, których nagrania dotyczą samochodów (części, serwis, zakup auta). Raport i sprawozdanie podają dla tego podzbioru osobno WER, nazwy własne, liczby, kody alfanumeryczne (etykieta `[kod: …]`: numery części, oznaczenia modeli i rozmiarów) oraz intencje — to miary najbliższe zadaniu asystenta części Toyota/Lexus.

Przerwaną transkrypcję wznawia się tym samym poleceniem; nagrania z poprawnym wynikiem są pomijane (`--force` zaczyna od nowa). Linie uszkodzone przez nagłe przerwanie procesu są pomijane i przetwarzane ponownie.

### Wyniki z innych źródeł

Jeśli system uruchomiono poza pakietem (np. w konsoli dostawcy), wystarczy zapisać jego wyniki w `results/<nazwa>/base.jsonl`, po jednej linii na nagranie:

```json
{"id": "266539-2", "text": "Czy pociąg do Krakowa o 16:20 jest opóźniony?", "status": "ok", "processing_time": 0.26, "audio_duration": 4.95}
```

i dodać sekcję `[systems.<nazwa>]` w `config.toml`.

## Testy

```bash
pip install pytest
python -m pytest
```

Testy używają wyłącznie danych ze zbioru `../nagrania-testowe`: transkrypcji z `data/transkrypcje`, nagrań z `data/audio` i wyników systemów z `results/*/base.jsonl`. Nie uruchamiają modeli ASR, więc nie obciążają długo procesora. Pary w `test_normalize.py` to fragment referencji i ten sam fragment w zapisie zwróconym przez Whispera albo Parakeeta. `test_metrics.py` sprawdza WER, encje i intencje na konkretnych wypowiedziach. `test_dataset.py` waliduje zbiór i wykonuje pełną ewaluację z raportem (do katalogu tymczasowego). Testy wymagające nagrań albo wyników są pomijane, jeśli ich brak.
