// Stoffa simulata: una rete rada di punti sopra la pelle animata, dopo "Wrinkle Meshes" (Mueller e Chentanez 2010).
// Ogni punto tiene uno scostamento dalla posa animata: inerzia, aria, peso, lati che non si allungano. Una distanza massima e un limite verso il corpo impediscono strappi e compenetrazioni.
// La maglia fitta segue i quattro punti piu' vicini (texture letta nel vertex shader), normali comprese.
import { ipo } from './mate.js';
import { DataTexture, RGBAFormat, FloatType, NearestFilter, BufferAttribute } from 'three';
const PASSO = .034, ss = (a, b, x) => { x = Math.max(0, Math.min(1, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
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
// Quanto puo' staccarsi la stoffa (metri): poco dove il corpo la tende, di piu' su pancia, gomiti e polpacci
function gioco(tipo, y, ossa) {
  const b = n => ossa[n] ?? 0; if (tipo == 2) return .013 * b('thigh') + .021 * b('calf') + .021 * b('foot') + .006 * b('pelvis');
  const br = b('upperarm') + b('lowerarm') + b('hand'); return (1 - br) * (.024 - .019 * ss(1.18, 1.42, y)) + .017 * b('upperarm') + .021 * (b('lowerarm') + b('hand'));
}
export function prepara(geo, nomi) {
  if (geo.userData.stoffa !== undefined) return geo.userData.stoffa; const A = geo.attributes, n = A.position.count; geo.userData.stoffa = null; if (!A._cloth || !A._cor || !A.skinIndex) return null;
  const leggi = (a, k) => { const o = new Float32Array(n * k), g = ['getX', 'getY', 'getZ', 'getW']; for (let i = 0; i < n; i++) for (let q = 0; q < k; q++) o[i * k + q] = a[g[q]](i); return o; };
  const X = leggi(A.position, 3), N = leggi(A.normal, 3), C = leggi(A._cloth, 4), tipo = new Uint8Array(n); for (let i = 0; i < n; i++) { const f = Math.floor(C[i * 4 + 1] * 255 / 60 + .5); tipo[i] = f == 1 || f == 2 ? f : 0; }
  const lod = geo.userData.lod ?? [geo], ix = geo.index.array, fine = geo.drawRange.count === Infinity ? ix.length : geo.drawRange.count;
  // vertici doppi sulle cuciture dell'immagine: uno solo
  const U = new Int32Array(n), H = new Map; for (let i = 0; i < n; i++) { const k = tipo[i] + ',' + Math.round(X[i * 3] * 2e4) + ',' + Math.round(X[i * 3 + 1] * 2e4) + ',' + Math.round(X[i * 3 + 2] * 2e4); const j = H.get(k); if (j === undefined) { H.set(k, i); U[i] = i; } else U[i] = j; }
  const V = Array(n), lati = new Map; for (let t = 0; t < fine; t += 3) { const q = [U[ix[t]], U[ix[t + 1]], U[ix[t + 2]]]; if (!tipo[q[0]] || tipo[q[0]] != tipo[q[1]] || tipo[q[0]] != tipo[q[2]]) continue; for (let k = 0; k < 3; k++) { const a = q[k], b = q[(k + 1) % 3]; if (a == b) continue; (V[a] ??= new Set).add(b); (V[b] ??= new Set).add(a); const c = a < b ? a * n + b : b * n + a; lati.set(c, (lati.get(c) ?? 0) + 1); } }
  const D = (a, b) => ipo(X[a * 3] - X[b * 3], X[a * 3 + 1] - X[b * 3 + 1], X[a * 3 + 2] - X[b * 3 + 2]);
  // semi sparsi ad almeno un passo l'uno dall'altro, sullo stesso verso della stoffa
  const G = new Map, cella = v => Math.floor(v / PASSO), P = []; for (let s = 0; s < 7; s++) for (let i = s; i < n; i += 7) { if (!V[i]) continue; const cx = cella(X[i * 3]), cy = cella(X[i * 3 + 1]), cz = cella(X[i * 3 + 2]); let ok = true; for (let a = -1; a < 2 && ok; a++) for (let b = -1; b < 2 && ok; b++) for (let c = -1; c < 2 && ok; c++) { const L = G.get((cx + a) + ',' + (cy + b) + ',' + (cz + c)); if (L) for (const j of L) if (tipo[j] == tipo[i] && N[i * 3] * N[j * 3] + N[i * 3 + 1] * N[j * 3 + 1] + N[i * 3 + 2] * N[j * 3 + 2] > -.2 && D(i, j) < PASSO) { ok = false; break; } } if (!ok) continue; const k = cx + ',' + cy + ',' + cz; (G.get(k) ?? G.set(k, []).get(k)).push(i); P.push(i); }
  const m = P.length; if (m < 40) return null;
  const onda = semi => { const d = new Float32Array(n).fill(1e9), r = new Int32Array(n).fill(-1); let F = []; semi.forEach((i, k) => { d[i] = 0; r[i] = k; F.push(i); }); while (F.length) { const Z = new Set; for (const i of F) for (const j of V[i] ?? []) { const e = d[i] + D(i, j); if (e < d[j] - 1e-7) { d[j] = e; r[j] = r[i]; Z.add(j); } } F = [...Z]; } return [d, r]; };
  const [, reg] = onda(P), bordo = new Set; for (const [c, k] of lati) if (k == 1) { bordo.add(c % n); bordo.add(Math.floor(c / n)); } const [db] = onda([...bordo]);
  const vic = Array.from({ length: m }, () => new Set); for (const c of lati.keys()) { const a = reg[c % n], b = reg[Math.floor(c / n)]; if (a >= 0 && b >= 0 && a != b) { vic[a].add(b); vic[b].add(a); } }
  const dp = (a, b) => D(P[a], P[b]), L = [], W = []; for (let a = 0; a < m; a++) { for (const b of vic[a]) if (b > a) L.push([a, b, dp(a, b)]); for (const b of vic[a]) { let mi = -1, md = PASSO * 1.75; for (const c of vic[b]) if (c > a && !vic[a].has(c)) { const d = dp(a, c); if (d > md) { md = d; mi = c; } } if (mi >= 0) W.push([a, mi, md]); } }
  // legame di ogni vertice coi quattro punti piu' vicini della sua zona
  const pa = new Uint16Array(n * 4), pw = new Uint8Array(n * 4), T = []; for (let i = 0; i < n; i++) { const r = reg[U[i]]; if (r < 0) { pa.fill(m, i * 4, i * 4 + 4); continue; } T.length = 0; T.push([D(i, P[r]), r]); for (const b of vic[r]) T.push([D(i, P[b]), b]); T.sort((a, b) => a[0] - b[0]); const far = (T[4] ?? T[T.length - 1])[0] * 1.02 + 1e-5; let s = 0; const w = [0, 0, 0, 0]; for (let q = 0; q < 4 && q < T.length; q++) { w[q] = Math.max(0, 1 - T[q][0] / far) ** 2; s += w[q]; } let tot = 0; for (let q = 0; q < 4; q++) { pa[i * 4 + q] = T[q]?.[1] ?? m; const b = q ? Math.round(w[q] / s * 255) : 0; pw[i * 4 + q] = b; tot += b; } pw[i * 4] = Math.max(0, 255 - tot); }
  for (const g of lod) { g.setAttribute('_pa', new BufferAttribute(pa, 4)); g.setAttribute('_pw', new BufferAttribute(pw, 4, true)); }
  const si = leggi(A.skinIndex, 4), sw = leggi(A.skinWeight, 4), co = leggi(A._cor, 4), S = { m, x: new Float32Array(m * 3), n: new Float32Array(m * 3), c: new Float32Array(m * 3), j: new Uint8Array(m * 4), w: new Float32Array(m * 4), r: new Float32Array(m), ea: Uint16Array.from(L, l => l[0]), eb: Uint16Array.from(L, l => l[1]), el: Float32Array.from(L, l => l[2]), ba: Uint16Array.from(W, l => l[0]), bb: Uint16Array.from(W, l => l[1]), bl: Float32Array.from(W, l => l[2]), gr: new Float32Array(m) };
  for (let k = 0; k < m; k++) { const i = P[k], o = {}; let s = 0; for (let q = 0; q < 4; q++) s += sw[i * 4 + q]; for (let q = 0; q < 3; q++) { S.x[k * 3 + q] = X[i * 3 + q]; S.n[k * 3 + q] = N[i * 3 + q]; S.c[k * 3 + q] = co[i * 4 + 3] > .5 ? X[i * 3 + q] : co[i * 4 + q] * 2.5; } for (let q = 0; q < 4; q++) { S.j[k * 4 + q] = si[i * 4 + q]; const w = S.w[k * 4 + q] = sw[i * 4 + q] / s, b = (nomi[si[i * 4 + q]] ?? '').split('_')[0]; o[b] = (o[b] ?? 0) + w; } S.r[k] = gioco(tipo[i], X[i * 3 + 1], o) * ss(.004, .075, db[i]); }
  for (let e = 0; e < S.ea.length; e++) { S.gr[S.ea[e]]++; S.gr[S.eb[e]]++; }
  return geo.userData.stoffa = S;
}
// Lati pronti per il calcolo: solo quelli che possono muoversi, coi pesi gia' fatti; la parte animata del lato si calcola una volta per quadro e non a ogni giro.
const lati = (A, B, L, r) => { const K = []; for (let e = 0; e < A.length; e++) if (r[A[e]] > 0 || r[B[e]] > 0) K.push(e); const n = K.length, q = { n, i: new Int32Array(n), j: new Int32Array(n), l: new Float64Array(n), p: new Float64Array(n), q: new Float64Array(n), b: new Float64Array(n * 3) }; K.forEach((e, k) => { const I = r[A[e]] > 0 ? 1 : 0, J = r[B[e]] > 0 ? 1 : 0; q.i[k] = A[e] * 3; q.j[k] = B[e] * 3; q.l[k] = L[e]; q.p[k] = I / (I + J); q.q[k] = J / (I + J); }); return q; };
function base(q, a, scala) { const { n, i, j, b } = q; q.s = scala; for (let e = 0, u = 0; e < n; e++, u += 3) { const s = i[e], t = j[e]; b[u] = a[t] - a[s]; b[u + 1] = a[t + 1] - a[s + 1]; b[u + 2] = a[t + 2] - a[s + 2]; } }
function lega(L, o, k) { const { n, i, j, l, p, q, b, s: scala } = L; for (let e = 0, u = 0; e < n; e++, u += 3) { const s = i[e], t = j[e], x = b[u] + o[t] - o[s], y = b[u + 1] + o[t + 1] - o[s + 1], z = b[u + 2] + o[t + 2] - o[s + 2], c = k * (1 - l[e] * scala / (Math.sqrt(x * x + y * y + z * z) || 1e-6)), P = c * p[e], Q = c * q[e]; o[s] += x * P; o[s + 1] += y * P; o[s + 2] += z * P; o[t] -= x * Q; o[t + 1] -= y * Q; o[t + 2] -= z * Q; } }
export class Stoffa {
  constructor(S) { const m = S.m; this.S = S; this.o = new Float64Array(m * 3); this.p = new Float64Array(m * 3); this.a = new Float64Array(m * 3); this.b = new Float64Array(m * 3); this.v = new Float64Array(m * 3); this.n = new Float64Array(m * 3); this.d = new Float32Array((m + 1) * 8); this.t = new DataTexture(this.d, m + 1, 2, RGBAFormat, FloatType); this.t.minFilter = this.t.magFilter = NearestFilter; this.t.needsUpdate = true; this.dt = 0; this.h = 1 / 60; this.nuovo = true; this.giri = 4; this.E = lati(S.ea, S.eb, S.el, S.r); this.Y = lati(S.ba, S.bb, S.bl, S.r); }
  passo(M, Q, scala) { // M: matrici delle ossa, Q: loro quaternioni (gli stessi dello shader)
    const S = this.S, m = S.m, { o, p, a, b, v, n } = this; let h = this.dt; this.dt = 0; if (h < 1e-4 && !this.nuovo) return; const lungo = h > .12; h = Math.max(.004, Math.min(.034, h));
    for (let i = 0, t = 0, u = 0; i < m; i++, t += 3, u += 4) { // posa animata: stessa formula di src/skin.js
      const cx = S.c[t], cy = S.c[t + 1], cz = S.c[t + 2]; let kx = 0, ky = 0, kz = 0, qx = 0, qy = 0, qz = 0, qw = 0; const z = S.j[u] * 4;
      for (let k = 0; k < 4; k++) { let w = S.w[u + k]; if (!w) continue; const j = S.j[u + k], e = j * 16, f = j * 4, q0 = Q[f], q1 = Q[f + 1], q2 = Q[f + 2], q3 = Q[f + 3]; kx += w * (M[e] * cx + M[e + 4] * cy + M[e + 8] * cz + M[e + 12]); ky += w * (M[e + 1] * cx + M[e + 5] * cy + M[e + 9] * cz + M[e + 13]); kz += w * (M[e + 2] * cx + M[e + 6] * cy + M[e + 10] * cz + M[e + 14]); if (k && q0 * Q[z] + q1 * Q[z + 1] + q2 * Q[z + 2] + q3 * Q[z + 3] < 0) w = -w; qx += w * q0; qy += w * q1; qz += w * q2; qw += w * q3; }
      const l = 1 / (Math.sqrt(qx * qx + qy * qy + qz * qz + qw * qw) || 1); qx *= l; qy *= l; qz *= l; qw *= l; const x = S.x[t] - cx, y = S.x[t + 1] - cy, w = S.x[t + 2] - cz; let ax = 2 * (qy * w - qz * y), ay = 2 * (qz * x - qx * w), az = 2 * (qx * y - qy * x);
      b[t] = a[t]; b[t + 1] = a[t + 1]; b[t + 2] = a[t + 2]; a[t] = kx + (x + qw * ax + qy * az - qz * ay) * scala; a[t + 1] = ky + (y + qw * ay + qz * ax - qx * az) * scala; a[t + 2] = kz + (w + qw * az + qx * ay - qy * ax) * scala;
      const nx = S.n[t], ny = S.n[t + 1], nz = S.n[t + 2]; ax = 2 * (qy * nz - qz * ny); ay = 2 * (qz * nx - qx * nz); az = 2 * (qx * ny - qy * nx); n[t] = nx + qw * ax + qy * az - qz * ay; n[t + 1] = ny + qw * ay + qz * ax - qx * az; n[t + 2] = nz + qw * az + qx * ay - qy * ax;
      // forze: peso rispetto a come il capo cade a riposo (gia' modellato), aria contro il verso di marcia, inerzia
      const gx = 2 * (qx * qy - qw * qz), gy = 1 - 2 * (qx * qx + qz * qz), gz = 2 * (qy * qz + qw * qx); let ux = (a[t] - b[t]) / h, uy = (a[t + 1] - b[t + 1]) / h, uz = (a[t + 2] - b[t + 2]) / h; if (this.nuovo || lungo || ux * ux + uy * uy + uz * uz > 400) { ux = uy = uz = 0; v[t] = v[t + 1] = v[t + 2] = 0; p[t] = o[t]; p[t + 1] = o[t + 1]; p[t + 2] = o[t + 2]; }
      const lim = c => c > 70 ? 70 : c < -70 ? -70 : c, fx = -lim((ux - v[t]) / h) * .55 - ux * .85 + gx * 6, fy = -lim((uy - v[t + 1]) / h) * .55 - uy * .85 + (gy - 1) * 6, fz = -lim((uz - v[t + 2]) / h) * .55 - uz * .85 + gz * 6; v[t] = ux; v[t + 1] = uy; v[t + 2] = uz;
      if (!S.r[i]) continue; const D = Math.exp(-6.5 * h) * h / this.h, h2 = h * h, K = 190; for (let k = 0; k < 3; k++) { const c = o[t + k], f = k == 0 ? fx : k == 1 ? fy : fz; o[t + k] = c + (c - p[t + k]) * D + (f - K * c) * h2; p[t + k] = c; } }
    this.h = h; this.nuovo = false;
    const { E: tesi, Y: piegati } = this; base(tesi, a, scala); base(piegati, a, scala);
    const tieni = () => { for (let i = 0, t = 0; i < m; i++, t += 3) { const r = S.r[i] * scala; if (!r) { o[t] = o[t + 1] = o[t + 2] = 0; continue; } const d = o[t] * n[t] + o[t + 1] * n[t + 1] + o[t + 2] * n[t + 2], z = -.22 * r - d; if (z > 0) { o[t] += n[t] * z; o[t + 1] += n[t + 1] * z; o[t + 2] += n[t + 2] * z; } const l = Math.sqrt(o[t] * o[t] + o[t + 1] * o[t + 1] + o[t + 2] * o[t + 2]); if (l > r) { const k = r / l; o[t] *= k; o[t + 1] *= k; o[t + 2] *= k; } } };
    for (let g = 0; g < this.giri; g++) { lega(tesi, o, .75); if (!(g & 1)) lega(piegati, o, .23); tieni(); } // la flessione e' morbida: un giro si' e uno no, col doppio della forza
    // scostamento, normale piegata dalla pendenza, compressione della stoffa (le pieghe si accentuano dove si raccoglie)
    const T = this.d, R = (m + 1) * 4; for (let i = 0, t = 0, u = 0; i < m; i++, t += 3, u += 4) { T[u] = o[t]; T[u + 1] = o[t + 1]; T[u + 2] = o[t + 2]; T[u + 3] = 0; T[R + u] = T[R + u + 1] = T[R + u + 2] = 0; }
    for (let e = 0; e < S.ea.length; e++) { const i = S.ea[e], j = S.eb[e], s = i * 3, t = j * 3, x = a[t] - a[s], y = a[t + 1] - a[s + 1], z = a[t + 2] - a[s + 2], d2 = x * x + y * y + z * z || 1e-6, hh = (o[t] - o[s]) * (n[t] + n[s]) + (o[t + 1] - o[s + 1]) * (n[t + 1] + n[s + 1]) + (o[t + 2] - o[s + 2]) * (n[t + 2] + n[s + 2]), g = -hh / d2, c = 1 - Math.sqrt(d2) / (S.el[e] * scala), A = i * 4, B = j * 4, p1 = 1 / S.gr[i], p2 = 1 / S.gr[j]; T[A + 3] += c * p1; T[B + 3] += c * p2; T[R + A] += x * g * p1; T[R + A + 1] += y * g * p1; T[R + A + 2] += z * g * p1; T[R + B] += x * g * p2; T[R + B + 1] += y * g * p2; T[R + B + 2] += z * g * p2; }
    this.t.needsUpdate = true;
  }
  butta() { this.t.dispose(); }
}
