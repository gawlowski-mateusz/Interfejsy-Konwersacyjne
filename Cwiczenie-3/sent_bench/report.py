"""Raport z badania w formacie Markdown (wyniki/raport.md)."""

from __future__ import annotations

from datetime import datetime

from .dataset import EMOTIONS, SENTIMENTS, TAG_LABELS
from .evaluate import TASK_LABEL, TASKS
from .metrics import MISSING


def display(r: dict, s: str) -> str:
    c = r["config"][s]
    if c.get("adapter") == "bielik":
        return "Bielik 11B v2.3"
    if c.get("adapter") == "gemini":
        v = r["results"][s].get("model_versions") or {}
        return f"Gemini ({next(iter(v), c.get('model'))})"
    return s


def f(x, d=2):
    return "—" if x is None else f"{x:.{d}f}"


def pct(x, d=1):
    return "—" if x is None else f"{100 * x:.{d}f}%"


def table(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + " --- |" * len(header)]
    out += ["| " + " | ".join(str(c) for c in row) + " |" for row in rows]
    return "\n".join(out)


def ci(x):
    return f"[{pct(x[0])}; {pct(x[1])}]" if x else ""


def render_report(r: dict) -> str:
    S, st, R = r["systems"], r["stats"], r["results"]
    names = [display(r, s) for s in S]
    out = ["# Ocena narzędzi do rozpoznawania sentymentu i emocji (język polski)\n",
           f"Wygenerowano automatycznie: {datetime.now():%Y-%m-%d %H:%M}. Opis metodyki: "
           "`sprawozdanie/Gawlowski_Wojtun_Interfejsy_Konwersacyjne_Cwiczenie_3_Sprawozdanie.pdf`.\n"]
    add = out.append
    add("## 1. Zbiór\n")
    add(f"{st['texts']} wypowiedzi od {st['authors']} autorów, {st['words']} słów "
        f"(mediana {st['words_median']}, od {st['words_min']} do {st['words_max']}). "
        f"Wyłączone: {', '.join(f'{a} ({b})' for a, b in st['excluded']) or 'brak'}.\n")
    for w in r["warnings"]:
        add(f"- uwaga: {w}")
    add("")
    add(table(["Sentyment \\ emocja"] + list(EMOTIONS) + ["razem"],
              [[s] + [st["pairs"].get(f"{s}-{e}", 0) for e in EMOTIONS] + [st["sentiment"].get(s, 0)]
               for s in SENTIMENTS]))
    add("")
    add(table(["Cecha", "Wypowiedzi"], [[TAG_LABELS[k], v] for k, v in st["tags"].items()]))
    add("")
    if not S:
        add("Brak wyników klasyfikacji — uruchom `python -m sent_bench classify --system <nazwa>`.\n")
        return "\n".join(out) + "\n"

    add("## 2. Wyniki ogólne\n")
    rows = []
    for task in TASKS:
        for key, label in [("accuracy", "accuracy"), ("macro_precision", "precision (makro)"),
                           ("macro_recall", "recall (makro)"), ("macro_f1", "F1 (makro)"),
                           ("weighted_f1", "F1 (ważone)"), ("kappa", "kappa Cohena")]:
            row = [f"{TASK_LABEL[task]}: {label}"]
            for s in S:
                v = R[s][task][key]
                extra = ""
                if key in ("accuracy", "macro_f1"):
                    extra = " " + ci(R[s][task]["ci"][key])
                row.append((pct(v) if key != "kappa" else f(v)) + extra)
            rows.append(row)
    rows.append(["sentyment i emocja jednocześnie"] + [pct(R[s]["joint_accuracy"]) for s in S])
    rows.append(["niepoprawne odpowiedzi"] + [R[s]["invalid"] for s in S])
    add(table(["Miara"] + names, rows))
    add("")

    for task, labels in TASKS.items():
        add(f"## 3. {TASK_LABEL[task].capitalize()} — wyniki dla klas\n")
        add(table(["Klasa", "liczność"] + [f"{n}: P / R / F1" for n in names],
                  [[c, R[S[0]][task]["per_class"][c]["support"]]
                   + [" / ".join(f(R[s][task]["per_class"][c][k]) for k in ("precision", "recall", "f1"))
                      for s in S] for c in labels]))
        add("")
        for s, n in zip(S, names):
            add(f"Macierz pomyłek — {n} (wiersze: ocena referencyjna, kolumny: wynik narzędzia):\n")
            add(table(["ref \\ wynik"] + labels + [MISSING],
                      [[c] + row for c, row in zip(labels, R[s][task]["confusion"])]))
            add("")

    add("## 4. Odporność: wyniki według cech wypowiedzi (accuracy)\n")
    rows = []
    for tag, label in TAG_LABELS.items():
        for flag in ("tak", "nie"):
            key = f"{tag}={flag}"
            row = [f"{label}: {flag}", R[S[0]]["tags"][key]["n"]]
            for s in S:
                t = R[s]["tags"][key]
                row.append(f"{pct(t['sentiment']['acc'], 0)} / {pct(t['emotion']['acc'], 0)}")
            rows.append(row)
    add(table(["Cecha", "n"] + [f"{n}: sentyment / emocja" for n in names], rows))
    add("")
    for s, n in zip(S, names):
        add(f"Ironia (n={sum(R[s]['irony_predicted_as'].values())}) rozpoznana przez {n} jako: "
            + ", ".join(f"{k} ×{v}" for k, v in sorted(R[s]["irony_predicted_as"].items(), key=lambda x: -x[1])))
    add("")

    if r["pairs"]:
        add("## 5. Porównanie narzędzi\n")
        rows = []
        for key, p in r["pairs"].items():
            a, b = key.split("|")
            for task in TASKS:
                m = p[task]["mcnemar"]
                rows.append([f"{display(r, a)} vs {display(r, b)}", TASK_LABEL[task],
                             pct(p[task]["agreement"]), f(p[task]["kappa"]),
                             f"{m['a_only']}/{m['b_only']}", f(m["p"], 3), pct(p[task]["oracle"])])
        add(table(["Para", "Zadanie", "zgodność", "kappa", "tylko A / tylko B dobrze",
                   "p (McNemar)", "którekolwiek dobrze"], rows))
        add("")

    add("## 6. Czas klasyfikacji (jedna wypowiedź)\n")
    add(table(["Miara"] + names, [
        ["mediana"] + [f(R[s]["timing"]["median_s"]) + " s" for s in S],
        ["90. percentyl"] + [f(R[s]["timing"]["p90_s"]) + " s" for s in S],
        ["maksimum"] + [f(R[s]["timing"]["max_s"]) + " s" for s in S],
        ["wypowiedzi na minutę"] + [f(R[s]["timing"]["per_minute"], 1) for s in S],
        ["tokeny odpowiedzi (mediana)"] + [f(R[s]["timing"]["tokens_out_median"], 0) for s in S],
        ["wczytanie modelu / klienta"] + [f(R[s]["timing"]["model_load_s"], 1) + " s" for s in S],
        ["uruchomienie"] + [f"lokalnie, {R[s]['timing']['hardware'].get('processor', '—')}"
                            if r["config"][s]["adapter"] == "bielik" else "API Google (przez internet)"
                            for s in S],
    ]))
    add("")
    add("## 7. Sygnały dla dialogu\n")
    rows = []
    for sig in R[S[0]]["signals"]:
        rows.append([sig] + [f"P {f(R[s]['signals'][sig]['precision'])}, R {f(R[s]['signals'][sig]['recall'])}, "
                             f"fałszywe alarmy {R[s]['signals'][sig]['fp']}" for s in S])
    rows.append(["negatywna uznana za pozytywną"] + [len(R[s]["negative_as_positive"]) for s in S])
    rows.append(["odwrócony wydźwięk (poz. ↔ neg.)"] + [len(R[s]["polarity_flips"]) for s in S])
    add(table(["Sygnał"] + names, rows))
    add("")
    add("## 8. Pewność deklarowana przez model\n")
    add(table(["Pewność"] + [f"{n}: n / trafność obu etykiet" for n in names],
              [[b["bin"]] + [f"{R[s]['calibration']['bins'][i]['n']} / {pct(R[s]['calibration']['bins'][i]['joint_accuracy'], 0)}"
                             for s in S] for i, b in enumerate(R[S[0]]["calibration"]["bins"])]))
    add("")
    add("## 9. Wypowiedzi błędnie sklasyfikowane przez wszystkie narzędzia\n")
    items = {u.id: u for u in r["items"]}
    for task in TASKS:
        add(f"**{TASK_LABEL[task]}** ({len(r['hard'][task])}):\n")
        for i in r["hard"][task][:40]:
            u = items[i]
            preds = ", ".join(f"{n}: {(r['records'][s].get(i) or {}).get(task)}" for s, n in zip(S, names))
            add(f"- `{i}` — ref. {getattr(u, task)}; {preds} — „{u.text[:160]}”")
        add("")
    return "\n".join(out) + "\n"
