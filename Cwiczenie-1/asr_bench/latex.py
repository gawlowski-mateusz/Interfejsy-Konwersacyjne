"""Wyniki w formacie LaTeX dla sprawozdania (results/latex/).

Sprawozdanie nie zawiera wpisanych ręcznie liczb z pomiarów: tabele są wczytywane
przez \\input, a liczby w tekście przez makra \\wynik{system}{klucz},
\\para{klucz}{podzbiór} i \\zbior{klucz}. Po każdym `evaluate` PDF odpowiada
ostatniemu przebiegowi badania.
"""

from __future__ import annotations

import statistics
from pathlib import Path

from .dataset import CATEGORIES, Dataset
from .evaluate import CRITERIA, INTEGRATION_ASPECTS, SystemEval, compute_label, hardware_scenarios
from .metrics import aggregate, ratio

_ESCAPE = {"&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#", "_": r"\_", "{": r"\{", "}": r"\}",
           "~": r"\textasciitilde{}", "^": r"\textasciicircum{}", "\\": r"\textbackslash{}"}

DISPLAY_NAMES = {"whisper": "Whisper large-v3", "parakeet": "Parakeet-TDT-0.6b-v3",
                 "google": "Google Chirp", "amazon": "Amazon Transcribe"}


def esc(text: str) -> str:
    return "".join(_ESCAPE.get(c, c) for c in str(text))


def name(system: str) -> str:
    return esc(DISPLAY_NAMES.get(system, system))


def short(system: str) -> str:
    """Nazwa do nagłówków tabel: pierwszy człon pełnej nazwy (Whisper, Parakeet, ...)."""
    return esc(DISPLAY_NAMES.get(system, system).split()[0].split("-")[0])


# -- liczby po polsku (przecinek dziesiętny) ---------------------------------

def num(x: float | None, digits: int = 1) -> str:
    return "---" if x is None else f"{x:.{digits}f}".replace(".", ",")


def pct(x: float | None, digits: int = 1) -> str:
    return "---" if x is None else num(100 * x, digits) + r"\,\%"


def pp(x: float | None, digits: int = 1) -> str:
    """Różnica w punktach procentowych ze znakiem, np. $-4,9$\\,pp."""
    if x is None:
        return "---"
    return f"${100 * x:+.{digits}f}$".replace(".", "{,}") + r"\,pp"


def sec(x: float | None, digits: int = 2) -> str:
    return "---" if x is None else num(x, digits) + r"\,s"


def frac(pair: tuple[int, int]) -> str:
    hits, total = pair
    return "---" if not total else f"{pct(hits / total)} ({hits}/{total})"


def pval(p: float | None) -> str:
    if p is None:
        return "---"
    return "$<0{,}001$" if p < 0.001 else num(p, 3)


def prel(p: float | None) -> str:
    """p-wartość z relacją do tekstu ciągłego: $p<0,001$ albo $p=0,207$."""
    if p is None:
        return "---"
    return "$p<0{,}001$" if p < 0.001 else f"$p={p:.3f}$".replace(".", "{,}")


WRAP_FIRST = r">{\raggedright\arraybackslash}X"  # pierwsza kolumna tabularx z zawijaniem


def ci(r: dict) -> str:
    lo, hi = r["ci95"]
    return f"[{pp(lo)}; {pp(hi)}]"


# -- pomocnicze miary nieobecne w raporcie -------------------------------------

def _rtf_by_length(s: SystemEval, lo: float | None, hi: float | None) -> float | None:
    vals = [r["rtf"] for r in s.records.values()
            if r.get("status") == "ok" and r.get("rtf") is not None
            and (lo is None or r["audio_duration"] >= lo) and (hi is None or r["audio_duration"] < hi)]
    return statistics.median(vals) if vals else None


def _noisy_wer_nonempty(s: SystemEval, ds: Dataset) -> float | None:
    """WER nagrań zakłóconych z pominięciem pustych transkrypcji (wpływ pojedynczych awarii)."""
    utt = ds.by_id()
    return aggregate(x for x in s.scores.values()
                     if utt[x.id].acoustic == "zaklocone" and x.hyp).wer


def _total_without(s: SystemEval, weights: dict, criterion: str) -> float | None:
    used = {k: w for k, w in weights.items() if k != criterion and s.criteria.get(k) is not None}
    total = sum(used.values())
    return sum(s.criteria[k] * w for k, w in used.items()) / total if total else None


# -- makra ---------------------------------------------------------------------

def _macros(result: dict) -> str:
    ds: Dataset = result["dataset"]
    st = result["stats"]
    weights = result["weights"]
    systems: list[SystemEval] = result["systems"]
    lines = [
        "% Wygenerowane automatycznie przez `python -m asr_bench evaluate` — nie edytować.",
        r"\providecommand{\wynikbrak}[1]{\textbf{\textcolor{red}{??#1}}}",
        r"\providecommand{\wynik}[2]{\ifcsname wynik/#1/#2\endcsname\csname wynik/#1/#2\endcsname"
        r"\else\wynikbrak{#1/#2}\fi}",
        r"\providecommand{\para}[2]{\ifcsname para/#1/#2\endcsname\csname para/#1/#2\endcsname"
        r"\else\wynikbrak{#1/#2}\fi}",
        r"\providecommand{\zbior}[1]{\ifcsname zbior/#1\endcsname\csname zbior/#1\endcsname"
        r"\else\wynikbrak{#1}\fi}",
        # dowolna para systemów: \parasys{whisper}{google}{dWER}{wszystkie}
        r"\providecommand{\parasys}[4]{\ifcsname para/#1/#2/#3/#4\endcsname"
        r"\csname para/#1/#2/#3/#4\endcsname\else\wynikbrak{#1/#2/#3/#4}\fi}",
    ]

    def define(prefix: str, key: str, value: str) -> None:
        lines.append(rf"\expandafter\def\csname {prefix}/{key}\endcsname{{{value}}}")

    noisy = [u for u in ds.utterances if u.acoustic == "zaklocone"]
    for key, value in {
        "wypowiedzi": st["utterances"], "mowcy": st["speakers"], "slowa": st["words_reference"],
        "slowaN": st["words_normalized"], "minuty": num(st["minutes"]),
        "sredniCzas": num(st["mean_duration_s"]), "zaklocone": len(noisy),
        "czyste": st["per_acoustic"]["czyste"], "mowcyZaklocone": len({u.speaker for u in noisy}),
        "probkaCzasu": len(result["speed_ids"]),
        "podejrzane": len(result.get("suspect_refs") or []),
        "wykluczone": len(st.get("excluded", [])),
        "wykluczoneLista": ", ".join(st.get("excluded", [])) or "---",
        "domenaWyp": sum(u.speaker in set((result.get("domain") or {}).get("speakers", []))
                         for u in ds.utterances),
        "domenaMowcy": len((result.get("domain") or {}).get("speakers", [])),
        "dziedziny": len({u.meta.get("interface") for u in ds.utterances if u.meta.get("interface")}),
        "kody": sum("kod" in sp.tags for u in ds.utterances for sp in u.ref.spans),
        **{f"kat{c}": n for c, n in st["per_category"].items()},
        **{f"tag{t}": n for t, n in st["per_tag"].items()},
    }.items():
        define("zbior", key, str(value))

    # scenariusz GPU: \ifgpu ... \fi w sprawozdaniu, makra \wynik{whisperGPU}{LAT} itd.
    scen = hardware_scenarios(result)
    lines.append(r"\newif\ifgpu" + (r" \gputrue" if scen else ""))
    if scen:
        hw = scen[0]["gpu"].metrics["speed"]["hardware"] or {}
        define("zbior", "gpuKarta", esc(hw.get("gpu", "---")))
        mem = (hw.get("gpu_details") or {}).get("memory_mib")
        define("zbior", "gpuPamiec", num(mem / 1024, 0) + r"\,GB" if isinstance(mem, int) else "---")
        define("zbior", "gpuProcesor", esc(hw.get("processor", "---")))
        # procesor przebiegu głównego (CPU) — inny komputer niż w scenariuszu GPU
        cpu_hw = scen[0]["cpu"].metrics["speed"]["hardware"] or {}
        define("zbior", "cpuProcesor", esc(cpu_hw.get("processor", "---")))

    for s, key_name in [(s, s.name) for s in systems] + [(x["gpu"], x["system"] + "GPU")
                                                         for x in scen]:
        m = s.metrics
        o, sp, rob, stab = m["overall"], m["speed"], m["robustness"], m["stability"]
        marks = [m["integration"][a] for a in INTEGRATION_ASPECTS if a in m["integration"]]
        values = {
            "nazwa": name(s.name),
            "WER": pct(o["WER"]), "CER": pct(o["CER"]),
            "S": o["S"], "D": o["D"], "I": o["I"], "N": o["words"],
            "WERCER": num(o["WER"] / o["CER"]) if o["CER"] else "---",
            **{f"WER{c}": pct(m["per_category"][c]["WER"]) for c in CATEGORIES},
            "NE": pct(ratio(m["named_entities"])), "NEfrac": frac(m["named_entities"]),
            "DN": pct(ratio(m["dates_numbers"])), "DNfrac": frac(m["dates_numbers"]),
            "CZAS": frac(m["dates"]), "LICZBA": frac(m["numbers"]),
            "INT": pct(ratio(m["intent"])), "INTfrac": frac(m["intent"]),
            "INTS": pct(ratio(m["intent_strict"])), "INTSfrac": frac(m["intent_strict"]),
            "WYKRZ": frac(m["exclamations"]),
            "KOD": pct(ratio(m["codes"])), "KODfrac": frac(m["codes"]),
            "NEfuzzy": pct(ratio(m["named_entities_fuzzy"])), "KODfuzzy": pct(ratio(m["codes_fuzzy"])),
            **({f"DOM{k}": v for k, v in {
                "WER": pct(m["domain"]["WER"]), "NE": frac(m["domain"]["named_entities"]),
                "DN": frac(m["domain"]["dates_numbers"]), "KOD": frac(m["domain"]["codes"]),
                "INT": frac(m["domain"]["intent"]), "INTS": frac(m["domain"]["intent_strict"]),
                "INTpct": pct(ratio(m["domain"]["intent"])),
                "INTSpct": pct(ratio(m["domain"]["intent_strict"])),
                "NEpct": pct(ratio(m["domain"]["named_entities"])),
                "NEfuzzy": frac(m["domain"]["named_entities_fuzzy"]),
                "KODpct": pct(ratio(m["domain"]["codes"])),
            }.items()} if "domain" in m else {}),
            # wariant z podpowiedziami słownictwa (tylko systemy, które go mają)
            **({f"HINT{k}{v}": pct(m["hints"][k][v]) for k in m["hints"] for v in ("base", "hints")}
               if "hints" in m else {}),
            **({"HINTnaprawione": sum(c["fixed"] for c in m["hints_changes"]),
                "HINTzepsute": sum(not c["fixed"] for c in m["hints_changes"])}
               if "hints_changes" in m else {}),
            "ROBnoisy": pct(rob["WER_noisy"]), "ROBclean": pct(rob["WER_clean_matched"]),
            "dROB": pp(rob["delta"]), "ROBnoisyNonEmpty": pct(_noisy_wer_nonempty(s, ds)),
            "LAT": sec(sp["latency_median"]), "LATp": sec(sp["latency_p90"]),
            "RTF": num(sp["rtf"], 3), "RTFshort": num(_rtf_by_length(s, None, 8.0), 2),
            "RTFlong": num(_rtf_by_length(s, 15.0, None), 2),
            "czasCalosc": num(sum(r["processing_time"] for r in s.records.values()) / 60, 1),
            "LOAD": sec(sp["model_load_time_s"], 1),
            "OK": f"{stab['ok']}/{stab['total']}", "PUSTE": stab["empty"],
            "HALUC": stab["hallucination"],
            "INTEG": num(statistics.mean(marks)) if marks else "---",
            "TOTAL": num(None if s.total is None else 100 * s.total),
            "TOTALbezSzybkosci": num(_none_mul(_total_without(s, weights, "speed"), 100)),
            **{f"ocena{k}": num(v, 3) for k, v in s.criteria.items()},
            # wartości liczbowe z kropką dziesiętną — do współrzędnych wykresów (TikZ, prezentacja)
            **{f"{k}raw": f"{v:.4f}" for k, v in {
                "TOTAL": _none_mul(s.total, 100),
                "TOTALbezSzybkosci": _none_mul(_total_without(s, weights, "speed"), 100),
                "WER": _none_mul(o["WER"], 100), "LAT": sp["latency_median"],
                "NE": _none_mul(ratio(m["named_entities"]), 100),
                "INTS": _none_mul(ratio(m["intent_strict"]), 100),
                "DOMINTS": _none_mul(ratio(m["domain"]["intent_strict"]), 100) if "domain" in m else None,
                "DOMWER": _none_mul(m["domain"]["WER"], 100) if "domain" in m else None,
            }.items() if v is not None},
        }
        for key, value in values.items():
            define(f"wynik/{key_name}", key, str(value))
    for x in scen:
        define(f"wynik/{x['system']}GPU", "takiSamTekst", f"{x['same_text']}/{x['n']}")
        c, g = (x[k].metrics["speed"] for k in ("cpu", "gpu"))
        if c["latency_median"] and g["latency_median"]:
            define(f"wynik/{x['system']}GPU", "przyspieszenie",
                   num(c["latency_median"] / g["latency_median"], 1))

    for p in result["pairs"]:
        for group, r in p["groups"].items():
            if r is None:
                continue
            for key, value in {"dWER": pp(r["delta_wer"]), "CI": ci(r),
                               "dWERabs": num(100 * abs(r["delta_wer"])) + r"\,pp",
                               "pWrel": prel(r["p_wilcoxon"]), "n": r["utterances"],
                               "A": r["a_better"], "B": r["b_better"], "remis": r["ties"]}.items():
                define(f"para/{p['a']}/{p['b']}/{key}", group, str(value))

    ranked = sorted((s for s in systems if s.total is not None), key=lambda s: -s.total)
    if ranked:
        define("zbior", "lider", name(ranked[0].name))
        define("zbior", "ranking", " $>$ ".join(f"{short(s.name)} ({num(100 * s.total)})"
                                                for s in ranked))
        if len(ranked) > 1:
            define("zbior", "liderPrzewaga", num(100 * (ranked[0].total - ranked[1].total)))

    for p in result["pairs"][:1]:  # para główna: dwa pierwsze systemy z config.toml
        for group, r in p["groups"].items():
            if r is None:
                continue
            for key, value in {"dWER": pp(r["delta_wer"]), "CI": ci(r), "pW": pval(r["p_wilcoxon"]),
                               "dWERabs": num(100 * abs(r["delta_wer"])) + r"\,pp",
                               "pWrel": prel(r["p_wilcoxon"]),
                               "pB": pval(r["p_bootstrap"]), "n": r["utterances"],
                               "A": r["a_better"], "B": r["b_better"], "remis": r["ties"]}.items():
                define(f"para/{key}", group, str(value))
        a, b = (next(s for s in systems if s.name == p[k]) for k in ("a", "b"))
        _tie_macros(define, "wszystkie", a, b, weights, result.get("scoring") or {})
        # ta sama para w scenariuszu GPU (jeśli oba systemy mają przebieg GPU)
        gpu = {x["system"]: x["gpu"] for x in scen}
        if a.name in gpu and b.name in gpu:
            _tie_macros(define, "gpu", gpu[a.name], gpu[b.name], weights, result.get("scoring") or {})
    return "\n".join(lines) + "\n"


def _tie_macros(define, group: str, a: SystemEval, b: SystemEval, weights: dict,
                scoring: dict) -> None:
    """Różnica ocen ważonych pary i szybkość, przy której słabszy system zremisowałby.

    remisSzybkosc — ocena cząstkowa szybkości dająca remis (pozostałe kryteria bez zmian),
    remisOpoznienie — mediana opóźnienia, która przy tym samym RTF daje taką ocenę.
    """
    low, high = (a, b) if (a.total or 0) < (b.total or 0) else (b, a)
    define("para/strataPkt", group, num(100 * ((high.total or 0) - (low.total or 0))))
    define("para/lider", group, name(high.name))
    if low.criteria.get("speed") is None or not weights.get("speed"):
        return
    tie = low.criteria["speed"] + ((high.total or 0) - (low.total or 0)) / weights["speed"]
    define("para/remisSzybkosc", group, num(tie, 2))
    sp = low.metrics["speed"]
    best, worst = scoring.get("latency_best_s", 0.3), scoring.get("latency_worst_s", 3.0)
    if sp.get("rtf_score") is not None:
        lat_score = 2 * tie - sp["rtf_score"]  # speed = ½·s_op + ½·s_RTF
        if 0 <= lat_score <= 1:
            define("para/remisOpoznienie", group, sec(worst - lat_score * (worst - best), 1))


def _none_mul(x: float | None, k: float) -> float | None:
    return None if x is None else x * k


# -- tabele ---------------------------------------------------------------------

def _tabular(spec: str, header: list[str] | str, rows: list[list[str]],
             total: list[str] | None = None, width: str | None = None) -> str:
    """Tabela booktabs; z `width` — tabularx o tej szerokości (kolumny X zawijają tekst)."""
    head = header if isinstance(header, str) else " & ".join(header) + r" \\"
    env, opening = ("tabularx", rf"\begin{{tabularx}}{{{width}}}{{{spec}}}") if width else \
        ("tabular", rf"\begin{{tabular}}{{{spec}}}")
    out = ["% Wygenerowane automatycznie przez `python -m asr_bench evaluate` — nie edytować.",
           opening, r"\toprule", head, r"\midrule"]
    out += [" & ".join(str(c) for c in r) + r" \\" for r in rows]
    if total:
        out += [r"\midrule", " & ".join(total) + r" \\"]
    out += [r"\bottomrule", rf"\end{{{env}}}"]
    return "\n".join(out) + "\n"


def _tables(result: dict) -> dict[str, str]:
    st = result["stats"]
    systems: list[SystemEval] = result["systems"]
    weights = result["weights"]
    names = [short(s.name) for s in systems]
    t: dict[str, str] = {}

    def measure(s: SystemEval, k: str) -> str:
        m = s.metrics
        return {
            "wer": f"WER {pct(m['overall']['WER'])}",
            "named_entities": frac(m["named_entities"]),
            "dates_numbers": frac(m["dates_numbers"]),
            "spontaneous": f"WER {pct(m['per_category']['SPO']['WER'])}",
            "robustness": rf"$\Delta$WER {pp(m['robustness']['delta'])}",
            "intent": frac(m["intent"]),
            "speed": f"{sec(m['speed']['latency_median'])}, RTF {num(m['speed']['rtf'], 3)}",
            "stability": f"{m['stability']['ok']}/{m['stability']['total']}",
            "integration": num(statistics.mean(
                [m["integration"][a] for a in INTEGRATION_ASPECTS if a in m["integration"]]))
            + "/5" if m["integration"] else "---",
        }[k]

    labels = {
        "wer": "Poprawność transkrypcji", "named_entities": "Nazwy własne",
        "dates_numbers": "Daty, czas, liczby", "spontaneous": "Wypowiedzi spontaniczne",
        "robustness": "Odporność akustyczna", "intent": "Intencje", "speed": "Szybkość",
        "stability": "Stabilność", "integration": "Integracja",
    }
    assert labels.keys() == CRITERIA.keys()
    # oceny cząstkowe i końcowa; miary, z których powstały — osobno (tab_miary), żeby
    # tabela mieściła się na stronie także przy czterech systemach
    best = {k: max((s.criteria.get(k) or 0) for s in systems) for k in CRITERIA}

    def score(s: SystemEval, k: str) -> str:
        v = s.criteria.get(k)
        return rf"\textbf{{{num(v, 3)}}}" if v is not None and v == best[k] and len(systems) > 1 \
            else num(v, 3)

    rows = [[labels[k], num(weights.get(k), 2)] + [score(s, k) for s in systems] for k in CRITERIA]
    total = [r"\textbf{Ocena końcowa (pkt)}", num(sum(weights.values()), 2)] + \
        [rf"\textbf{{{num(None if s.total is None else 100 * s.total)}}}" for s in systems]
    t["ocena"] = _tabular("lr" + "r" * len(systems), ["Kryterium", "Waga", *names], rows, total)
    t["miary"] = _tabular(WRAP_FIRST + "r" * len(systems), ["Kryterium", *names],
                          [[labels[k]] + [measure(s, k) for s in systems] for k in CRITERIA],
                          width=r"\textwidth")

    t["zbior"] = _tabular("lrl", ["Wielkość", "Wartość", "Wymaganie ćwiczenia"], [
        ["wypowiedzi", st["utterances"], "ok. 200"],
        ["mówcy", st["speakers"], r"$\geq 25$"],
        ["słowa (transkrypcje źródłowe)", st["words_reference"], "zalecane 5--10 tys."],
        ["łączny czas", num(st["minutes"]) + r"\,min", r"$\leq 90$\,min"],
        ["nagrania zakłócone / czyste",
         f"{st['per_acoustic']['zaklocone']} / {st['per_acoustic']['czyste']}", "---"],
    ])

    pair = result["pairs"][0] if result["pairs"] else None
    rows = []
    groups = ["wszystkie", *CATEGORIES] + (["domena"] if pair and "domena" in pair["groups"] else [])
    for g in groups:
        r = pair["groups"].get(g) if pair else None
        if g in CATEGORIES and not st["per_category"].get(g):
            continue
        if g == "wszystkie":
            werkey, count = (lambda s: s.metrics["overall"]["WER"]), st["utterances"]
        elif g == "domena":
            werkey, count = (lambda s: s.metrics["domain"]["WER"]), r["utterances"]
        else:
            werkey, count = (lambda s, g=g: s.metrics["per_category"][g]["WER"]), st["per_category"][g]
        label = "motoryzacja" if g == "domena" else g
        wers = {s.name: werkey(s) for s in systems}
        low = min(v for v in wers.values() if v is not None)
        rows.append([esc(label), count] + [
            rf"\textbf{{{pct(wers[s.name])}}}" if wers[s.name] == low and len(systems) > 1
            else pct(wers[s.name]) for s in systems])
    t["kategorie"] = _tabular("lr" + "r" * len(systems), ["Podzbiór", "Wyp."] + names, rows)

    # porównania sparowane wszystkich par: cały zbiór i podzbiór motoryzacyjny
    def pair_cells(r: dict | None) -> list[str]:
        if not r:
            return ["---"] * 4
        lo, hi = r["ci95"]  # zwięzły zapis przedziału (bez jednostek) — tabela ma 9 kolumn
        signed = lambda x: f"${100 * x:+.1f}$".replace(".", "{,}")  # noqa: E731
        return [pp(r["delta_wer"]), f"[{signed(lo)}; {signed(hi)}]", pval(r["p_wilcoxon"]),
                f"{r['a_better']}/{r['b_better']}/{r['ties']}"]

    has_domain = any("domena" in p["groups"] for p in result["pairs"])
    header = (r" & \multicolumn{4}{c}{Wszystkie wypowiedzi}"
              + (r" & \multicolumn{4}{c}{Motoryzacja}" if has_domain else "") + r" \\" + "\n"
              + r"\cmidrule(lr){2-5}" + (r" \cmidrule(lr){6-9}" if has_domain else "") + "\n"
              + r"Para (A -- B) & $\Delta$WER & 95\,\% CI (pp) & $p$ & A/B/= "
              + (r"& $\Delta$WER & 95\,\% CI (pp) & $p$ & A/B/= " if has_domain else "") + r"\\")
    t["pary"] = _tabular("l" + "rlrc" * (2 if has_domain else 1), header, [
        [f"{short(p['a'])} -- {short(p['b'])}"] + pair_cells(p["groups"].get("wszystkie"))
        + (pair_cells(p["groups"].get("domena")) if has_domain else [])
        for p in result["pairs"]])

    t["encje"] = _tabular(WRAP_FIRST + "r" * len(systems), ["Miara"] + names, [
        [label] + [f(s.metrics) for s in systems] for label, f in [
            ("Nazwy własne", lambda m: frac(m["named_entities"])),
            ("Daty i określenia czasu", lambda m: frac(m["dates"])),
            ("Liczby", lambda m: frac(m["numbers"])),
            ("Daty, czas i liczby razem", lambda m: frac(m["dates_numbers"])),
            ("Kody alfanumeryczne", lambda m: frac(m["codes"])),
            (r"Nazwy własne --- dopasowanie przybliżone$^{*}$", lambda m: frac(m["named_entities_fuzzy"])),
            (r"Kody --- dopasowanie przybliżone$^{*}$", lambda m: frac(m["codes_fuzzy"])),
            ("Intencja", lambda m: frac(m["intent"])),
            ("Intencja i wszystkie encje", lambda m: frac(m["intent_strict"])),
            ("Wykrzyknienia", lambda m: frac(m["exclamations"])),
        ]], width=r"\textwidth")

    t["odpornosc"] = _tabular("l" + "r" * len(systems), ["Miara"] + names, [
        ["WER nagrań zakłóconych"] + [pct(s.metrics["robustness"]["WER_noisy"]) for s in systems],
        ["WER nagrań czystych tych samych mówców"]
        + [pct(s.metrics["robustness"]["WER_clean_matched"]) for s in systems],
        [r"$\Delta$WER (do oceny)"] + [pp(s.metrics["robustness"]["delta_matched"]) for s in systems],
        ["WER czystych, wszyscy mówcy"] + [pct(s.metrics["robustness"]["WER_clean"]) for s in systems],
        [r"$\Delta$WER względem wszystkich"]
        + [pp(s.metrics["robustness"]["delta_overall"]) for s in systems],
    ])

    t["szybkosc"] = _tabular("l" + "r" * len(systems), ["Miara"] + names, [
        [f"mediana opóźnienia ({len(result['speed_ids'])} nagrań)"]
        + [sec(s.metrics["speed"]["latency_median"]) for s in systems],
        ["90. percentyl opóźnienia"] + [sec(s.metrics["speed"]["latency_p90"]) for s in systems],
        [r"RTF ($\Sigma T_{proc} / \Sigma T_{audio}$)"]
        + [num(s.metrics["speed"]["rtf"], 3) for s in systems],
        [r"mediana RTF, nagrania $<8$\,s"] + [num(_rtf_by_length(s, None, 8.0), 2) for s in systems],
        [r"mediana RTF, nagrania $\geq 15$\,s"]
        + [num(_rtf_by_length(s, 15.0, None), 2) for s in systems],
        [rf"cały zbiór ({num(st['minutes'])}\,min audio)"]
        + [num(sum(r["processing_time"] for r in s.records.values()) / 60, 1) + r"\,min"
           for s in systems],
        ["wczytanie modelu"] + [sec(s.metrics["speed"]["model_load_time_s"], 1) for s in systems],
    ])

    t["stabilnosc"] = _tabular("l" + "r" * len(systems), ["Wynik"] + names, [
        [label] + [str(s.metrics["stability"][k]) for s in systems] for label, k in [
            ("poprawny", "ok"), ("błąd wywołania", "error"), ("brak wyniku", "missing"),
            ("pusta transkrypcja", "empty"), ("podejrzenie halucynacji", "hallucination")]
    ])

    if all("domain" in s.metrics for s in systems):
        t["domena"] = _tabular(WRAP_FIRST + "r" * len(systems), ["Miara"] + names, [
            [label] + [f(s.metrics["domain"]) for s in systems] for label, f in [
                ("WER", lambda d: pct(d["WER"])),
                ("Nazwy własne (marki, modele, firmy)", lambda d: frac(d["named_entities"])),
                (r"Nazwy własne --- dopasowanie przybliżone$^{*}$", lambda d: frac(d["named_entities_fuzzy"])),
                ("Daty, czas i liczby", lambda d: frac(d["dates_numbers"])),
                ("Kody alfanumeryczne", lambda d: frac(d["codes"])),
                ("Intencja", lambda d: frac(d["intent"])),
                ("Intencja i wszystkie encje", lambda d: frac(d["intent_strict"])),
            ]], width=r"\textwidth")

    hinted = [s for s in systems if "hints" in s.metrics]
    if hinted:
        k = len(hinted)
        header = (" & " + " & ".join(rf"\multicolumn{{2}}{{c}}{{{short(s.name)}}}" for s in hinted)
                  + r" \\" + "\n"
                  + " ".join(rf"\cmidrule(lr){{{2 + 2 * i}-{3 + 2 * i}}}" for i in range(k))
                  + "\nMiara (te same nagrania)" + " & bez & z" * k + r" \\")
        t["podpowiedzi"] = _tabular("l" + "rr" * k, header, [
            [label] + [v for s in hinted for v in (pct(s.metrics["hints"][key]["base"]),
                                                   pct(s.metrics["hints"][key]["hints"]))]
            for label, key in [
                ("WER", "WER"), ("Nazwy własne", "named_entities"),
                ("Daty, czas i liczby", "dates_numbers"), ("Kody alfanumeryczne", "codes"),
                ("Intencja", "intent"), ("Intencja i wszystkie encje", "intent_strict")]])
        changes = [(s, c) for s in hinted for c in s.metrics.get("hints_changes", [])]
        wrap = r">{\raggedright}X"
        t["podpowiedzi_zmiany"] = _tabular(
            f"ll{wrap}{wrap}" + r">{\raggedright\arraybackslash}X",
            ["System", "Nagranie", "Fragment", "Bez podpowiedzi", "Z podpowiedziami"],
            [[short(s.name), esc(c["id"]), esc(c["text"]), esc(c["base"] or "∅"),
              (r"\tak{} " if c["fixed"] else r"\nie{} ") + esc(c["hints"] or "∅")]
             for s, c in changes],
            width=r"\textwidth",
        ) if changes else "% brak zmian\n\\emph{brak zmian}\n"

    suspects = result.get("suspect_refs") or []
    if suspects:
        t["podejrzane"] = _tabular("lrrr", ["Nagranie"] + [f"WER {n}" for n in names[:2]]
                                   + ["Różnica systemów"], [
            [esc(x["id"]), pct(x["wer_a"]), pct(x["wer_b"]), pct(x["between"])] for x in suspects])
    else:
        t["podejrzane"] = "% brak podejrzanych referencji\n" + r"\emph{brak}" + "\n"

    t["gpu"] = _gpu_table(result)

    t["integracja"] = _tabular("l" + "r" * len(systems), ["Aspekt"] + names, [
        [esc(label)] + [str(s.metrics["integration"].get(a, "---")) for s in systems]
        for a, label in INTEGRATION_ASPECTS.items()
    ])
    return t


def _gpu_table(result: dict) -> str:
    scen = hardware_scenarios(result)
    if not scen:
        return "% brak wyników pomiaru na GPU\n" + r"\emph{brak wyników pomiaru na GPU}" + "\n"
    runs = [(x, e) for x in scen for e in (x["cpu"], x["gpu"])]
    header = (" & " + " & ".join(rf"\multicolumn{{2}}{{c}}{{{short(x['system'])}}}" for x in scen)
              + r" \\" + "\n"
              + " ".join(rf"\cmidrule(lr){{{2 + 2 * k}-{3 + 2 * k}}}" for k in range(len(scen)))
              + "\nMiara" + " & CPU & GPU" * len(scen) + r" \\")
    sp = lambda e: e.metrics["speed"]  # noqa: E731
    rows = [
        ["typ obliczeń"] + [esc(compute_label(sp(e))) for _, e in runs],
        [f"mediana opóźnienia ({len(result['speed_ids'])} nagrań)"]
        + [sec(sp(e)["latency_median"]) for _, e in runs],
        ["90. percentyl opóźnienia"] + [sec(sp(e)["latency_p90"]) for _, e in runs],
        [r"RTF ($\Sigma T_{proc} / \Sigma T_{audio}$)"] + [num(sp(e)["rtf"], 3) for _, e in runs],
        [r"mediana RTF, nagrania $<8$\,s"] + [num(_rtf_by_length(e, None, 8.0), 2) for _, e in runs],
        ["wczytanie modelu"] + [sec(sp(e)["model_load_time_s"], 1) for _, e in runs],
        ["cały zbiór"] + [num(sum(r["processing_time"] for r in e.records.values()) / 60, 1)
                          + r"\,min" for _, e in runs],
        ["WER"] + [pct(e.metrics["overall"]["WER"]) for _, e in runs],
        ["nazwy własne"] + [pct(ratio(e.metrics["named_entities"])) for _, e in runs],
        ["intencja i wszystkie encje"] + [pct(ratio(e.metrics["intent_strict"])) for _, e in runs],
        ["tekst identyczny jak na CPU"] + [r"\multicolumn{2}{c}{" + f"{x['same_text']}/{x['n']}}}"
                                           for x in scen],
        ["ocena szybkości (0--1)"] + [num(e.criteria["speed"], 3) for _, e in runs],
    ]
    total =[r"\textbf{ocena ważona}"] + [r"\textbf{" + num(_none_mul(e.total, 100)) + "}"
                                          for _, e in runs]
    return _tabular("l" + "rr" * len(scen), header, rows, total)


def write_latex(result: dict, out_dir: Path) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = [out_dir / "makra.tex"]
    paths[0].write_text(_macros(result), encoding="utf-8")
    for key, body in _tables(result).items():
        p = out_dir / f"tab_{key}.tex"
        p.write_text(body, encoding="utf-8")
        paths.append(p)
    return paths
