// Tre versioni della stessa maglia (tools/optimize.mjs): vertici in comune, indici diversi. Da vicino la fitta, da lontano le leggere.
import { BufferAttribute, MeshDepthMaterial } from 'three';
export function lods(root) {
  const base = {}, far = []; root.traverse(o => { if (!o.isMesh) return; const m = /^LOD(\d)/.exec(o.name); if (m) far.push([+m[1], o]); else base[o.material.name] ??= o; });
  for (const [l, o] of far) { const b = base[o.material.name]; o.removeFromParent(); if (!b) continue; const L = b.geometry.userData.lod ??= [b.geometry]; if (l == 9) L.fitta = o.geometry; else L[l] = o.geometry; o.geometry.userData.lod = L; }
  // L'ombra usa la versione dopo: i suoi indici stanno in coda a quelli della maglia, si cambia solo l'intervallo da disegnare
  for (const k in base) { const L = base[k].geometry.userData.lod; if (!L) continue; if (L.fitta) { const a = L.fitta.index.array, b = (L[1] ?? L[0]).index.array, t = new (Math.max(a.BYTES_PER_ELEMENT, b.BYTES_PER_ELEMENT) > 2 ? Uint32Array : Uint16Array)(a.length + b.length); t.set(a); t.set(b, a.length); L.fitta.setIndex(new BufferAttribute(t, 1)); L.fitta.setDrawRange(0, a.length); L.fitta.userData.ombra = [a.length, b.length]; } const I = L.map(g => g.index.array); L.forEach((g, i) => { const a = I[i], b = I[Math.min(i + (a.length > 6e4 ? 2 : 1), L.length - 1)] /* la maglia fittissima del protagonista scende di due gradini */; if (a == b) return; const T_ = Math.max(a.BYTES_PER_ELEMENT, b.BYTES_PER_ELEMENT) > 2 ? Uint32Array : Uint16Array, t = new T_(a.length + b.length); t.set(a); t.set(b, a.length); g.setIndex(new BufferAttribute(t, 1)); g.setDrawRange(0, a.length); g.userData.ombra = [a.length, b.length]; }); }
  return root;
}
export const ombraLieve = m => { m.onBeforeShadow = () => { const o = m.geometry.userData.ombra; if (o) m.geometry.setDrawRange(o[0], o[1]); }; m.onAfterShadow = () => { const o = m.geometry.userData.ombra; if (o) m.geometry.setDrawRange(0, o[0]); }; };
const EDGE = [240, matchMedia('(pointer: coarse)').matches ? 115 : 85]; // altezza in pixel sotto cui si passa alla versione dopo
export function level(px, now) { let l = 0; for (let i = 0; i < EDGE.length; i++) if (px < EDGE[i] * (now > i ? 1.12 : 1)) l = i + 1; return l; }
// vicino: il personaggio riempie lo schermo e si disegna la superficie curva (LOD9 di tools/optimize.mjs)
export function detail(meshes, l, vicino) { for (const m of meshes) { const L = m.geometry.userData.lod; if (L) m.geometry = vicino && L.fitta || L[Math.max(0, Math.min(l, L.length - 1))]; } }
export const tutteLe = g => { const L = g.userData.lod; return L ? L.fitta ? [...L, L.fitta] : L : [g]; };
export const piena = g => g.userData.lod?.fitta ?? g.userData.lod?.[0] ?? g; // l'unica che usa tutti i vertici
// Un materiale usato sia da maglie singole sia da gruppi (BatchedMesh, InstancedMesh) fa rifare a three.js il conto del programma a ogni passaggio dall'una all'altro. Una copia per i gruppi, e una per la loro ombra.
export function copia(m) { const u = m.userData; m.userData = {}; const c = m.clone(); m.userData = c.userData = u; c.onBeforeCompile = m.onBeforeCompile; if (Object.hasOwn(m, 'customProgramCacheKey')) c.customProgramCacheKey = m.customProgramCacheKey; return c; }
const ombre = {}; export function ombraDi(o) { const m = o.material; if (!(m.alphaTest > 0) && !m.alphaToCoverage) o.customDepthMaterial = ombre[o.isBatchedMesh ? 'b' : 'i'] ??= new MeshDepthMaterial; return o; } // i traforati tengono la loro: legge l'immagine
