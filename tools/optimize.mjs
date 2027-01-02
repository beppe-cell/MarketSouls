// Alleggerisce i GLB prodotti da Blender. Gonne, falde e zone che si piegano (peso diviso fra piu' ossa) restano fitte: coi triangoli grandi si spezzerebbero nel movimento.
// Uso: node tools/optimize.mjs [nomi...]
import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { weld, prune, reorder } from '@gltf-transform/functions'; import { MeshoptSimplifier, MeshoptEncoder } from 'meshoptimizer';
import fs from 'node:fs'; await MeshoptSimplifier.ready; await MeshoptEncoder.ready;
// Triangoli da vicino; LOD: quota per le due versioni da lontano, che usano gli stessi vertici (src/lod.js).
const T = { tobia: 125000, direttore: 84000, wanda: 84000, nando: 76000, ivo: 62000, ornella: 64000, righetti: 60000,  mezzena: 2900, mezzena_garza: 2900 }, BASE = 50000, LOD = [.36, .11], SRC = process.env.SRC || 'assets/hi', DST = process.env.DST || 'assets';
// Oggetti in mano: niente originale in assets/hi, si aggiungono solo le versioni da lontano. Uso: SRC=assets node tools/optimize.mjs bastone cestino ...
const OGGETTI = ['bastone', 'cestino', 'deambulatore', 'spazzolone', 'taglierino', 'carrello', 'mannaia', 'timbro', 'penna', 'baguette', 'timone', 'ombrello', 'merluzzo', 'megafono', 'formaggio', 'prezzatrice', 'coperchio'];
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS); const names = process.argv.slice(2).length ? process.argv.slice(2) : fs.readdirSync(SRC).map(f => f.replace('.glb', ''));
// Centri di rotazione per src/skin.js: media dei triangoli con pesi simili, vertice per vertice.
const COR = 2.5, NB = 64;
function centri(d, p) {
  const get = s => p.getAttribute(s), P = get('POSITION'), J = get('JOINTS_0'), W = get('WEIGHTS_0'), k = P.getCount(), ix = p.getIndices().getArray(), w = new Float32Array(k * NB), pos = new Float32Array(k * 3), e = [], f = [];
  for (let i = 0; i < k; i++) { P.getElement(i, e); pos.set(e.slice(0, 3), i * 3); J.getElement(i, e); W.getElement(i, f); const s = f[0] + f[1] + f[2] + f[3]; for (let q = 0; q < 4; q++) w[i * NB + e[q]] += f[q] / s; }
  const G = new Map; // triangoli raggruppati per pesi quasi uguali
  for (let t = 0; t < ix.length; t += 3) { const [a, b, c] = [ix[t], ix[t + 1], ix[t + 2]], u = [0, 1, 2].map(q => pos[b * 3 + q] - pos[a * 3 + q]), v = [0, 1, 2].map(q => pos[c * 3 + q] - pos[a * 3 + q]), A = Math.hypot(u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]); if (A < 1e-10) continue;
    const z = new Float32Array(NB); let key = '', n = 0; for (let q = 0; q < NB; q++) { z[q] = (w[a * NB + q] + w[b * NB + q] + w[c * NB + q]) / 3; if (z[q] > .004) { n++; key += q + ':' + Math.round(z[q] * 40) + ','; } } if (n < 2) continue;
    let g = G.get(key); if (!g) G.set(key, g = { z: new Float32Array(NB), A: 0, c: [0, 0, 0] }); g.A += A; for (let q = 0; q < NB; q++) g.z[q] += z[q] * A; for (let q = 0; q < 3; q++) g.c[q] += A * (pos[a * 3 + q] + pos[b * 3 + q] + pos[c * 3 + q]) / 3; }
  const L = [...G.values()].map(g => ({ z: g.z.map(x => x / g.A), A: g.A, c: g.c.map(x => x / g.A) })), out = new Int16Array(k * 4); let n = 0;
  for (let i = 0; i < k; i++) { const b = []; for (let q = 0; q < NB; q++) if (w[i * NB + q] > .004) b.push(q); let s = 0, c = [0, 0, 0];
    if (b.length > 1) for (const g of L) { let r = 0; for (let x = 0; x < b.length; x++) { const zx = g.z[b[x]]; if (!zx) continue; for (let y = x + 1; y < b.length; y++) { const zy = g.z[b[y]]; if (!zy) continue; const wx = w[i * NB + b[x]], wy = w[i * NB + b[y]], h = wx * zy - wy * zx; r += wx * wy * zx * zy * Math.exp(-h * h / .01); } } if (r) { r *= g.A; s += r; for (let q = 0; q < 3; q++) c[q] += r * g.c[q]; } }
    if (s > 1e-14) { c = c.map(x => x / s); n++; } else c = [0, 1, 2].map(q => pos[i * 3 + q]); for (let q = 0; q < 3; q++) out[i * 4 + q] = Math.round(c[q] / COR * 32767); }
  p.setAttribute('_COR', d.createAccessor().setType('VEC4').setArray(out).setNormalized(true).setBuffer(d.getRoot().listBuffers()[0])); return n;
}
// La sagoma di testa e dita conta piu' del resto: li' le normali pesano di piu' e la semplificazione tiene i triangoli.
function teste(d, p, at, q) {
  const J = p.getAttribute('JOINTS_0'), W = p.getAttribute('WEIGHTS_0'), N = p.getAttribute('NORMAL'); if (!J || p.getMaterial().getName() != 'body') return; const h = new Set(d.getRoot().listSkins()[0].listJoints().flatMap((n, i) => /^(Head$|f[1-5][123]_)/.test(n.getName()) ? [i] : [])), a = [], b = [], n = [];
  for (let i = 0; i < J.getCount(); i++) { J.getElement(i, a); W.getElement(i, b); let w = 0; for (let k = 0; k < 4; k++) if (h.has(a[k])) w += b[k]; if (w > .5) { N.getElement(i, n); for (let k = 0; k < 3; k++) at[i * 4 + k] = n[k] * q; } }
}
// Scolli, polsi e orli: i vertici sul bordo aperto non si toccano, altrimenti il taglio diventa a zig-zag.
function orli(ix, pos, lock) {
  const id = new Map, n = pos.length / 3, c = new Int32Array(n), E = new Map; for (let i = 0; i < n; i++) { const k = [0, 1, 2].map(q => Math.round(pos[i * 3 + q] * 2e4)).join(); if (!id.has(k)) id.set(k, i); c[i] = id.get(k); }
  for (let t = 0; t < ix.length; t += 3) for (let q = 0; q < 3; q++) { const a = c[ix[t + q]], b = c[ix[t + (q + 1) % 3]], k = a < b ? a * n + b : b * n + a; E.set(k, (E.get(k) || 0) + 1); }
  const o = new Set; for (const [k, v] of E) if (v == 1) { o.add(k % n); o.add(Math.floor(k / n)); } for (let i = 0; i < n; i++) if (o.has(c[i])) lock[i] = 1;
}
// Capelli da lontano: resta una ciocca ogni st, intera.
function ciuffi(ix, v, st) { const g = new Int32Array(v).map((_, i) => i), f = i => { while (g[i] != i) i = g[i] = g[g[i]]; return i; }; for (let i = 0; i < ix.length; i += 3) { g[f(ix[i + 1])] = f(ix[i]); g[f(ix[i + 2])] = f(ix[i]); } const id = new Map, o = []; for (let i = 0; i < ix.length; i += 3) { const r = f(ix[i]); if (!id.has(r)) id.set(r, id.size); if (id.get(r) % st == 0) o.push(ix[i], ix[i + 1], ix[i + 2]); } return new Uint32Array(o); }
for (const n of names) {
  const d = await io.read(`${SRC}/${n}.glb`), prims = () => d.getRoot().listMeshes().flatMap(m => m.listPrimitives()), cnt = () => prims().reduce((a, p) => a + p.getIndices().getCount() / 3, 0);
  if (d.getRoot().listNodes().some(q => /^LOD/.test(q.getName()))) { console.log(n, 'ha gia\' le versioni leggere'); continue; }
  await d.transform(weld()); const a = cnt(), t = T[n] || BASE; let fissi = 0;
  for (const p of prims()) if (p.getMaterial().getName() == 'body' && p.getAttribute('JOINTS_0')) centri(d, p);
  const L = prims().map(p => { const P = p.getAttribute('POSITION'), N = p.getAttribute('NORMAL'), C = p.getAttribute('_CLOTH'), K = p.getMaterial().getName() == 'body' && p.getAttribute('WEIGHTS_0'), k = P.getCount(), pos = new Float32Array(k * 3), at = new Float32Array(k * 4), lock = new Uint8Array(k), e = []; for (let i = 0; i < k; i++) { P.getElement(i, e); pos.set(e.slice(0, 3), i * 3); N.getElement(i, e); at.set(e.slice(0, 3), i * 4); if (C) { C.getElement(i, e); at[i * 4 + 3] = Math.floor(e[2] * 32) / 32; lock[i] = e[3] > 0 && pos[i * 3 + 1] < .96 ? 1 : 0; } if (K) { K.getElement(i, e); if (Math.max(...e) < .86) lock[i] = 1; } } teste(d, p, at, 2.4); const ix = new Uint32Array(p.getIndices().getArray()); if (K) orli(ix, pos, lock); let f = 0; for (let i = 0; i < ix.length; i += 3) if (lock[ix[i]] && lock[ix[i + 1]] && lock[ix[i + 2]]) f++; fissi += f; return { p, pos, at, lock, ix, f }; });
  const r = Math.min(1, Math.max(.3, (t - fissi) / Math.max(1, a - fissi)));
  for (const { p, pos, at, lock, ix, f } of L) { const goal = Math.round((f + (ix.length / 3 - f) * r)) * 3; if (goal >= ix.length) continue; const [q] = MeshoptSimplifier.simplifyWithAttributes(ix, pos, 3, at, 4, [.45, .45, .45, 1], lock, goal, .02); p.setIndices(d.createAccessor().setType('SCALAR').setArray(q).setBuffer(d.getRoot().listBuffers()[0])); }
  await d.transform(weld(), prune({ keepAttributes: true }), reorder({ encoder: MeshoptEncoder }));
  const root = d.getRoot(), buf = root.listBuffers()[0], fermo = /^mezz/.test(n) || OGGETTI.includes(n), base = root.listNodes().filter(q => q.getMesh() && (q.getSkin() || fermo)), conta = [cnt()];
  LOD.forEach((k, l) => { let tot = 0; for (const q of base) for (const p of q.getMesh().listPrimitives()) { const m = p.getMaterial().getName(); if (m == 'eyes') continue;
    const P = p.getAttribute('POSITION'), N = p.getAttribute('NORMAL'), C = p.getAttribute('_CLOTH'), v = P.getCount(), pos = new Float32Array(v * 3), at = new Float32Array(v * 4), e = []; for (let i = 0; i < v; i++) { P.getElement(i, e); pos.set(e.slice(0, 3), i * 3); N.getElement(i, e); at.set(e.slice(0, 3), i * 4); if (C) { C.getElement(i, e); at[i * 4 + 3] = Math.floor(e[2] * 32) / 32; } }
    teste(d, p, at, 1.6); let ix = new Uint32Array(p.getIndices().getArray()); const goal = Math.round(ix.length / 3 * k) * 3;
    if (m == 'hair') { ix = ciuffi(ix, v, Math.max(1, Math.round(1 / k))); } else [ix] = MeshoptSimplifier.simplifyWithAttributes(ix, pos, 3, at, 4, [.3, .3, .3, 1], null, goal, l ? .08 : .03);
    const u = d.createPrimitive().setMaterial(p.getMaterial()).setIndices(d.createAccessor().setType('SCALAR').setArray(v > 65535 ? ix : new Uint16Array(ix)).setBuffer(buf)); for (const s of p.listSemantics()) u.setAttribute(s, p.getAttribute(s)); tot += ix.length / 3;
    const nd = d.createNode(`LOD${l + 1}_${m}`).setMesh(d.createMesh(`LOD${l + 1}_${m}`).addPrimitive(u)); if (q.getSkin()) nd.setSkin(q.getSkin()); const pa = q.getParentNode(); pa ? pa.addChild(nd) : root.listScenes()[0].addChild(nd); } conta.push(Math.round(tot)); });
  fs.writeFileSync(`${DST}/${n}.glb`, await io.writeBinary(d)); console.log(n, a, '->', conta.join(' / '), 'fissi', fissi, Math.round(fs.statSync(`${DST}/${n}.glb`).size / 1024) + ' KB');
}
