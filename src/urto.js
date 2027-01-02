// L'arma si ferma dove c'e' materia. Il mondo, mentre si monta, lascia qui ogni pezzo con il suo materiale; durante il fendente si segue il tratto spalla - mano - punta
// e il primo triangolo toccato dice punto, direzione e materiale. Un rigo per materiale decide suono, schegge, segno e se la lama rimbalza (come le "surface properties" dei motori).
import { ipo } from './mate.js';
import * as T from 'three';
import { pezzo } from './superfici.js';
import * as A from './audio.js';
// s: suono; c: colori delle schegge; p: polvere; f: forma (8 scheggia, 9 truciolo, 1 carta, 5 goccia); q: quante; seg: segno che resta (0 graffio, 1 cratere, 2 crepa, 3 tacca, 4 ammaccatura, 5 brina); sc: scintille se l'arma e' di ferro; cede: non ferma la lama
export const FAMIGLIE = {
  metallo: { s: 'urto_metallo', c: ['#b8b2a4', '#6a6660'], f: 8, q: 2, d: .010, p: null, seg: 0, sc: 1.3 },
  lamiera: { s: 'urto_lamiera', c: ['#8f938d', '#cfcdc2', '#4a4c4a'], f: 8, q: 5, d: .013, p: '#8f8b80', kp: .10, seg: 4, sc: 1 },
  muro: { s: 'urto_muro', c: ['#cfc8b6', '#a89f8c', '#e4decf'], f: 8, q: 12, d: .024, p: '#bdb4a0', kp: .34, seg: 1, sc: .3 },
  piastrella: { s: 'urto_piastrella', c: ['#e8e9e2', '#c9d2cc', '#9fb0aa'], f: 8, q: 13, d: .021, p: '#d0d2ca', kp: .16, seg: 2, sc: .35 },
  legno: { s: 'urto_legno', c: ['#b98a55', '#8a5f36', '#d9b27c'], f: 9, q: 11, d: .034, p: '#9a7a52', kp: .12, seg: 3, sc: 0 },
  pannello: { s: 'urto_pannello', c: ['#e8eef0', '#c4d2d8'], f: 8, q: 5, d: .014, p: '#dcebf2', kp: .20, seg: 4, sc: .8 },
  plastica: { s: 'urto_plastica', c: ['#c94a3a', '#d8d4c8', '#4a5a66'], f: 8, q: 7, d: .017, p: null, seg: 0, sc: 0 },
  cartone: { s: 'urto_cartone', c: ['#b08a5c', '#c9a878', '#8a6a44'], f: 1, q: 8, d: .030, p: '#a48a66', kp: .18, seg: 3, sc: 0 },
  tessuto: { s: 'urto_tessuto', c: ['#8a8478', '#b0a898'], f: 1, q: 3, d: .014, p: '#a09888', kp: .20, seg: -1, sc: 0, cede: 1 },
  ghiaccio: { s: 'urto_ghiaccio', c: ['#eaf6fc', '#bfe0f0', '#ffffff'], f: 8, q: 14, d: .022, p: '#e6f3fa', kp: .26, seg: 5, sc: 0 },
  vetro: { s: 'urto_vetro', c: ['#dfeee8', '#a9c4bc', '#ffffff'], f: 8, q: 8, d: .013, p: null, seg: 2, sc: 0 },
  carne: { s: 'carne', c: ['#5a1512'], f: 5, q: 5, d: .022, p: null, seg: -1, sc: 0, cede: 1 },
};
// materiali di superfici.js e colori fatti in casa -> famiglia. Cio' che manca (luci dipinte, ombre, veli) non si tocca
const DI = { acciaio: 'metallo', zinco: 'metallo', mandorlata: 'metallo', lamiera: 'lamiera', vernice: 'lamiera', smalto: 'lamiera', rossa: 'lamiera', ruggine: 'lamiera', intonaco: 'muro', cemento: 'muro', solaio: 'muro', controsoffitto: 'muro', maiolica: 'piastrella', piastrelle: 'piastrella', legno: 'legno', legnoscuro: 'legno', pannello: 'pannello', cella: 'pannello',
  plastica: 'plastica', cartone: 'cartone', prodotti: 'cartone', cose: 'cartone', tessuto: 'tessuto', moquette: 'tessuto', moquette2: 'tessuto', ghiaccio: 'ghiaccio', gelida: 'ghiaccio', neve: 'ghiaccio', luce: 'vetro', neon: 'vetro', fuori: 'vetro', quadro: 'vetro', carne: 'carne' };
export const famiglia = m => DI[m] ?? DI[m.replace(/^[fc]_/, '')] ?? (m.startsWith('cart_') ? 'plastica' : null);
const MERCE = { passata: 'vetro', marmellata: 'vetro', olio: 'vetro', vino: 'vetro', salse: 'plastica', candeggina: 'plastica', detersivo: 'plastica', igiene: 'plastica', cola: 'plastica', acqua: 'plastica', succo: 'cartone', yogurt: 'plastica', pelati: 'lamiera', tonno: 'lamiera', conserve: 'lamiera', birra: 'vetro' };
export const suonoMerce = f => ({ lamiera: 'lattina', vetro: 'urto_vetro', plastica: 'urto_plastica' })[MERCE[f]] ?? 'urto_cartone'; // confezione che tocca terra intera
// di che cosa e' fatta l'arma: il ferro fa scintille e canta, il resto lascia un po' di se'
export const FERRO = new Set(['mannaia', 'taglierino', 'timone', 'formaggio', 'penna']), PERDE = { baguette: ['#c98a3e', '#e8c890', '#8a5520'], merluzzo: ['#dff1fa', '#a9c4d0'] };

const P = [], H = new Map, MOB = [], L = 1, chiave = (i, j) => i * 4096 + j; let giro = 0, merce = null;
export const conMerce = m => { merce = m; };
export function svuota() { P.length = MOB.length = 0; H.clear(); }
function metti(e, b) { if (b[1] > 3 || b[4] < .12) return; e.b = b; e.g = 0; P.push(e); for (let i = Math.floor(b[0] / L); i <= Math.floor(b[3] / L); i++) for (let j = Math.floor(b[2] / L); j <= Math.floor(b[5] / L); j++) { const k = chiave(i, j), c = H.get(k); c ? c.push(e) : H.set(k, [e]); } }
const scatola = () => [1e9, 1e9, 1e9, -1e9, -1e9, -1e9], entra = (b, x, y, z) => { if (x < b[0]) b[0] = x; if (y < b[1]) b[1] = y; if (z < b[2]) b[2] = z; if (x > b[3]) b[3] = x; if (y > b[4]) b[4] = y; if (z > b[5]) b[5] = z; };
// un pezzo del mondo: p posizioni nel mondo; se nasce da un modello si tengono solo il modello e la sua matrice
export function posa(m, e) { const f = famiglia(m); if (!f) return; const b = scatola(); for (let i = 0; i < e.p.length; i += 3) entra(b, e.p[i], e.p[i + 1], e.p[i + 2]); metti(e.M ? { f, p: e.q.p, i: e.q.l2 ?? e.q.i, M: e.M } : { f, p: e.p, i: e.i }, b); }
export function posaPezzo(n, M) { for (const q of pezzo(n) ?? []) { const f = famiglia(q.m); if (!f) continue; const b = scatola(), m = M.elements, p = q.p; for (let i = 0; i < p.length; i += 3) entra(b, m[0] * p[i] + m[4] * p[i + 1] + m[8] * p[i + 2] + m[12], m[1] * p[i] + m[5] * p[i + 1] + m[9] * p[i + 2] + m[13], m[2] * p[i] + m[6] * p[i + 1] + m[10] * p[i + 2] + m[14]); metti({ f, p, i: q.l2 ?? q.i, M }, b); } }
// porte, scaffali girevoli, carrelli: si muovono, il raggio si porta nel loro riferimento al momento
export function mobile(o, fam) { let parti = o.userData.parti?.map(q => ({ f: famiglia(q.m), p: q.p, i: q.i })).filter(q => q.f); if (!parti) { parti = []; o.updateMatrixWorld(true); const inv = o.matrixWorld.clone().invert(), M = new T.Matrix4, v = new T.Vector3; o.traverse(c => { if (!c.isMesh) return; const a = c.geometry.attributes.position, p = new Float32Array(a.count * 3); M.multiplyMatrices(inv, c.matrixWorld); for (let i = 0; i < a.count; i++) v.fromBufferAttribute(a, i).applyMatrix4(M).toArray(p, i * 3); parti.push({ f: fam, p, i: c.geometry.index?.array }); }); } if (!parti.length) return; let r = 0; for (const q of parti) for (let i = 0; i < q.p.length; i += 3) r = Math.max(r, ipo(q.p[i], q.p[i + 2])); MOB.push({ o, parti, r }); }

const R = { t: 1, f: null, p: new T.Vector3, n: new T.Vector3, mob: false, fila: null }, I = new T.Matrix4, a0 = new T.Vector3, b0 = new T.Vector3, w0 = new T.Vector3, e1 = new T.Vector3, e2 = new T.Vector3;
let tx, ty, tz, ux, uy, uz; // i due lati del triangolo toccato, nel riferimento del pezzo
function triangoli(p, I_, a, b, max) { const dx = b.x - a.x, dy = b.y - a.y, dz = b.z - a.z, n = I_ ? I_.length : p.length / 3; let best = max; for (let k = 0; k < n; k += 3) { const i = (I_ ? I_[k] : k) * 3, j = (I_ ? I_[k + 1] : k + 1) * 3, l = (I_ ? I_[k + 2] : k + 2) * 3, x = p[i], y = p[i + 1], z = p[i + 2], ax = p[j] - x, ay = p[j + 1] - y, az = p[j + 2] - z, bx = p[l] - x, by = p[l + 1] - y, bz = p[l + 2] - z, px = dy * bz - dz * by, py = dz * bx - dx * bz, pz = dx * by - dy * bx, d = ax * px + ay * py + az * pz; if (d > -1e-12 && d < 1e-12) continue; const q = 1 / d, sx = a.x - x, sy = a.y - y, sz = a.z - z, u = (sx * px + sy * py + sz * pz) * q; if (u < 0 || u > 1) continue; const cx = sy * az - sz * ay, cy = sz * ax - sx * az, cz = sx * ay - sy * ax, v = (dx * cx + dy * cy + dz * cz) * q; if (v < 0 || u + v > 1) continue; const t = (bx * cx + by * cy + bz * cz) * q; if (t >= 0 && t < best) { best = t; tx = ax; ty = ay; tz = az; ux = bx; uy = by; uz = bz; } } return best; }
function segna(t, f, M, a, b, mob) { R.t = t; R.f = f; R.mob = mob; R.fila = null; e1.set(tx, ty, tz); e2.set(ux, uy, uz); if (M) { const m = M.elements, g = v => v.set(m[0] * v.x + m[4] * v.y + m[8] * v.z, m[1] * v.x + m[5] * v.y + m[9] * v.z, m[2] * v.x + m[6] * v.y + m[10] * v.z); g(e1); g(e2); } R.n.crossVectors(e1, e2).normalize(); if (R.n.x * (b.x - a.x) + R.n.y * (b.y - a.y) + R.n.z * (b.z - a.z) > 0) R.n.negate(); }
const dentro = (b, a, c, max) => { let t0 = 0, t1 = max; for (const [p, d, lo, hi] of [[a.x, c.x - a.x, b[0], b[3]], [a.y, c.y - a.y, b[1], b[4]], [a.z, c.z - a.z, b[2], b[5]]]) { if (Math.abs(d) < 1e-9) { if (p < lo - .001 || p > hi + .001) return false; continue; } let q = (lo - .001 - p) / d, r = (hi + .001 - p) / d; if (q > r) [q, r] = [r, q]; if (q > t0) t0 = q; if (r < t1) t1 = r; if (t0 > t1) return false; } return true; };
// primo punto toccato andando da a verso b (segmento corto, due o tre metri): rende R o null. fermi = solo le cose che non si muovono (la telecamera non si sposta per una confezione)
export function raggio(a, b, fermi = false) {
  R.t = 1; R.f = null; const g = ++giro, i0 = Math.floor(Math.min(a.x, b.x) / L), i1 = Math.floor(Math.max(a.x, b.x) / L), j0 = Math.floor(Math.min(a.z, b.z) / L), j1 = Math.floor(Math.max(a.z, b.z) / L);
  for (let i = i0; i <= i1; i++) for (let j = j0; j <= j1; j++) for (const e of H.get(chiave(i, j)) ?? []) { if (e.g == g) continue; e.g = g; if (!dentro(e.b, a, b, R.t)) continue; let p = a, q = b; if (e.M) { I.copy(e.M).invert(); p = a0.copy(a).applyMatrix4(I); q = b0.copy(b).applyMatrix4(I); } const t = triangoli(e.p, e.i, p, q, R.t); if (t < R.t) segna(t, e.f, e.M, a, b, false); }
  if (fermi) { if (!R.f) return null; R.p.copy(a).lerp(b, R.t); return R; }
  for (const m of MOB) { const M = m.o.matrixWorld, x = M.elements[12], z = M.elements[14]; if (ipo(a.x - x, a.z - z) > m.r + 3.2) continue; m.o.updateWorldMatrix(true, false); I.copy(M).invert(); const p = a0.copy(a).applyMatrix4(I), q = b0.copy(b).applyMatrix4(I); for (const e of m.parti) { const t = triangoli(e.p, e.i, p, q, R.t); if (t < R.t) segna(t, e.f, M, a, b, true); } }
  if (merce) { const n = Math.ceil(a.distanceTo(b) / .05); for (let k = 0; k <= n && k / n < R.t; k++) { const t = merce.tocca(w0.copy(a).lerp(b, k / n), true); if (!t?.r.n) continue; R.t = k / n; R.f = MERCE[t.r.n.slice(2, -1)] ?? 'cartone'; R.mob = true; R.fila = t; R.n.set(t.b.nx, 0, t.b.nz); break; } }
  if (!R.f) return null; R.p.copy(a).lerp(b, R.t); return R;
}

const c0 = new T.Vector3, c1 = new T.Vector3, c2 = new T.Vector3, t1 = new T.Vector3, t2 = new T.Vector3, q1 = new T.Vector3, U = new T.Vector3(0, 1, 0);
// il segno resta solo dove la superficie sotto e' piana e abbastanza larga
function largo(p, n, r) { t1.crossVectors(Math.abs(n.y) > .9 ? U.set(1, 0, 0) : U.set(0, 1, 0), n).normalize(); t2.crossVectors(n, t1); const x = p.x, y = p.y, z = p.z, nx = n.x, ny = n.y, nz = n.z; for (let k = 0; k < 4; k++) { const s = k & 1 ? 1 : -1, d = k < 2 ? t1 : t2; c1.set(x + d.x * r * s + nx * .05, y + d.y * r * s + ny * .05, z + d.z * r * s + nz * .05); c2.set(c1.x - nx * .08, c1.y - ny * .08, c1.z - nz * .08); const h = raggio(c1, c2); if (!h || Math.abs(h.t * .08 - .05) > .012) return false; } return true; }
// suono, schegge e segno di un impatto. forza: 0 leggero, 1 pesante; ferro: l'arma e' di metallo
export function effetto(G, p, n, f, { forza = 0, ferro = false, perde = null, g = 1, r = 1, mob = false, taglio = null, segno = true } = {}) {
  const F = FAMIGLIE[f], x = p.x, y = p.y, z = p.z, nx = n.x, ny = n.y, nz = n.z; c0.set(x, y, z); A.play(F.s, c0, { g: g * (forza ? 1.15 : .92), r: r * (forza ? .90 : 1) }); if (ferro && F.sc) A.play('urto_lama', c0, { g: g * .55 * Math.min(1, .5 + F.sc * .5), r });
  G.fx.impatto(q1.set(x + nx * .02, y + ny * .02, z + nz * .02), nx, ny, nz, F, forza, ferro, perde); if (!segno || mob || F.seg < 0) return; const s = (forza ? .13 : .085) * (F.seg == 0 || F.seg == 3 ? 1.35 : 1); for (const k of [1, .55]) if (largo(c0.set(x, y, z), q1.set(nx, ny, nz), s * k * .8)) { let a = Math.random() * 6.28; if (taglio && (F.seg == 0 || F.seg == 3)) { t1.crossVectors(Math.abs(ny) > .9 ? U.set(1, 0, 0) : U.set(0, 1, 0), q1).normalize(); t2.crossVectors(q1, t1); a = Math.atan2(taglio.dot(t2), taglio.dot(t1)); } G.fx.segno(x, y, z, nx, ny, nz, s * k, a, F.seg); return; }
}
// segue l'arma fra il quadro prima e questo. st: memoria di chi colpisce; rende l'urto o null. h.subito: era gia' oltre la superficie nel quadro prima
const m0 = new T.Vector3, p0 = new T.Vector3, mN = new T.Vector3, pN = new T.Vector3, s0 = new T.Vector3;
export function segui(st, wp, punta, pos, passato = true) {
  wp.updateWorldMatrix(true, false); mN.setFromMatrixPosition(wp.matrixWorld); pN.set(0, 0, punta).applyMatrix4(wp.matrixWorld); const prima = st.ok && passato; m0.copy(prima ? st.m : mN); p0.copy(prima ? st.p : pN); (st.m ??= new T.Vector3).copy(mN); (st.p ??= new T.Vector3).copy(pN); st.ok = true; const dentro = st.dentro; st.dentro = false;
  const passi = prima ? Math.min(5, 1 + Math.ceil(p0.distanceTo(pN) / .22)) : 1; for (let k = 1; k <= passi; k++) { const f = k / passi, m = c1.copy(m0).lerp(mN, f), q = c2.copy(p0).lerp(pN, f), l = m.distanceTo(q); let h = raggio(s0.set(pos.x, m.y, pos.z), m), fondo = 0; if (h) fondo = l + .1; else if (h = raggio(m, q)) { fondo = (1 - h.t) * l; if (fondo < .03) h = null; } if (h) { h.f_ = f; h.fondo = fondo; h.subito = dentro; h.via = p0.copy(pN).sub(p0).normalize(); st.dentro = true; return h; } } return null;
}
// Spazio per il colpo. tr: traiettoria dell'arma nel riferimento di chi colpisce (src/traiettorie.json, in centimetri: mano, punta e avanzata, sette numeri per istante). Rende di quanto spostarsi perche' passi libera: [0, 0] se
// lo e' gia', null se non c'e' posto entro `max` metri. Chi sta contro un muro si stacca lungo la normale di cio' che toccherebbe; se non basta si provano otto direzioni.
const A0 = new T.Vector3, B0 = new T.Vector3; let spinta = 0, sx_ = 0, sz_ = 0;
let peggio = 0;
function passa(tr, x, z, ry, av) { const c = Math.cos(ry) / 100, s = Math.sin(ry) / 100; spinta = 0; for (let k = 0; k < tr.length; k += 7) { const f = Math.min(tr[k + 6], av * 100), u = tr[k + 2] + f, v = tr[k + 5] + f; A0.set(x + tr[k] * c + u * s, tr[k + 1] / 100, z + u * c - tr[k] * s); B0.set(x + tr[k + 3] * c + v * s, tr[k + 4] / 100, z + v * c - tr[k + 3] * s); const h = raggio(A0, B0); if (!h || FAMIGLIE[h.f].cede) continue; let nx = h.n.x, nz = h.n.z, l = ipo(nx, nz); if (l < .35) { nx = x - h.p.x; nz = z - h.p.z; l = ipo(nx, nz) || 1; } nx /= l; nz /= l; const d = Math.max(.05, (h.p.x - B0.x) * nx + (h.p.z - B0.z) * nz) + .05; if (d > spinta) { spinta = d; sx_ = nx; sz_ = nz; } } return !spinta; }
export function spazio(tr, pos, verso, libero, max = .9, avanti = () => 9) {
  let x = 0, z = 0, m = 1e9, mx = 0, mz = 0; const prova = (u, v) => { const ok = passa(tr, pos.x + u, pos.z + v, verso(u, v), avanti(u, v)); if (!u && !v) peggio = spinta; if (spinta < m) { m = spinta; mx = u; mz = v; } return ok; }; for (let i = 0; i < 5; i++) { if (prova(x, z)) return [x, z]; x += sx_ * spinta; z += sz_ * spinta; if (ipo(x, z) > max || !libero(x, z)) break; }
  for (const r of [.3, .55, .8]) { if (r > max) break; for (let k = 0; k < 8; k++) { const a = k * .7854, u = Math.sin(a) * r, v = Math.cos(a) * r; if (libero(u, v) && prova(u, v)) return [u, v]; } } return m < peggio * .6 ? [mx, mz] : null; // se pulito non si puo', almeno piu' tardi e meno a fondo
}
export const quanti = () => [P.length, MOB.length];
