// Alleggerisce i GLB prodotti da Blender. Gonne, falde e zone che si piegano (peso diviso fra piu' ossa) restano fitte: coi triangoli grandi si spezzerebbero nel movimento.
// Uso: node tools/optimize.mjs [nomi...]
import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { weld, prune, reorder } from '@gltf-transform/functions'; import { MeshoptSimplifier, MeshoptEncoder } from 'meshoptimizer';
import fs from 'node:fs'; await MeshoptSimplifier.ready; await MeshoptEncoder.ready;
const T = { tobia: 17000, direttore: 17000, ornella: 15000, righetti: 14000, nando: 12500, wanda: 12500, ivo: 12500, samira: 8500, gino: 8500, pensionato: 14000, pensionata: 14000, reclamo: 14500, bigodini: 14000 }, SRC = process.env.SRC || 'assets/hi', DST = process.env.DST || 'assets';
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS); const names = process.argv.slice(2).length ? process.argv.slice(2) : fs.readdirSync(SRC).map(f => f.replace('.glb', ''));
// Centri di rotazione per src/skin.js: media dei triangoli con pesi simili, vertice per vertice.
const COR = 2.5, NB = 32;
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
for (const n of names) {
  const d = await io.read(`${SRC}/${n}.glb`), prims = () => d.getRoot().listMeshes().flatMap(m => m.listPrimitives()), cnt = () => prims().reduce((a, p) => a + p.getIndices().getCount() / 3, 0);
  await d.transform(weld()); const a = cnt(), t = T[n] || 9000; let fissi = 0;
  for (const p of prims()) if (p.getMaterial().getName() == 'body' && p.getAttribute('JOINTS_0')) centri(d, p);
  const L = prims().map(p => { const P = p.getAttribute('POSITION'), N = p.getAttribute('NORMAL'), C = p.getAttribute('_CLOTH'), K = p.getMaterial().getName() == 'body' && p.getAttribute('WEIGHTS_0'), k = P.getCount(), pos = new Float32Array(k * 3), at = new Float32Array(k * 4), lock = new Uint8Array(k), e = []; for (let i = 0; i < k; i++) { P.getElement(i, e); pos.set(e.slice(0, 3), i * 3); N.getElement(i, e); at.set(e.slice(0, 3), i * 4); if (C) { C.getElement(i, e); at[i * 4 + 3] = e[2]; lock[i] = e[3] > 0 && pos[i * 3 + 1] < .96 ? 1 : 0; } if (K) { K.getElement(i, e); if (Math.max(...e) < .86) lock[i] = 1; } } const ix = new Uint32Array(p.getIndices().getArray()); let f = 0; for (let i = 0; i < ix.length; i += 3) if (lock[ix[i]] && lock[ix[i + 1]] && lock[ix[i + 2]]) f++; fissi += f; return { p, pos, at, lock, ix, f }; });
  const r = Math.min(1, Math.max(.3, (t - fissi) / Math.max(1, a - fissi)));
  for (const { p, pos, at, lock, ix, f } of L) { const goal = Math.round((f + (ix.length / 3 - f) * r)) * 3; if (goal >= ix.length) continue; const [q] = MeshoptSimplifier.simplifyWithAttributes(ix, pos, 3, at, 4, [.45, .45, .45, 1], lock, goal, .02); p.setIndices(d.createAccessor().setType('SCALAR').setArray(q).setBuffer(d.getRoot().listBuffers()[0])); }
  await d.transform(weld(), prune({ keepAttributes: true }), reorder({ encoder: MeshoptEncoder }));
  fs.writeFileSync(`${DST}/${n}.glb`, await io.writeBinary(d)); console.log(n, a, '->', cnt(), 'fissi', fissi, Math.round(fs.statSync(`${DST}/${n}.glb`).size / 1024) + ' KB');
}
