"""Analiza wyników: szybkość (kryterium 7), miary obiektywne, oceny odsłuchowe (1–6, 8).

Oceny subiektywne pochodzą wyłącznie z formularza wypełnionego przez ludzi
(wyniki/oceny/*.csv); bez nich raport zawiera tylko część obiektywną.
"""

from __future__ import annotations

import json
import statistics
from collections import Counter, defaultdict
from pathlib import Path

import jiwer
import numpy as np

from .audio import clipping_ratio, read_wav, speech_profile
from .config import Config
from .dataset import CATEGORIES, dataset_stats, evaluation_subset, load_dataset
from .listening import CRITERIA_CLIP, ERROR_TYPES, load_key, load_ratings
from .synth import load_records

CRITERIA = {
    "k1": "Poprawność wymowy",
    "k2": "Zrozumiałość wypowiedzi",
    "k3": "Naturalność brzmienia",
    "k4": "Intonacja i prozodia",
    "k5": "Płynność wypowiedzi",
    "k6": "Stabilność syntezy",
    "k7": "Szybkość generowania",
    "k8": "Przydatność w dialogu",
}
LIKERT_KEYS = list(CRITERIA_CLIP)          # k2, k3, k4, k5, k8 — oceniane dla każdego nagrania


def _pct(values, q):
    return float(np.percentile(values, q)) if len(values) else None


def _mean(values):
    return float(statistics.mean(values)) if values else None


def bootstrap_ci(values: list[float], samples: int, seed: int = 2026) -> tuple | None:
    if len(values) < 2:
        return None
    rng = np.random.default_rng(seed)
    arr = np.asarray(values, dtype=float)
    means = arr[rng.integers(0, len(arr), (samples, len(arr)))].mean(axis=1)
    return float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))


# -- szybkość i miary obiektywne --------------------------------------------------

def synthesis_summary(records: dict[str, dict], texts, meta: dict) -> dict:
    ok = [records[t.id] for t in texts if records.get(t.id, {}).get("status") == "ok"]
    syn = [r["synthesis_s"] for r in ok]
    first = [r["first_audio_s"] for r in ok if r.get("first_audio_s") is not None]
    per_cat = {}
    for c in CATEGORIES:
        rs = [records[t.id] for t in texts if t.category == c
              and records.get(t.id, {}).get("status") == "ok"]
        per_cat[c] = {"median_s": _pct([r["synthesis_s"] for r in rs], 50),
                      "first_median_s": _pct([r["first_audio_s"] for r in rs
                                              if r.get("first_audio_s") is not None], 50),
                      "audio_median_s": _pct([r["audio_s"] for r in rs], 50),
                      "rtf": (sum(r["synthesis_s"] for r in rs) / sum(r["audio_s"] for r in rs)
                              if rs else None)}
    return {
        "ok": len(ok), "total": len(texts),
        "errors": [{"id": t.id, "error": records[t.id].get("error")} for t in texts
                   if records.get(t.id, {}).get("status") == "error"],
        "missing": [t.id for t in texts if t.id not in records],
        "median_s": _pct(syn, 50), "p90_s": _pct(syn, 90), "mean_s": _mean(syn),
        "max_s": max(syn, default=None),
        "first_median_s": _pct(first, 50), "first_p90_s": _pct(first, 90),
        "rtf": sum(syn) / sum(r["audio_s"] for r in ok) if ok else None,
        "audio_total_min": sum(r["audio_s"] for r in ok) / 60,
        "synthesis_total_min": sum(syn) / 60,
        "model_load_s": meta.get("model_load_s"),
        "hardware": meta.get("hardware", {}),
        "per_category": per_cat,
    }


def audio_profiles(cfg: Config, system: str, texts, pause_min_s: float) -> dict[str, dict]:
    out = {}
    for t in texts:
        p = cfg.out_dir / "audio" / system / f"{t.id}.wav"
        if p.exists():
            x, rate = read_wav(p)
            prof = speech_profile(x, rate, pause_min_s)
            prof["clipping"] = clipping_ratio(x)
            prof["words"] = t.words
            prof["category"] = t.category
            out[t.id] = prof
    return out


def profile_summary(profiles: dict[str, dict]) -> dict:
    vals = list(profiles.values())

    def agg(rows):
        speech = sum(r["speech_s"] for r in rows)
        words = sum(r["words"] for r in rows)
        return {"texts": len(rows),
                "words_per_min": 60 * words / speech if speech else None,
                "pauses_per_10_words": 10 * sum(r["pauses"] for r in rows) / words if words else None,
                "pause_share": sum(r["pause_total_s"] for r in rows) / speech if speech else None,
                "longest_pause_s": max((r["longest_pause_s"] for r in rows), default=None),
                "lead_silence_median_s": _pct([r["lead_silence_s"] for r in rows], 50),
                "clipped_texts": sum(r["clipping"] > 0.001 for r in rows)}

    return {**agg(vals), "per_category": {c: agg([r for r in vals if r["category"] == c])
                                          for c in CATEGORIES}}


def asr_summary(asr: dict[str, dict], texts, norm) -> dict:
    per_text, subs = {}, Counter()
    for t in texts:
        if t.id not in asr:
            continue
        ref, hyp = norm(t.text), norm(asr[t.id]["asr"])
        if not ref:
            continue
        out = jiwer.process_words(" ".join(ref), " ".join(hyp) if hyp else "")
        cer = jiwer.cer(" ".join(ref), " ".join(hyp) if hyp else "")
        errs = out.substitutions + out.deletions + out.insertions
        diffs = []
        for chunk in out.alignments[0]:
            if chunk.type == "equal":
                continue
            r = " ".join(ref[chunk.ref_start_idx:chunk.ref_end_idx])
            h = " ".join(hyp[chunk.hyp_start_idx:chunk.hyp_end_idx])
            diffs.append((r or "∅", h or "∅"))
            subs[(r or "∅", h or "∅")] += 1
        per_text[t.id] = {"wer": errs / len(ref), "cer": cer, "errors": errs, "words": len(ref),
                          "category": t.category, "asr": asr[t.id]["asr"], "diffs": diffs}

    def agg(rows):
        words = sum(r["words"] for r in rows)
        return {"texts": len(rows), "wer": sum(r["errors"] for r in rows) / words if words else None,
                "cer_mean": _mean([r["cer"] for r in rows]),
                "perfect": sum(r["errors"] == 0 for r in rows)}

    rows = list(per_text.values())
    return {**agg(rows), "per_category": {c: agg([r for r in rows if r["category"] == c])
                                          for c in CATEGORIES},
            "per_text": per_text, "top_diffs": subs.most_common(20)}


# -- oceny odsłuchowe --------------------------------------------------------------

def _int(v):
    try:
        return int(float(v))
    except (TypeError, ValueError):
        return None


def ratings_summary(cfg: Config, systems: list[str], by_id: dict) -> dict | None:
    key = load_key(cfg)
    rows = load_ratings(cfg)
    if not key or not rows:
        return None
    samples = cfg.section("evaluation").get("bootstrap_samples", 10000)
    pseud = {r["pseudonym"]: r["system"] for r in key.values()}
    clip_rows, stab = [], defaultdict(list)
    stab_by_rater = defaultdict(lambda: defaultdict(list))
    unknown = set()
    for r in rows:
        code = r.get("nagranie", "")
        if code.startswith("STABILNOSC-"):
            p = code.split("-", 1)[1]
            if p in pseud and _int(r.get("k6")):
                stab[pseud[p]].append(_int(r["k6"]))
                stab_by_rater[r.get("oceniajacy", r["_plik"])][pseud[p]].append(_int(r["k6"]))
            continue
        if code not in key:
            unknown.add(code)
            continue
        k = key[code]
        rec = {"rater": r.get("oceniajacy", r["_plik"]), "code": code, "system": k["system"],
               "text_id": k["text_id"], "category": k["category"],
               "comment": (r.get("uwagi") or "").strip()}
        for c in LIKERT_KEYS:
            rec[c] = _int(r.get(c))
        for e in ERROR_TYPES:
            rec[e] = _int(r.get(e)) or 0
        if all(rec[c] for c in LIKERT_KEYS):
            clip_rows.append(rec)
    if not clip_rows:
        return None

    raters = sorted({r["rater"] for r in clip_rows})
    group = set(cfg.section("dataset").get("group_indices", []))

    def per_text_means(rs, crit):
        acc = defaultdict(list)
        for r in rs:
            acc[r["text_id"]].append(r[crit])
        return {t: statistics.mean(v) for t, v in acc.items()}

    out = {"raters": raters, "n_ratings": len(clip_rows), "unknown_codes": sorted(unknown),
           "systems": {}, "pairs": {}, "comments": defaultdict(list)}
    for s in systems:
        rs = [r for r in clip_rows if r["system"] == s]
        crit = {}
        for c in LIKERT_KEYS:
            ptm = list(per_text_means(rs, c).values())
            crit[c] = {"mean": _mean([r[c] for r in rs]), "ci": bootstrap_ci(ptm, samples),
                       "n": len(rs)}
        overall_by_cat = {}
        for cat in CATEGORIES:
            rc = [r for r in rs if r["category"] == cat]
            overall_by_cat[cat] = {c: _mean([r[c] for r in rc]) for c in LIKERT_KEYS}
            overall_by_cat[cat]["mean"] = _mean([statistics.mean(r[c] for c in LIKERT_KEYS) for r in rc])
            overall_by_cat[cat]["errors"] = _mean([sum(r[e] for e in ERROR_TYPES) for r in rc])
        cat_means = [v["mean"] for v in overall_by_cat.values() if v["mean"] is not None]
        errors = {e: sum(r[e] for r in rs) for e in ERROR_TYPES}
        out["systems"][s] = {
            "criteria": crit,
            "per_category": overall_by_cat,
            "own_vs_common": {
                "own": _mean([statistics.mean(r[c] for c in LIKERT_KEYS) for r in rs
                              if r["text_id"].split("-")[0] in group]),
                "common": _mean([statistics.mean(r[c] for c in LIKERT_KEYS) for r in rs
                                 if r["text_id"].split("-")[0] not in group])},
            "errors": errors,
            "errors_total": sum(errors.values()),
            "errors_per_clip": _mean([sum(r[e] for e in ERROR_TYPES) for r in rs]),
            "clips_with_errors": sum(any(r[e] for e in ERROR_TYPES) for r in rs) / len(rs),
            "stability_likert": _mean(stab.get(s, [])), "stability_n": len(stab.get(s, [])),
            "stability_raters": sorted(rt for rt, d in stab_by_rater.items() if d.get(s)),
            "stability_spread": (max(cat_means) - min(cat_means)) if cat_means else None,
        }
        for r in rs:
            if r["comment"]:
                out["comments"][s].append({"text_id": r["text_id"], "rater": r["rater"],
                                           "comment": r["comment"]})

    # każdy oceniający osobno — czy kierunek różnicy jest ten sam mimo różnej skali ocen
    out["per_rater"] = {}
    for rater in raters:
        rr = [r for r in clip_rows if r["rater"] == rater]
        per_sys = {}
        for s in systems:
            rs = [r for r in rr if r["system"] == s]
            per_sys[s] = {**{c: _mean([r[c] for r in rs]) for c in LIKERT_KEYS},
                          "mean": _mean([statistics.mean(r[c] for c in LIKERT_KEYS) for r in rs]),
                          "errors_per_clip": _mean([sum(r[e] for e in ERROR_TYPES) for r in rs]),
                          "stability": _mean([v for v in stab_by_rater[rater].get(s, [])])}
        wins = None
        if len(systems) == 2:
            a, b = systems
            ma = {r["text_id"]: statistics.mean(r[c] for c in LIKERT_KEYS) for r in rr if r["system"] == a}
            mb = {r["text_id"]: statistics.mean(r[c] for c in LIKERT_KEYS) for r in rr if r["system"] == b}
            common = sorted(set(ma) & set(mb))
            d = [ma[t] - mb[t] for t in common]
            nz = [x for x in d if x != 0]
            from scipy.stats import wilcoxon

            wins = {"a": sum(x > 0 for x in d), "b": sum(x < 0 for x in d),
                    "ties": sum(x == 0 for x in d), "diff": _mean(d),
                    "p": float(wilcoxon(nz).pvalue) if len(nz) >= 5 else None}
        out["per_rater"][rater] = {"systems": per_sys, "wins": wins}

    # porównanie sparowane: średnia ocen tekstu (po oceniających), system A vs B
    if len(systems) == 2:
        from scipy.stats import wilcoxon

        a, b = systems
        for c in LIKERT_KEYS + ["errors"]:
            def tm(sys_):
                rs = [r for r in clip_rows if r["system"] == sys_]
                if c == "errors":
                    acc = defaultdict(list)
                    for r in rs:
                        acc[r["text_id"]].append(sum(r[e] for e in ERROR_TYPES))
                    return {t: statistics.mean(v) for t, v in acc.items()}
                return per_text_means(rs, c)
            ma, mb = tm(a), tm(b)
            common = sorted(set(ma) & set(mb))
            d = [ma[t] - mb[t] for t in common]
            nz = [x for x in d if x != 0]
            p = float(wilcoxon(nz).pvalue) if len(nz) >= 5 else None
            out["pairs"][c] = {"n": len(common), "diff": _mean(d), "ci": bootstrap_ci(d, samples),
                               "p": p, "a_better": sum(x > 0 for x in d),
                               "b_better": sum(x < 0 for x in d), "ties": sum(x == 0 for x in d)}

    # zgodność oceniających (≥ 2 osoby, te same nagrania)
    if len(raters) >= 2:
        from scipy.stats import spearmanr

        agree = {}
        for c in LIKERT_KEYS:
            by = defaultdict(dict)
            for r in clip_rows:
                by[r["rater"]][r["code"]] = r[c]
            rhos, diffs = [], []
            for i, r1 in enumerate(raters):
                for r2 in raters[i + 1:]:
                    codes = sorted(set(by[r1]) & set(by[r2]))
                    x, y = [by[r1][k] for k in codes], [by[r2][k] for k in codes]
                    if len(codes) > 2 and len(set(x)) > 1 and len(set(y)) > 1:
                        rhos.append(float(spearmanr(x, y).statistic))
                    diffs += [abs(u - v) for u, v in zip(x, y)]
            agree[c] = {"spearman": _mean(rhos), "within_1": _mean([d <= 1 for d in diffs]),
                        "mad": _mean(diffs)}
        out["agreement"] = agree
    out["comments"] = dict(out["comments"])
    return out


# -- całość -----------------------------------------------------------------------

def evaluate_all(cfg: Config) -> dict:
    ds = load_dataset(cfg)
    if ds.errors:
        raise SystemExit("Błędy w zbiorze tekstów — uruchom `validate`")
    subset = evaluation_subset(cfg, ds)
    pause_min = cfg.section("evaluation").get("pause_min_s", 0.25)
    systems = [s for s in cfg.systems if (cfg.out_dir / s / "synteza.jsonl").exists()]
    if not systems:
        raise SystemExit("Brak wyników syntezy — uruchom `synthesize`")
    from .asr_check import normalizer

    norm = normalizer()
    res = {"stats": dataset_stats(ds), "subset": [t.id for t in subset], "systems": systems,
           "config": {s: cfg.system(s) for s in systems}, "synthesis": {}, "audio": {},
           "asr": {}, "profiles": {}}
    for s in systems:
        recs = load_records(cfg.out_dir / s / "synteza.jsonl")
        meta_p = cfg.out_dir / s / "synteza.meta.json"
        meta = json.loads(meta_p.read_text(encoding="utf-8")) if meta_p.exists() else {}
        res["synthesis"][s] = synthesis_summary(recs, ds.texts, meta)
        prof = audio_profiles(cfg, s, ds.texts, pause_min)
        res["profiles"][s] = prof
        res["audio"][s] = profile_summary(prof)
        asr_p = cfg.out_dir / s / "asr.jsonl"
        if asr_p.exists():
            res["asr"][s] = asr_summary(load_records(asr_p), ds.texts, norm)
    # tempo: ten sam tekst w obu systemach — stosunek czasu mowy
    if len(systems) == 2:
        a, b = systems
        common = sorted(set(res["profiles"][a]) & set(res["profiles"][b]))
        ratios = [res["profiles"][b][t]["speech_s"] / res["profiles"][a][t]["speech_s"]
                  for t in common if res["profiles"][a][t]["speech_s"]]
        res["tempo"] = {"pair": [a, b], "ratio_median": _pct(ratios, 50),
                        "ratio_p10": _pct(ratios, 10), "ratio_p90": _pct(ratios, 90)}
    res["ratings"] = ratings_summary(cfg, systems, ds.by_id())
    res["dataset"] = ds
    return res


def write_outputs(result: dict, cfg: Config) -> dict[str, Path]:
    from .latex import write_latex
    from .report import render_report

    out = cfg.out_dir
    out.mkdir(parents=True, exist_ok=True)
    paths = {"raport": out / "raport.md", "podsumowanie": out / "podsumowanie.json",
             "latex": out / "latex"}
    paths["raport"].write_text(render_report(result), encoding="utf-8")
    summary = {k: v for k, v in result.items() if k not in ("dataset", "profiles")}
    paths["podsumowanie"].write_text(json.dumps(summary, ensure_ascii=False, indent=2, default=str),
                                     encoding="utf-8")
    write_latex(result, paths["latex"])
    return paths
