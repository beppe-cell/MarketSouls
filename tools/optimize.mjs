// Alleggerisce i GLB prodotti da Blender: meno triangoli e attributi quantizzati. Uso: node tools/optimize.mjs [nomi...]
import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { weld, simplify, quantize, prune, reorder } from '@gltf-transform/functions'; import { MeshoptSimplifier, MeshoptEncoder } from 'meshoptimizer';
import fs from 'node:fs'; await MeshoptSimplifier.ready; await MeshoptEncoder.ready;
const T = { tobia: 13000, direttore: 17000, ornella: 15000, righetti: 14000, nando: 12500, wanda: 12500, ivo: 12500, samira: 8500, gino: 8500 }, SRC = 'assets/hi', DST = 'assets';
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS); const names = process.argv.slice(2).length ? process.argv.slice(2) : fs.readdirSync(SRC).map(f => f.replace('.glb', ''));
for (const n of names) {
  const d = await io.read(`${SRC}/${n}.glb`), cnt = () => d.getRoot().listMeshes().flatMap(m => m.listPrimitives()).reduce((a, p) => a + p.getIndices().getCount() / 3, 0), a = cnt(), t = T[n] || 7500;
  await d.transform(weld(), simplify({ simplifier: MeshoptSimplifier, ratio: Math.min(1, t / a), error: .012, lockBorder: false }), prune({ keepAttributes: true }), reorder({ encoder: MeshoptEncoder }));
  fs.writeFileSync(`${DST}/${n}.glb`, await io.writeBinary(d)); console.log(n, a, '->', cnt(), Math.round(fs.statSync(`${DST}/${n}.glb`).size / 1024) + ' KB');
}
