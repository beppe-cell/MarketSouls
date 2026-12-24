// Tre versioni della stessa maglia (tools/optimize.mjs): vertici in comune, indici diversi. Da vicino la fitta, da lontano le leggere.
export function lods(root) {
  const base = {}, far = []; root.traverse(o => { if (!o.isMesh) return; const m = /^LOD(\d)/.exec(o.name); if (m) far.push([+m[1], o]); else base[o.material.name] ??= o; });
  for (const [l, o] of far) { const b = base[o.material.name]; o.removeFromParent(); if (!b) continue; const L = b.geometry.userData.lod ??= [b.geometry]; L[l] = o.geometry; o.geometry.userData.lod = L; }
  return root;
}
const EDGE = [240, 85]; // altezza in pixel sotto cui si passa alla versione dopo
export function level(px, now) { let l = 0; for (let i = 0; i < EDGE.length; i++) if (px < EDGE[i] * (now > i ? 1.12 : 1)) l = i + 1; return l; }
export function detail(meshes, l) { for (const m of meshes) { const L = m.geometry.userData.lod; if (L) m.geometry = L[Math.min(l, L.length - 1)]; } }
