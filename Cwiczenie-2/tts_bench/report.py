"""Raport z badania w formacie Markdown (wyniki/raport.md)."""

from __future__ import annotations

from datetime import datetime

from .dataset import CATEGORIES
from .evaluate import CRITERIA
from .listening import CRITERIA_CLIP, ERROR_TYPES


def display(result: dict, s: str) -> str:
    c = result["config"][s]
    # system Google opisujemy nazwą modelu (Chirp 3 HD), nie całą usługą Google TTS
    return {"piper": "Piper", "google": "Chirp 3 HD (Google Cloud TTS)"}.get(
        c.get("adapter"), s) + f" ({c.get('voice')})"


def f(x, d=2, suffix=""):
    return "—" if x is None else f"{x:.{d}f}{suffix}"


def pct(x, d=1):
    return "—" if x is None else f"{100 * x:.{d}f}%"


def table(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + " --- |" * len(header)]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def render_report(r: dict) -> str:
    S = r["systems"]
    names = [display(r, s) for s in S]
    st = r["stats"]
    out = ["# Ocena porównawcza syntezy mowy polskiej (TTS)\n",
           f"Wygenerowano automatycznie: {datetime.now():%Y-%m-%d %H:%M}. "
           "Opis metodyki: `sprawozdanie/Gawlowski_Wojtun_Interfejsy_Konwersacyjne_Cwiczenie_2_Sprawozdanie.pdf`.\n"]
    add = out.append

    add("## 1. Zbiór tekstów\n")
    add(table(["Wielkość", "Wartość"], [
        ["teksty", st["texts"]], ["autorzy", st["authors"]], ["słowa", st["words"]],
        ["znaki", st["characters"]], ["teksty z „?” lub „!”", st["marked"]],
        ["podzbiór odsłuchowy", f"{len(r['subset'])} tekstów × {len(S)} systemy = "
                                f"{len(r['subset']) * len(S)} nagrań"]]))
    add("")
    add(table(["Kategoria", "Opis", "Teksty", "Śr. liczba słów"],
              [[c, d, st["per_category"][c], st["mean_words"][c]] for c, d in CATEGORIES.items()]))
    add("")

    add("## 2. Systemy\n")
    add(table(["System", "Parametry"], [[n, ", ".join(f"{k}={v}" for k, v in r["config"][s].items())]
                                        for s, n in zip(S, names)]))
    add("")

    add("## 3. Szybkość generowania (kryterium 7)\n")
    add("Czas od przekazania tekstu do syntezatora do otrzymania całego dźwięku, po rozgrzewce; "
        "„pierwszy dźwięk” — do otrzymania pierwszego fragmentu (Piper: pierwsze zdanie, "
        "Chirp 3 HD: pierwsza porcja strumienia). Chirp 3 HD: łącznie z przesłaniem przez internet.\n")
    add(table(["Miara"] + names, [
        ["udane syntezy"] + [f"{r['synthesis'][s]['ok']}/{r['synthesis'][s]['total']}" for s in S],
        ["mediana czasu syntezy"] + [f(r["synthesis"][s]["median_s"], 2, " s") for s in S],
        ["90. percentyl"] + [f(r["synthesis"][s]["p90_s"], 2, " s") for s in S],
        ["maksimum"] + [f(r["synthesis"][s]["max_s"], 2, " s") for s in S],
        ["mediana do pierwszego dźwięku"] + [f(r["synthesis"][s]["first_median_s"], 2, " s") for s in S],
        ["RTF (Σ czas / Σ długość dźwięku)"] + [f(r["synthesis"][s]["rtf"], 3) for s in S],
        ["wczytanie modelu / klienta"] + [f(r["synthesis"][s]["model_load_s"], 1, " s") for s in S],
        ["sprzęt"] + [r["synthesis"][s]["hardware"].get("processor", "—") for s in S],
    ]))
    add("\nMediana czasu syntezy według kategorii:\n")
    add(table(["Kategoria"] + names, [[c] + [
        f"{f(r['synthesis'][s]['per_category'][c]['median_s'], 2, ' s')} "
        f"(pierwszy dźwięk {f(r['synthesis'][s]['per_category'][c]['first_median_s'], 2, ' s')})"
        for s in S] for c in CATEGORIES]))
    add("")

    add("## 4. Miary obiektywne nagrań\n")
    add(table(["Miara"] + names, [
        ["tempo (słowa/min, bez ciszy na brzegach)"] + [f(r["audio"][s]["words_per_min"], 0) for s in S],
        ["pauzy ≥ 250 ms na 10 słów"] + [f(r["audio"][s]["pauses_per_10_words"], 2) for s in S],
        ["udział pauz w czasie mowy"] + [pct(r["audio"][s]["pause_share"]) for s in S],
        ["najdłuższa pauza"] + [f(r["audio"][s]["longest_pause_s"], 2, " s") for s in S],
        ["cisza przed mową (mediana)"] + [f(r["audio"][s]["lead_silence_median_s"], 2, " s") for s in S],
        ["nagrania z przesterowaniem"] + [r["audio"][s]["clipped_texts"] for s in S],
    ]))
    if r.get("tempo"):
        t = r["tempo"]
        add(f"\nStosunek czasu mowy {display(r, t['pair'][1])} / {display(r, t['pair'][0])} "
            f"dla tych samych tekstów: mediana {f(t['ratio_median'])} "
            f"(10.–90. percentyl {f(t['ratio_p10'])}–{f(t['ratio_p90'])}).\n")
    if r["asr"]:
        add("### Zrozumiałość dla ASR (pomocniczo)\n")
        add("Transkrypcja nagrań przez Google Speech-to-Text, model ASR `chirp_3` (inny model niż "
            "syntezator Chirp 3 HD), WER względem tekstu po normalizacji z ćwiczenia 1. "
            "Rozbieżności wskazują kandydatów na błędy wymowy; nie zastępują odsłuchu.\n")
        A = r["asr"]
        add(table(["Kategoria"] + names, [["wszystkie"] + [
            f"WER {pct(A[s]['wer'])}, bezbłędnie {A[s]['perfect']}/{A[s]['texts']}" if s in A else "—"
            for s in S]] + [[c] + [
            f"WER {pct(A[s]['per_category'][c]['wer'])}" if s in A else "—" for s in S]
            for c in CATEGORIES]))
        for s in S:
            if s in r["asr"]:
                add(f"\nNajczęstsze rozbieżności — {display(r, s)} (tekst → ASR): " + ", ".join(
                    f"„{a}” → „{b}” ×{n}" for (a, b), n in r["asr"][s]["top_diffs"][:12]))
        add("")

    rt = r.get("ratings")
    add("## 5. Oceny odsłuchowe\n")
    if not rt:
        add("Brak ocen. Zestaw odsłuchowy: `wyniki/odsluch/formularz.html`; wyeksportowane pliki CSV "
            "należy umieścić w `wyniki/oceny/` i ponownie uruchomić `evaluate`.\n")
    else:
        add(f"Oceniający: {', '.join(rt['raters'])}; ocen nagrań: {rt['n_ratings']}.\n")
        add(table(["Kryterium"] + names, [
            [CRITERIA[c]] + [
                f"{f(rt['systems'][s]['criteria'][c]['mean'])}"
                + (f" [{f(rt['systems'][s]['criteria'][c]['ci'][0])}; {f(rt['systems'][s]['criteria'][c]['ci'][1])}]"
                   if rt['systems'][s]['criteria'][c]['ci'] else "") for s in S]
            for c in ["k2", "k3", "k4", "k5", "k8"]] + [
            [CRITERIA["k6"] + " (Likert)"] + [f(rt["systems"][s]["stability_likert"]) for s in S],
            [CRITERIA["k1"] + " — błędy na nagranie"] + [f(rt["systems"][s]["errors_per_clip"]) for s in S],
        ]))
        add("\nŚrednia ocen (kryteria 2–5, 8) według kategorii:\n")
        add(table(["Kategoria"] + names, [[c] + [f(rt["systems"][s]["per_category"][c]["mean"]) for s in S]
                                          for c in CATEGORIES]))
        add("\nBłędy wymowy (liczba wskazań):\n")
        add(table(["Typ błędu"] + names, [[d] + [rt["systems"][s]["errors"][e] for s in S]
                                         for e, d in ERROR_TYPES.items()]))
        if rt["pairs"]:
            add(f"\nPorównanie sparowane ({names[0]} − {names[1]}, średnia po oceniających dla tekstu):\n")
            add(table(["Kryterium", "Teksty", "Różnica", "95% CI", "p (Wilcoxon)", "lepszy A/B/remis"], [
                [CRITERIA.get(c, "Błędy wymowy na nagranie"), p["n"], f(p["diff"]),
                 f"[{f(p['ci'][0])}; {f(p['ci'][1])}]" if p["ci"] else "—",
                 "<0.001" if p["p"] is not None and p["p"] < 0.001 else f(p["p"], 3),
                 f"{p['a_better']}/{p['b_better']}/{p['ties']}"] for c, p in rt["pairs"].items()]))
        if rt.get("per_rater"):
            add("\nKażdy oceniający osobno (średnia kryteriów 2–5 i 8; błędy na nagranie; "
                "teksty, w których lepszy był dany system):\n")
            add(table(["Oceniający"] + [f"{n}: średnia / błędy" for n in names] + ["lepszy A/B/remis"], [
                [rater] + [f"{f(d['systems'][s]['mean'])} / {f(d['systems'][s]['errors_per_clip'])}" for s in S]
                + [f"{d['wins']['a']}/{d['wins']['b']}/{d['wins']['ties']}" if d["wins"] else "—"]
                for rater, d in rt["per_rater"].items()]))
            add("\nStabilność (kryterium 6) ocenili: " + ", ".join(
                f"{display(r, s)} — {', '.join(rt['systems'][s]['stability_raters']) or 'nikt'}" for s in S) + "\n")
        if rt.get("agreement"):
            add("\nZgodność oceniających:\n")
            add(table(["Kryterium", "Spearman", "różnica ≤ 1", "średnia |różnica|"], [
                [CRITERIA_CLIP[c][0], f(a["spearman"]), pct(a["within_1"], 0), f(a["mad"])]
                for c, a in rt["agreement"].items()]))
        for s in S:
            cm = rt["comments"].get(s, [])
            if cm:
                add(f"\nUwagi oceniających — {display(r, s)}:\n")
                add("\n".join(f"- {c['text_id']} ({c['rater']}): {c['comment']}" for c in cm[:30]))
        add("")
    return "\n".join(out) + "\n"
