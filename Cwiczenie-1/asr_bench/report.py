"""Raport z badania w formacie Markdown (results/raport.md)."""

from __future__ import annotations

from datetime import datetime

from .dataset import CATEGORIES, Dataset
from .evaluate import CRITERIA, INTEGRATION_ASPECTS, SystemEval, compute_label, hardware_scenarios
from .metrics import ratio


def pct(x: float | None, digits: int = 1) -> str:
    return "—" if x is None else f"{100 * x:.{digits}f}%"


def num(x: float | None, digits: int = 2) -> str:
    return "—" if x is None else f"{x:.{digits}f}"


def pval(p: float | None) -> str:
    return "—" if p is None else ("<0.001" if p < 0.001 else f"{p:.3f}")


def sec(x: float | None, digits: int = 2) -> str:
    return "—" if x is None else f"{x:.{digits}f} s"


def frac(pair: tuple[int, int]) -> str:
    hits, total = pair
    return "—" if not total else f"{pct(hits / total)} ({hits}/{total})"


def table(header: list[str], rows: list[list[str]]) -> str:
    lines = ["| " + " | ".join(header) + " |", "|" + "|".join(" --- " for _ in header) + "|"]
    lines += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(lines)


def _signed_pct(x: float | None) -> str:
    return "—" if x is None else f"{100 * x:+.1f} pp"


def render_report(result: dict) -> str:
    ds: Dataset = result["dataset"]
    st = result["stats"]
    systems: list[SystemEval] = result["systems"]
    names = [s.name for s in systems]
    weights = result["weights"]
    out: list[str] = []
    add = out.append

    add("# Raport z badania porównawczego systemów rozpoznawania mowy\n")
    add(f"Wygenerowano automatycznie: {datetime.now():%Y-%m-%d %H:%M}. "
        "Opis metodyki i reguł oceny: `sprawozdanie/sprawozdanie.pdf`.\n")

    # 1 ------------------------------------------------------------------------
    add("## 1. Zbiór testowy\n")
    add(table(["Wielkość", "Wartość"], [
        ["Liczba wypowiedzi", st["utterances"]],
        ["Liczba mówców", st["speakers"]],
        ["Liczba słów (transkrypcje źródłowe)", st["words_reference"]],
        ["Liczba słów po normalizacji (N do WER)", st["words_normalized"]],
        ["Łączny czas nagrań", "—" if st["minutes"] is None else f"{st['minutes']:.1f} min"],
        ["Średni czas wypowiedzi", sec(st["mean_duration_s"], 1)],
        ["Wypowiedzi na mówcę (min–max)", f"{st['per_speaker_min']}–{st['per_speaker_max']}"],
    ]))
    add("")
    add(table(["Kategoria", "Opis", "Wypowiedzi"],
              [[c, CATEGORIES[c], st["per_category"][c]] for c in CATEGORIES]))
    add("")
    add(table(["Oznaczenie", "Liczba fragmentów"], [[t, n] for t, n in st["per_tag"].items()]))
    add("")
    if st["requirements_unmet"]:
        add("> **Uwaga — niespełnione wymagania ćwiczenia:** " + "; ".join(st["requirements_unmet"]) + "\n")
    if st.get("excluded"):
        add(f"Wyłączone z oceny ({len(st['excluded'])}): {', '.join(st['excluded'])} — "
            f"{(result.get('exclude_reason') or 'patrz config.toml')}.\n")

    # 2 ------------------------------------------------------------------------
    add("## 2. Ocena ważona\n")
    add("Ocena cząstkowa każdego kryterium w skali 0–1 (1 = najlepiej), ocena końcowa = "
        "Σ waga × ocena, w punktach 0–100.\n")
    rows = []
    for k, label in CRITERIA.items():
        rows.append([label, num(weights.get(k), 2)] + [num(s.criteria.get(k), 3) for s in systems])
    rows.append(["**Ocena końcowa**", f"**{num(sum(weights.values()), 2)}**"] +
                [f"**{num(None if s.total is None else 100 * s.total, 1)}**" for s in systems])
    add(table(["Kryterium", "Waga"] + names, rows))
    add("")
    partial = [s.name for s in systems if abs(s.total_weights_used - sum(weights.values())) > 1e-9]
    if partial:
        add(f"> Dla systemów {', '.join(partial)} część kryteriów nie miała danych — ocenę "
            "końcową przeskalowano do sumy wag kryteriów dostępnych.\n")
    ranking = sorted((s for s in systems if s.total is not None), key=lambda s: -s.total)
    if ranking:
        add("Ranking: " + " > ".join(f"**{s.name}** ({100 * s.total:.1f})" for s in ranking) + "\n")

    # 3 ------------------------------------------------------------------------
    add("## 3. Poprawność transkrypcji (WER, CER)\n")
    add(table(["System", "WER", "CER", "S", "D", "I", "N"], [
        [s.name, pct(o["WER"]), pct(o["CER"]), o["S"], o["D"], o["I"], o["words"]]
        for s in systems for o in [s.metrics["overall"]]]))
    add("\nWER w kategoriach wypowiedzi:\n")
    add(table(["Kategoria", "Wypowiedzi"] + names, [
        [c, st["per_category"][c]] + [pct(s.metrics["per_category"][c]["WER"]) for s in systems]
        for c in CATEGORIES]))
    add("\nWER według warunków akustycznych:\n")
    add(table(["Warunki", "Wypowiedzi"] + names, [
        [a, st["per_acoustic"][a]] + [pct(s.metrics["per_acoustic"][a]["WER"]) for s in systems]
        for a in ("czyste", "zaklocone")]))
    add("")

    # 4 ------------------------------------------------------------------------
    add("## 4. Informacje kluczowe i intencje\n")
    add(table(["System", "Nazwy własne", "Daty i czas", "Liczby", "Daty+czas+liczby",
               "Kody alfanumeryczne", "Intencja", "Intencja + encje"], [
        [s.name, frac(m["named_entities"]), frac(m["dates"]), frac(m["numbers"]),
         frac(m["dates_numbers"]), frac(m["codes"]), frac(m["intent"]), frac(m["intent_strict"])]
        for s in systems for m in [s.metrics]]))
    add("")
    dom = result.get("domain") or {}
    if all("domain" in s.metrics for s in systems) and dom:
        n_dom = systems[0].metrics["domain"]["utterances"]
        add(f"### Podzbiór dziedzinowy: {dom.get('name', '')}\n")
        add(f"{dom.get('description', '')}: {n_dom} wypowiedzi mówców "
            f"{', '.join(dom.get('speakers', []))}.\n")
        add(table(["System", "WER", "Nazwy własne", "Daty+czas+liczby", "Kody", "Intencja",
                   "Intencja + encje"], [
            [s.name, pct(d["WER"]), frac(d["named_entities"]), frac(d["dates_numbers"]),
             frac(d["codes"]), frac(d["intent"]), frac(d["intent_strict"])]
            for s in systems for d in [s.metrics["domain"]]]))
        add("")
    hint_rows = [[s.name, k, pct(v["base"]), pct(v["hints"])]
                 for s in systems if "hints" in s.metrics for k, v in s.metrics["hints"].items()]
    if hint_rows:
        add("Wpływ podpowiedzi słownictwa (te same nagrania, wariant `base` vs `hints`):\n")
        add(table(["System", "Miara", "Bez podpowiedzi", "Z podpowiedziami"], hint_rows))
        add("")
        changes = [(s.name, c) for s in systems for c in s.metrics.get("hints_changes", [])]
        if changes:
            add("Fragmenty, których poprawność zmieniły podpowiedzi:\n")
            add(table(["System", "Nagranie", "Fragment", "Bez podpowiedzi", "Z podpowiedziami", "Zmiana"], [
                [n, c["id"], c["text"], c["base"] or "∅", c["hints"] or "∅",
                 "naprawione" if c["fixed"] else "zepsute"] for n, c in changes]))
            add("")

    # 5 ------------------------------------------------------------------------
    add("## 5. Wypowiedzi spontaniczne i dźwięki pozawerbalne\n")
    add(table(["System", "WER (SPO)", "S", "D", "I", "Wykrzyknienia rozpoznane"], [
        [s.name, pct(c["WER"]), c["S"], c["D"], c["I"], frac(s.metrics["exclamations"])]
        for s in systems for c in [s.metrics["per_category"]["SPO"]]]))
    add("")
    for s in systems:
        e = s.metrics["errors_spontaneous"]
        add(f"- **{s.name}** — najczęstsze pominięcia: {_top(e['deletions'])}; "
            f"wstawienia: {_top(e['insertions'])}; zamiany: {_top(e['substitutions'])}")
    add("")

    # 6 ------------------------------------------------------------------------
    add("## 6. Odporność na warunki akustyczne\n")
    rob0 = systems[0].metrics["robustness"]
    add(f"Nagrania zakłócone: {st['per_acoustic']['zaklocone']}, od {rob0['speakers']} mówców.\n")
    add(table(["System", "WER zakłócone", "WER czyste (wszyscy)", "ΔWER",
               "WER czyste (ci sami mówcy)", "ΔWER dopasowane", "Użyte do oceny"], [
        [s.name, pct(r["WER_noisy"]), pct(r["WER_clean"]), _signed_pct(r["delta_overall"]),
         pct(r["WER_clean_matched"]), _signed_pct(r["delta_matched"]),
         "dopasowane" if r["source"] == "matched" else "wszyscy"]
        for s in systems for r in [s.metrics["robustness"]]]))
    add("\nΔWER dopasowane porównuje nagrania w hałasie z nagraniami w ciszy **tych samych osób**, "
        "co ogranicza wpływ różnic między mówcami i urządzeniami. Treść wypowiedzi w obu grupach "
        "jest różna, więc ΔWER obejmuje też różnicę trudności treści.\n")

    # 7 ------------------------------------------------------------------------
    add("## 7. Szybkość działania\n")
    add(f"Pomiar na próbce {len(result['speed_ids'])} nagrań (po równo z każdej kategorii), "
        "po rozgrzewce modelu; czas od wczytania pliku do otrzymania tekstu, "
        "dla usług chmurowych łącznie z przesłaniem danych.\n")
    add(table(["System", "Zmierzone", "Opóźnienie mediana", "p90", "Średnio", "RTF (Σt/Σd)",
               "RTF mediana", "Wczytanie modelu", "Sprzęt"], [
        [s.name, sp["measured"], sec(sp["latency_median"]), sec(sp["latency_p90"]),
         sec(sp["latency_mean"]), num(sp["rtf"], 3), num(sp["rtf_median"], 3),
         sec(sp["model_load_time_s"], 1), _hw(sp["hardware"])]
        for s in systems for sp in [s.metrics["speed"]]]))
    add("")
    scen = hardware_scenarios(result)
    if scen:
        add("### Pomiar na GPU (drugi scenariusz sprzętowy)\n")
        add(f"Wyniki wariantu `{result['gpu_variant']}`: te same nagrania, ta sama próbka pomiaru "
            "czasu i te same reguły oceny; zmienia się sprzęt (i typ obliczeń).\n")
        add(table(["System", "Scenariusz", "Sprzęt", "Obliczenia", "Opóźnienie mediana", "p90",
                   "RTF", "Wczytanie", "WER", "Nazwy własne", "Intencja + encje", "Ocena szybkości",
                   "Ocena ważona"], [
            [x["system"], label, _hw(sp["hardware"]), compute_label(sp), sec(sp["latency_median"]),
             sec(sp["latency_p90"]), num(sp["rtf"], 3), sec(sp["model_load_time_s"], 1),
             pct(e.metrics["overall"]["WER"]), pct(ratio(e.metrics["named_entities"])),
             pct(ratio(e.metrics["intent_strict"])), num(e.criteria["speed"], 3),
             num(None if e.total is None else 100 * e.total, 1)]
            for x in scen for label, e in (("CPU", x["cpu"]), ("GPU", x["gpu"]))
            for sp in [e.metrics["speed"]]]))
        for x in scen:
            add(f"\n- {x['system']}: identyczny tekst po normalizacji w {x['same_text']}/{x['n']} "
                f"nagraniach" + ("" if x["complete"] else " — **przebieg GPU niekompletny**"))
        add("")

    # 8 ------------------------------------------------------------------------
    add("## 8. Stabilność i kompletność\n")
    add(table(["System", "Poprawne", "Błąd wywołania", "Brak wyniku", "Pusta transkrypcja",
               "Podejrzenie halucynacji", "Odsetek poprawnych"], [
        [s.name, b["ok"], b["error"], b["missing"], b["empty"], b["hallucination"], pct(b["success_rate"])]
        for s in systems for b in [s.metrics["stability"]]]))
    add("\nHalucynacja: hipoteza dłuższa niż 2 × liczba słów referencji + 3.\n")

    # 9 ------------------------------------------------------------------------
    add("## 9. Możliwość integracji (ocena ekspercka 1–5)\n")
    add(table(["Aspekt"] + names, [
        [label] + [str(s.metrics["integration"].get(a, "—")) for s in systems]
        for a, label in INTEGRATION_ASPECTS.items()]))
    add("\nUzasadnienie ocen: `sprawozdanie/sprawozdanie.pdf`, rozdz. 5.\n")

    # 10 -----------------------------------------------------------------------
    add("## 10. Porównanie sparowane\n")
    add("ΔWER = WER(A) − WER(B) na tych samych nagraniach; ujemna wartość oznacza, że A jest lepszy. "
        "Przedział ufności 95% z bootstrapu po wypowiedziach; p-wartość testu Wilcoxona dla WER "
        "poszczególnych wypowiedzi.\n")
    for p in result["pairs"]:
        add(f"### {p['a']} (A) vs {p['b']} (B)\n")
        rows = []
        for g, r in p["groups"].items():
            if r is None:
                continue
            rows.append([g, r["utterances"], _signed_pct(r["delta_wer"]),
                         f"[{_signed_pct(r['ci95'][0])}; {_signed_pct(r['ci95'][1])}]",
                         pval(r["p_bootstrap"]), pval(r["p_wilcoxon"]),
                         r["a_better"], r["b_better"], r["ties"]])
        add(table(["Podzbiór", "Wypowiedzi", "ΔWER", "95% CI", "p (bootstrap)", "p (Wilcoxon)",
                   "A lepszy", "B lepszy", "Remis"], rows))
        add("")

    # 11 -----------------------------------------------------------------------
    add("## 11. Analiza błędów\n")
    utt = ds.by_id()
    for s in systems:
        e = s.metrics["errors"]
        add(f"### {s.name}\n")
        add(f"- Zamiany: {_top(e['substitutions'], 10)}")
        add(f"- Pominięcia: {_top(e['deletions'], 10)}")
        add(f"- Wstawienia: {_top(e['insertions'], 10)}")
        sp = sorted(((k, v) for k, v in s.metrics["per_speaker"].items() if v["WER"] is not None),
                    key=lambda kv: -kv[1]["WER"])[:5]
        add("- Mówcy z najwyższym WER: " + ", ".join(f"{k} ({pct(v['WER'])})" for k, v in sp))
        add("")
        worst = sorted((x for x in s.scores.values() if x.n), key=lambda x: -x.wer)[:8]
        add(table(["Nagranie", "Kat.", "WER", "Referencja (znorm.)", "Hipoteza (znorm.)"], [
            [x.id, utt[x.id].category, pct(x.wer), " ".join(x.ref), " ".join(x.hyp) or "∅"]
            for x in worst]))
        add("")
        missed = [(r.text, r.hyp) for x in s.scores.values() for r in x.spans
                  if not r.ok and r.tags & {"ne", "czas", "liczba"}][:12]
        if missed:
            add("Błędnie rozpoznane encje: " + "; ".join(f"„{t}” → „{h or '∅'}”" for t, h in missed))
            add("")

    # 12 -----------------------------------------------------------------------
    suspects = result.get("suspect_refs") or []
    add("### Kontrola transkrypcji referencyjnych\n")
    add("Wypowiedzi, w których oba systemy mają WER > 50%, a ich transkrypcje różnią się między "
        "sobą o mniej niż 25% — wskazuje to na niezgodność referencji z nagraniem.\n")
    if suspects:
        add(table(["Nagranie", f"WER {systems[0].name}", f"WER {systems[1].name}",
                   "Różnica między systemami", "Referencja", f"Hipoteza {systems[0].name}"], [
            [x["id"], pct(x["wer_a"]), pct(x["wer_b"]), pct(x["between"]), x["ref"], x["hyp_a"]]
            for x in suspects]))
    else:
        add("Brak takich wypowiedzi.")
    add("")

    add("## 12. Zestawienie pomocnicze do wniosków\n")
    add(_conclusions(systems))
    return "\n".join(out) + "\n"


def _top(items: list, k: int = 5) -> str:
    return ", ".join(f"„{w}” ×{n}" for w, n in items[:k]) or "—"


def _hw(hw: dict | None) -> str:
    if not hw:
        return "—"
    return hw.get("gpu") or hw.get("processor") or hw.get("platform", "—")


def _conclusions(systems: list[SystemEval]) -> str:
    lines = []

    def best(key, label, lower=True):
        vals = [(s.name, key(s)) for s in systems if key(s) is not None]
        if vals:
            name, v = (min if lower else max)(vals, key=lambda x: x[1])
            lines.append(f"- {label}: **{name}** ({pct(v)})")

    lines.append("**1. Który system dokładniej rozpoznaje wypowiedzi typowe dla interfejsu?**\n")
    best(lambda s: s.metrics["per_category"]["POL"]["WER"], "Najniższy WER w poleceniach i pytaniach (POL)")
    best(lambda s: ratio(s.metrics["intent"]), "Najwyższy odsetek poprawnie rozpoznanych intencji", lower=False)
    best(lambda s: ratio(s.metrics["dates_numbers"]), "Najlepsze rozpoznawanie dat, czasu i liczb", lower=False)
    best(lambda s: ratio(s.metrics["named_entities"]), "Najlepsze rozpoznawanie nazw własnych", lower=False)

    lines.append("\n**2. Gdzie różnice są największe?**\n")
    if len(systems) >= 2:
        gaps = []
        for c in CATEGORIES:
            w = [s.metrics["per_category"][c]["WER"] for s in systems]
            if all(x is not None for x in w):
                gaps.append((max(w) - min(w), c))
        for gap, c in sorted(gaps, reverse=True)[:3]:
            lines.append(f"- {c} ({CATEGORIES[c]}): rozrzut WER między systemami {100 * gap:.1f} pp")
        rob = [(s.name, s.metrics["robustness"]["delta"]) for s in systems
               if s.metrics["robustness"]["delta"] is not None]
        if rob:
            lines.append("- Wzrost WER w hałasie: " + ", ".join(f"{n} {_signed_pct(d)}" for n, d in rob))

    lines.append("\n**3. Czy jakość przekłada się na czas przetwarzania?**\n")
    for s in sorted(systems, key=lambda s: s.metrics["overall"]["WER"] or 0):
        sp = s.metrics["speed"]
        lines.append(f"- {s.name}: WER {pct(s.metrics['overall']['WER'])}, "
                     f"opóźnienie {num(sp['latency_median'])} s, RTF {num(sp['rtf'], 3)}")

    lines.append("\n**4. Który system jest korzystniejszy do wdrożenia?**\n")
    for s in sorted((s for s in systems if s.total is not None), key=lambda s: -s.total):
        lines.append(f"- {s.name}: {100 * s.total:.1f} pkt (integracja: {num(s.criteria.get('integration'), 2)})")
    lines.append("\nInterpretacja i rekomendacja: `sprawozdanie/sprawozdanie.pdf`, rozdz. 7.")
    return "\n".join(lines) + "\n"
