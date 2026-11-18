"""Zanonimizowany zestaw odsłuchowy i formularz ocen (kryteria 1–6 i 8).

Zestaw: teksty grupy (10) + 20 tekstów wspólnej bazy, każdy w wersji każdego systemu.
Nagrania mają losowe kody, wyrównaną głośność i ten sam format; klucz (kod → system)
leży osobno w wyniki/odsluch/klucz/ i nie trafia do formularza.

Formularz (wyniki/odsluch/formularz.html) działa lokalnie w przeglądarce:
  część 1 — każde nagranie osobno, w losowej kolejności, bez informacji o systemie:
            kryteria 2–5 i 8 (skala 1–5) oraz liczba błędów wymowy w kategoriach (kryterium 1);
  część 2 — stabilność (kryterium 6): po zakończeniu części 1 oceniający słucha po jednym
            nagraniu z każdej kategorii dla „Syntezatora A” i „Syntezatora B” (pseudonimy).
Wynik eksportowany jest do CSV i kopiowany do wyniki/oceny/.
"""

from __future__ import annotations

import csv
import json
import random
import shutil
from pathlib import Path

from .audio import normalize_loudness, read_wav, write_wav
from .config import Config
from .dataset import CATEGORIES, Text, evaluation_subset, load_dataset

LIKERT = {
    5: "bardzo dobra — naturalna, płynna i zrozumiała mowa",
    4: "dobra — niewielkie niedoskonałości",
    3: "dostateczna — zauważalne niedoskonałości, ale wypowiedź zrozumiała",
    2: "słaba — liczne niedoskonałości utrudniające odbiór",
    1: "bardzo słaba — wypowiedź trudna do zrozumienia",
}
CRITERIA_CLIP = {
    "k2": ("Zrozumiałość", "Na ile łatwo można rozpoznać treść?"),
    "k3": ("Naturalność brzmienia", "Czy wypowiedź jest podobna do naturalnej mowy ludzkiej?"),
    "k4": ("Intonacja i prozodia", "Akcentowanie, rytm, tempo, intonacja (np. pytań i wykrzyknień)."),
    "k5": ("Płynność", "Brak nienaturalnych przerw, zniekształceń i artefaktów."),
    "k8": ("Przydatność w dialogu", "Czy tak wypowiedziany komunikat nadaje się do rozmowy z użytkownikiem?"),
}
ERROR_TYPES = {
    "e_liczby": "liczby, daty, godziny",
    "e_skroty": "skróty i symbole",
    "e_nazwy": "nazwy własne",
    "e_obce": "wyrazy obce i spolszczone",
    "e_akcent": "akcent i wymowa innych słów",
}
CSV_FIELDS = ["oceniajacy", "nagranie", *CRITERIA_CLIP, *ERROR_TYPES, "k6", "uwagi"]
CODE_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"


def _codes(rng: random.Random, n: int) -> list[str]:
    codes: set[str] = set()
    while len(codes) < n:
        codes.add("".join(rng.choice(CODE_ALPHABET) for _ in range(4)))
    return sorted(codes, key=lambda _: rng.random())


def _order(rng: random.Random, clips: list[dict]) -> list[dict]:
    """Losowa kolejność bez dwóch wersji tego samego tekstu obok siebie."""
    for _ in range(1000):
        order = clips[:]
        rng.shuffle(order)
        if all(a["text_id"] != b["text_id"] for a, b in zip(order, order[1:])):
            return order
    return order


def stability_samples(texts: list[Text], group: set[str]) -> list[Text]:
    """Po jednym tekście grupy z każdej kategorii (te same dla obu syntezatorów)."""
    own = [t for t in texts if t.index in group]
    return [next(t for t in own if t.category == c) for c in CATEGORIES
            if any(t.category == c for t in own)]


def prepare_listening_test(cfg: Config, force: bool = False) -> dict[str, Path]:
    ds = load_dataset(cfg)
    texts = evaluation_subset(cfg, ds)
    systems = cfg.systems
    sec, aud = cfg.section("dataset"), cfg.section("audio")
    rng = random.Random(f"{sec.get('seed', 2026)}-odsluch")
    out = cfg.out_dir / "odsluch"
    if out.exists():
        if not force:
            raise SystemExit(f"{out} już istnieje — zestaw mógł zostać rozesłany oceniającym. "
                             "Użyj --force, aby go nadpisać (zmienią się kody nagrań).")
        shutil.rmtree(out)
    (out / "audio").mkdir(parents=True)
    (out / "klucz").mkdir()

    missing = [(s, t.id) for s in systems for t in texts
               if not (cfg.out_dir / "audio" / s / f"{t.id}.wav").exists()]
    if missing:
        raise SystemExit(f"Brak nagrań (uruchom synthesize): {missing[:5]}")

    pseudonyms = dict(zip(systems, rng.sample(["A", "B", "C", "D"][:len(systems)], len(systems))))
    codes = iter(_codes(rng, len(texts) * len(systems)))
    clips = []
    for t in texts:
        for s in systems:
            x, rate = read_wav(cfg.out_dir / "audio" / s / f"{t.id}.wav")
            y = normalize_loudness(x, rate, aud.get("target_rms_dbfs", -20.0),
                                   aud.get("peak_limit_dbfs", -1.0))
            code = next(codes)
            write_wav(out / "audio" / f"{code}.wav", y, rate)
            clips.append({"code": code, "system": s, "pseudonym": pseudonyms[s],
                          "text_id": t.id, "category": t.category, "text": t.text})
    order = _order(rng, clips)

    group = set(sec.get("group_indices", []))
    stab_ids = [t.id for t in stability_samples(texts, group)]
    stability = {p: [c["code"] for c in clips if c["pseudonym"] == p and c["text_id"] in stab_ids]
                 for p in sorted(pseudonyms.values())}

    key = out / "klucz" / "klucz.csv"
    with open(key, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["code", "system", "pseudonym", "text_id", "category"],
                           delimiter=";", extrasaction="ignore")
        w.writeheader()
        w.writerows(clips)
    (out / "klucz" / "README.txt").write_text(
        "Klucz anonimizacji: kod nagrania -> system TTS. Nie otwierać przed zakończeniem ocen.\n",
        encoding="utf-8")

    form = out / "formularz.html"
    form.write_text(_html([{"code": c["code"], "text": c["text"]} for c in order], stability,
                          {c["code"]: c["text"] for c in clips}), encoding="utf-8")
    (cfg.out_dir / "oceny").mkdir(exist_ok=True)
    return {"formularz": form, "nagrania": out / "audio", "klucz": key}


def load_key(cfg: Config) -> dict[str, dict]:
    path = cfg.out_dir / "odsluch" / "klucz" / "klucz.csv"
    if not path.exists():
        return {}
    with open(path, encoding="utf-8-sig", newline="") as f:
        return {r["code"]: r for r in csv.DictReader(f, delimiter=";")}


def load_ratings(cfg: Config) -> list[dict]:
    """Wszystkie pliki CSV z wyniki/oceny/ (eksport z formularza)."""
    rows = []
    for p in sorted((cfg.out_dir / "oceny").glob("*.csv")):
        with open(p, encoding="utf-8-sig", newline="") as f:
            for r in csv.DictReader(f, delimiter=";"):
                r["_plik"] = p.name
                rows.append(r)
    return rows


def _html(order: list[dict], stability: dict[str, list[str]], texts: dict[str, str]) -> str:
    data = json.dumps({"clips": order, "stability": stability, "texts": texts,
                       "criteria": CRITERIA_CLIP, "errors": ERROR_TYPES, "likert": LIKERT,
                       "fields": CSV_FIELDS}, ensure_ascii=False)
    return HTML_TEMPLATE.replace("/*DATA*/", data)


HTML_TEMPLATE = r"""<!doctype html>
<html lang="pl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Ocena syntezy mowy</title>
<style>
  :root { --fg:#1b1e23; --muted:#6b7280; --line:#d9dce1; --acc:#2b59e0; --soft:#e8eefc; --bg:#ffffff; --surf:#f6f7f9; }
  @media (prefers-color-scheme: dark) { :root { --fg:#e6e8eb; --muted:#9aa3ad; --line:#3a3f47; --acc:#7c9cff; --soft:#232b45; --bg:#16181c; --surf:#1e2126; } }
  * { box-sizing: border-box; }
  body { margin:0; font:15px/1.5 system-ui, -apple-system, "Segoe UI", sans-serif; color:var(--fg); background:var(--bg); }
  main { max-width: 860px; margin: 0 auto; padding: 24px 16px 80px; }
  h1 { font-size: 1.5rem; margin: 0 0 4px; } h2 { font-size: 1.15rem; margin: 28px 0 8px; }
  .muted { color: var(--muted); } .small { font-size: .85rem; }
  header.bar { position: sticky; top: 0; background: var(--bg); border-bottom: 1px solid var(--line); z-index: 2; }
  header.bar div { max-width: 860px; margin: 0 auto; padding: 10px 16px; display:flex; gap:12px; align-items:center; flex-wrap: wrap; }
  .progress { flex:1; min-width: 160px; height: 6px; background: var(--line); border-radius: 3px; overflow: hidden; }
  .progress i { display:block; height:100%; background: var(--acc); width:0; }
  input[type=text] { padding: 6px 8px; border:1px solid var(--line); border-radius:6px; background:var(--bg); color:var(--fg); }
  button { padding: 7px 12px; border:1px solid var(--acc); background: var(--acc); color:#fff; border-radius:6px; cursor:pointer; }
  button.ghost { background: transparent; color: var(--acc); }
  button:disabled { opacity:.4; cursor: default; }
  .card { border:1px solid var(--line); border-radius: 10px; padding: 14px; margin: 14px 0; background: var(--surf); }
  .card.done { border-color: var(--acc); }
  .card h3 { margin: 0 0 6px; font-size: 1rem; display:flex; justify-content: space-between; gap: 8px; }
  .text { margin: 6px 0 10px; padding: 8px 10px; background: var(--bg); border-left: 3px solid var(--acc); border-radius: 4px; }
  audio { width: 100%; margin: 4px 0 8px; }
  table.rate { width:100%; border-collapse: collapse; }
  table.rate td { padding: 4px 4px; border-top: 1px solid var(--line); vertical-align: middle; }
  table.rate td.lbl { width: 48%; }
  .likert { display:flex; gap: 4px; flex-wrap: wrap; }
  .likert label { display:inline-flex; align-items:center; justify-content:center; min-width: 34px; min-height: 30px; border:1px solid var(--line); border-radius: 6px; cursor:pointer; background: var(--bg); }
  .likert input { position:absolute; opacity:0; pointer-events:none; }
  .likert input:checked + span { color:#fff; }
  .likert label:has(input:checked) { background: var(--acc); border-color: var(--acc); color: #fff; }
  .errs { display:grid; grid-template-columns: repeat(auto-fill, minmax(180px, 1fr)); gap: 6px 12px; margin-top: 8px; }
  .errs label { display:flex; justify-content: space-between; align-items:center; gap:8px; }
  .errs input { width: 56px; padding: 4px; border:1px solid var(--line); border-radius: 6px; background: var(--bg); color: var(--fg); }
  textarea { width:100%; min-height: 38px; margin-top: 8px; padding: 6px 8px; border:1px solid var(--line); border-radius:6px; background:var(--bg); color:var(--fg); font: inherit; }
  .legend { columns: 2; font-size: .9rem; } @media (max-width: 600px) { .legend { columns: 1; } }
  .hidden { display:none; }
</style>
</head>
<body>
<header class="bar"><div>
  <label>Oceniający: <input type="text" id="rater" placeholder="np. mateusz" size="14"></label>
  <span class="small muted" id="count"></span>
  <div class="progress"><i id="bar"></i></div>
  <button id="export" class="ghost">Eksportuj CSV</button>
</div></header>
<main>
  <h1>Ocena syntezy mowy polskiej</h1>
  <p class="muted">Ćwiczenie 2 — interfejsy konwersacyjne. Nagrania są zanonimizowane: nie wiadomo, który system je wygenerował.</p>
  <h2>Instrukcja</h2>
  <ol>
    <li>Słuchaj w słuchawkach, w cichym miejscu, z tą samą głośnością przez cały test.</li>
    <li>Każde nagranie oceniaj osobno — nie porównuj z poprzednim. Możesz odsłuchać je kilka razy.</li>
    <li>Pod nagraniem jest tekst, który syntezator miał wypowiedzieć. Policz błędy wymowy w każdej kategorii (0, jeśli brak) i krótko je opisz.</li>
    <li>Postęp zapisuje się w przeglądarce. Na koniec kliknij „Eksportuj CSV” i przekaż plik.</li>
  </ol>
  <div class="legend small" id="legend"></div>
  <h2>Część 1 — ocena nagrań</h2>
  <div id="part1"></div>
  <h2>Część 2 — stabilność syntezatorów</h2>
  <p id="lock2" class="muted">Dostępna po ocenie wszystkich nagrań z części 1.</p>
  <div id="part2" class="hidden"></div>
  <p class="small muted">Po zakończeniu: „Eksportuj CSV” → plik <code>oceny-&lt;oceniający&gt;.csv</code> → do folderu <code>wyniki/oceny/</code>.</p>
</main>
<script>
const D = /*DATA*/;
const store = (() => { try { const k = '__t'; localStorage.setItem(k, k); localStorage.removeItem(k); return localStorage; } catch (e) { return null; } })();
let state = { rater: '', clips: {}, stab: {} };
function key() { return 'tts-ocena'; }
function load() { try { const s = store && store.getItem(key()); if (s) state = JSON.parse(s); } catch (e) {} }
function save() { try { store && store.setItem(key(), JSON.stringify(state)); } catch (e) {} }
function esc(s) { return s.replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c])); }

function likert(name, value, onChange) {
  const box = document.createElement('div'); box.className = 'likert';
  for (let v = 1; v <= 5; v++) {
    const l = document.createElement('label'); l.title = D.likert[v];
    const i = document.createElement('input'); i.type = 'radio'; i.name = name; i.value = v; i.checked = String(value) === String(v);
    i.addEventListener('change', () => onChange(v));
    const s = document.createElement('span'); s.textContent = v;
    l.append(i, s); box.append(l);
  }
  return box;
}

function complete(c) { const r = state.clips[c] || {}; return Object.keys(D.criteria).every(k => r[k]); }

function render1() {
  const root = document.getElementById('part1'); root.innerHTML = '';
  D.clips.forEach((c, n) => {
    const r = state.clips[c.code] = state.clips[c.code] || {};
    const card = document.createElement('section'); card.className = 'card' + (complete(c.code) ? ' done' : '');
    card.innerHTML = `<h3><span>Nagranie ${n + 1} z ${D.clips.length}</span><span class="small muted">kod ${c.code}</span></h3>
      <audio controls preload="none" src="audio/${c.code}.wav"></audio>
      <div class="text">${esc(c.text)}</div>`;
    const t = document.createElement('table'); t.className = 'rate';
    for (const [k, [name, help]] of Object.entries(D.criteria)) {
      const tr = document.createElement('tr');
      const a = document.createElement('td'); a.className = 'lbl'; a.innerHTML = `<b>${name}</b><br><span class="small muted">${help}</span>`;
      const b = document.createElement('td');
      b.append(likert(`${c.code}-${k}`, r[k], v => { r[k] = v; save(); card.classList.toggle('done', complete(c.code)); progress(); }));
      tr.append(a, b); t.append(tr);
    }
    card.append(t);
    const errs = document.createElement('div'); errs.className = 'errs';
    errs.innerHTML = '<div class="small"><b>Błędy wymowy</b> (liczba)</div>';
    for (const [k, name] of Object.entries(D.errors)) {
      const l = document.createElement('label'); l.className = 'small';
      const i = document.createElement('input'); i.type = 'number'; i.min = 0; i.max = 20; i.value = r[k] ?? 0;
      i.addEventListener('input', () => { r[k] = Math.max(0, parseInt(i.value || '0', 10)); save(); });
      l.append(document.createTextNode(name), i); errs.append(l);
    }
    card.append(errs);
    const note = document.createElement('textarea'); note.placeholder = 'Uwagi: które słowa/fragmenty były błędne, artefakty…'; note.value = r.uwagi || '';
    note.addEventListener('input', () => { r.uwagi = note.value; save(); });
    card.append(note);
    root.append(card);
  });
}

function render2() {
  const done = D.clips.every(c => complete(c.code));
  document.getElementById('lock2').classList.toggle('hidden', done);
  const root = document.getElementById('part2'); root.classList.toggle('hidden', !done);
  if (!done) return;
  root.innerHTML = '<p>Każdy syntezator przeczytał te same teksty różnych typów (komunikat, pytanie, liczby, długie zdanie, nazwy obce). Oceń, czy jakość jest podobna dla wszystkich typów wypowiedzi.</p>';
  for (const [p, codes] of Object.entries(D.stability)) {
    const card = document.createElement('section'); card.className = 'card';
    card.innerHTML = `<h3>Syntezator ${p}</h3>` + codes.map(c => `<audio controls preload="none" src="audio/${c}.wav"></audio><div class="text small">${esc(D.texts[c])}</div>`).join('');
    const row = document.createElement('div'); row.innerHTML = '<b>Stabilność syntezy</b> <span class="small muted">— czy jakość jest podobna dla różnych typów wypowiedzi?</span>';
    row.append(likert('stab-' + p, state.stab[p], v => { state.stab[p] = v; save(); }));
    card.append(row); root.append(card);
  }
}

function progress() {
  const n = D.clips.filter(c => complete(c.code)).length;
  document.getElementById('count').textContent = `${n} / ${D.clips.length} nagrań`;
  document.getElementById('bar').style.width = (100 * n / D.clips.length) + '%';
  render2();
}

function csvCell(v) { v = v == null ? '' : String(v); return /[;"\n]/.test(v) ? '"' + v.replace(/"/g, '""') + '"' : v; }
function exportCsv() {
  const rater = (state.rater || '').trim();
  if (!rater) { alert('Wpisz identyfikator oceniającego.'); return; }
  const rows = [D.fields.join(';')];
  for (const c of D.clips) {
    const r = state.clips[c.code] || {};
    rows.push(D.fields.map(f => csvCell(f === 'oceniajacy' ? rater : f === 'nagranie' ? c.code : f === 'k6' ? '' : (r[f] ?? (f.startsWith('e_') ? 0 : '')))).join(';'));
  }
  for (const [p, v] of Object.entries(state.stab)) {
    rows.push(D.fields.map(f => csvCell(f === 'oceniajacy' ? rater : f === 'nagranie' ? 'STABILNOSC-' + p : f === 'k6' ? v : '')).join(';'));
  }
  const blob = new Blob(['﻿' + rows.join('\r\n')], { type: 'text/csv;charset=utf-8' });
  const a = document.createElement('a'); a.href = URL.createObjectURL(blob);
  a.download = `oceny-${rater.replace(/[^\w-]+/g, '_')}.csv`; a.click();
}

load();
document.getElementById('legend').innerHTML = '<b>Skala ocen (Likert)</b><br>' + [5,4,3,2,1].map(v => `${v} — ${D.likert[v]}`).join('<br>');
const rater = document.getElementById('rater'); rater.value = state.rater || '';
rater.addEventListener('input', () => { state.rater = rater.value; save(); });
document.getElementById('export').addEventListener('click', exportCsv);
render1(); progress();
</script>
</body>
</html>
"""
