// Alleggerisce i GLB prodotti da Blender. Le gonne e le falde restano fitte: le gambe le deformano e coi triangoli grandi bucherebbero.
// Uso: node tools/optimize.mjs [nomi...]
import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { weld, prune, reorder } from '@gltf-transform/functions'; import { MeshoptSimplifier, MeshoptEncoder } from 'meshoptimizer';
import fs from 'node:fs'; await MeshoptSimplifier.ready; await MeshoptEncoder.ready;
const T = { tobia: 13000, direttore: 17000, ornella: 15000, righetti: 14000, nando: 12500, wanda: 12500, ivo: 12500, samira: 8500, gino: 8500, pensionato: 9500, pensionata: 10500, reclamo: 11000, bigodini: 10500 }, SRC = 'assets/hi', DST = 'assets';
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS); const names = process.argv.slice(2).length ? process.argv.slice(2) : fs.readdirSync(SRC).map(f => f.replace('.glb', ''));
for (const n of names) {
  const d = await io.read(`${SRC}/${n}.glb`), prims = () => d.getRoot().listMeshes().flatMap(m => m.listPrimitives()), cnt = () => prims().reduce((a, p) => a + p.getIndices().getCount() / 3, 0);
  await d.transform(weld()); const a = cnt(), t = T[n] || 9000; let fissi = 0;
  const L = prims().map(p => { const P = p.getAttribute('POSITION'), N = p.getAttribute('NORMAL'), C = p.getAttribute('_CLOTH'), k = P.getCount(), pos = new Float32Array(k * 3), at = new Float32Array(k * 4), lock = new Uint8Array(k), e = []; for (let i = 0; i < k; i++) { P.getElement(i, e); pos.set(e.slice(0, 3), i * 3); N.getElement(i, e); at.set(e.slice(0, 3), i * 4); if (C) { C.getElement(i, e); at[i * 4 + 3] = e[2]; lock[i] = e[3] > 0 && pos[i * 3 + 1] < .96 ? 1 : 0; } } const ix = new Uint32Array(p.getIndices().getArray()); let f = 0; for (let i = 0; i < ix.length; i += 3) if (lock[ix[i]] && lock[ix[i + 1]] && lock[ix[i + 2]]) f++; fissi += f; return { p, pos, at, lock, ix, f }; });
  const r = Math.min(1, Math.max(.3, (t - fissi) / Math.max(1, a - fissi)));
  for (const { p, pos, at, lock, ix, f } of L) { const goal = Math.round((f + (ix.length / 3 - f) * r)) * 3; if (goal >= ix.length) continue; const [q] = MeshoptSimplifier.simplifyWithAttributes(ix, pos, 3, at, 4, [.45, .45, .45, 1], lock, goal, .02); p.setIndices(d.createAccessor().setType('SCALAR').setArray(q).setBuffer(d.getRoot().listBuffers()[0])); }
  await d.transform(weld(), prune({ keepAttributes: true }), reorder({ encoder: MeshoptEncoder }));
  fs.writeFileSync(`${DST}/${n}.glb`, await io.writeBinary(d)); console.log(n, a, '->', cnt(), 'fissi', fissi, Math.round(fs.statSync(`${DST}/${n}.glb`).size / 1024) + ' KB');
}
