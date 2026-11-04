"""Obliczenie wszystkich kryteriów z tabeli ćwiczenia, oceny ważonej i porównań sparowanych.

Każde kryterium sprowadzane jest do oceny cząstkowej w skali 0-1 (1 = najlepiej),
a ocena końcowa to suma ocen cząstkowych pomnożonych przez wagi z config.toml.
Reguły przeliczania opisuje sprawozdanie (sprawozdanie/sprawozdanie.tex), rozdz. 4.
"""

from __future__ import annotations

import itertools
import json
import statistics
from dataclasses import dataclass
from pathlib import Path

import jiwer
import numpy as np

from .audio import stable_seed
from .config import Config
from .dataset import CATEGORIES, Dataset, Utterance, dataset_stats, load_dataset
from .metrics import (
    ENTITY_GROUPS, UtteranceScore, aggregate, error_counters, intent_accuracy, ratio,
    score_utterance, span_accuracy,
)
from .normalize import Normalizer
from .run import load_results

CRITERIA = {
    "wer": "Poprawność transkrypcji (WER)",
    "named_entities": "Poprawność rozpoznawania nazw własnych",
    "dates_numbers": "Poprawność rozpoznawania dat, określeń czasu, liczb",
    "spontaneous": "Krótkie, spontaniczne wypowiedzi (WER w podzbiorze SPO)",
    "robustness": "Odporność na warunki akustyczne (ΔWER)",
    "intent": "Poprawność rozpoznawania wypowiedzi istotnych dla intencji",
    "speed": "Szybkość działania (opóźnienie, RTF)",
    "stability": "Stabilność i kompletność wyników",
    "integration": "Możliwość integracji z interfejsem",
}
INTEGRATION_ASPECTS = {
    "api": "dostępność API / SDK",
    "format": "format wyników",
    "hardware": "wymagania sprzętowe",
    "cost": "koszty",
    "privacy": "przetwarzanie danych / prywatność",
}


def clip01(x: float | None) -> float | None:
    return None if x is None else max(0.0, min(1.0, x))


@dataclass
class SystemEval:
    name: str
    scores: dict[str, UtteranceScore]        # wariant oceniany (bazowy)
    records: dict[str, dict]
    variants: dict[str, dict[str, UtteranceScore]]
    metrics: dict
    criteria: dict[str, float | None]
    total: float | None
    total_weights_used: float


def _score_variant(ds: Dataset, normalizer: Normalizer, records: dict[str, dict],
                   ids: set[str] | None = None) -> dict[str, UtteranceScore]:
    out = {}
    for u in ds.utterances:
        if ids is not None and u.id not in ids:
            continue
        rec = records.get(u.id)
        hyp = rec["text"] if rec and rec.get("status") == "ok" else ""
        out[u.id] = score_utterance(u.id, u.ref, normalizer(hyp))
    return out


def speed_subset(ds: Dataset, per_category: int, seed: int) -> set[str]:
    """Reprezentatywna, deterministyczna próbka: po `per_category` nagrań z każdej kategorii."""
    if per_category <= 0:
        return {u.id for u in ds.utterances}
    chosen: set[str] = set()
    for cat in CATEGORIES:
        ids = sorted((u.id for u in ds.utterances if u.category == cat and u.audio),
                     key=lambda i: stable_seed(seed, i))
        chosen.update(ids[:per_category])
    return chosen


def _pct(values: list[float], q: float) -> float | None:
    return float(np.percentile(values, q)) if values else None


def evaluate_system(name: str, ds: Dataset, cfg: Config, normalizer: Normalizer,
                    speed_ids: set[str], variant: str | None = None) -> SystemEval | None:
    """Ocena systemu na wariancie `variant` (domyślnie [evaluation] scoring_variant = base).

    Dla wariantu innego niż bazowy (np. pomiar na GPU) pozostałe warianty nie są wczytywane.
    """
    ev = cfg.section("evaluation")
    sc = cfg.section("scoring")
    sys_dir = cfg.results_dir / name
    main_variant = ev.get("scoring_variant", "base")
    base_variant = variant or main_variant
    base_file = sys_dir / f"{base_variant}.jsonl"
    if not base_file.exists():
        return None
    records = load_results(base_file)
    scores = _score_variant(ds, normalizer, records)
    utt = ds.by_id()

    variants: dict[str, dict[str, UtteranceScore]] = {}
    for f in sorted(sys_dir.glob("*.jsonl")) if base_variant == main_variant else []:
        if f.stem != base_variant:
            recs = load_results(f)
            variants[f.stem] = _score_variant(ds, normalizer, recs, set(recs))

    m: dict = {}
    vals = list(scores.values())
    m["overall"] = aggregate(vals).as_dict()
    m["per_category"] = {c: aggregate(s for s in vals if utt[s.id].category == c).as_dict()
                         for c in CATEGORIES}
    m["per_acoustic"] = {a: aggregate(s for s in vals if utt[s.id].acoustic == a).as_dict()
                         for a in ("czyste", "zaklocone")}
    speakers = sorted({u.speaker for u in ds.utterances})
    m["per_speaker"] = {sp: aggregate(s for s in vals if utt[s.id].speaker == sp).as_dict()
                        for sp in speakers}

    # informacje kluczowe
    m["named_entities"] = span_accuracy(vals, ENTITY_GROUPS["named_entities"])
    m["dates_numbers"] = span_accuracy(vals, ENTITY_GROUPS["dates_numbers"])
    m["dates"] = span_accuracy(vals, ("czas",))
    m["numbers"] = span_accuracy(vals, ("liczba",))
    m["exclamations"] = span_accuracy(vals, ENTITY_GROUPS["exclamations"])
    m["intent"] = intent_accuracy(vals)
    m["intent_strict"] = intent_accuracy(vals, strict=True)
    m["codes"] = span_accuracy(vals, ("kod",))
    fuzzy = ev.get("fuzzy_max_cer", 0.25)
    m["named_entities_fuzzy"] = span_accuracy(vals, ENTITY_GROUPS["named_entities"], fuzzy)
    m["codes_fuzzy"] = span_accuracy(vals, ("kod",), fuzzy)

    # podzbiór dziedzinowy projektu (config.toml, [domain])
    domain = set(cfg.section("domain").get("speakers", []))
    if domain:
        dv = [s for s in vals if utt[s.id].speaker in domain]
        m["domain"] = {**aggregate(dv).as_dict(),
                       "named_entities": span_accuracy(dv, ENTITY_GROUPS["named_entities"]),
                       "named_entities_fuzzy": span_accuracy(dv, ENTITY_GROUPS["named_entities"], fuzzy),
                       "dates_numbers": span_accuracy(dv, ENTITY_GROUPS["dates_numbers"]),
                       "codes": span_accuracy(dv, ("kod",)),
                       "intent": intent_accuracy(dv),
                       "intent_strict": intent_accuracy(dv, strict=True)}

    # odporność: nagrania w hałasie vs w ciszy. Wariant dopasowany porównuje nagrania
    # tych samych mówców, co usuwa wpływ różnic między osobami i urządzeniami.
    wer_clean = m["per_acoustic"]["czyste"]["WER"]
    wer_noisy = m["per_acoustic"]["zaklocone"]["WER"]
    overall = wer_noisy - wer_clean if wer_clean is not None and wer_noisy is not None else None
    noisy_speakers = {u.speaker for u in ds.utterances if u.acoustic == "zaklocone"}
    matched_clean = aggregate(s for s in vals if utt[s.id].acoustic == "czyste"
                              and utt[s.id].speaker in noisy_speakers).wer
    matched = wer_noisy - matched_clean if wer_noisy is not None and matched_clean is not None else None
    source = sc.get("robustness_source", "matched")
    delta = matched if source == "matched" else overall
    m["robustness"] = {"WER_noisy": wer_noisy, "WER_clean": wer_clean,
                       "WER_clean_matched": matched_clean, "speakers": len(noisy_speakers),
                       "delta_overall": overall, "delta_matched": matched,
                       "delta": delta, "source": source}

    # szybkość — tylko poprawne wyniki z próbki pomiarowej
    lat_field = sc.get("latency_field", "processing_time")
    timed = [records[i] for i in speed_ids if i in records and records[i].get("status") == "ok"]
    lat = [r[lat_field] for r in timed if r.get(lat_field) is not None]
    proc = [r["processing_time"] for r in timed]
    dur = [r["audio_duration"] for r in timed if r.get("audio_duration")]
    meta_path = sys_dir / f"{base_variant}.meta.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}
    m["speed"] = {
        "measured": len(timed),
        "latency_field": lat_field,
        "latency_median": statistics.median(lat) if lat else None,
        "latency_p90": _pct(lat, 90),
        "latency_mean": statistics.mean(lat) if lat else None,
        "rtf": sum(proc) / sum(dur) if dur and sum(dur) else None,
        "rtf_median": statistics.median(r["rtf"] for r in timed if r.get("rtf")) if timed else None,
        "model_load_time_s": meta.get("model_load_time_s"),
        "hardware": meta.get("hardware"),
        "runtime": meta.get("runtime"),
        "config": meta.get("config"),
        "variant": base_variant,
    }

    # stabilność i kompletność
    hall_ratio = ev.get("hallucination_ratio", 2.0)
    hall_margin = ev.get("hallucination_margin", 3)
    counts = {"ok": 0, "error": 0, "missing": 0, "empty": 0, "hallucination": 0}
    for u in ds.utterances:
        rec, s = records.get(u.id), scores[u.id]
        if rec is None:
            counts["missing"] += 1
        elif rec.get("status") != "ok":
            counts["error"] += 1
        elif s.n and not s.hyp:
            counts["empty"] += 1
        elif len(s.hyp) > hall_ratio * s.n + hall_margin:
            counts["hallucination"] += 1
        else:
            counts["ok"] += 1
    m["stability"] = {**counts, "total": len(ds.utterances),
                      "success_rate": counts["ok"] / len(ds.utterances) if ds.utterances else None}

    # wariant z podpowiedziami słownictwa (etap 1, p. 3.3)
    if "hints" in variants and variants["hints"]:
        hv = list(variants["hints"].values())
        ids = set(variants["hints"])
        bv = [s for s in vals if s.id in ids]
        m["hints"] = {k: {"base": ratio(f(bv)), "hints": ratio(f(hv))} for k, f in {
            "named_entities": lambda x: span_accuracy(x, ENTITY_GROUPS["named_entities"]),
            "dates_numbers": lambda x: span_accuracy(x, ENTITY_GROUPS["dates_numbers"]),
            "codes": lambda x: span_accuracy(x, ("kod",)),
            "intent": intent_accuracy,
            "intent_strict": lambda x: intent_accuracy(x, strict=True),
        }.items()}
        m["hints"]["WER"] = {"base": aggregate(bv).wer, "hints": aggregate(hv).wer}
        # encje i słowa intencji, których poprawność zmieniły podpowiedzi
        m["hints_changes"] = [
            {"id": b.id, "text": rb.text, "tags": sorted(rb.tags), "base": rb.hyp, "hints": rh.hyp,
             "fixed": rh.ok}
            for b in bv for h in [variants["hints"][b.id]]
            for rb, rh in zip(b.spans, h.spans) if rb.ok != rh.ok]

    m["errors"] = {k: c.most_common(15) for k, c in error_counters(vals).items()}
    spo = [s for s in vals if utt[s.id].category == "SPO"]
    m["errors_spontaneous"] = {k: c.most_common(10) for k, c in error_counters(spo).items()}

    # oceny cząstkowe 0-1
    crit: dict[str, float | None] = {}
    wer = m["overall"]["WER"]
    crit["wer"] = clip01(1 - wer) if wer is not None else None
    crit["named_entities"] = ratio(m["named_entities"])
    crit["dates_numbers"] = ratio(m["dates_numbers"])
    spo_wer = m["per_category"]["SPO"]["WER"]
    crit["spontaneous"] = clip01(1 - spo_wer) if spo_wer is not None else None
    worst = sc.get("robustness_worst_delta", 0.30)
    crit["robustness"] = clip01(1 - max(delta, 0) / worst) if delta is not None else None
    crit["intent"] = ratio(m["intent"])
    sp = m["speed"]
    if sp["latency_median"] is not None and sp["rtf"] is not None:
        best, worst_l = sc.get("latency_best_s", 0.3), sc.get("latency_worst_s", 3.0)
        lat_score = clip01((worst_l - sp["latency_median"]) / (worst_l - best))
        rtf_score = clip01(1 - sp["rtf"] / sc.get("rtf_worst", 1.0))
        sp["latency_score"], sp["rtf_score"] = lat_score, rtf_score
        crit["speed"] = 0.5 * lat_score + 0.5 * rtf_score
    else:
        crit["speed"] = None
    crit["stability"] = m["stability"]["success_rate"]
    integ = cfg.section("integration").get(name, {})
    marks = [integ[a] for a in INTEGRATION_ASPECTS if a in integ]
    crit["integration"] = (statistics.mean(marks) - 1) / 4 if marks else None
    m["integration"] = integ

    weights = cfg.section("weights")
    used = {k: weights[k] for k, v in crit.items() if v is not None and k in weights}
    wsum = sum(used.values())
    total = sum(crit[k] * w for k, w in used.items()) / wsum if wsum else None

    return SystemEval(name, scores, records, variants, m, crit, total, wsum)


# -- porównanie sparowane --------------------------------------------------------

def paired_comparison(a: SystemEval, b: SystemEval, ids: list[str], samples: int,
                      seed: int) -> dict | None:
    """Różnica WER(a) − WER(b) na tych samych nagraniach: bootstrap + test Wilcoxona."""
    ids = [i for i in ids if a.scores[i].n]
    if not ids:
        return None
    ea = np.array([a.scores[i].errors for i in ids], dtype=float)
    eb = np.array([b.scores[i].errors for i in ids], dtype=float)
    n = np.array([a.scores[i].n for i in ids], dtype=float)
    diff = (ea.sum() - eb.sum()) / n.sum()
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(ids), size=(samples, len(ids)))
    boot = (ea[idx].sum(axis=1) - eb[idx].sum(axis=1)) / n[idx].sum(axis=1)
    lo, hi = np.percentile(boot, [2.5, 97.5])
    p_boot = min(1.0, 2 * min(np.mean(boot <= 0), np.mean(boot >= 0)))

    wa, wb = ea / n, eb / n
    p_wilcoxon = None
    if np.any(wa != wb):
        try:
            from scipy.stats import wilcoxon

            p_wilcoxon = float(wilcoxon(wa, wb).pvalue)
        except ImportError:
            pass
    return {
        "utterances": len(ids), "delta_wer": float(diff), "ci95": (float(lo), float(hi)),
        "p_bootstrap": float(p_boot), "p_wilcoxon": p_wilcoxon,
        "a_better": int(np.sum(wa < wb)), "b_better": int(np.sum(wa > wb)),
        "ties": int(np.sum(wa == wb)),
    }


def evaluate_all(cfg: Config) -> dict:
    normalizer = Normalizer.from_config(cfg.section("normalization"))
    ds = load_dataset(cfg, normalizer)
    if ds.errors:
        raise SystemExit("Zbiór testowy zawiera błędy — uruchom `validate`:\n  " + "\n  ".join(ds.errors))
    ev = cfg.section("evaluation")
    seed = ev.get("seed", 2026)
    speed_ids = speed_subset(ds, ev.get("speed_subset_per_category", 8), seed)

    systems = [e for name in cfg.systems
               if (e := evaluate_system(name, ds, cfg, normalizer, speed_ids)) is not None]
    if not systems:
        raise SystemExit(f"Brak wyników w {cfg.results_dir} — najpierw uruchom `transcribe`")

    pairs = []
    all_ids = [u.id for u in ds.utterances]
    domain = set(cfg.section("domain").get("speakers", []))
    for a, b in itertools.combinations(systems, 2):
        groups = {"wszystkie": all_ids}
        groups.update({c: [u.id for u in ds.utterances if u.category == c] for c in CATEGORIES})
        if domain:
            groups["domena"] = [u.id for u in ds.utterances if u.speaker in domain]
        res = {g: paired_comparison(a, b, ids, ev.get("bootstrap_samples", 10000), seed)
               for g, ids in groups.items()}
        pairs.append({"a": a.name, "b": b.name, "groups": res})

    # scenariusz GPU: te same kryteria i próbka czasu, wyniki z results/<system>/gpu.jsonl
    gpu_variant = ev.get("gpu_variant", "gpu")
    gpu = [e for s in systems
           if (e := evaluate_system(s.name, ds, cfg, normalizer, speed_ids, gpu_variant)) is not None]
    for g in gpu:
        g.metrics["complete"] = all(u.id in g.records for u in ds.utterances)

    return {"gpu": gpu, "gpu_variant": gpu_variant,"dataset": ds, "stats": dataset_stats(ds), "systems": systems, "pairs": pairs,
            "speed_ids": sorted(speed_ids), "weights": cfg.section("weights"),
            "scoring": cfg.section("scoring"),
            "normalizer": normalizer, "domain": cfg.section("domain"),
            "exclude_reason": cfg.section("dataset").get("exclude_reason"),
            "suspect_refs": suspect_references(systems, ds, ev)}


def compute_label(speed: dict) -> str:
    """Urządzenie i typ obliczeń przebiegu: z metadanych (faktycznie użyte), inaczej z konfiguracji."""
    rt, cfg = speed.get("runtime") or {}, speed.get("config") or {}
    providers = sorted({p[0] for p in rt["providers"].values() if p}) if "providers" in rt \
        else cfg.get("providers", [])[:1]
    if providers:
        return ", ".join(providers).replace("ExecutionProvider", "")
    if rt.get("device") or cfg.get("device"):
        return f"{rt.get('device') or cfg['device']} {rt.get('compute_type') or cfg.get('compute_type', '')}".strip()
    return "CPU" if cfg.get("backend") == "onnx" else "—"


def hardware_scenarios(result: dict) -> list[dict]:
    """Pary (przebieg CPU, przebieg GPU) tego samego systemu do zestawienia w raporcie."""
    cpu = {s.name: s for s in result["systems"]}
    out = []
    for g in result.get("gpu", []):
        c = cpu[g.name]
        same = sum(c.scores[i].hyp == g.scores[i].hyp for i in g.scores)
        out.append({"system": g.name, "cpu": c, "gpu": g, "same_text": same, "n": len(g.scores),
                    "complete": g.metrics.get("complete", False)})
    return out


def suspect_references(systems: list[SystemEval], ds: Dataset, ev: dict) -> list[dict]:
    """Wypowiedzi, w których oba systemy zgadzają się ze sobą, a oba odbiegają od referencji.

    Taki układ wskazuje raczej na niezgodność transkrypcji referencyjnej z nagraniem niż na
    błąd rozpoznawania. Reguła (progi w config.toml) jest stała i ustalona przed analizą wyników;
    wypowiedzi nie są wykluczane automatycznie, tylko raportowane.
    """
    if len(systems) < 2:
        return []
    min_wer = ev.get("suspect_min_wer", 0.5)
    max_agree = ev.get("suspect_max_disagreement", 0.25)
    a, b = systems[:2]
    out = []
    for u in ds.utterances:
        sa, sb = a.scores[u.id], b.scores[u.id]
        if not sa.n or not sa.hyp or not sb.hyp:
            continue
        between = jiwer.wer(" ".join(sa.hyp), " ".join(sb.hyp))
        if min(sa.wer, sb.wer) > min_wer and between < max_agree:
            out.append({"id": u.id, "wer_a": sa.wer, "wer_b": sb.wer, "between": between,
                        "ref": u.ref.plain, "hyp_a": a.records[u.id]["text"]})
    return out


def write_outputs(result: dict, out_dir: Path) -> dict[str, Path]:
    from .latex import write_latex
    from .report import render_report

    out_dir.mkdir(parents=True, exist_ok=True)
    ds: Dataset = result["dataset"]
    paths = {"report": out_dir / "raport.md", "summary": out_dir / "podsumowanie.json",
             "utterances": out_dir / "wyniki_wypowiedzi.csv", "latex": out_dir / "latex"}
    paths["report"].write_text(render_report(result), encoding="utf-8")
    write_latex(result, paths["latex"])  # tabele i makra wczytywane przez sprawozdanie.tex

    summary = {
        "dataset": result["stats"],
        "weights": result["weights"],
        "systems": {s.name: {"criteria": s.criteria, "total": s.total, "metrics": s.metrics}
                    for s in result["systems"]},
        "pairs": result["pairs"],
        "gpu": {s.name: {"criteria": s.criteria, "total": s.total, "metrics": s.metrics}
                for s in result.get("gpu", [])},
    }
    paths["summary"].write_text(json.dumps(summary, ensure_ascii=False, indent=2, default=list),
                                encoding="utf-8")

    import csv

    with open(paths["utterances"], "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["id", "mowca", "kategoria", "akustyka", "system", "status", "N", "S", "D", "I",
                    "WER", "czas_s", "referencja", "hipoteza", "referencja_norm", "hipoteza_norm"])
        utt: dict[str, Utterance] = ds.by_id()
        for s in result["systems"]:
            for uid, sc in s.scores.items():
                u, rec = utt[uid], s.records.get(uid, {})
                w.writerow([uid, u.speaker, u.category, u.acoustic, s.name, rec.get("status", "missing"),
                            sc.n, sc.sub, sc.dele, sc.ins, f"{sc.wer:.4f}",
                            f"{rec['processing_time']:.3f}" if "processing_time" in rec else "",
                            u.ref.plain, rec.get("text", ""), " ".join(sc.ref), " ".join(sc.hyp)])
    return paths
