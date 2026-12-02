# Ćwiczenie 3 — ocena narzędzi do rozpoznawania sentymentu i emocji

Porównanie dwóch bezpłatnych narzędzi dla języka polskiego na wspólnym zbiorze roku
(`../teksty-sentyment`, 175 wypowiedzi z oceną referencyjną w nazwie pliku):

| Narzędzie | Uruchomienie | Etykiety |
| --- | --- | --- |
| **Bielik 11B v2.3 Instruct** (SpeakLeash, Apache 2.0) | lokalnie, llama.cpp na CPU, GGUF Q6_K | sentyment (3) + emocja (6, z ironią), pewność, uzasadnienie |
| **Gemini 3.5 Flash-Lite** (Google, Gemini API — plan bezpłatny) | API w chmurze | jak wyżej |

Oba modele dostają to samo polecenie (`sent_bench/prompt.py`): definicje etykiet z `readme.txt`
zbioru, bez przykładów ze zbioru (zero-shot), odpowiedź w JSON. Szczegóły metodyki i wyniki:
`sprawozdanie/Gawlowski_Wojtun_Interfejsy_Konwersacyjne_Cwiczenie_3_Sprawozdanie.pdf`.

## Instalacja

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install llama-cpp-python==0.3.19 --extra-index-url https://abetlen.github.io/llama-cpp-python/whl/cpu --only-binary llama-cpp-python
.venv\Scripts\python -m pip install -r requirements.txt
# Bielik 11B v2.3 (GGUF Q6_K, 9,2 GB) → modele/bielik/
curl -L -o modele/bielik/Bielik-11B-v2.3-Instruct.Q6_K.gguf https://huggingface.co/speakleash/Bielik-11B-v2.3-Instruct-GGUF/resolve/main/Bielik-11B-v2.3-Instruct.Q6_K.gguf
# Gemini: klucz z Google AI Studio (aistudio.google.com → Get API key), w zmiennej środowiskowej
setx GEMINI_API_KEY "<klucz>"
```

## Przebieg

```powershell
.venv\Scripts\python -m sent_bench validate                   # zbiór: etykiety, duplikaty, cechy
.venv\Scripts\python -m sent_bench classify --system bielik   # ok. 1 h na CPU (Ryzen 7 7700)
.venv\Scripts\python -m sent_bench classify --system gemini
.venv\Scripts\python -m sent_bench evaluate --pdf             # miary, raport, LaTeX, PDF
```

Klasyfikację można przerwać i wznowić — gotowe wypowiedzi są pomijane (`--force` liczy od nowa).

Wyniki (`wyniki/`):

- `zbior_referencyjny.csv` — zestaw testowy z oceną referencyjną i cechami wypowiedzi,
- `<narzędzie>/klasyfikacja.jsonl` — odpowiedź modelu, etykiety, pewność, uzasadnienie, czas,
- `porownanie.csv` — wszystkie wypowiedzi z wynikami obu narzędzi,
- `raport.md`, `podsumowanie.json` — miary (accuracy, precision, recall, F1, macierze pomyłek,
  kappa, McNemar, wyniki według cech, czas, kalibracja pewności, sygnały dla dialogu),
- `latex/` — makra i tabele dla sprawozdania i prezentacji.

Prezentacja: `prezentacja/prezentacja.tex` (pdflatex ×2 w folderze `prezentacja/`).

## Testy

```powershell
.venv\Scripts\python -m pytest
```
