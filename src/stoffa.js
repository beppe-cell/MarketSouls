// Stoffa simulata: una rete rada di punti sopra la pelle animata, dopo "Wrinkle Meshes" (Mueller e Chentanez 2010).
// Ogni punto tiene uno scostamento dalla posa animata: inerzia, aria, peso, lati che non si allungano. Una distanza massima e un limite verso il corpo impediscono strappi e compenetrazioni.
// La maglia fitta segue i quattro punti piu' vicini (texture letta nel vertex shader), normali comprese.
import { cuci } from './cucito.js';
import { tutteLe } from './lod.js';
import { DataTexture, RGBAFormat, FloatType, NearestFilter, BufferAttribute } from 'three';
export const STOFFA_VERT = `
#ifdef STOFFA
attribute vec4 _pa, _pw; uniform highp sampler2D uStoffa; varying float vPiega;
vec4 stoffa(int r) { return texelFetch(uStoffa, ivec2(int(_pa.x), r), 0) * _pw.x + texelFetch(uStoffa, ivec2(int(_pa.y), r), 0) * _pw.y + texelFetch(uStoffa, ivec2(int(_pa.z), r), 0) * _pw.z + texelFetch(uStoffa, ivec2(int(_pa.w), r), 0) * _pw.w; }
#endif`;
export const STOFFA_NORMALE = `
#ifdef STOFFA
objectNormal = normalize(objectNormal + (bindMatrixInverse * vec4(stoffa(1).xyz, 0.)).xyz / max(length(bindMatrixInverse[0].xyz), 1e-6));
#endif`;
export const STOFFA_MUOVE = `
#ifdef STOFFA
{ vec4 so = stoffa(0); transformed += (bindMatrixInverse * vec4(so.xyz, 0.)).xyz; vPiega = so.w; }
#endif`;
// dati nudi della maglia, per src/cucito.js
function dati(geo, nomi, duri = []) {
  const A = geo.attributes, n = A.position.count; if (!A._cloth || !A._cor || !A.skinIndex) return null;
  const leggi = (a, k) => { const o = new Float32Array(n * k), g = ['getX', 'getY', 'getZ', 'getW']; for (let q = 0; q < k; q++) { const f = g[q]; for (let i = 0; i < n; i++) o[i * k + q] = a[f](i); } return o; }, ix = geo.index.array;
  return { n, X: leggi(A.position, 3), N: leggi(A.normal, 3), C: leggi(A._cloth, 4), co: leggi(A._cor, 4), si: leggi(A.skinIndex, 4), sw: leggi(A.skinWeight, 4), ix: ix.slice(), fine: geo.drawRange.count === Infinity ? ix.length : geo.drawRange.count, nomi, duri: duri.map(a => { const o = new Float32Array(a.count * 3); for (let i = 0; i < a.count; i++) { o[i * 3] = a.getX(i); o[i * 3 + 1] = a.getY(i); o[i * 3 + 2] = a.getZ(i); } return o; }) };
}
function lega_(geo, r) { if (!r) return geo.userData.stoffa = null; for (const g of tutteLe(geo)) { g.setAttribute('_pa', new BufferAttribute(r.pa, 4)); g.setAttribute('_pw', new BufferAttribute(r.pw, 4, true)); } return geo.userData.stoffa = r.S; }
// duri: posizioni delle maglie rigide portate sopra i vestiti (carichi, ganci, timbri): la stoffa che toccano resta ferma con loro
export function prepara(geo, nomi, duri) { if (geo.userData.stoffa !== undefined) return geo.userData.stoffa; const D = dati(geo, nomi, duri); return lega_(geo, D && cuci(D)); }
// lo stesso in un processo a parte, mentre il modello si carica: un corpo intero chiede duecento millisecondi e fermerebbe il gioco. Se il processo manca o tace, si fa qui
let sarto, conto = 0; const attesa = new Map;
export async function preparaPiano(geo, nomi, duri) {
  if (geo.userData.stoffa !== undefined) return; const D = dati(geo, nomi, duri); if (!D) return void lega_(geo, null);
  if (sarto === undefined) try { sarto = new Worker(new URL('./cucito.js', import.meta.url), { type: 'module' }); sarto.onmessage = e => { attesa.get(e.data.k)?.(e.data.r); attesa.delete(e.data.k); }; sarto.onerror = () => { sarto = null; for (const f of attesa.values()) f(null); attesa.clear(); }; } catch { sarto = null; }
  let r = null; if (sarto) { const k = ++conto; r = await new Promise(f => { attesa.set(k, f); sarto.postMessage({ k, D }, [D.X, D.N, D.C, D.co, D.si, D.sw, D.ix, ...D.duri].map(a => a.buffer)); setTimeout(() => { if (attesa.delete(k)) f(null); }, 8000); }); }
  if (geo.userData.stoffa === undefined) r ? lega_(geo, r) : prepara(geo, nomi, duri);
}
// Lati pronti per il calcolo: solo quelli che possono muoversi, coi pesi gia' fatti; la parte animata del lato si calcola una volta per quadro e non a ogni giro.
const lati = (A, B, L, r) => { const K = []; for (let e = 0; e < A.length; e++) if (r[A[e]] > 0 || r[B[e]] > 0) K.push(e); const n = K.length, q = { n, i: new Int32Array(n), j: new Int32Array(n), l: new Float64Array(n), p: new Float64Array(n), q: new Float64Array(n), b: new Float64Array(n * 3) }; K.forEach((e, k) => { const I = r[A[e]] > 0 ? 1 : 0, J = r[B[e]] > 0 ? 1 : 0; q.i[k] = A[e] * 3; q.j[k] = B[e] * 3; q.l[k] = L[e]; q.p[k] = I / (I + J); q.q[k] = J / (I + J); }); return q; };
function base(q, a, scala) { const { n, i, j, b } = q; q.s = scala; for (let e = 0, u = 0; e < n; e++, u += 3) { const s = i[e], t = j[e]; b[u] = a[t] - a[s]; b[u + 1] = a[t + 1] - a[s + 1]; b[u + 2] = a[t + 2] - a[s + 2]; } }
function lega(L, o, k) { const { n, i, j, l, p, q, b, s: scala } = L; for (let e = 0, u = 0; e < n; e++, u += 3) { const s = i[e], t = j[e], x = b[u] + o[t] - o[s], y = b[u + 1] + o[t + 1] - o[s + 1], z = b[u + 2] + o[t + 2] - o[s + 2], c = k * (1 - l[e] * scala / (Math.sqrt(x * x + y * y + z * z) || 1e-6)), P = c * p[e], Q = c * q[e]; o[s] += x * P; o[s + 1] += y * P; o[s + 2] += z * P; o[t] -= x * Q; o[t + 1] -= y * Q; o[t + 2] -= z * Q; } }
export class Stoffa {
  constructor(S) { const m = S.m; this.S = S; this.o = new Float64Array(m * 3); this.p = new Float64Array(m * 3); this.a = new Float64Array(m * 3); this.b = new Float64Array(m * 3); this.v = new Float64Array(m * 3); this.n = new Float64Array(m * 3); this.d = new Float32Array((m + 1) * 8); this.t = new DataTexture(this.d, m + 1, 2, RGBAFormat, FloatType); this.t.minFilter = this.t.magFilter = NearestFilter; this.t.needsUpdate = true; this.dt = 0; this.T = 0; this.vivo = true; this.fermo = false; this.h = 1 / 60; this.nuovo = true; this.giri = 4; this.E = lati(S.ea, S.eb, S.el, S.r); this.Y = lati(S.ba, S.bb, S.bl, S.r); }
  // chi e' lontano non si simula: i lembi tornano al posto in un quarto di secondo e poi non costa piu' nulla
  riposa() { if (this.fermo) return; const { o, d } = this, R = (this.S.m + 1) * 4; let x = 0; for (let i = 0, t = 0, u = 0; i < this.S.m; i++, t += 3, u += 4) { for (let k = 0; k < 3; k++) { const c = o[t + k] *= .82; x = Math.max(x, Math.abs(c)); d[u + k] = c; d[R + u + k] *= .82; } d[u + 3] *= .82; } if (x < 4e-4) { o.fill(0); d.fill(0); this.fermo = true; } this.nuovo = true; this.dt = 0; this.t.needsUpdate = true; }
  passo(M, Q, scala) { // M: matrici delle ossa, Q: loro quaternioni (gli stessi dello shader)
    if (!this.vivo) return this.riposa(); if (this.meta && this.dt < .03 && !this.nuovo && !this.saltato) { this.saltato = true; return; } this.saltato = false; /* gli altri si calcolano un quadro si' e uno no: lo scostamento e' rispetto alla posa, quindi nulla scatta */ this.fermo = false; const S = this.S, m = S.m, { o, p, a, b, v, n } = this; let h = this.dt; this.dt = 0; if (h < 1e-4 && !this.nuovo) return; const lungo = h > .12; h = Math.max(.004, Math.min(.034, h)); const ora = this.T = (this.T + h) % 628.318;
    for (let i = 0, t = 0, u = 0; i < m; i++, t += 3, u += 4) { // posa animata: stessa formula di src/skin.js
      const cx = S.c[t], cy = S.c[t + 1], cz = S.c[t + 2]; let kx = 0, ky = 0, kz = 0, qx = 0, qy = 0, qz = 0, qw = 0; const z = S.j[u] * 4;
      for (let k = 0; k < 4; k++) { let w = S.w[u + k]; if (!w) continue; const j = S.j[u + k], e = j * 16, f = j * 4, q0 = Q[f], q1 = Q[f + 1], q2 = Q[f + 2], q3 = Q[f + 3]; kx += w * (M[e] * cx + M[e + 4] * cy + M[e + 8] * cz + M[e + 12]); ky += w * (M[e + 1] * cx + M[e + 5] * cy + M[e + 9] * cz + M[e + 13]); kz += w * (M[e + 2] * cx + M[e + 6] * cy + M[e + 10] * cz + M[e + 14]); if (k && q0 * Q[z] + q1 * Q[z + 1] + q2 * Q[z + 2] + q3 * Q[z + 3] < 0) w = -w; qx += w * q0; qy += w * q1; qz += w * q2; qw += w * q3; }
      const l = 1 / (Math.sqrt(qx * qx + qy * qy + qz * qz + qw * qw) || 1); qx *= l; qy *= l; qz *= l; qw *= l; const x = S.x[t] - cx, y = S.x[t + 1] - cy, w = S.x[t + 2] - cz; let ax = 2 * (qy * w - qz * y), ay = 2 * (qz * x - qx * w), az = 2 * (qx * y - qy * x);
      b[t] = a[t]; b[t + 1] = a[t + 1]; b[t + 2] = a[t + 2]; a[t] = kx + (x + qw * ax + qy * az - qz * ay) * scala; a[t + 1] = ky + (y + qw * ay + qz * ax - qx * az) * scala; a[t + 2] = kz + (w + qw * az + qx * ay - qy * ax) * scala;
      const nx = S.n[t], ny = S.n[t + 1], nz = S.n[t + 2]; ax = 2 * (qy * nz - qz * ny); ay = 2 * (qz * nx - qx * nz); az = 2 * (qx * ny - qy * nx); n[t] = nx + qw * ax + qy * az - qz * ay; n[t + 1] = ny + qw * ay + qz * ax - qx * az; n[t + 2] = nz + qw * az + qx * ay - qy * ax;
      // forze: peso rispetto a come il capo cade a riposo (gia' modellato), aria contro il verso di marcia, inerzia
      const gx = 2 * (qx * qy - qw * qz), gy = 1 - 2 * (qx * qx + qz * qz), gz = 2 * (qy * qz + qw * qx); let ux = (a[t] - b[t]) / h, uy = (a[t + 1] - b[t + 1]) / h, uz = (a[t + 2] - b[t + 2]) / h; if (this.nuovo || lungo || ux * ux + uy * uy + uz * uz > 400) { ux = uy = uz = 0; v[t] = v[t + 1] = v[t + 2] = 0; p[t] = o[t]; p[t + 1] = o[t + 1]; p[t + 2] = o[t + 2]; }
      // l'aria spinge dove il panno le da' la faccia e lo fa fremere quando si corre; il peso cresce con quanto il capo e' largo
      const lim = c => c > 70 ? 70 : c < -70 ? -70 : c, G = S.g[i], ve = Math.sqrt(ux * ux + uy * uy + uz * uz), W = -(ux * n[t] + uy * n[t + 1] + uz * n[t + 2]) * 1.5 + (ve > .6 ? Math.min(5, ve - .6) * .9 * (Math.sin(ora * 13 + S.x[t] * 21 + S.x[t + 1] * 15) + .6 * Math.sin(ora * 21 - S.x[t + 1] * 27 + S.x[t + 2] * 19)) : 0), fx = -lim((ux - v[t]) / h) * .62 - ux * .7 + n[t] * W + gx * G, fy = -lim((uy - v[t + 1]) / h) * .62 - uy * .7 + n[t + 1] * W + (gy - 1) * G, fz = -lim((uz - v[t + 2]) / h) * .62 - uz * .7 + n[t + 2] * W + gz * G; v[t] = ux; v[t + 1] = uy; v[t + 2] = uz;
      if (!S.r[i]) continue; const inerzia = S.r[i] / (S.r[i] + S.t[i]); /* lo scorrimento serve al tiro, non a far ballare il capo */ const ra = (S.r[i] + S.t[i]) * scala, D = Math.exp(-S.s[i] * h) * h / this.h, h2 = h * h, K = S.k[i] * (1 + 1.8 * (o[t] * o[t] + o[t + 1] * o[t + 1] + o[t + 2] * o[t + 2]) / (ra * ra)); const lento = Math.min(1, .3 / (K * h2)); /* a passo lungo la molla non supera il bersaglio */ /* vicino al limite la molla si irrigidisce: il lembo rallenta, non sbatte */ for (let k = 0; k < 3; k++) { const c = o[t + k], f = (k == 0 ? fx : k == 1 ? fy : fz) * inerzia; o[t + k] = c + (c - p[t + k]) * D + (f - K * c) * h2 * lento; p[t + k] = c; } }
    this.h = h; this.nuovo = false;
    const { E: tesi, Y: piegati } = this; base(tesi, a, scala); base(piegati, a, scala);
    const tieni = () => { for (let i = 0, t = 0; i < m; i++, t += 3) { const r = S.r[i] * scala; if (!r) { o[t] = o[t + 1] = o[t + 2] = 0; continue; } const d = o[t] * n[t] + o[t + 1] * n[t + 1] + o[t + 2] * n[t + 2], z = -S.z[i] * scala - d; if (z > 0) { o[t] += n[t] * z; o[t + 1] += n[t + 1] * z; o[t + 2] += n[t + 2] * z; } const gs = S.t[i] * scala; if (gs > 0) { /* vicino ai giunti: in fuori resta entro il gioco, lungo il corpo scorre */ let e = o[t] * n[t] + o[t + 1] * n[t + 1] + o[t + 2] * n[t + 2]; const x = o[t] - n[t] * e, y = o[t + 1] - n[t + 1] * e, w = o[t + 2] - n[t + 2] * e, s = Math.sqrt(x * x + y * y + w * w), k = s > r + gs ? (r + gs) / s : 1; if (e > r) e = r; o[t] = x * k + n[t] * e; o[t + 1] = y * k + n[t + 1] * e; o[t + 2] = w * k + n[t + 2] * e; continue; } const l = Math.sqrt(o[t] * o[t] + o[t + 1] * o[t + 1] + o[t + 2] * o[t + 2]); if (l > r) { const k = r / l; o[t] *= k; o[t + 1] *= k; o[t + 2] *= k; } } };
    for (let g = 0; g < this.giri; g++) { lega(tesi, o, .75); if (!(g & 1)) lega(piegati, o, .34); tieni(); } // la flessione e' morbida: un giro si' e uno no, col doppio della forza
    // scostamento, normale piegata dalla pendenza, compressione della stoffa (le pieghe si accentuano dove si raccoglie)
    const T = this.d, R = (m + 1) * 4; for (let i = 0, t = 0, u = 0; i < m; i++, t += 3, u += 4) { T[u] = o[t]; T[u + 1] = o[t + 1]; T[u + 2] = o[t + 2]; T[u + 3] = 0; T[R + u] = T[R + u + 1] = T[R + u + 2] = 0; }
    for (let e = 0; e < S.ea.length; e++) { const i = S.ea[e], j = S.eb[e], s = i * 3, t = j * 3, x = a[t] - a[s], y = a[t + 1] - a[s + 1], z = a[t + 2] - a[s + 2], d2 = x * x + y * y + z * z || 1e-6, hh = (o[t] - o[s]) * (n[t] + n[s]) + (o[t + 1] - o[s + 1]) * (n[t + 1] + n[s + 1]) + (o[t + 2] - o[s + 2]) * (n[t + 2] + n[s + 2]), g = -hh / d2, c = 1 - Math.sqrt(d2) / (S.el[e] * scala), A = i * 4, B = j * 4, p1 = 1 / S.gr[i], p2 = 1 / S.gr[j]; T[A + 3] += c * p1; T[B + 3] += c * p2; T[R + A] += x * g * p1; T[R + A + 1] += y * g * p1; T[R + A + 2] += z * g * p1; T[R + B] += x * g * p2; T[R + B + 1] += y * g * p2; T[R + B + 2] += z * g * p2; }
    for (let i = 0, u = R; i < m; i++, u += 4) { const l = Math.sqrt(T[u] * T[u] + T[u + 1] * T[u + 1] + T[u + 2] * T[u + 2]), k = .55 / (1 + l); T[u] *= k; T[u + 1] *= k; T[u + 2] *= k; } // onde larghe e basse: la luce non deve mai scavare solchi
    this.t.needsUpdate = true;
  }
  butta() { this.t.dispose(); }
}
