// Superfici fotografate degli ambienti (assets/sup, vedi tools/superfici.py) e pezzi modellati (assets/ambiente.bin, vedi tools/blender/ambiente.py).
import { scarica, unaVolta, dove, rete, TEL } from './scarica.js'; import { latoSuperficie } from './misure.js';
import * as T from 'three';
// lato in metri di una ripetizione, e carattere del materiale; ril = il colore porta il rilievo nella trasparenza. O e' metallo o non lo e' (0 o 1): quello che sta in mezzo lo fanno sporco, ruggine e usura nel programma
export const SUP = {
  piastrelle: { m: 3.0, nk: .8, ril: 1 }, cemento: { m: 4.2, nk: 1, ril: 1 }, moquette: { m: 2.4, nk: 1 }, moquette2: { m: 1.3, nk: 1 }, cella: { m: 5.2, nk: 1, ril: 1 }, mandorlata: { m: .9, nk: 1, metal: .95, ril: 1 },
  intonaco: { m: 3.4, nk: .9, ril: 1 }, lamiera: { m: 3.2, nk: .8, ril: 1 }, solaio: { m: 4.6, nk: .8 }, maiolica: { m: 1.8, nk: .8, ril: 1 }, legnoscuro: { m: 1.9, nk: 1, ril: 1 }, pannello: { m: 2.6, nk: .8, ril: 1 }, controsoffitto: { m: 3.6, nk: 1 },
  tessuto: { m: .34, nk: .9 }, vernice: { m: 1.15, nk: .7, us: 1, ril: 1 }, acciaio: { m: .7, nk: .6, metal: 1 }, zinco: { m: 1.3, nk: .7, metal: .95, ril: 1 }, legno: { m: .55, nk: 1 }, cartone: { m: .9, nk: 1 }, neve: { m: 1.2, nk: 1 }, ghiaccio: { m: 1.1, nk: .6 }, ruggine: { m: 1.0, nk: 1, ril: 1 },
};
const img = {}, FOGLI = ['ritratti', 'prodotti', 'manifesti', 'volantino'];
async function bitmap(f, fresco) { const b = new Blob([await rete(dove(`sup/${f}.webp`), fresco)], { type: 'image/webp' }), o = { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }; let i = await createImageBitmap(b, o); const maxPx = latoSuperficie(f, TEL); if (i.width > maxPx) i = await createImageBitmap(b, { ...o, resizeWidth: maxPx, resizeHeight: maxPx, resizeQuality: 'high' }); return i; }
// un'immagine che non arriva nemmeno dopo i tentativi non ferma il gioco: tinta neutra, e ci si riprova piu' tardi
const tinta = f => { const c = document.createElement('canvas'); c.width = c.height = 4; const g = c.getContext('2d'); g.fillStyle = f.endsWith('_n') ? 'rgb(128,128,255)' : '#8d877c'; g.fillRect(0, 0, 4, 4); return createImageBitmap(c); }, manca = (f, k = 1) => setTimeout(() => bitmap(f, true).then(b => { const t = img[f]; t.dispose(); t.image = b; unaVolta(t, b); t.needsUpdate = true; }, () => k < 6 && manca(f, k + 1)), 2e4 * k);
export async function carica(giro = x => x) { // scarica tutto una volta; sui telefoni le immagini si riducono subito
  await Promise.all([...Object.keys(SUP).flatMap(k => [k + '_c', k + '_n']), 'sporco', ...FOGLI].map(async f => { const b = await bitmap(f).catch(() => bitmap(f, true)).catch(() => { manca(f); return tinta(f); }), t = unaVolta(new T.Texture(b), b); t.flipY = false; t.wrapS = t.wrapT = T.RepeatWrapping; t.anisotropy = 8; if (f.endsWith('_c') || FOGLI.includes(f)) t.colorSpace = T.SRGBColorSpace; t.needsUpdate = true; if (SUP[f.slice(0, -2)]?.ril && f.endsWith('_c')) t.userData.alfa = true; img[f] = t; giro(); }));
}
export const tex = f => img[f];
// ---- pezzi: tutti in un file solo, un blocco di numeri per materiale
// Ogni pezzo ha tre elenchi di triangoli sugli stessi vertici (tools/gradini.mjs): i da vicino, l1 scarto 2,5 mm, l2 scarto 12 mm. Sul telefono la prima e' gia' l1: a quella risoluzione la differenza sta sotto il punto.
const pezzi = {}, dito = matchMedia('(pointer: coarse)').matches;
export async function caricaPezzi() {
  const b = await scarica('ambiente.bin'), n = new DataView(b).getUint32(0, true), J = JSON.parse(new TextDecoder().decode(new Uint8Array(b, 4, n))), o = 4 + n + (4 - n % 4) % 4;
  for (const k in J) pezzi[k] = J[k].map(q => { const nv = q.v, P = new Uint16Array(b, o + q.p, nv * 3), N = new Int8Array(b, o + q.n, nv * 3), U = new Int16Array(b, o + q.u, nv * 2), A = new Uint8Array(b, o + q.a, nv * 4), K = new Uint8Array(b, o + q.k, nv * 3), ix = (da, t) => q.big ? new Uint32Array(b, o + da, t * 3) : new Uint16Array(b, o + da, t * 3), l1 = q.l1 ? ix(...q.l1) : ix(q.i, q.t), l2 = q.l2 ? ix(...q.l2) : l1, I = dito ? l1 : ix(q.i, q.t);
    for (let i = 2; i < nv * 4; i += 4) if (A[i] > 250) A[i] = 250; const p = new Float32Array(nv * 3), u = new Float32Array(nv * 2), c = new Uint8Array(nv * 4); for (let i = 0; i < nv; i++) { for (let a = 0; a < 3; a++) { p[i * 3 + a] = q.o[a] + P[i * 3 + a] / 65535 * q.s[a]; c[i * 4 + a] = K[i * 3 + a]; } c[i * 4 + 3] = 255; u[i * 2] = U[i * 2] / 32767 * q.us; u[i * 2 + 1] = U[i * 2 + 1] / 32767 * q.us; }
    return { m: q.m, p, n: N, u, c, a: A, i: I, l1, l2 }; });
}
export const pezzo = k => pezzi[k];
// ---- scatola smussata: 24 vertici di faccia piu' gli smussi, con l'usura sugli spigoli. UV in metri.
export function scatola(w, h, d, s) {
  const m = Math.min(w, h, d); s ??= Math.min(.012, m * .16); const X = w / 2, Y = h / 2, Z = d / 2, p = [], n = [], u = [], a = [], ix = [], H = [X, Y, Z];
  const pt = (q, ax, big) => { p.push(...q); const v = [0, 0, 0]; v[ax] = Math.sign(q[ax]); n.push(...v); const [i, j] = ax == 0 ? [2, 1] : ax == 1 ? [0, 2] : [0, 1]; u.push(q[i], q[j]); a.push(255, big ? 0 : 255, 0, 128); return p.length / 3 - 1; };
  const tri = (i, j, k) => { const P = q => [p[q * 3], p[q * 3 + 1], p[q * 3 + 2]], A = P(i), B = P(j), D = P(k), e = B.map((x, q) => x - A[q]), f = D.map((x, q) => x - A[q]), c = [e[1] * f[2] - e[2] * f[1], e[2] * f[0] - e[0] * f[2], e[0] * f[1] - e[1] * f[0]]; (c[0] * (A[0] + B[0] + D[0]) + c[1] * (A[1] + B[1] + D[1]) + c[2] * (A[2] + B[2] + D[2])) < 0 ? ix.push(i, k, j) : ix.push(i, j, k); };
  const quad = (A, B, D, E) => { tri(A, B, D); tri(A, D, E); }, S = [-1, 1];
  for (let ax = 0; ax < 3; ax++) { const [i, j] = [(ax + 1) % 3, (ax + 2) % 3]; for (const g of S) { const c = (a_, b_) => { const q = [0, 0, 0]; q[ax] = g * H[ax]; q[i] = a_ * (H[i] - s); q[j] = b_ * (H[j] - s); return pt(q, ax, 1); }; quad(c(-1, -1), c(1, -1), c(1, 1), c(-1, 1)); } }
  if (s > 0) { for (let ax = 0; ax < 3; ax++) { const [i, j] = [(ax + 1) % 3, (ax + 2) % 3]; for (const g of S) for (const f of S) { const c = (t, su) => { const q = [0, 0, 0]; q[ax] = t * (H[ax] - s); q[i] = g * (H[i] - (su ? 0 : s)); q[j] = f * (H[j] - (su ? s : 0)); const k = pt(q, su ? i : j); const [ui, vi] = ax == 1 ? [i, j].includes(0) ? [0, 1] : [2, 1] : [ax, su ? j : i]; u[k * 2] = q[ui]; u[k * 2 + 1] = q[vi]; return k; }; quad(c(-1, 1), c(1, 1), c(1, 0), c(-1, 0)); } } for (const x of S) for (const y of S) for (const z of S) tri(pt([x * X, y * (Y - s), z * (Z - s)], 0), pt([x * (X - s), y * Y, z * (Z - s)], 1), pt([x * (X - s), y * (Y - s), z * Z], 2)); }
  const g = new T.BufferGeometry; g.setAttribute('position', new T.Float32BufferAttribute(p, 3)); g.setAttribute('normal', new T.Float32BufferAttribute(n, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(u, 2)); g.setAttribute('aux', new T.Uint8BufferAttribute(a, 4, true)); g.setIndex(ix); return g;
}
