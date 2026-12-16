// Makieta aplikacji asystenta (prototyp „Czarnoksiężnik z Oz”): odtwarza scenariusze rozmów
// z scenariusze.js krok po kroku i pokazuje, co dzieje się w systemie.
// Parametry adresu: ?s=R1&k=4 (rozmowa i krok), &ekran=koszyk|zamowienia|konto, &tylko=telefon (zrzuty).
"use strict";

const IKONY = {
  mic: "M12 14a3 3 0 0 0 3-3V5a3 3 0 0 0-6 0v6a3 3 0 0 0 3 3zm5-3a5 5 0 0 1-10 0H5a7 7 0 0 0 6 6.92V21h2v-3.08A7 7 0 0 0 19 11h-2z",
  wyslij: "M3 20.5 21 12 3 3.5v6.6l12 1.9-12 1.9z",
  koszyk: "M7 18a2 2 0 1 0 0 4 2 2 0 0 0 0-4zm10 0a2 2 0 1 0 0 4 2 2 0 0 0 0-4zM5.2 4l-.9-2H1v2h2l3.6 7.6-1.4 2.5A2 2 0 0 0 7 17h12v-2H7.4l1.1-2h7.5a2 2 0 0 0 1.7-1l3.6-6.5A1 1 0 0 0 20.4 4H5.2z",
  lista: "M4 6h2v2H4zm4 0h12v2H8zM4 11h2v2H4zm4 0h12v2H8zm-4 5h2v2H4zm4 0h12v2H8z",
  osoba: "M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8zm0 2c-3.3 0-8 1.7-8 5v1h16v-1c0-3.3-4.7-5-8-5z",
  czat: "M6 4h12a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H9l-5 4V6a2 2 0 0 1 2-2z",
  auto: "M5 11l1.6-4.6A2 2 0 0 1 8.5 5h7a2 2 0 0 1 1.9 1.4L19 11v6a1 1 0 0 1-1 1h-1a1 1 0 0 1-1-1v-1H8v1a1 1 0 0 1-1 1H6a1 1 0 0 1-1-1zm2.3 0h9.4l-1-3.1a1 1 0 0 0-1-.7H9.3a1 1 0 0 0-1 .7zM7.5 14.2a1.2 1.2 0 1 0 0-2.4 1.2 1.2 0 0 0 0 2.4zm9 0a1.2 1.2 0 1 0 0-2.4 1.2 1.2 0 0 0 0 2.4z",
  glosnik: "M3 9v6h4l5 5V4L7 9H3zm13.5 3A4.5 4.5 0 0 0 14 8v8a4.5 4.5 0 0 0 2.5-4zM14 3.2v2.1a7 7 0 0 1 0 13.4v2.1a9 9 0 0 0 0-17.6z",
  zegar: "M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20zm0 18a8 8 0 1 1 0-16 8 8 0 0 1 0 16zm.5-13H11v6l5.2 3.2.8-1.3-4.5-2.7z",
  brakSieci: "M22.6 9.2A15.9 15.9 0 0 0 7.6 5.1l1.9 1.9a13.9 13.9 0 0 1 11.7 3.6zM18.8 13a10.6 10.6 0 0 0-4.5-2.6l2.6 2.6zM3.3 2 2 3.3l2.8 2.8A16 16 0 0 0 1.4 9.2l1.4 1.4a14 14 0 0 1 3.5-2.9l2 2a10.5 10.5 0 0 0-3.5 2.4l1.4 1.4a8.5 8.5 0 0 1 3.8-2.2l2.3 2.3a5.6 5.6 0 0 0-4 1.7l3.7 3.7 3.7-3.7-.1-.1 5.5 5.5 1.3-1.3z",
  ok: "M9 16.2 4.8 12l-1.4 1.4L9 19 21 7l-1.4-1.4z",
  sluchawki: "M12 2a9 9 0 0 0-9 9v6a3 3 0 0 0 3 3h2v-8H5v-1a7 7 0 0 1 14 0v1h-3v8h3v1h-6v2h6a2 2 0 0 0 2-2V11a9 9 0 0 0-9-9z",
  klawiatura: "M20 5H4a2 2 0 0 0-2 2v10a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2V7a2 2 0 0 0-2-2zm-9 3h2v2h-2zm0 3h2v2h-2zM8 8h2v2H8zm0 3h2v2H8zm-3 0h2v2H5zm0-3h2v2H5zm3 6h8v2H8zm6-3h2v2h-2zm0-3h2v2h-2zm3 3h2v2h-2zm0-3h2v2h-2z",
  olowek: "M3 17.2V21h3.8l11-11-3.8-3.8zM20.7 7a1 1 0 0 0 0-1.4l-2.3-2.3a1 1 0 0 0-1.4 0l-1.8 1.8 3.8 3.8z",
  stop: "M7 7h10v10H7z",
  halas: "M7 18h2V6H7zm4 4h2V2h-2zm-8-8h2v-4H3zm12 4h2V6h-2zm4-8v4h2v-4z",
  skan: "M3 5v4h2V5h4V3H5a2 2 0 0 0-2 2zm2 10H3v4a2 2 0 0 0 2 2h4v-2H5zm14 4h-4v2h4a2 2 0 0 0 2-2v-4h-2zm0-16h-4v2h4v4h2V5a2 2 0 0 0-2-2zM7 11h10v2H7z",
  wiecej: "M12 8a2 2 0 1 0 0-4 2 2 0 0 0 0 4zm0 2a2 2 0 1 0 0 4 2 2 0 0 0 0-4zm0 6a2 2 0 1 0 0 4 2 2 0 0 0 0-4z",
  magazyn: "M12 3 2 8v13h6v-7h8v7h6V8zm-2 13h4v5h-4z",
  zasieg: "M2 22h3v-4H2zm5 0h3v-8H7zm5 0h3V10h-3zm5 0h3V6h-3z",
  bateria: "M16 4h-2V2h-4v2H8a1 1 0 0 0-1 1v16a1 1 0 0 0 1 1h8a1 1 0 0 0 1-1V5a1 1 0 0 0-1-1z",
};
const ik = (nazwa, klasa = "") => `<svg viewBox="0 0 24 24" class="${klasa}"><path d="${IKONY[nazwa]}"/></svg>`;

const zl = (x) => x.toLocaleString("pl-PL", {minimumFractionDigits: 2, maximumFractionDigits: 2}) + " zł";
const esc = (t) => String(t).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");

// Dane ekranów pomocniczych (spójne ze scenariuszami R1, R2 i R4)
const DANE = {
  koszyk: [{nazwa: "Filtr kabinowy (oryginał Toyota)", numer: "87139-50100", ilosc: 2, jedn: "szt.", netto: 89.90}],
  zamowienia: [
    {numer: "51302", opis: "TRW GDB4176 — klocki hamulcowe przód, 1 kpl.", status: "przyjęte", klasa: "przyjete", kiedy: "odbiór dziś po 15:00 · Wrocław", netto: 121.87},
    {numer: "48216", opis: "KYB Excel-G — amortyzator przód, 2 szt.", status: "w drodze", klasa: "droga", kiedy: "gotowe jutro do 12:00", netto: 512.20},
    {numer: "47950", opis: "Denso DCF105P — filtr kabinowy, 2 szt.", status: "odebrane", klasa: "odebrane", kiedy: "odebrano 2 grudnia", netto: 81.14},
  ],
};

const P = new URLSearchParams(location.search);
const stan = {
  s: Math.max(0, SCENARIUSZE.findIndex((x) => x.id === (P.get("s") || "R1"))),
  k: parseInt(P.get("k") || "0", 10),
  ekran: P.get("ekran") || "rozmowa",
};
if (P.get("tylko") === "telefon") document.body.classList.add("tylko-telefon");

function scen() { return SCENARIUSZE[stan.s]; }
function krokiDo(k) { return scen().kroki.slice(0, k); }
if (!stan.k) stan.k = scen().kroki.length;

// ------------------------------------------------------------------ telefon
function ostatnie(pole, k) {
  let w = null;
  for (const krok of krokiDo(k)) if (krok[pole] !== undefined) w = krok[pole];
  return w;
}
function ostatnieUi(pole, k) {
  let w = 0;
  for (const krok of krokiDo(k)) if (krok.ui && krok.ui[pole] !== undefined) w = krok.ui[pole];
  return w;
}

function kartaHtml(c) {
  const znaczki = [];
  if (c.oryginal) znaczki.push(`<span class="znaczek niebieski">oryginał</span>`);
  if (c.znacznik) znaczki.push(`<span class="znaczek zielony">${esc(c.znacznik)}</span>`);
  const odReki = c.dostepnosc.startsWith("od ręki");
  return `<div class="karta">
    <div class="gora"><span class="producent">${esc(c.producent)}</span>${znaczki.join("")}</div>
    <div class="nazwa">${esc(c.nazwa)} · ${esc(c.numer)}</div>
    <div class="cena"><b>${zl(c.netto)}</b> netto · ${zl(c.brutto)} brutto</div>
    <div class="dost"><span class="kropka ${odReki ? "zielona" : "bursztyn"}"></span><span class="dost-tekst">${esc(c.dostepnosc)} · ${esc(c.termin)}</span><span class="przycisk-tekst">+ Koszyk</span></div>
  </div>`;
}

function wypowiedzA(a, mowi) {
  let h = `<div class="wypowiedz-a"><div class="dymek dymek-a">${esc(a.tekst)}</div>`;
  h += `<div class="meta meta-a ${mowi ? "mowi" : ""}">${ik("glosnik")}${mowi ? "mówię…" : "odpowiedź głosowa"}</div>`;
  for (const c of a.karty || []) h += kartaHtml(c);
  if (a.wiecej) h += `<div class="wiecej">Pokaż jeszcze ${a.wiecej}</div>`;
  if (a.porownanie) {
    const p = a.porownanie;
    h += `<div class="porownanie"><table><tr><th></th>${p.kolumny.map((x) => `<th>${esc(x)}</th>`).join("")}</tr>`;
    for (const w of p.wiersze) h += `<tr>${w.map((x) => `<td>${esc(x)}</td>`).join("")}</tr>`;
    h += `</table></div>`;
  }
  if (a.zgloszenie) {
    const z = a.zgloszenie;
    h += `<div class="zgloszenie"><div class="naglowek">${ik("sluchawki")}Zgłoszenie ${esc(z.numer)} — u konsultanta</div><dl>`;
    for (const [k, v] of z.pola) h += `<dt>${esc(k)}</dt><dd>${esc(v)}</dd>`;
    h += `</dl></div>`;
  }
  return h + `</div>`;
}

function wypowiedzU(u, czekaUi, przerwanie) {
  const kanal = {glos: ik("mic") + "głos", tekst: ik("klawiatura") + "tekst", skan: ik("skan") + "skan VIN"}[u.kanal] || "";
  let meta = kanal;
  if (u.halas) meta += ` · ${ik("halas")}hałas`;
  if (przerwanie) meta += " · przerwanie odpowiedzi";
  if (czekaUi) meta = ik("zegar") + "czeka na połączenie";
  return `<div class="dymek dymek-u">${esc(u.tekst)}</div><div class="meta meta-u">${meta}</div>`;
}

function ekranRozmowy() {
  const k = stan.k;
  const kroki = krokiDo(k);
  const biezacy = kroki[kroki.length - 1] || {};
  const ui = biezacy.ui || {};
  const tryb = ui.stan || (biezacy.a ? "mowi" : "bezczynny");

  let wiad = "";
  kroki.forEach((krok, i) => {
    const ostatni = i === kroki.length - 1;
    if (krok.u) wiad += wypowiedzU(krok.u, ostatni && krok.u.oczekuje, krok.ui && krok.ui.przerwanie);
    if (krok.a) wiad += wypowiedzA(krok.a, ostatni && tryb === "mowi");
  });

  const kontekst = ostatnie("kontekst", k);
  let gora = "";
  if (kontekst) gora += `<div class="kontekst">${ik("auto")}<span>${esc(kontekst)}</span>${ik("olowek", "edytuj")}</div>`;
  if (ui.baner) gora += `<div class="baner blad">${ik("brakSieci")}<span>${esc(ui.baner)}</span></div>`;
  if (ui.baner_ok) gora += `<div class="baner ok">${ik("ok")}<span>${esc(ui.baner_ok)}</span></div>`;

  // podpowiedzi z ostatniej odpowiedzi asystenta (tylko gdy to bieżący krok)
  let chipy = "";
  if (biezacy.a && biezacy.a.chipy && tryb !== "slucha") {
    chipy = `<div class="chipy">${biezacy.a.chipy.map((c, i) => `<span class="chip ${i === 0 ? "wazny" : ""}">${esc(c)}</span>`).join("")}</div>`;
  }

  let dol = "";
  if (tryb === "slucha") {
    const fala = [10, 18, 26, 14, 22, 8, 20, 12].map((h) => `<span style="height:${h}px"></span>`).join("");
    dol = `<div class="nasluch"><div class="naglowek">Słucham</div><div class="fala">${fala}</div>
      <div class="czesciowy">${esc(ui.czesciowy)}</div>
      <div class="mikrofon">${ik("stop")}</div><div class="podpis">Dotknij, aby zakończyć · koniec mowy wykrywany automatycznie</div></div>`;
  } else if (tryb === "tekst") {
    dol = `<div class="wejscie"><div class="pole aktywne">${esc(ui.pole || "")}<span class="kursor"></span></div>
      <div class="mikrofon wyslij">${ik("wyslij")}</div></div>${klawiatura()}`;
  } else if (tryb === "offline") {
    dol = `<div class="wejscie"><div class="pole">${ik("klawiatura")}Napisz wiadomość</div>
      <div class="mikrofon wylaczony">${ik("brakSieci")}</div></div>`;
  } else {
    const mowi = tryb === "mowi";
    dol = `<div class="wejscie"><div class="pole">${ik("klawiatura")}Napisz lub dotknij mikrofonu</div>
      <div class="mikrofon ${mowi ? "przerwij" : ""}">${ik("mic")}</div></div>`;
  }

  let arkusz = "";
  if (biezacy.a && biezacy.a.arkusz) arkusz = arkuszHtml(biezacy.a.arkusz);

  const nawigacja = tryb === "tekst" ? "" : nawigacjaDolna("rozmowa", k);
  return `${gora}<div class="wiadomosci${arkusz ? " z-arkuszem" : ""}" id="wiadomosci">${wiad}</div>${chipy}${dol}${nawigacja}${arkusz}`;
}

function klawiatura() {
  const rzedy = ["1234567890", "qwertyuiop", "asdfghjkl", "zxcvbnm"];
  let h = `<div class="klawiatura">`;
  for (const r of rzedy) h += `<div class="rzad">${[...r].map((z) => `<div class="k">${z}</div>`).join("")}</div>`;
  h += `<div class="rzad"><div class="k sredni">?123</div><div class="k">-</div><div class="k szeroki">polski</div><div class="k">.</div><div class="k sredni">OK</div></div>`;
  return h + `</div>`;
}

function arkuszHtml(a) {
  const poz = a.pozycje.map((p) => `<div class="pozycja"><span>${esc(p.nazwa)}<br><span class="maly">${esc(p.ilosc)}</span></span><span>${zl(p.netto)}</span></div>`).join("");
  return `<div class="zaslona"><div class="arkusz"><div class="uchwyt"></div>
    <h3>${esc(a.tytul)}</h3><div class="opis">Sprawdź pozycje — zamówienie zostanie złożone dopiero po potwierdzeniu.</div>
    ${poz}
    <div class="suma"><span>Razem</span><span><b>${zl(a.suma_netto)}</b> netto<br><span class="maly">${zl(a.suma_brutto)} brutto</span></span></div>
    <div class="odbior">${ik("magazyn")}<span>${esc(a.odbior)}</span></div>
    <div class="przyciski"><div class="drugi">Zmień</div><div class="glowny">Zamawiam</div></div>
    <div class="glosem">${ik("mic")}albo powiedz „tak, zamawiam”</div>
  </div></div>`;
}

function nawigacjaDolna(aktywny, k) {
  const koszyk = ostatnieUi("koszyk", k);
  const zam = ostatnieUi("zamowienia", k);
  const poz = [
    ["rozmowa", "czat", "Rozmowa", 0],
    ["koszyk", "koszyk", "Koszyk", koszyk],
    ["zamowienia", "lista", "Zamówienia", zam],
    ["konto", "osoba", "Konto", 0],
  ];
  return `<div class="nawigacja-dolna">${poz.map(([id, ikona, nazwa, n]) =>
    `<div class="${id === aktywny ? "aktywny" : ""}"><span class="ik">${ik(ikona)}${n ? `<span class="odznaka">${n}</span>` : ""}</span>${nazwa}</div>`).join("")}</div>`;
}

function ekranKoszyka() {
  const pozycje = DANE.koszyk.map((p) => `<div class="element"><div class="wiersz"><b>${esc(p.nazwa)}</b><span>${p.ilosc} ${p.jedn}</span></div>
    <div class="pod">${esc(p.numer)} · ${zl(p.netto)} netto / szt.</div></div>`).join("");
  const suma = DANE.koszyk.reduce((s, p) => s + p.netto * p.ilosc, 0);
  const brutto = Math.round(suma * 123) / 100;
  return `<div class="zawartosc"><h2>Koszyk</h2>${pozycje}
    <div class="element"><div class="wiersz"><span>Razem</span><b>${zl(suma)} netto</b></div><div class="pod" style="text-align:right">${zl(brutto)} brutto</div></div>
    <div class="duzy-przycisk">Przejdź do zamówienia</div>
    <p class="maly" style="text-align:center">albo powiedz w rozmowie: „zamawiam koszyk”</p></div>${nawigacjaDolna("koszyk", 99)}`;
}

function ekranZamowien() {
  const el = DANE.zamowienia.map((z) => `<div class="element"><div class="wiersz"><b>Nr ${z.numer}</b><span class="status ${z.klasa}">${z.status}</span></div>
    <div class="pod">${esc(z.opis)}</div><div class="pod">${esc(z.kiedy)} · ${zl(z.netto)} netto</div></div>`).join("");
  return `<div class="zawartosc"><h2>Zamówienia</h2>${el}
    <p class="maly" style="text-align:center">O status można też zapytać: „co z zamówieniem na amortyzatory?”</p></div>${nawigacjaDolna("zamowienia", 99)}`;
}

function ekranKonta() {
  const u = [
    ["Ceny w odpowiedziach głosowych", "Konto warsztatu: netto (na ekranie zawsze netto i brutto)", `<span class="wartosc">netto</span>`],
    ["Mikrofon", "Dotknij i mów; koniec mowy wykrywany automatycznie", `<span class="wartosc">dotknij</span>`],
    ["Przycisk słuchawki Bluetooth", "Uruchamia i kończy nasłuch", `<span class="przelacznik"></span>`],
    ["Odpowiedzi głosowe", "Asystent czyta odpowiedzi; po wyłączeniu tylko tekst i karty", `<span class="przelacznik"></span>`],
    ["Głos asystenta", "Chirp 3 HD · tempo 1,0", `<span class="wartosc">Kore</span>`],
    ["Historia rozmów", "Transkrypcje bez nagrań audio", `<span class="wartosc">30 dni</span>`],
  ];
  return `<div class="zawartosc"><h2>Konto</h2>
    <div class="element"><div class="wiersz"><b>Warsztat — konto demonstracyjne</b></div><div class="pod">Odbiór: magazyn Wrocław · zalogowano przez Firebase</div></div>
    ${u.map(([t, o, w]) => `<div class="ustawienie"><div>${t}<div class="opis">${o}</div></div>${w}</div>`).join("")}
  </div>${nawigacjaDolna("konto", 99)}`;
}

function telefonHtml() {
  const konto = scen().konto === "klient" ? "Klient indywidualny" : "Warsztat · konto demonstracyjne";
  const tresc = {rozmowa: ekranRozmowy, koszyk: ekranKoszyka, zamowienia: ekranZamowien, konto: ekranKonta}[stan.ekran]();
  const pasekApl = stan.ekran === "rozmowa"
    ? `<div class="pasek-aplikacji"><div class="logo">${ik("czat")}</div><div class="tytul"><b>Asystent części</b><span>${konto}</span></div>
       <div class="przycisk-ikona">${ik("koszyk")}${ostatnieUi("koszyk", stan.k) ? `<span class="odznaka">${ostatnieUi("koszyk", stan.k)}</span>` : ""}</div>
       <div class="przycisk-ikona">${ik("wiecej")}</div></div>`
    : "";
  return `<div class="telefon"><div class="ekran">
    <div class="pasek-stanu"><span>14:32</span><span class="ikony">${ik("zasieg")}${ik("bateria")}</span></div>
    ${pasekApl}${tresc}</div></div>`;
}

// ------------------------------------------------------------------ panele
function emocjaHtml(e) {
  if (!e) return "";
  const kl = e.sentyment === "negatywny" ? "neg" : e.sentyment === "pozytywny" ? "poz" : "neu";
  return `<span class="emocja ${kl}">${esc(e.sentyment)} · ${esc(e.emocja)} · ${e.pewnosc}</span>`;
}

function panelSzczegolow() {
  const s = scen();
  const krok = s.kroki[stan.k - 1];
  let h = `<h1>${s.id}. ${esc(s.tytul)}</h1><div>${s.su.map((x) => `<span class="znacznik-su">${x}</span>`).join("")}
    <span class="znacznik-su">${s.konto === "klient" ? "klient indywidualny · ceny brutto" : "warsztat · ceny netto"}</span></div>
    <p class="maly">${esc(s.opis)}</p>`;
  if (stan.ekran !== "rozmowa") {
    return h + `<div class="sekcja"><div class="etykieta">Ekran</div><p>Ekran pomocniczy „${stan.ekran}” — dostępny także poza rozmową (WF-20). Dane spójne ze scenariuszami R1, R2 i R4.</p></div>`;
  }
  h += `<div class="sekcja"><div class="etykieta">Krok ${stan.k} z ${s.kroki.length}</div></div>`;
  if (krok.u) {
    const info = [krok.u.kanal === "glos" ? "głos" : krok.u.kanal === "skan" ? "skan VIN (aparat)" : "tekst"];
    if (krok.u.asr_pewnosc !== undefined) info.push(`pewność rozpoznania ${String(krok.u.asr_pewnosc).replace(".", ",")}`);
    if (krok.u.halas) info.push("hałas w tle");
    h += `<div class="sekcja"><div class="etykieta">Użytkownik · ${info.join(" · ")}</div><p>„${esc(krok.u.tekst)}”</p></div>`;
  }
  if (krok.nlu) {
    const wyw = krok.nlu.map((w) => {
      const arg = Object.assign({}, w.argumenty); delete arg.emocja;
      return `${w.funkcja}(${JSON.stringify(arg, null, 1).replace(/\n\s*/g, " ")})${w.zrodlo ? `   // bez Gemini: ${w.zrodlo === "regula" ? "reguła" : "aplikacja"}` : ""}`;
    }).join("\n");
    const emo = krok.nlu.map((w) => w.argumenty.emocja).filter(Boolean)[0];
    h += `<div class="sekcja"><div class="etykieta">Rozumienie — Gemini (function calling)</div><pre>${esc(wyw)}</pre>
      ${emo ? `<p>Emocja: ${emocjaHtml(emo)} <span class="maly">— nie jest pokazywana użytkownikowi</span></p>` : ""}</div>`;
  }
  if (krok.baza && krok.baza !== "—") h += `<div class="sekcja"><div class="etykieta">Baza części</div><p>${esc(krok.baza)}</p></div>`;
  if (krok.dm) h += `<div class="sekcja"><div class="etykieta">Menedżer dialogu</div><p>${esc(krok.dm)}</p></div>`;
  if (krok.a) h += `<div class="sekcja"><div class="etykieta">Tekst dla syntezy mowy (Chirp 3 HD)</div><div class="mowa">„${esc(krok.a.mowa)}”</div></div>`;
  return h;
}

function panelLewy() {
  const lista = SCENARIUSZE.map((x, i) => `<button class="${i === stan.s && stan.ekran === "rozmowa" ? "aktywny" : ""}" data-s="${i}">
    <span class="id">${x.id}</span>${esc(x.tytul)}<span class="su">${x.su.join(", ")} · ${x.kroki.length} kroków</span></button>`).join("");
  const ekrany = [["koszyk", "Koszyk"], ["zamowienia", "Zamówienia"], ["konto", "Konto i ustawienia"]]
    .map(([id, n]) => `<button class="${stan.ekran === id ? "aktywny" : ""}" data-ekran="${id}">${n}</button>`).join("");
  return `<h1>Makieta aplikacji</h1><p class="maly">Asystent hurtowni części Toyota/Lexus · etap 2 projektu. Rozmowy są odtwarzane ze scenariuszy (prototyp „Czarnoksiężnik z Oz”) — bez połączenia z modelami.</p>
    <h2>Rozmowy</h2><div class="lista-scen">${lista}</div>
    <h2>Ekrany</h2><div class="ekrany">${ekrany}</div>
    <h2>Sterowanie</h2><p class="maly">← → kolejne kroki · ↑ ↓ rozmowy.<br>Dane (ceny, stany, numery) są ilustracyjne.</p>`;
}

function nawigacjaKrokow() {
  if (stan.ekran !== "rozmowa") return "";
  const n = scen().kroki.length;
  const kropki = Array.from({length: n}, (_, i) => `<span class="${i + 1 === stan.k ? "aktywny" : ""}" data-k="${i + 1}"></span>`).join("");
  return `<div class="nawigacja"><button id="wstecz" ${stan.k <= 1 ? "disabled" : ""}>← Wstecz</button>
    <span class="maly">krok ${stan.k} / ${n}</span><button id="dalej" ${stan.k >= n ? "disabled" : ""}>Dalej →</button></div>
    <div class="kropki">${kropki}</div>`;
}

function render() {
  document.getElementById("lewy").innerHTML = panelLewy();
  document.getElementById("kolumna-telefonu").innerHTML = telefonHtml() + nawigacjaKrokow();
  document.getElementById("prawy").innerHTML = panelSzczegolow();
  const w = document.getElementById("wiadomosci");
  if (w) w.scrollTop = w.scrollHeight;
  const q = new URLSearchParams({s: scen().id, k: stan.k});
  if (stan.ekran !== "rozmowa") q.set("ekran", stan.ekran);
  if (P.get("tylko")) q.set("tylko", P.get("tylko"));
  history.replaceState(null, "", "?" + q.toString());
}

document.addEventListener("click", (e) => {
  const t = e.target.closest("[data-s],[data-ekran],[data-k],#wstecz,#dalej");
  if (!t) return;
  if (t.dataset.s !== undefined) { stan.s = +t.dataset.s; stan.k = 1; stan.ekran = "rozmowa"; }
  else if (t.dataset.ekran) stan.ekran = t.dataset.ekran;
  else if (t.dataset.k) stan.k = +t.dataset.k;
  else if (t.id === "wstecz") stan.k = Math.max(1, stan.k - 1);
  else if (t.id === "dalej") stan.k = Math.min(scen().kroki.length, stan.k + 1);
  render();
});
document.addEventListener("keydown", (e) => {
  const n = scen().kroki.length;
  if (e.key === "ArrowRight") stan.k = Math.min(n, stan.k + 1);
  else if (e.key === "ArrowLeft") stan.k = Math.max(1, stan.k - 1);
  else if (e.key === "ArrowDown") { stan.s = (stan.s + 1) % SCENARIUSZE.length; stan.k = 1; stan.ekran = "rozmowa"; }
  else if (e.key === "ArrowUp") { stan.s = (stan.s - 1 + SCENARIUSZE.length) % SCENARIUSZE.length; stan.k = 1; stan.ekran = "rozmowa"; }
  else return;
  render();
});
render();
