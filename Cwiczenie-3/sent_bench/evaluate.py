"""Ewaluacja: porównanie wyników narzędzi z oceną referencyjną i między sobą.

Wyniki: wyniki/podsumowanie.json, wyniki/raport.md, wyniki/porownanie.csv (każda wypowiedź),
wyniki/zbior_referencyjny.csv (zestaw testowy z oceną referencyjną), wyniki/latex/.
"""

from __future__ import annotations

import csv
import json
from collections import Counter
from itertools import combinations

import numpy as np

from .classify import load_records
from .dataset import EMOTIONS, SENTIMENTS, TAG_LABELS, dataset_stats, load_dataset
from .metrics import binary, bootstrap, cohen_kappa, mcnemar, summary, wilson

TASKS = {"sentiment": list(SENTIMENTS), "emotion": list(EMOTIONS)}
TASK_LABEL = {"sentiment": "sentyment", "emotion": "emocja"}
# sygnały, na które asystent mógłby reagować (pytania z opisu ćwiczenia)
SIGNALS = {"złość": {"anger"}, "frustracja (złość lub ironia)": {"anger", "irony"},
           "niepokój": {"fear"}, "smutek": {"sadness"}}


def _q(values, q):
    return float(np.percentile(values, q)) if values else None


def timing(recs: list[dict], meta: dict) -> dict:
    s = [r["seconds"] for r in recs if r.get("seconds") is not None]
    tin = [r["tokens_in"] for r in recs if r.get("tokens_in")]
    tout = [r["tokens_out"] for r in recs if r.get("tokens_out")]
    return {"n": len(s), "median_s": _q(s, 50), "mean_s": float(np.mean(s)) if s else None,
            "p90_s": _q(s, 90), "max_s": max(s) if s else None, "min_s": min(s) if s else None,
            "total_s": float(sum(s)) if s else None,
            "per_minute": 60 * len(s) / sum(s) if s else None,
            "tokens_in_median": _q(tin, 50), "tokens_out_median": _q(tout, 50),
            "model_load_s": meta.get("model_load_s"), "warmup_s": meta.get("warmup_s"),
            "hardware": meta.get("hardware", {})}


def calibration(items, recs_by_id) -> dict:
    bins = [(0, 69, "< 70"), (70, 89, "70–89"), (90, 100, "≥ 90")]
    out = []
    for lo, hi, label in bins:
        sel = [u for u in items if (r := recs_by_id.get(u.id)) and r.get("confidence") is not None
               and lo <= r["confidence"] <= hi]
        both = [recs_by_id[u.id]["sentiment"] == u.sentiment and recs_by_id[u.id]["emotion"] == u.emotion
                for u in sel]
        out.append({"bin": label, "n": len(sel),
                    "joint_accuracy": sum(both) / len(both) if both else None})
    conf_ok = [recs_by_id[u.id]["confidence"] for u in items if (r := recs_by_id.get(u.id))
               and r.get("confidence") is not None and r["emotion"] == u.emotion]
    conf_bad = [recs_by_id[u.id]["confidence"] for u in items if (r := recs_by_id.get(u.id))
                and r.get("confidence") is not None and r["emotion"] != u.emotion]
    return {"bins": out, "mean_conf_correct": float(np.mean(conf_ok)) if conf_ok else None,
            "mean_conf_wrong": float(np.mean(conf_bad)) if conf_bad else None}


def by_tag(items, recs_by_id) -> dict:
    out = {}
    for tag in TAG_LABELS:
        for flag in (True, False):
            sel = [u for u in items if u.tags[tag] == flag]
            row = {"n": len(sel)}
            for task in TASKS:
                k = sum((recs_by_id.get(u.id) or {}).get(task) == getattr(u, task) for u in sel)
                row[task] = {"k": k, "acc": k / len(sel) if sel else None, "ci": wilson(k, len(sel))}
            out[f"{tag}={'tak' if flag else 'nie'}"] = row
    return out


def evaluate_system(cfg, items, recs, meta) -> dict:
    ev = cfg.section("evaluation")
    by_id = {r["id"]: r for r in recs}
    res = {"n_records": len(recs), "complete": all(u.id in by_id for u in items),
           "invalid": sum(1 for r in recs if not r.get("valid")),
           "errors": [r["id"] for r in recs if r.get("error")],
           "model_versions": dict(Counter(r.get("model_version") for r in recs if r.get("model_version")))}
    for task, labels in TASKS.items():
        y_true = [getattr(u, task) for u in items]
        y_pred = [(by_id.get(u.id) or {}).get(task) for u in items]
        s = summary(y_true, y_pred, labels)
        s["ci"] = bootstrap(y_true, y_pred, labels, ev.get("bootstrap_samples", 10000),
                            cfg.section("dataset").get("seed", 2026))
        s["predicted_dist"] = dict(Counter(p if p else "brak" for p in y_pred))
        res[task] = s
    joint = [(by_id.get(u.id) or {}).get("sentiment") == u.sentiment
             and (by_id.get(u.id) or {}).get("emotion") == u.emotion for u in items]
    res["joint_accuracy"] = sum(joint) / len(items) if items else None
    res["tags"] = by_tag(items, by_id)
    res["timing"] = timing(recs, meta)
    res["calibration"] = calibration(items, by_id)
    y_e = [u.emotion for u in items]
    p_e = [(by_id.get(u.id) or {}).get("emotion") for u in items]
    res["signals"] = {k: binary(y_e, p_e, v) for k, v in SIGNALS.items()}
    # odwrócenie wydźwięku: pozytywna ↔ negatywna (najgroźniejszy błąd dla dialogu)
    flips = [u.id for u in items if {u.sentiment, (by_id.get(u.id) or {}).get("sentiment")} == {"positive", "negative"}]
    res["polarity_flips"] = flips
    neg_as_pos = [u.id for u in items if u.sentiment == "negative" and (by_id.get(u.id) or {}).get("sentiment") == "positive"]
    res["negative_as_positive"] = neg_as_pos
    res["irony_predicted_as"] = dict(Counter((by_id.get(u.id) or {}).get("emotion") or "brak"
                                             for u in items if u.emotion == "irony"))
    res["group"] = [{"id": u.id, "sentiment": (by_id.get(u.id) or {}).get("sentiment"),
                     "emotion": (by_id.get(u.id) or {}).get("emotion")} for u in items if u.tags["grupa"]]
    return res


def compare(items, recs_by_sys: dict[str, dict]) -> dict:
    out = {}
    for a, b in combinations(recs_by_sys, 2):
        A, B = recs_by_sys[a], recs_by_sys[b]
        pair = {}
        for task in TASKS:
            pa = [(A.get(u.id) or {}).get(task) for u in items]
            pb = [(B.get(u.id) or {}).get(task) for u in items]
            ref = [getattr(u, task) for u in items]
            pair[task] = {"agreement": sum(x == y for x, y in zip(pa, pb)) / len(items),
                          "kappa": cohen_kappa(pa, pb),
                          "mcnemar": mcnemar([x == r for x, r in zip(pa, ref)],
                                             [y == r for y, r in zip(pb, ref)]),
                          "oracle": sum(x == r or y == r for x, y, r in zip(pa, pb, ref)) / len(items)}
        out[f"{a}|{b}"] = pair
    return out


def evaluate_all(cfg) -> dict:
    ds = load_dataset(cfg)
    items = ds.items
    systems, recs_by_sys, results = [], {}, {}
    for s in cfg.systems:
        path = cfg.out_dir / s / "klasyfikacja.jsonl"
        recs = load_records(path)
        if not recs:
            continue
        meta_p = cfg.out_dir / s / "klasyfikacja.meta.json"
        meta = json.loads(meta_p.read_text(encoding="utf-8")) if meta_p.exists() else {}
        systems.append(s)
        recs_by_sys[s] = {r["id"]: r for r in recs}
        results[s] = evaluate_system(cfg, items, recs, meta)
        results[s]["info"] = meta.get("info", {})
    # wypowiedzi, które wszystkie narzędzia sklasyfikowały źle (do analizy jakościowej)
    hard = {}
    for task in TASKS:
        hard[task] = [u.id for u in items if systems and all(
            (recs_by_sys[s].get(u.id) or {}).get(task) != getattr(u, task) for s in systems)]
    return {"systems": systems, "config": {s: cfg.system(s) for s in systems},
            "stats": dataset_stats(ds), "warnings": ds.warnings, "results": results,
            "pairs": compare(items, recs_by_sys) if len(systems) > 1 else {},
            "hard": hard, "items": items, "records": recs_by_sys}


def write_outputs(r: dict, cfg) -> dict:
    from .latex import write_latex
    from .report import render_report

    out = cfg.out_dir
    out.mkdir(parents=True, exist_ok=True)
    S, items, R = r["systems"], r["items"], r["records"]
    paths = {}
    # zestaw testowy z oceną referencyjną (rezultat ćwiczenia) i porównanie wypowiedź po wypowiedzi
    p = out / "zbior_referencyjny.csv"
    with open(p, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["id", "autor", "sentyment", "emocja", "slowa", *TAG_LABELS, "tekst"])
        for u in items:
            w.writerow([u.id, u.author, u.sentiment, u.emotion, u.words,
                        *[int(u.tags[t]) for t in TAG_LABELS], u.text])
    paths["zbiór referencyjny"] = p
    p = out / "porownanie.csv"
    with open(p, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["id", "sentyment_ref", "emocja_ref"]
                   + [f"{s}_{k}" for s in S for k in ("sentyment", "emocja", "pewnosc", "czas_s", "uzasadnienie")]
                   + ["tekst"])
        for u in items:
            row = [u.id, u.sentiment, u.emotion]
            for s in S:
                x = R[s].get(u.id) or {}
                row += [x.get("sentiment"), x.get("emotion"), x.get("confidence"), x.get("seconds"),
                        x.get("rationale")]
            w.writerow(row + [u.text])
    paths["porównanie"] = p
    summary_ = {k: v for k, v in r.items() if k not in ("items", "records")}
    p = out / "podsumowanie.json"
    p.write_text(json.dumps(summary_, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    paths["podsumowanie"] = p
    p = out / "raport.md"
    p.write_text(render_report(r), encoding="utf-8")
    paths["raport"] = p
    paths["latex"] = write_latex(r, out / "latex")
    return paths
