"""Wyniki w formacie LaTeX dla sprawozdania (wyniki/latex/).

Sprawozdanie nie zawiera wpisanych ręcznie liczb: tabele są wczytywane przez \\input,
a liczby w tekście przez makra \\wynik{system}{klucz} i \\zbior{klucz}.
Przełączniki \\ifoceny i \\ifasr włączają części zależne od ocen odsłuchowych i od ASR.
"""

from __future__ import annotations

from pathlib import Path

from .dataset import CATEGORIES
from .evaluate import CRITERIA
from .listening import CRITERIA_CLIP, ERROR_TYPES

_ESC = {"&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#", "_": r"\_", "{": r"\{", "}": r"\}",
        "~": r"\textasciitilde{}", "^": r"\textasciicircum{}", "\\": r"\textbackslash{}"}
CAT_LABEL = {"info": "komunikaty", "qna": "pytania i odpowiedzi", "numbers": "liczby, daty, skróty",
             "long": "długie wypowiedzi", "unique-foreign": "nazwy własne i obce"}


def esc(s: str) -> str:
    return "".join(_ESC.get(c, c) for c in str(s))


def num(x, d=1):
    return "---" if x is None else f"{x:.{d}f}".replace(".", ",")


def sec(x, d=2):
    return "---" if x is None else num(x, d) + r"\,s"


def pct(x, d=1):
    return "---" if x is None else num(100 * x, d) + r"\,\%"


def name(r: dict, s: str) -> str:
    # system Google opisujemy nazwą modelu (Chirp 3 HD), nie całą usługą Google TTS
    return {"piper": "Piper", "google": "Chirp 3 HD"}.get(r["config"][s].get("adapter"), s)


def voice(r: dict, s: str) -> str:
    return esc(r["config"][s].get("voice", ""))


def _tabular(spec, header, rows, total=None, width=None):
    head = header if isinstance(header, str) else " & ".join(header) + r" \\"
    env = "tabularx" if width else "tabular"
    opening = rf"\begin{{tabularx}}{{{width}}}{{{spec}}}" if width else rf"\begin{{tabular}}{{{spec}}}"
    out = ["% Wygenerowane automatycznie przez `python -m tts_bench evaluate` — nie edytować.",
           opening, r"\toprule", head, r"\midrule"]
    out += [" & ".join(str(c) for c in row) + r" \\" for row in rows]
    if total:
        out += [r"\midrule", " & ".join(total) + r" \\"]
    out += [r"\bottomrule", rf"\end{{{env}}}"]
    return "\n".join(out) + "\n"


def _macros(r: dict) -> str:
    S, st = r["systems"], r["stats"]
    rt = r.get("ratings")
    lines = [
        "% Wygenerowane automatycznie przez `python -m tts_bench evaluate` — nie edytować.",
        r"\providecommand{\wynikbrak}[1]{\textbf{\textcolor{red}{??#1}}}",
        r"\providecommand{\wynik}[2]{\ifcsname wynik/#1/#2\endcsname\csname wynik/#1/#2\endcsname"
        r"\else\wynikbrak{#1/#2}\fi}",
        r"\providecommand{\zbior}[1]{\ifcsname zbior/#1\endcsname\csname zbior/#1\endcsname"
        r"\else\wynikbrak{#1}\fi}",
        r"\newif\ifoceny" + (r" \ocenytrue" if rt else ""),
        r"\newif\ifasr" + (r" \asrtrue" if r["asr"] else ""),
    ]

    def define(prefix, key, value):
        lines.append(rf"\expandafter\def\csname {prefix}/{key}\endcsname{{{value}}}")

    z = {"teksty": st["texts"], "autorzy": st["authors"], "slowa": st["words"],
         "znaki": st["characters"], "oznaczone": st["marked"], "podzbior": len(r["subset"]),
         "nagraniaOdsluch": len(r["subset"]) * len(S), "systemy": len(S),
         **{f"kat{c}": n for c, n in st["per_category"].items()},
         **{f"slowa{c}": num(v) for c, v in st["mean_words"].items()}}
    if r.get("tempo"):
        t = r["tempo"]
        z.update({"tempoRatio": num(t["ratio_median"], 2), "tempoP10": num(t["ratio_p10"], 2),
                  "tempoP90": num(t["ratio_p90"], 2)})
    if rt:
        z.update({"oceniajacy": len(rt["raters"]), "liczbaOcen": rt["n_ratings"]})
        best = lambda k: max(S, key=lambda s: rt["systems"][s]["criteria"][k]["mean"] or 0)  # noqa: E731
        z["liderDialog"] = name(r, best("k8"))
        z["liderNaturalnosc"] = name(r, best("k3"))
    for k, v in z.items():
        define("zbior", k, v)

    for s in S:
        sy, au = r["synthesis"][s], r["audio"][s]
        v = {"nazwa": name(r, s), "glos": voice(r, s),
             "OK": f"{sy['ok']}/{sy['total']}", "BLEDY": len(sy["errors"]),
             "SYNmed": sec(sy["median_s"]), "SYNp90": sec(sy["p90_s"]), "SYNmax": sec(sy["max_s"]),
             "SYNmean": sec(sy["mean_s"]), "FIRSTmed": sec(sy["first_median_s"]),
             "FIRSTp90": sec(sy["first_p90_s"]), "RTF": num(sy["rtf"], 3),
             "LOAD": sec(sy["model_load_s"], 1), "AUDIOmin": num(sy["audio_total_min"], 1),
             "SYNmin": num(sy["synthesis_total_min"], 1),
             "CPU": esc(sy["hardware"].get("processor", "---")),
             "SYNmedraw": f"{sy['median_s']:.4f}", "FIRSTmedraw": f"{sy['first_median_s']:.4f}",
             "SYNp90raw": f"{sy['p90_s']:.4f}",
             "WPM": num(au["words_per_min"], 0), "PAUZY10": num(au["pauses_per_10_words"], 2),
             "PAUZYudzial": pct(au["pause_share"]), "PAUZAmax": sec(au["longest_pause_s"]),
             "CISZA": sec(au["lead_silence_median_s"]), "PRZESTER": au["clipped_texts"]}
        for c in CATEGORIES:
            pc = sy["per_category"][c]
            v[f"SYNmed{c}"] = sec(pc["median_s"])
            v[f"FIRSTmed{c}"] = sec(pc["first_median_s"])
        if s in r["asr"]:
            a = r["asr"][s]
            v.update({"ASRwer": pct(a["wer"]), "ASRperfect": f"{a['perfect']}/{a['texts']}",
                      **{f"ASRwer{c}": pct(a["per_category"][c]["wer"]) for c in CATEGORIES}})
        if rt:
            q = rt["systems"][s]
            for c in CRITERIA_CLIP:
                v[c.upper()] = num(q["criteria"][c]["mean"], 2)
            v["K6kto"] = esc(", ".join(q["stability_raters"])) or "---"
            v["K6n"] = q["stability_n"]
            for c in CATEGORIES:
                v[f"CAT{c}"] = num(q["per_category"][c]["mean"], 2)
            # wartości liczbowe (kropka) do wykresów w prezentacji
            for c in CRITERIA_CLIP:
                v[f"{c.upper()}raw"] = f"{q['criteria'][c]['mean']:.4f}"
            for c in CATEGORIES:
                if q["per_category"][c]["mean"] is not None:
                    v[f"CAT{c}raw"] = f"{q['per_category'][c]['mean']:.4f}"
            for e in ERROR_TYPES:
                v[f"ERR{e}"] = q["errors"][e]
            v["K1raw"] = f"{q['errors_per_clip']:.4f}"
            for rt_, d in rt.get("per_rater", {}).items():
                v[f"RATER{rt_}"] = num(d["systems"][s]["mean"], 2)
                v[f"RATERERR{rt_}"] = num(d["systems"][s]["errors_per_clip"], 2)
                v[f"RATER{rt_}raw"] = f"{d['systems'][s]['mean']:.4f}"
                v[f"RATERERR{rt_}raw"] = f"{d['systems'][s]['errors_per_clip']:.4f}"
                for c in CRITERIA_CLIP:
                    v[f"RATER{rt_}{c.upper()}"] = num(d["systems"][s][c], 2)
            v.update({"K6": num(q["stability_likert"], 2), "K1": num(q["errors_per_clip"], 2),
                      "ERRtotal": q["errors_total"], "CLIPSerr": pct(q["clips_with_errors"], 0),
                      "SPREAD": num(q["stability_spread"], 2), "OWN": num(q["own_vs_common"]["own"], 2),
                      "COMMON": num(q["own_vs_common"]["common"], 2)})
        for k, val in v.items():
            define(f"wynik/{s}", k, val)
    if rt:
        for rt_, d in rt.get("per_rater", {}).items():
            w = d.get("wins")
            if w:
                define("zbior", f"wygrane{rt_}", f"{w['a']}/{w['b']}/{w['ties']}")
                define("zbior", f"roznica{rt_}", num(w["diff"], 2))
                define("zbior", f"p{rt_}", "---" if w["p"] is None else
                       ("$<0{,}001$" if w["p"] < 0.001 else num(w["p"], 3)))
        for c, a in (rt.get("agreement") or {}).items():
            define("zbior", f"spearman{c.upper()}", num(a["spearman"], 2))
    if rt and rt.get("pairs"):
        for c, p in rt["pairs"].items():
            define("zbior", f"p{c}", "---" if p["p"] is None else
                   ("$<0{,}001$" if p["p"] < 0.001 else num(p["p"], 3)))
            define("zbior", f"d{c}", num(p["diff"], 2))
    return "\n".join(lines) + "\n"


def _tables(r: dict) -> dict[str, str]:
    S = r["systems"]
    names = [name(r, s) for s in S]
    st = r["stats"]
    t = {}
    t["zbior"] = _tabular("lrr", ["Kategoria", "Teksty", "Śr. liczba słów"],
                          [[CAT_LABEL[c], st["per_category"][c], num(st["mean_words"][c])]
                           for c in CATEGORIES],
                          [r"\textbf{razem}", str(st["texts"]), num(st["words"] / st["texts"])])
    sy = r["synthesis"]
    t["szybkosc"] = _tabular("l" + "r" * len(S), ["Miara"] + names, [
        ["udane syntezy"] + [f"{sy[s]['ok']}/{sy[s]['total']}" for s in S],
        ["mediana czasu syntezy"] + [sec(sy[s]["median_s"]) for s in S],
        ["90. percentyl"] + [sec(sy[s]["p90_s"]) for s in S],
        ["maksimum"] + [sec(sy[s]["max_s"]) for s in S],
        ["mediana do pierwszego dźwięku"] + [sec(sy[s]["first_median_s"]) for s in S],
        [r"RTF ($\Sigma T_{synt}/\Sigma T_{audio}$)"] + [num(sy[s]["rtf"], 3) for s in S],
        ["wczytanie modelu / klienta"] + [sec(sy[s]["model_load_s"], 1) for s in S],
    ])
    t["szybkosc_kategorie"] = _tabular("l" + "rr" * len(S),
        " & " + " & ".join(rf"\multicolumn{{2}}{{c}}{{{n}}}" for n in names) + r" \\" + "\n"
        + " ".join(rf"\cmidrule(lr){{{2 + 2 * i}-{3 + 2 * i}}}" for i in range(len(S))) + "\n"
        + "Kategoria" + " & całość & 1. dźwięk" * len(S) + r" \\",
        [[CAT_LABEL[c]] + [v for s in S for v in (sec(sy[s]["per_category"][c]["median_s"]),
                                                   sec(sy[s]["per_category"][c]["first_median_s"]))]
         for c in CATEGORIES])
    au = r["audio"]
    t["obiektywne"] = _tabular("l" + "r" * len(S), ["Miara"] + names, [
        ["tempo mowy (słowa/min)"] + [num(au[s]["words_per_min"], 0) for s in S],
        [r"pauzy $\geq 250$\,ms na 10 słów"] + [num(au[s]["pauses_per_10_words"], 2) for s in S],
        ["udział pauz w czasie mowy"] + [pct(au[s]["pause_share"]) for s in S],
        ["najdłuższa pauza"] + [sec(au[s]["longest_pause_s"]) for s in S],
        ["cisza przed mową (mediana)"] + [sec(au[s]["lead_silence_median_s"]) for s in S],
        ["nagrania z przesterowaniem"] + [au[s]["clipped_texts"] for s in S],
    ] + ([["WER transkrypcji ASR"] + [pct(r["asr"][s]["wer"]) if s in r["asr"] else "---" for s in S],
          ["nagrania bez rozbieżności ASR"] + [f"{r['asr'][s]['perfect']}/{r['asr'][s]['texts']}"
                                               if s in r["asr"] else "---" for s in S]]
         if r["asr"] else []))
    if r["asr"]:
        A = r["asr"]
        t["asr_kategorie"] = _tabular("l" + "r" * len(S), ["Kategoria"] + names,
            [[CAT_LABEL[c]] + [pct(A[s]["per_category"][c]["wer"]) if s in A else "---" for s in S]
             for c in CATEGORIES],
            [r"\textbf{wszystkie}"] + [pct(A[s]["wer"]) if s in A else "---" for s in S])
        wrap = r">{\raggedright\arraybackslash}X"
        rows = []
        for s in S:
            for (a, b), n in (A[s]["top_diffs"][:8] if s in A else []):
                gap = r"\emph{(brak)}"   # słowo pominięte / wstawione
                rows.append([name(r, s), gap if a == "∅" else esc(a), gap if b == "∅" else esc(b), n])
        t["asr_rozbieznosci"] = _tabular(f"l{wrap}{wrap}r", ["System", "Tekst (znorm.)", "ASR", "Liczba"],
                                         rows, width=r"\textwidth")
    rt = r.get("ratings")
    if rt:
        q = rt["systems"]

        def ci(s, c):
            m = q[s]["criteria"][c]
            return num(m["mean"], 2) + (rf" \tiny[{num(m['ci'][0], 2)}; {num(m['ci'][1], 2)}]"
                                        if m["ci"] else "")
        t["oceny"] = _tabular("cl" + "r" * len(S), ["Nr", "Kryterium"] + names, [
            ["1", "Poprawność wymowy (błędy / nagranie)"] + [num(q[s]["errors_per_clip"], 2) for s in S],
            *[[c[1], CRITERIA[c]] + [ci(s, c) for s in S] for c in ["k2", "k3", "k4", "k5"]],
            ["6", "Stabilność syntezy"] + [num(q[s]["stability_likert"], 2) for s in S],
            ["7", "Szybkość (mediana czasu syntezy)"] + [sec(sy[s]["median_s"]) for s in S],
            ["8", "Przydatność w dialogu"] + [ci(s, "k8") for s in S],
        ])
        t["oceny_kategorie"] = _tabular("l" + "r" * len(S), ["Kategoria"] + names,
            [[CAT_LABEL[c]] + [num(q[s]["per_category"][c]["mean"], 2) for s in S] for c in CATEGORIES])
        t["bledy"] = _tabular("l" + "r" * len(S), ["Typ błędu wymowy"] + names,
            [[esc(d)] + [q[s]["errors"][e] for s in S] for e, d in ERROR_TYPES.items()],
            [r"\textbf{razem}"] + [str(q[s]["errors_total"]) for s in S])
        if rt.get("pairs"):
            t["pary"] = _tabular("lrrlrc", ["Kryterium", "Teksty", "Różnica", r"95\,\% CI", "$p$",
                                            "lepszy A/B/="], [
                [esc(CRITERIA.get(c, "Błędy wymowy na nagranie")), p["n"], num(p["diff"], 2),
                 f"[{num(p['ci'][0], 2)}; {num(p['ci'][1], 2)}]" if p["ci"] else "---",
                 "---" if p["p"] is None else ("$<0{,}001$" if p["p"] < 0.001 else num(p["p"], 3)),
                 f"{p['a_better']}/{p['b_better']}/{p['ties']}"] for c, p in rt["pairs"].items()])
        if rt.get("per_rater"):
            pr = rt["per_rater"]
            raters = list(pr)
            header = (" & " + " & ".join(rf"\multicolumn{{{len(S)}}}{{c}}{{{esc(rt_)}}}" for rt_ in raters)
                      + r" \\" + "\n"
                      + " ".join(rf"\cmidrule(lr){{{2 + len(S) * i}-{1 + len(S) * (i + 1)}}}"
                                 for i in range(len(raters))) + "\n"
                      + "Kryterium & " + " & ".join(names * len(raters)) + r" \\")
            rows = [[CRITERIA_CLIP[c][0]] + [num(pr[rt_]["systems"][s][c], 2) for rt_ in raters for s in S]
                    for c in CRITERIA_CLIP]
            rows.append(["Błędy wymowy na nagranie"] + [num(pr[rt_]["systems"][s]["errors_per_clip"], 2)
                                                        for rt_ in raters for s in S])
            rows.append(["Stabilność (część 2)"] + [num(pr[rt_]["systems"][s]["stability"], 0)
                                                    for rt_ in raters for s in S])
            total = [r"\textbf{średnia 2--5, 8}"] + [rf"\textbf{{{num(pr[rt_]['systems'][s]['mean'], 2)}}}"
                                                     for rt_ in raters for s in S]
            t["oceniajacy"] = _tabular("l" + "r" * len(S) * len(raters), header, rows, total)
        if rt.get("agreement"):
            t["zgodnosc"] = _tabular("lrrr", ["Kryterium", "Spearman", r"różnica $\leq 1$", r"śr. $|$różnica$|$"],
                [[CRITERIA_CLIP[c][0], num(a["spearman"], 2), pct(a["within_1"], 0), num(a["mad"], 2)]
                 for c, a in rt["agreement"].items()])
    return t


def write_latex(result: dict, out_dir: Path) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    for old in out_dir.glob("tab_*.tex"):
        old.unlink()
    paths = [out_dir / "makra.tex"]
    paths[0].write_text(_macros(result), encoding="utf-8")
    for key, body in _tables(result).items():
        p = out_dir / f"tab_{key}.tex"
        p.write_text(body, encoding="utf-8")
        paths.append(p)
    return paths
