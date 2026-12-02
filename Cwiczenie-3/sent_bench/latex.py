"""Wyniki w formacie LaTeX (wyniki/latex/): makra liczbowe i tabele dla sprawozdania i prezentacji.

Sprawozdanie nie zawiera wpisanych ręcznie liczb: \\wynik{system}{klucz}, \\zbior{klucz}
oraz tabele tab_*.tex. Przełącznik \\ifgemini włącza części zależne od wyników Gemini,
\\ifpary — porównanie dwóch narzędzi. Klucze z sufiksem „raw” mają kropkę dziesiętną (wykresy).
"""

from __future__ import annotations

import unicodedata
from pathlib import Path

from .dataset import CANONICAL, EMOTIONS, SENTIMENTS, TAG_LABELS
from .metrics import MISSING

_ESC = {"&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#", "_": r"\_", "{": r"\{", "}": r"\}",
        "~": r"\textasciitilde{}", "^": r"\textasciicircum{}", "\\": r"\textbackslash{}"}
SENT_PL = {"positive": "pozytywny", "negative": "negatywny", "neutral": "neutralny"}
EMO_PL = {"joy": "radość", "sadness": "smutek", "anger": "złość", "fear": "strach",
          "irony": "ironia", "none": "brak"}
TAG_PL = {k: v.replace("≤", r"$\leq$").replace("≥", r"$\geq$") for k, v in TAG_LABELS.items()}
HEADER = "% Wygenerowane automatycznie przez `python -m sent_bench evaluate` — nie edytować."


def esc(s) -> str:
    return "".join(_ESC.get(c, c) for c in str(s))


def text_tex(s: str, limit: int | None = None) -> str:
    """Tekst wypowiedzi do tabeli: emotikony graficzne → znacznik (czcionka nie ma emoji)."""
    out, prev_emoji = [], False
    for c in s:
        if unicodedata.category(c) in ("So", "Cs", "Mn") and ord(c) > 0x2000 or c in "‍️":
            if not prev_emoji:
                out.append("\x00")
            prev_emoji = True
            continue
        prev_emoji = False
        out.append(c)
    t = "".join(out).replace("\x00 ", "\x00").strip()
    if limit and len(t) > limit:
        t = t[:limit].rsplit(" ", 1)[0] + "…"
    return esc(t).replace("\x00", r"\,\emo{}")


def num(x, d=2):
    return "---" if x is None else f"{x:.{d}f}".replace(".", ",")


def pct(x, d=1):
    return "---" if x is None else num(100 * x, d) + r"\,\%"


def sec(x, d=2):
    return "---" if x is None else num(x, d) + r"\,s"


def pval(p):
    return "---" if p is None else (r"$<0{,}001$" if p < 0.001 else num(p, 3))


def name(r: dict, s: str) -> str:
    return {"bielik": "Bielik 11B", "gemini": "Gemini"}.get(r["config"][s]["adapter"], s)


def _tabular(spec, header, rows, total=None):
    head = header if isinstance(header, str) else " & ".join(header) + r" \\"
    out = [HEADER, rf"\begin{{tabular}}{{{spec}}}", r"\toprule", head, r"\midrule"]
    out += [" & ".join(str(c) for c in row) + r" \\" for row in rows]
    if total:
        out += [r"\midrule", " & ".join(str(c) for c in total) + r" \\"]
    out += [r"\bottomrule", r"\end{tabular}"]
    return "\n".join(out) + "\n"


def _macros(r: dict) -> str:
    S, st, R = r["systems"], r["stats"], r["results"]
    lines = [HEADER,
             r"\providecommand{\wynikbrak}[1]{\textbf{\textcolor{red}{??#1}}}",
             r"\providecommand{\wynik}[2]{\ifcsname wynik/#1/#2\endcsname\csname wynik/#1/#2\endcsname"
             r"\else\wynikbrak{#1/#2}\fi}",
             r"\providecommand{\zbior}[1]{\ifcsname zbior/#1\endcsname\csname zbior/#1\endcsname"
             r"\else\wynikbrak{#1}\fi}",
             r"\newif\ifgemini" + (r" \geminitrue" if "gemini" in S else ""),
             r"\newif\ifbielik" + (r" \bieliktrue" if "bielik" in S else ""),
             r"\newif\ifpary" + (r" \parytrue" if r["pairs"] else "")]

    def define(prefix, key, value):
        lines.append(rf"\expandafter\def\csname {prefix}/{key}\endcsname{{{value}}}")

    z = {"teksty": st["texts"], "autorzy": st["authors"], "slowa": st["words"],
         "slowaMed": st["words_median"], "slowaMin": st["words_min"], "slowaMax": st["words_max"],
         "wykluczone": len(st["excluded"]), "grupa": st["group_texts"], "systemy": len(S)}
    z.update({f"S{k}": v for k, v in st["sentiment"].items()})
    z.update({f"E{k}": v for k, v in st["emotion"].items()})
    z.update({f"T{k}": v for k, v in st["tags"].items()})
    z.update({f"P{k}": v for k, v in st["pairs"].items()})
    z["niekanoniczne"] = sum(v for k, v in st["pairs"].items()
                             if tuple(k.split("-")) not in CANONICAL)
    z.update({f"trudne{t}": len(v) for t, v in r["hard"].items()})
    for k, v in z.items():
        define("zbior", k, v)

    for s in S:
        x = R[s]
        v = {"nazwa": name(r, s), "WERSJA": esc(next(iter(x.get("model_versions") or {}), r["config"][s].get("model", ""))),
             "JOINT": pct(x["joint_accuracy"]), "INVALID": x["invalid"], "BLEDYAPI": len(x["errors"]),
             "N": x["n_records"]}
        for task, T in (("sentiment", "S"), ("emotion", "E")):
            m = x[task]
            v.update({f"ACC{T}": pct(m["accuracy"]), f"F1{T}": pct(m["macro_f1"]),
                      f"P{T}": pct(m["macro_precision"]), f"R{T}": pct(m["macro_recall"]),
                      f"WF1{T}": pct(m["weighted_f1"]), f"K{T}": num(m["kappa"]),
                      f"ACC{T}ci": f"{pct(m['ci']['accuracy'][0], 0)}--{pct(m['ci']['accuracy'][1], 0)}",
                      f"F1{T}ci": f"{pct(m['ci']['macro_f1'][0], 0)}--{pct(m['ci']['macro_f1'][1], 0)}",
                      f"ACC{T}raw": f"{100 * m['accuracy']:.2f}", f"F1{T}raw": f"{100 * m['macro_f1']:.2f}"})
            for c, pc in m["per_class"].items():
                v[f"{T}{c}P"] = num(pc["precision"])
                v[f"{T}{c}R"] = num(pc["recall"])
                v[f"{T}{c}F"] = num(pc["f1"])
                v[f"{T}{c}Fraw"] = f"{100 * (pc['f1'] or 0):.2f}"
                v[f"{T}{c}Rraw"] = f"{100 * (pc['recall'] or 0):.2f}"
                v[f"{T}{c}pred"] = pc["predicted"]
        for key, t in x["tags"].items():
            tag, flag = key.split("=")
            suffix = "" if flag == "tak" else "nie"
            v[f"TAG{tag}{suffix}S"] = pct(t["sentiment"]["acc"], 0)
            v[f"TAG{tag}{suffix}E"] = pct(t["emotion"]["acc"], 0)
            v[f"TAG{tag}{suffix}Sraw"] = f"{100 * (t['sentiment']['acc'] or 0):.1f}"
            v[f"TAG{tag}{suffix}Eraw"] = f"{100 * (t['emotion']['acc'] or 0):.1f}"
        tm = x["timing"]
        v.update({"TMED": sec(tm["median_s"]), "TP90": sec(tm["p90_s"]), "TMAX": sec(tm["max_s"]),
                  "TMIN": sec(tm["min_s"]), "TPM": num(tm["per_minute"], 1), "TTOTAL": num((tm["total_s"] or 0) / 60, 1),
                  "LOAD": sec(tm["model_load_s"], 1), "WARM": sec(tm["warmup_s"], 1),
                  "TOKOUT": num(tm["tokens_out_median"], 0), "TOKIN": num(tm["tokens_in_median"], 0),
                  "CPU": esc(tm["hardware"].get("processor", "---")),
                  "TMEDraw": f"{tm['median_s'] or 0:.3f}", "TP90raw": f"{tm['p90_s'] or 0:.3f}"})
        for sig, key in [("złość", "ANG"), ("frustracja (złość lub ironia)", "FRU"), ("niepokój", "FEAR"),
                         ("smutek", "SAD")]:
            b = x["signals"][sig]
            v.update({f"{key}P": num(b["precision"]), f"{key}R": num(b["recall"]), f"{key}FP": b["fp"],
                      f"{key}FN": b["fn"], f"{key}TP": b["tp"]})
        v.update({"FLIPS": len(x["polarity_flips"]), "NEGPOS": len(x["negative_as_positive"])})
        for c in list(EMOTIONS) + [MISSING]:
            v[f"IRO{c}"] = x["irony_predicted_as"].get(c, 0)
        cal = x["calibration"]
        v.update({"CONFOK": num(cal["mean_conf_correct"], 0), "CONFBAD": num(cal["mean_conf_wrong"], 0)})
        for i, b in enumerate(cal["bins"]):
            v[f"CAL{i}n"] = b["n"]
            v[f"CAL{i}"] = pct(b["joint_accuracy"], 0)
        for k, val in v.items():
            define(f"wynik/{s}", k, val)

    for key, p in r["pairs"].items():
        for task, T in (("sentiment", "S"), ("emotion", "E")):
            m = p[task]["mcnemar"]
            for k, val in {f"zgodnosc{T}": pct(p[task]["agreement"], 0), f"kappa{T}": num(p[task]["kappa"]),
                           f"p{T}": pval(m["p"]), f"aOnly{T}": m["a_only"], f"bOnly{T}": m["b_only"],
                           f"oracle{T}": pct(p[task]["oracle"], 0), f"oba{T}": m["both"],
                           f"zaden{T}": m["neither"]}.items():
                define("zbior", k, val)
    return "\n".join(lines) + "\n"


def _cm(m, labels, pl):
    """Macierz pomyłek z cieniowaniem: przekątna — trafienia, poza nią — pomyłki."""
    cols = labels + [MISSING]
    spec = "l" + "r" * len(cols) + "r"
    header = ([r"ref.\,$\downarrow$"] + [pl.get(c, c) for c in labels]
              + [r"\textit{b.\,odp.}", "razem"])  # b. odp. — brak poprawnej odpowiedzi narzędzia
    rows = []
    for i, c in enumerate(labels):
        tot = sum(m[i])
        cells = []
        for j, v in enumerate(m[i]):
            share = v / tot if tot else 0
            color = "cmok" if j == i else "cmerr"
            shade = int(round(70 * share))
            cells.append(rf"\cmcell{{{color}!{shade}}}{{{v}}}" if v else r"\textcolor{black!30}{0}")
        rows.append([pl.get(c, c)] + cells + [tot])
    return _tabular(spec, header, rows)


def _tables(r: dict) -> dict[str, str]:
    S, st, R = r["systems"], r["stats"], r["results"]
    t = {}
    n_ = [name(r, s) for s in S]
    t["zbior"] = _tabular("l" + "r" * (len(EMOTIONS) + 1),
                          ["Sentyment \\textbackslash{} emocja"] + [EMO_PL[e] for e in EMOTIONS] + ["razem"],
                          [[SENT_PL[s]] + [st["pairs"].get(f"{s}-{e}", 0) or r"\textcolor{black!30}{0}" for e in EMOTIONS]
                           + [st["sentiment"].get(s, 0)] for s in SENTIMENTS],
                          [r"\textbf{razem}"] + [st["emotion"].get(e, 0) for e in EMOTIONS] + [st["texts"]])
    t["cechy_zbior"] = _tabular("lr", ["Cecha wypowiedzi", "Liczba"],
                                [[TAG_PL[k], v] for k, v in st["tags"].items()])
    if not S:
        return t
    rows = []
    for task, label in (("sentiment", "Sentyment (3 klasy)"), ("emotion", "Emocja (6 klas)")):
        rows.append([rf"\multicolumn{{{len(S) + 1}}}{{l}}{{\textbf{{{label}}}}}"])
        for key, lab in [("accuracy", "accuracy [95\\,\\% CI]"), ("macro_precision", "precision (makro)"),
                         ("macro_recall", "recall (makro)"), ("macro_f1", "F1 (makro) [95\\,\\% CI]"),
                         ("weighted_f1", "F1 (ważone liczebnością)"), ("kappa", "kappa Cohena")]:
            row = [r"\quad " + lab]
            for s in S:
                m = R[s][task]
                val = num(m[key]) if key == "kappa" else pct(m[key])
                if key in ("accuracy", "macro_f1"):
                    lo, hi = m["ci"][key]
                    val += rf" {{\footnotesize[{pct(lo, 0)}; {pct(hi, 0)}]}}"
                row.append(val)
            rows.append(row)
    rows.append([r"\midrule\textbf{Sentyment i emocja jednocześnie}"] + [pct(R[s]["joint_accuracy"]) for s in S])
    rows.append(["Niepoprawne lub brakujące odpowiedzi"] + [R[s]["invalid"] for s in S])
    t["wyniki"] = _tabular("l" + "r" * len(S), ["Miara"] + n_, rows)

    for task, labels, pl in (("sentiment", list(SENTIMENTS), SENT_PL), ("emotion", list(EMOTIONS), EMO_PL)):
        header = (r"& & " + " & ".join(rf"\multicolumn{{3}}{{c}}{{{n}}}" for n in n_) + r" \\"
                  + " ".join(rf"\cmidrule(lr){{{3 + 3 * i}-{5 + 3 * i}}}" for i in range(len(S)))
                  + "\nKlasa & $n$ & " + " & ".join(["P & R & F1"] * len(S)) + r" \\")
        rows = []
        for c in labels:
            row = [pl[c], R[S[0]][task]["per_class"][c]["support"]]
            for s in S:
                pc = R[s][task]["per_class"][c]
                row += [num(pc["precision"]), num(pc["recall"]), num(pc["f1"])]
            rows.append(row)
        total = [r"\textbf{makro}", st["texts"]]
        for s in S:
            m = R[s][task]
            total += [num(m["macro_precision"]), num(m["macro_recall"]), num(m["macro_f1"])]
        t[f"klasy_{task}"] = _tabular("lr" + "rrr" * len(S), header, rows, total)
        for s in S:
            t[f"cm_{s}_{task}"] = _cm(R[s][task]["confusion"], labels, pl)

    rows = []
    for tag in TAG_LABELS:
        k_yes, k_no = f"{tag}=tak", f"{tag}=nie"
        row = [TAG_PL[tag], R[S[0]]["tags"][k_yes]["n"]]
        for s in S:
            a, b = R[s]["tags"][k_yes], R[s]["tags"][k_no]
            row += [rf"{pct(a['sentiment']['acc'], 0)} {{\footnotesize\color{{black!55}}({pct(b['sentiment']['acc'], 0)})}}",
                    rf"{pct(a['emotion']['acc'], 0)} {{\footnotesize\color{{black!55}}({pct(b['emotion']['acc'], 0)})}}"]
        rows.append(row)
    header = (r"& & " + " & ".join(rf"\multicolumn{{2}}{{c}}{{{n}}}" for n in n_) + r" \\"
              + " ".join(rf"\cmidrule(lr){{{3 + 2 * i}-{4 + 2 * i}}}" for i in range(len(S)))
              + "\nCecha & $n$ & " + " & ".join(["sentyment & emocja"] * len(S)) + r" \\")
    t["cechy"] = _tabular("lr" + "rr" * len(S), header, rows)

    rows = [["Mediana na wypowiedź"] + [sec(R[s]["timing"]["median_s"]) for s in S],
            ["90. percentyl"] + [sec(R[s]["timing"]["p90_s"]) for s in S],
            ["Najdłużej"] + [sec(R[s]["timing"]["max_s"]) for s in S],
            ["Wypowiedzi na minutę"] + [num(R[s]["timing"]["per_minute"], 1) for s in S],
            ["Tokeny odpowiedzi (mediana)"] + [num(R[s]["timing"]["tokens_out_median"], 0) for s in S],
            ["Wczytanie modelu / klienta"] + [sec(R[s]["timing"]["model_load_s"], 1) for s in S],
            ["Pierwsze wywołanie (rozgrzewka)"] + [sec(R[s]["timing"]["warmup_s"], 1) for s in S],
            ["Cały zbiór (bez rozgrzewki)"] + [num((R[s]["timing"]["total_s"] or 0) / 60, 1) + r"\,min" for s in S]]
    t["czas"] = _tabular("l" + "r" * len(S), ["Miara"] + n_, rows)

    rows = []
    for sig in R[S[0]]["signals"]:
        row = [sig, R[S[0]]["signals"][sig]["tp"] + R[S[0]]["signals"][sig]["fn"]]
        for s in S:
            b = R[s]["signals"][sig]
            row += [num(b["precision"]), num(b["recall"]), b["fp"]]
        rows.append(row)
    header = (r"& & " + " & ".join(rf"\multicolumn{{3}}{{c}}{{{n}}}" for n in n_) + r" \\"
              + " ".join(rf"\cmidrule(lr){{{3 + 3 * i}-{5 + 3 * i}}}" for i in range(len(S)))
              + "\nSygnał & $n$ & " + " & ".join(["P & R & fałsz."] * len(S)) + r" \\")
    t["sygnaly"] = _tabular("lr" + "rrr" * len(S), header, rows)

    rows = []
    for i, b in enumerate(R[S[0]]["calibration"]["bins"]):
        row = [b["bin"].replace("≥", r"$\geq$").replace("<", r"$<$").replace("–", "--")]
        for s in S:
            c = R[s]["calibration"]["bins"][i]
            row += [c["n"], pct(c["joint_accuracy"], 0)]
        rows.append(row)
    header = (r"& " + " & ".join(rf"\multicolumn{{2}}{{c}}{{{n}}}" for n in n_) + r" \\"
              + " ".join(rf"\cmidrule(lr){{{2 + 2 * i}-{3 + 2 * i}}}" for i in range(len(S)))
              + "\nDeklarowana pewność & " + " & ".join([r"$n$ & obie etykiety trafne"] * len(S)) + r" \\")
    t["pewnosc"] = _tabular("l" + "rr" * len(S), header, rows)

    t["ironia"] = _tabular("l" + "r" * len(S), ["Wynik dla ironii"] + n_,
                           [[EMO_PL.get(c, c)] + [R[s]["irony_predicted_as"].get(c, 0) for s in S]
                            for c in list(EMOTIONS) + [MISSING]
                            if any(R[s]["irony_predicted_as"].get(c) for s in S)])

    items = {u.id: u for u in r["items"]}
    rec = r["records"]

    def pred(s, i, task, pl):
        v = (rec[s].get(i) or {}).get(task)
        return pl.get(v, "brak") if v else "brak"

    rows = []
    for i in r["hard"]["emotion"][:14]:
        u = items[i]
        rows.append([rf"\texttt{{{esc(i.split('-')[0])}}}", text_tex(u.text, 95),
                     EMO_PL[u.emotion]] + [pred(s, i, "emotion", EMO_PL) for s in S])
    t["trudne"] = _tabular(r"l>{\raggedright\arraybackslash}p{0.50\linewidth}l" + "l" * len(S),
                           ["Autor", "Wypowiedź", "Ref."] + n_, rows)
    rows = []
    for u in r["items"]:
        if not u.tags["grupa"]:
            continue
        rows.append([text_tex(u.text, 80), f"{SENT_PL[u.sentiment][:3]}./{EMO_PL[u.emotion]}"]
                    + [f"{pred(s, u.id, 'sentiment', SENT_PL)[:3]}./{pred(s, u.id, 'emotion', EMO_PL)}" for s in S])
    t["grupa"] = _tabular(r">{\raggedright\arraybackslash}p{0.52\linewidth}l" + "l" * len(S),
                          ["Wypowiedź (teksty grupy)", "Ref."] + n_, rows)

    if r["pairs"]:
        rows = []
        for key, p in r["pairs"].items():
            for task, label in (("sentiment", "sentyment"), ("emotion", "emocja")):
                m = p[task]["mcnemar"]
                rows.append([label, pct(p[task]["agreement"], 0), num(p[task]["kappa"]), m["both"],
                             m["a_only"], m["b_only"], m["neither"], pval(m["p"]), pct(p[task]["oracle"], 0)])
        a, b = list(r["pairs"])[0].split("|")
        t["pary"] = _tabular("lrrrrrrrr", ["Zadanie", "Zgodność", "$\\kappa$", "oba dobrze",
                                           f"tylko {name(r, a)}", f"tylko {name(r, b)}", "oba źle",
                                           "$p$ (McNemar)", "którekolwiek"], rows)
    return t


def write_latex(r: dict, out_dir: Path) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "makra.tex").write_text(_macros(r), encoding="utf-8")
    for k, v in _tables(r).items():
        (out_dir / f"tab_{k}.tex").write_text(v, encoding="utf-8")
    return out_dir
