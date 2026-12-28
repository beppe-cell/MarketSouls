// Numeri di maglie messi in fila: ogni dato diventa la differenza dal precedente, spezzata in byte dello stesso peso, cosi' gzip li stringe a meta'. Li scrive tools/pubblica.mjs, li rilegge scarica.js nel browser.
// Il file rifatto e' identico all'originale, tranne le posizioni (arrotondate a 1/32768 di metro) e il vertice da cui parte ogni triangolo.
// Pezzi: [tipo, inizio, quanti, componenti, byte, passo, riferimento]. tipo: 0 copia, 1 interi, 2 posizioni, 3 centri di rotazione (come scarto dalla posizione), 4 triangoli
import { MeshoptDecoder } from '../node_modules/meshoptimizer/meshopt_decoder_reference.js';
const Q = 32768, COR = 32767 / 2.5, VISTA = { 1: Uint8Array, 2: Uint16Array, 4: Uint32Array };
export const MAGIA = 0x3153534d; // MSS1
export const lungo = ([t, , n, c, b, , , l]) => t == 2 ? n * c * 3 : t == 0 || t == 4 ? l : n * c * b;
export function sciogli(buf) {
  const D = new DataView(buf), h = D.getUint32(4, true), J = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 8, h))), src = new Uint8Array(buf, 8 + h), out = new ArrayBuffer(J.n), u8 = new Uint8Array(out), pos = {}; let s = 0;
  for (const g of J.p) { const [t, o, n, c, b, passo, rif] = g, L = lungo(g);
    if (t == 0) u8.set(src.subarray(s, s + L), o);
    else if (t == 4) { const x = new Uint8Array(n * b); MeshoptDecoder.decodeIndexBuffer(x, n, b, src.subarray(s, s + L)); u8.set(x, o); }
    else if (t == 2) { const F = new Float32Array(out, o, ((n - 1) * passo >> 2) + c), P = pos[o] = new Int32Array(n * c), k = passo >> 2; for (let a = 0; a < c; a++) { let v = 0, p = s + a * 3 * n; for (let i = 0; i < n; i++, p++) { const z = src[p] | src[p + n] << 8 | src[p + 2 * n] << 16; v += (z >>> 1) ^ -(z & 1); P[i * c + a] = v; F[i * k + a] = v / Q; } } }
    else { const T = VISTA[b], A = new T(out, o, (n - 1) * passo / b + c), k = passo / b, P = t == 3 ? pos[rif] : null; for (let a = 0; a < c; a++) { const p0 = s + a * b * n, R = P && a < 3; let v = 0; for (let i = 0, p = p0; i < n; i++, p++) { let z = src[p]; if (b > 1) z |= src[p + n] << 8; if (b > 2) z |= src[p + 2 * n] << 16 | src[p + 3 * n] << 24; const d = (z >>> 1) ^ -(z & 1); v = R ? Math.round(P[i * 3 + a] / Q * COR) + d : v + d; A[i * k + a] = v; } } }
    s += L; }
  return out;
}
export function intreccia(orig, pezzi, indici) { // indici: codifica dei triangoli, solo in fase di pubblicazione
  const L = orig.byteLength, u8 = new Uint8Array(orig.buffer, orig.byteOffset, L), dv = new DataView(orig.buffer, orig.byteOffset, L), leggi = (o, b) => b == 1 ? dv.getUint8(o) : b == 2 ? dv.getUint16(o, true) : dv.getUint32(o, true), preso = new Uint8Array(L), P = [], X = [];
  for (const g of pezzi) { const [t, o, n, c, b, passo, rif] = g; for (let i = 0; i < n; i++) preso.fill(1, o + i * passo, o + i * passo + c * b); let x;
    if (t == 4) { const I = new Uint32Array(n); for (let i = 0; i < n; i++) I[i] = leggi(o + i * b, b); x = indici(I); }
    else { const by = t == 2 ? 3 : b; x = new Uint8Array(n * c * by); for (let a = 0; a < c; a++) { let v = 0; for (let i = 0; i < n; i++) { const q = o + i * passo + a * b; let w, d; if (t == 2) { w = Math.round(dv.getFloat32(q, true) * Q); d = w - v; } else { w = leggi(q, b); if (t == 3 && a < 3) { v = Math.round(Math.round(dv.getFloat32(rif + i * g[7] + a * 4, true) * Q) / Q * COR); w = w << 16 >> 16; } d = w - v; d = b == 1 ? d << 24 >> 24 : b == 2 ? d << 16 >> 16 : d | 0; } v = w; const z = (d << 1) ^ (d >> 31); if (t == 2 && z >>> 24) throw Error('posizione fuori misura'); for (let k = 0; k < by; k++) x[(a * by + k) * n + i] = z >>> (8 * k); } } }
    P.push([t, o, n, c, b, passo, rif ?? 0, x.length]); X.push(x); }
  for (let i = 0; i < L;) { if (preso[i]) { i++; continue; } let j = i, vuoti = 0; while (j < L && !preso[j]) vuoti += !u8[j++]; if (vuoti < j - i) { P.push([0, i, 1, 1, 1, 1, 0, j - i]); X.push(u8.slice(i, j)); } i = j; } // i riempitivi a zero non si scrivono
  const J = new TextEncoder().encode(JSON.stringify({ n: L, p: P })), h = J.length + (4 - (J.length + 8) % 4) % 4, out = new Uint8Array(8 + h + X.reduce((a, x) => a + x.length, 0)), od = new DataView(out.buffer); od.setUint32(0, MAGIA, true); od.setUint32(4, h, true); out.fill(32, 8, 8 + h); out.set(J, 8); let s = 8 + h; for (const x of X) { out.set(x, s); s += x.length; } return out;
}
