// Suoni registrati, a strati, con varianti a rotazione (assets/suoni, montati da tools/suoni.py). Ogni suono nasce in un punto della scena:
// lato, distanza e muri si calcolano da chi ascolta; annunci e musichetta escono dagli altoparlanti del soffitto. I temi stanno in assets/musica (tools/musica.py); finche' uno manca o non parte, suona quello sintetizzato.
import { ipo } from './mate.js';
import { VARIANTI, DURATE, MUSICHE } from './suoni.js';
let C, finale, out, mus, sfx, fondo, voce, eco, noiseBuf, cur, timer, dati, scarto = 0, brano;
export const vol = { master: .8, musica: 1 };
export function unlock() {
  if (C) { if (C.state != 'running') C.resume().catch(() => {}); return; }
  const AC = window.AudioContext || window.webkitAudioContext; if (!AC) return;
  try { if (navigator.audioSession) navigator.audioSession.type = 'playback'; } catch {} // iPhone: si sente anche con la levetta su silenzioso
  try { C = new AC({ latencyHint: 'interactive' }); } catch { return; }
  const cp = C.createDynamicsCompressor(); cp.threshold.value = -14; cp.knee.value = 10; cp.ratio.value = 5; cp.attack.value = .004; cp.release.value = .16; finale = cp; out = C.createGain(); out.gain.value = vol.master; out.connect(cp); cp.connect(C.destination);
  const bus = g => { const n = C.createGain(); n.gain.value = g; n.connect(out); return n; }; sfx = bus(1); mus = bus(0); fondo = bus(1); voce = bus(1);
  eco = { in: C.createGain(), ora: null };
  noiseBuf = C.createBuffer(1, C.sampleRate, C.sampleRate); const d = noiseBuf.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
  sblocca(); stanza(sala ?? 'corsie', true); carica(); prepara(); if (cur) { const m = cur; cur = null; music(m); }
}
export function presa() { const d = C.createMediaStreamDestination(); finale.connect(d); return d.stream; } // per la prova: registra quello che esce davvero
export const stato = () => ({ C, dati, scarto, sala, cur, voci, parla, trombe: trombe(O.x, O.z).slice(0, 3) });
export function setVol(v) { vol.master = v; if (out) out.gain.value = v; }
export function setMusica(v) { vol.musica = v; if (mus && cur) mus.gain.setTargetAtTime(livello(), C.currentTime, .05); }
export function pause(p) { if (!C) return; (p ? C.suspend() : C.resume()).catch(() => {}); if (brano) { p ? brano.el.pause() : brano.el.play().catch(() => {}); if (p) brano.poi?.el.pause(); } }
const prendi = async u => C.decodeAudioData(await (await fetch(u)).arrayBuffer());
async function carica() { if (dati || carica.via) return; carica.via = true; try { const b = await prendi('./suoni/suoni.mp3'), x = b.getChannelData(0), n = b.sampleRate * .3 | 0; let i = 0; while (i < n && Math.abs(x[i]) < .25) i++; scarto = i < n ? i / b.sampleRate - .1 : 0; dati = b; cicli(); } catch { carica.via = false; } } // lo scatto a 0,1 s dice quanto silenzio ha aggiunto il decodificatore

// ---- chi ascolta: le distanze dal protagonista, destra e sinistra dalla telecamera
const O = { x: 0, z: 0, yaw: 0, vede: () => true }; let sala, tv = 0;
export function ascolta(p, yaw, vede, k, dt) { O.x = p.x; O.z = p.z; O.yaw = yaw; O.vede = vede; if (!C) return; if (k && k != sala) stanza(k); if ((tv -= dt) < 0) { tv = .12; for (const l of vive) l.segui(); } }
const dove = p => { const dx = p.x - O.x, dz = p.z - O.z, d = ipo(dx, dz), lato = d < .05 ? 0 : (dx * Math.cos(O.yaw) - dz * Math.sin(O.yaw)) / d, muro = d > 1.5 && !O.vede(O, p); return { d, pan: lato * Math.min(.85, d / 4), g: Math.min(1, 3 / Math.max(3, d)) ** 1.25 * (muro ? .5 : 1), f: Math.max(700, 17000 / (1 + (d / 13) ** 2)) * (muro ? .16 : 1), eco: Math.min(1, .3 + d / 16) }; };
function posto(p, dst, manda = 1) { const f = C.createBiquadFilter(), g = C.createGain(), s = C.createStereoPanner?.() ?? C.createGain(), e = C.createGain(); f.type = 'lowpass'; f.Q.value = .3; f.connect(g); g.connect(s); s.connect(dst); g.connect(e); e.connect(eco.in);
  const n = { in: f, k: 1, metti(q, dolce) { const a = dove(q), t = C.currentTime, v = (P, x) => dolce ? P.setTargetAtTime(x, t, .08) : P.setValueAtTime(x, t); v(f.frequency, a.f); v(g.gain, a.g * n.k); if (s.pan) v(s.pan, a.pan); v(e.gain, a.eco * manda); return a; }, via() { f.disconnect(); g.disconnect(); s.disconnect(); e.disconnect(); } }; n.a = n.metti(p); return n; }

// ---- riverbero: ogni reparto ha la sua coda (secondi, smorzamento, taglio, quanto)
const SALE = { magazzino: [2.0, 3.0, 3800, .34], corsie: [1.5, 3.4, 4600, .26], freschi: [1.2, 3.2, 6500, .30], cella: [2.3, 2.6, 7200, .46], casse: [1.7, 3.2, 5000, .30], corridoio: [1.3, 2.6, 4200, .40], raccordo: [1.3, 2.6, 4200, .40], personale: [.6, 4, 3600, .20], direzione: [.9, 4, 2600, .22], laboratorio: [1.1, 3, 7600, .38], baia: [2.2, 2.8, 3600, .34], serra: [1.2, 3, 6800, .30], sotto: [1.7, 2.6, 2400, .44], spogliatoi: [1.0, 3.2, 6200, .36], docce: [1.3, 2.8, 7200, .44], armadi: [1.0, 3.2, 5600, .36] }, code = {};
// La coda si calcola a fette: tutta insieme ferma il gioco mezzo decimo proprio sulla soglia. Pronte in anticipo, una sala alla volta (prepara).
function* coda(k) { const [s, a, lp] = SALE[k], n = C.sampleRate * s | 0, b = C.createBuffer(2, n, C.sampleRate), h = Math.exp(-6.283 * lp / C.sampleRate); for (let c = 0; c < 2; c++) { const d = b.getChannelData(c); let y = 0; for (let i = 0; i < n; i++) { y = (Math.random() * 2 - 1) * (1 - h) + y * h; d[i] = y * (1 - i / n) ** a; if (!(i & 4095)) yield; } for (let r = 0; r < 7; r++) d[(.006 + r * .0085 * (1 + .3 * Math.random())) * C.sampleRate | 0] += (.5 - r * .055) * (r % 2 ? -1 : 1); } if (code[k]) return; const c = C.createConvolver(), g = C.createGain(); c.buffer = b; /* qui il browser prepara la coda: dieci millesimi di secondo, percio' un riverbero per sala, pronto prima */ g.gain.value = 0; c.connect(g); code[k] = { c, g }; }
const pausa = () => new Promise(r => setTimeout(r, 12)); let pronto = false; async function prepara() { if (pronto) return; pronto = true; for (const L of [...Object.keys(SALE).map(k => [k, coda(k)]), ['', gocce()]]) { let t = performance.now(); while (!code[L[0]] && !L[1].next().done) if (performance.now() - t > 1.5) { await pausa(); t = performance.now(); } } }
function stanza(k, subito) {
  const q = SALE[k]; if (!q || (k == sala && !subito)) return; sala = k; const w = q[3]; if (!code[k]) for (const _ of coda(k));
  const da = eco.ora, b = eco.ora = code[k], t = C.currentTime; if (da != b) { clearTimeout(b.poi); eco.in.connect(b.c); b.g.connect(out); if (da) { da.g.gain.setTargetAtTime(0, t, .25); clearTimeout(da.poi); da.poi = setTimeout(() => { eco.in.disconnect(da.c); da.g.disconnect(); }, 2500); } } b.g.gain.setTargetAtTime(w * 1.5, t, .25); // una sala spenta non costa niente
  if (dati) cicli();
}

// ---- varianti a rotazione: si pesca da un mazzo mescolato, la prima del mazzo nuovo non e' mai l'ultima sentita
const mazzi = {};
export function pesca(n, tot) { const m = mazzi[n] ??= { L: [], u: -1 }; if (!m.L.length) { m.L = [...Array(tot).keys()]; for (let i = tot; --i > 0;) { const j = Math.random() * (i + 1) | 0; [m.L[i], m.L[j]] = [m.L[j], m.L[i]]; } if (tot > 1 && m.L[tot - 1] == m.u) m.L.unshift(m.L.pop()); } return m.u = m.L.pop(); }
const FERMI = new Set(['dindon', 'orologio', 'serranda', 'prendi', 'ui', 'no']); let voci = 0; export const sentiti = [];
export function play(n, p, { g = 1, r = 1, t = 0 } = {}) { // p: punto della scena, niente = addosso al protagonista
  if (!C || C.state != 'running') return 0; if (SINTESI[n]) { if (p && ipo(p.x - O.x, p.z - O.z) > 20 || voci > 26) return 0; const L = campione(n), i = pesca(n, L.length), s = C.createBufferSource(), a = C.createGain(), w = posto(p ?? O, sfx, 1); s.buffer = L[i]; s.playbackRate.value = r * (.92 + Math.random() * .16); a.gain.value = g; s.connect(a); a.connect(w.in); voci++; s.onended = () => { voci--; a.disconnect(); w.via(); }; s.start(C.currentTime + t); sentiti.push([n, i]); return s.buffer.duration; } if (NOTE[n]) { NOTE[n](C.currentTime + .001); return 1; } const L = VARIANTI[n]; if (!L || !dati) return 0; if (p && ipo(p.x - O.x, p.z - O.z) > 26 || voci > 26) return 0;
  const i = pesca(n, L.length), [da, d] = L[i], s = C.createBufferSource(), a = C.createGain(), fisso = FERMI.has(n), k = r * (fisso ? 1 : .955 + Math.random() * .09); if (sentiti.push([n, i]) > 200) sentiti.shift(); s.buffer = dati; s.playbackRate.value = k; a.gain.value = g * (fisso ? 1 : .86 + Math.random() * .22); s.connect(a);
  const w = posto(p ?? O, sfx, n == 'ui' ? 0 : 1); a.connect(w.in); voci++; s.onended = () => { voci--; a.disconnect(); w.via(); }; s.start(C.currentTime + t, da + scarto, d + .02); return d / k;
}

// ---- impianto del soffitto: annunci e musichetta escono dalle tre trombe piu' vicine, ognuna col suo ritardo
let trombe = () => []; export const impianto = f => { trombe = f; };
// Vetro che si rompe e liquido che esce: calcolati, non registrati. Vetro = schiocco e una pioggia di parziali acute non armoniche, ognuna un coccio che rimbalza; liquido = rumore filtrato che si chiude piu' qualche bolla.
const SINTESI = {
  vetro(x, r) { for (let i = 0; i < r * .05; i++) x[i] += (Math.random() * 2 - 1) * Math.exp(-i / r * 120) * .55; for (let j = 0; j < 46; j++) { const o = Math.random() ** 2.2 * .42 * r | 0, f = 2100 + Math.random() ** 1.5 * 7200, g = (.05 + .16 * Math.random()) * Math.exp(-o / r * 4), k = 28 + Math.random() * 90; for (let i = 0; i < r * .16 && o + i < x.length; i++) x[o + i] += Math.sin(i / r * f * 6.283) * Math.exp(-i / r * k) * g; } },
  sciabordio(x, r) { let l = 0, h = 0; for (let i = 0; i < x.length; i++) { const t = i / r, w = Math.random() * 2 - 1; l += (w - l) * (.05 + .30 * Math.exp(-t * 9)); h += (l - h) * .02; x[i] = (l - h) * 1.5 * Math.min(1, t * 120) * Math.exp(-t * 6.5); } for (let j = 0; j < 14; j++) { const o = (.04 + Math.random() * .4) * r | 0, f = 320 + Math.random() * 900; for (let i = 0; i < r * .05 && o + i < x.length; i++) x[o + i] += Math.sin(i / r * f * (1 + i / r * 7) * 6.283) * Math.exp(-i / r * 70) * .13; } },
  // prezzatrice: leva, scatto del timbro, ritorno della molla
  scatto(x, r) { for (const [o, f, k, g] of [[0, 1900, 160, .35], [.022, 820, 95, .7], [.024, 3400, 210, .5], [.105, 1300, 140, .3], [.112, 4200, 260, .2]]) { const q = o * r | 0, F = f * (.95 + Math.random() * .1); for (let i = 0; i < r * .08; i++) x[q + i] += (Math.sin(i / r * F * 6.283) * .6 + (Math.random() * 2 - 1) * .4) * Math.exp(-i / r * k) * g; } },
  // prima dell'urlo: aria presa di corsa
  fiato(x, r) { let l = 0, h = 0; for (let i = 0; i < r * .28; i++) { const t = i / r / .28, w = Math.random() * 2 - 1; l += (w - l) * (.12 + .3 * t); h += (l - h) * .10; x[i] = (l - h) * .9 * Math.sin(Math.PI * t) ** 1.5 * t; } },
  // urlo nel megafono: corda vocale ruvida, due formanti aperte (una "e"), poi la banda stretta e la saturazione della tromba
  urlo(x, r) { let f = 0, a1 = 0, a2 = 0, b1 = 0, b2 = 0, h = 0, l = 0; const F = 185 + Math.random() * 45, ris = (f, q) => { const w = 6.283 * f / r, R = Math.exp(-w / q / 2); return [2 * R * Math.cos(w), -R * R]; }, [p, q] = ris(640, 7), [s, u] = ris(1750, 9); for (let i = 0; i < x.length; i++) { const t = i / r, e = Math.min(1, t * 28) * Math.exp(-Math.max(0, t - .30) * 11); f += F * (1 + .28 * Math.exp(-t * 9) - .22 * t + .02 * Math.sin(t * 210)) / r; const g = ((f % 1) < .42 ? 1 - (f % 1) * 3.4 : -.35) + (Math.random() - .5) * .7; const A = g + p * a1 + q * a2; a2 = a1; a1 = A; const B = g + s * b1 + u * b2; b2 = b1; b1 = B; const v = A * .045 + B * .040; h += (v - h) * .065; l += (Math.tanh((v - h) * 3.6) - l) * .55; x[i] = l * e * .75; } },
  // tela che si apre di colpo, poi le stecche
  ombrello(x, r) { let l = 0, h = 0; for (let i = 0; i < r * .3; i++) { const t = i / r, w = Math.random() * 2 - 1; l += (w - l) * .22; h += (l - h) * .015; x[i] = (l - h) * 1.7 * Math.min(1, t * 26) * Math.exp(-Math.max(0, t - .05) * 26); } for (const o of [.052, .060]) for (let i = 0; i < r * .06; i++) x[(o * r | 0) + i] += Math.sin(i / r * 2300 * 6.283) * Math.exp(-i / r * 120) * .22; },
}, calcolati = {};
const campione = n => calcolati[n] ??= [0, 1, 2].map(() => { const b = C.createBuffer(1, C.sampleRate * .62 | 0, C.sampleRate); SINTESI[n](b.getChannelData(0), C.sampleRate); return b; });
let parla = 0; const attesa = s => new Promise(r => setTimeout(r, s * 1000));
export function annuncia(n) { // rende la durata, o 0 se non puo' suonare
  if (!C || C.state != 'running' || !DURATE[n] || parla) return 0; const T = DURATE[n]; parla = 1; (async () => {
    try { const b = await prendi(`./suoni/a_${n}.mp3`), P = trombe(O.x, O.z).slice(0, 3); if (!P.length) P.push({ x: O.x, z: O.z }); const t = C.currentTime + .05, din = VARIANTI.dindon[0]; for (const m of [mus, fondo]) m.gain.setTargetAtTime(m == mus ? livello() * .22 : .45, t, .15);
      const N = P.map((p, i) => { const w = posto(p, voce, .55), rit = i ? Math.min(.09, .022 * i + ipo(p.x - O.x, p.z - O.z) / 343) : 0; w.k = i ? .5 : 1.15; w.p = p; w.segui = () => { const a = dove(p), q = C.currentTime; w.in.frequency.setTargetAtTime(Math.max(5200, a.f), q, .1); }; w.metti(p); w.in.frequency.setValueAtTime(Math.max(5200, w.a.f), C.currentTime); if (dati) { const s = C.createBufferSource(), a = C.createGain(); s.buffer = dati; a.gain.value = .8; s.connect(a); a.connect(w.in); s.start(t + rit, din[0] + scarto, din[1]); } const s = C.createBufferSource(); s.buffer = b; s.connect(w.in); s.start(t + 1.7 + rit); return w; });
      sentiti.push(['annuncio', n]); await attesa(T + 2.1); for (const w of N) w.via(); } catch {} finally { parla = 0; if (cur) mus.gain.setTargetAtTime(livello(), C.currentTime, .5); fondo.gain.setTargetAtTime(1, C.currentTime, .5); } })(); return T + 1.8;
}

// ---- fondi: frigoriferi e tubi al neon dove stanno, l'aria dell'impianto ovunque
const vive = [], ARIA = { magazzino: .8, corsie: .7, freschi: .6, cella: 1.2, casse: .7, corridoio: 1.1, raccordo: 1.1, personale: .45, direzione: .3, laboratorio: .8, baia: 1.2, serra: .9, sotto: 1.0, spogliatoi: .8, docce: .9, armadi: .9 }; let punti = {}; export const sorgenti = o => { punti = o; if (dati) cicli(); };
// La pioggia sulla lamiera non e' in un file: rumore filtrato piu' gocce singole, quattro secondi in ciclo.
let acqua; function* gocce() { const r = C.sampleRate, n = r * 4 | 0, b = C.createBuffer(1, n, r), x = b.getChannelData(0); let l = 0, h = 0; for (let i = 0; i < n; i++) { const w = Math.random() * 2 - 1; l += (w - l) * .28; h += (l - h) * .03; x[i] = (l - h) * .16; if (!(i & 4095)) yield; } for (let j = 0; j < 260; j++) { const o = Math.random() * n | 0, f = 700 + Math.random() * 2600, g = .03 + Math.random() ** 3 * .16; for (let i = 0; i < r * .03; i++) x[(o + i) % n] += Math.sin(i / r * f * 6.283) * Math.exp(-i / r * 160) * g; if (!(j & 3)) yield; } acqua ??= b; }
function pioggia() { if (!acqua) for (const _ of gocce()); return acqua; }
function ciclo(n, p, k) { const [da, d] = n == 'g_pioggia' ? [-scarto, 4] : VARIANTI[n][0], s = C.createBufferSource(), a = C.createGain(); s.buffer = n == 'g_pioggia' ? pioggia() : dati; s.loop = true; s.loopStart = da + scarto; s.loopEnd = da + scarto + d; a.gain.value = 0; a.gain.setTargetAtTime(k, C.currentTime, .6); s.connect(a); let w; if (p) { w = posto(p, fondo, .25); a.connect(w.in); } else a.connect(fondo); s.start(0, da + scarto + Math.random() * d); return { segui() { w?.metti(p, true); }, ferma() { a.gain.setTargetAtTime(0, C.currentTime, .4); setTimeout(() => { s.stop(); a.disconnect(); w?.via(); }, 2500); } }; }
function cicli() { for (const l of vive.splice(0)) l.ferma(); vive.push(ciclo('g_aria', null, ARIA[sala] ?? .5)); for (const [n, p, k] of punti[sala] ?? []) vive.push(ciclo(n, p, k ?? 1)); }

// ---- musica
const LV = { muzak: .5, vuoto: .55, boss1: .62, boss2: .62, fine: .7, titolo: .6 }, livello = () => (LV[cur] ?? .5) * vol.musica * (brano ? 1.15 : 1);
let filo; function altoparlante() { if (filo) return filo; const a = C.createBiquadFilter(), b = C.createBiquadFilter(), g = C.createGain(); a.type = 'highpass'; a.frequency.value = 240; b.type = 'lowpass'; b.frequency.value = 4300; a.connect(b); b.connect(g); g.connect(mus); const e = C.createGain(); e.gain.value = .5; g.connect(e); e.connect(eco.in); return filo = a; } // la musichetta del negozio passa dalle trombe, i temi dei boss no
let uscita = null;
// Brani veri: tre lettori creati e sbloccati al primo tocco (Safari lascia suonare fuori da un tocco solo quelli gia' partiti in un tocco), poi riusati. Il ciclo si chiude sovrapponendo la coda del brano al suo inizio: il secondo lettore parte dal principio, cosi' non serve mai saltare dentro il file.
const lettori = [], MUTO = 'data:audio/wav;base64,UklGRiQAAABXQVZFZm10IBAAAAABAAEARKwAAIhYAQACABAAZGF0YQAAAAA='; const CODA = 2.6;
function sblocca() { if (lettori.length) return; for (let i = 0; i < 3; i++) { const el = new Audio, g = C.createGain(); el.preload = 'auto'; el.src = MUTO; g.gain.value = 0; C.createMediaElementSource(el).connect(g); lettori.push({ el, g, n: 0 }); el.play().catch(() => {}); } }
let ordine = 0;
function lettore(m) { const l = lettori.filter(l => l != brano && l != brano?.poi).sort((a, b) => a.n - b.n)[0]; clearTimeout(l.via); l.n = ++ordine; l.m = m; l.poi = null; l.el.pause(); l.g.disconnect(); l.g.connect(m == 'muzak' ? altoparlante() : mus); l.g.gain.cancelScheduledValues(0); l.g.gain.value = 0; l.el.src = `./musica/${m}.mp3`; l.el.load(); return l; }
function lascia(l, t) { l.g.gain.cancelScheduledValues(C.currentTime); l.g.gain.setTargetAtTime(0, C.currentTime, t); l.via = setTimeout(() => l.el.pause(), t * 6e3); }
function parti(l, t) { l.g.gain.setTargetAtTime(1, C.currentTime, t); const n = l.n; l.el.play().catch(() => { if (brano == l && l.n == n) brano = null; }); } // se il brano non parte torna il tema sintetizzato; il numero esclude i rifiuti di un uso precedente dello stesso lettore
function gira() { const l = brano, G = l && MUSICHE[l.m]; if (!G) return; const t = l.el.currentTime; if (!l.poi && t > G - 12) l.poi = lettore(l.m); if (l.poi && t >= G - .05) { const p = l.poi; l.poi = null; brano = p; parti(p, CODA / 9); lascia(l, CODA / 5); } }
export const statoMusica = () => ({ tema: cur, brano: brano?.m ?? null, t: brano?.el.currentTime ?? 0, giro: MUSICHE[brano?.m] ?? 0, fermo: brano?.el.paused ?? true, lettori: lettori.map(l => [l.m ?? '', l.el.paused, +l.g.gain.value.toFixed(2)]), salta: s => brano && (brano.el.currentTime = s) });
export function music(m) {
  if (cur == m) return; cur = m; step = 0; next = 0; if (!C) return; if (!timer) timer = setInterval(sched, 90); if (brano) { const v = brano; brano = null; if (v.poi) v.poi.el.pause(); v.poi = null; lascia(v, .4); }
  uscita = m == 'muzak' ? altoparlante() : mus; if (m in MUSICHE && lettori.length) { brano = lettore(m); parti(brano, .5); }
  mus.gain.cancelScheduledValues(C.currentTime); mus.gain.setValueAtTime(0, C.currentTime); mus.gain.linearRampToValueAtTime(livello() * (parla ? .22 : 1), C.currentTime + 1.6);
}
function tone(f, t0, d, g = .2, type = 'sine', f2, dst = sfx) { const o = C.createOscillator(), a = C.createGain(); o.type = type; o.frequency.setValueAtTime(f, t0); if (f2) o.frequency.exponentialRampToValueAtTime(f2, t0 + d); a.gain.setValueAtTime(0, t0); a.gain.linearRampToValueAtTime(g, t0 + .006); a.gain.exponentialRampToValueAtTime(.0008, t0 + d); o.connect(a); a.connect(dst); o.start(t0); o.stop(t0 + d + .05); }
function hiss(t0, d, g, f = 1200, q = .8, type = 'bandpass', f2, dst = sfx) { const s = C.createBufferSource(), b = C.createBiquadFilter(), a = C.createGain(); s.buffer = noiseBuf; s.loop = true; b.type = type; b.Q.value = q; b.frequency.setValueAtTime(f, t0); if (f2) b.frequency.exponentialRampToValueAtTime(f2, t0 + d); a.gain.setValueAtTime(0, t0); a.gain.linearRampToValueAtTime(g, t0 + Math.min(.02, d * .3)); a.gain.exponentialRampToValueAtTime(.0008, t0 + d); s.connect(b); b.connect(a); a.connect(dst); s.start(t0, Math.random()); s.stop(t0 + d + .05); }
const NOTE = { // i soli suoni fuori scena: avanzamento, vittoria, fine turno
  level: t => [392, 523, 659, 784].forEach((f, i) => { tone(f, t + i * .09, 1.1, .12, 'triangle'); tone(f * 2, t + i * .09, .7, .04); }),
  die: t => { [196, 185, 147, 98].forEach((f, i) => { tone(f, t + i * .42, 2.2, .14, 'sawtooth', 0, sfx); tone(f / 2, t + i * .42, 2.6, .2); }); tone(49, t, 3.4, .4); },
  win: t => [[196, 294, 392], [220, 330, 440], [262, 392, 523, 659]].forEach((c, i) => c.forEach(f => { tone(f, t + i * .55, 2.6, .10, 'triangle'); tone(f / 2, t + i * .55, 2.8, .07); })) };
// Temi sintetizzati: muzak scordata, silenzio inquieto, due temi da boss, chiusura.
const S = { bpm: { muzak: 92, vuoto: 50, boss1: 126, boss2: 104, fine: 66 } };
const mt = n => 440 * 2 ** ((n - 69) / 12);
let step = 0, next = 0;
function sched() {
  if (brano) gira();
  if (!C || !cur || brano || !S.bpm[cur] || C.state != 'running') return; if (next < C.currentTime) next = C.currentTime + .05; const d = 60 / S.bpm[cur] / 2;
  while (next < C.currentTime + .35) {
    const t = next, b = step % 16, bar = Math.floor(step / 16) % 4, det = 1 + .012 * Math.sin(step * .21), n = (m, l, g, w = 'triangle') => tone(mt(m) * det, t, l, g, w, 0, uscita);
    if (cur == 'muzak') { const ch = [[48, 64, 67, 71], [45, 60, 64, 67], [50, 60, 65, 69], [43, 59, 65, 69]][bar]; if (b % 8 == 0) n(ch[0], .9, .16); if (b % 8 == 4) n(ch[0] + 7, .6, .11); if (b % 4 == 2) ch.slice(1).forEach(m => n(m, .34, .032, 'sine')); const ml = [76, , 79, , 83, 81, 79, , 76, , 74, , 72, , , ,][b]; if (ml && (bar % 2 == 0 || b < 6)) n(ml + (bar == 2 ? 2 : 0), .55, .045, 'sine'); }
    if (cur == 'vuoto') { if (b == 0) { n([33, 31, 34, 32][bar], 5, .20, 'sine'); n([45, 46, 45, 44][bar], 5, .04, 'sawtooth'); } if (b == 9 && Math.random() < .6) n([72, 71, 75, 68][bar], 2.4, .022, 'sine'); }
    if (cur == 'boss1') { const r = [38, 38, 41, 37][bar]; if (b % 2 == 0) n(r + (b % 8 == 6 ? 12 : 0), .20, .22, 'sawtooth'); if (b % 8 == 0) hiss(t, .09, .30, 160, .7, 'lowpass', 60, uscita); if (b % 8 == 4) hiss(t, .10, .13, 1900, .7, 'bandpass', 900, uscita); const a = [62, 65, 69, 68, 74, 69, 65, 61][Math.floor(b / 2)]; if (b % 2 == 0) n(a + (bar == 2 ? 3 : 0), .3, .055, 'square'); if (b == 0) [r + 24, r + 27, r + 31].forEach(m => n(m, 1.8, .035, 'sawtooth')); }
    if (cur == 'boss2') { const r = [36, 32, 34, 31][bar]; if ([0, 3, 6, 8, 11, 14].includes(b)) n(r, .28, .26, 'sawtooth'); if (b % 8 == 0) { tone(110, t, .3, .5, 'sine', 34, uscita); } if (b % 8 == 4) hiss(t, .18, .2, 900, .6, 'bandpass', 300, uscita); if (b % 8 == 0) [r + 24, r + 27, r + 31, r + 36].forEach(m => n(m, 1.4, .045, 'sawtooth')); const a = [75, , 74, , 72, , 71, 72, 67, , 68, , 71, , 74, ,][b]; if (a) n(a - (bar % 2 ? 4 : 0), .42, .06, 'square'); }
    if (cur == 'fine') { const ch = [[41, 60, 65, 69], [48, 60, 64, 67], [43, 59, 62, 67], [45, 60, 64, 69]][bar]; if (b == 0) n(ch[0], 3.4, .18, 'sine'); if (b % 2 == 0) n(ch[1 + (b / 2) % 3] + (b > 8 ? 12 : 0), 1.5, .05, 'triangle'); }
    step++; next += d;
  }
}
