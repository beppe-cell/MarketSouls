// Pelle a centri di rotazione (Le e Hodgins 2016): ogni vertice fra piu' ossa gira attorno al proprio centro, calcolato in tools/optimize.mjs.
// Spalle, gomiti, anche e ginocchia tengono il volume; lo skinning lineare di three.js le strozza.
import { Quaternion, Vector3, Matrix4, Vector4 } from 'three';
export const BONES = 57, COR = 2.5; // COR: scala dell'attributo _cor (int16 normalizzato)
export const SKIN_VERT = `
#ifdef USE_SKINNING
uniform vec4 uBQ[${BONES}]; uniform float uBS; attribute vec4 _cor;
vec3 qrot(vec4 q, vec3 v) { return v + 2. * cross(q.xyz, cross(q.xyz, v) + q.w * v); }
vec4 qskin() { vec4 a = uBQ[int(skinIndex.x)], b = uBQ[int(skinIndex.y)], c = uBQ[int(skinIndex.z)], d = uBQ[int(skinIndex.w)];
  return normalize(a * skinWeight.x + b * (dot(a, b) < 0. ? -skinWeight.y : skinWeight.y) + c * (dot(a, c) < 0. ? -skinWeight.z : skinWeight.z) + d * (dot(a, d) < 0. ? -skinWeight.w : skinWeight.w)); }
#endif`;
export const SKIN_NORMAL = `
#ifdef USE_SKINNING
vec4 bq = qskin(); objectNormal = normalize((bindMatrixInverse * vec4(qrot(bq, (bindMatrix * vec4(objectNormal, 0.)).xyz), 0.)).xyz);
#endif`;
// Quarto numero di _cor: 0 nei modelli con i centri; se l'attributo manca vale 1 e la pelle torna lineare invece di esplodere.
export const SKIN_MOVE = `
#ifdef USE_SKINNING
{ vec4 c = bindMatrix * vec4(_cor.w > .5 ? transformed : _cor.xyz * ${COR.toFixed(1)}, 1.);
  vec3 r = (bindMatrix * vec4(transformed, 1.)).xyz - c.xyz;
  vec4 k = boneMatX * c * skinWeight.x + boneMatY * c * skinWeight.y + boneMatZ * c * skinWeight.z + boneMatW * c * skinWeight.w;
  transformed = (bindMatrixInverse * vec4(k.xyz + qrot(bq, r) * uBS, 1.)).xyz; }
#endif`;
const M = new Matrix4, q = new Quaternion, p = new Vector3, s = new Vector3;
// un solo scheletro per personaggio; a ogni aggiornamento ricava i quaternioni delle ossa per lo shader
export function skin(root, mats) {
  let k; const Q = Array.from({ length: BONES }, () => new Vector4(0, 0, 0, 1)), S = { value: 1 };
  root.traverse(o => { if (o.isSkinnedMesh) { if (!k) k = o.skeleton; else if (o.skeleton != k && o.skeleton.bones.length == k.bones.length) o.skeleton = k; } }); if (!k) return;
  for (const m of mats) if (m.userData.u) { m.userData.u.uBQ = { value: Q }; m.userData.u.uBS = S; }
  const up = k.update.bind(k); k.update = () => { up(); for (let i = 0; i < k.bones.length; i++) { M.fromArray(k.boneMatrices, i * 16).decompose(p, q, s); Q[i].set(q.x, q.y, q.z, q.w); } S.value = s.x; k.dopo?.(k.boneMatrices, Q, s.x); };
}
