// Pelle a centri di rotazione (Le e Hodgins 2016): ogni vertice fra piu' ossa gira attorno al proprio centro, calcolato in tools/optimize.mjs.
// Spalle, gomiti, anche e ginocchia tengono il volume; lo skinning lineare di three.js le strozza.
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
// un solo scheletro per personaggio; a ogni aggiornamento ricava i quaternioni delle ossa per lo shader
// k.fresco: gia' pronto per questo quadro (src/main.js lo calcola e lo manda prima di disegnare), three.js non lo rifa'
export function skin(root, mats) {
  let k; const Q = new Float32Array(BONES * 4), S = { value: 1 }; for (let i = 3; i < Q.length; i += 4) Q[i] = 1;
  root.traverse(o => { if (o.isSkinnedMesh) { if (!k) k = o.skeleton; else if (o.skeleton != k && o.skeleton.bones.length == k.bones.length) o.skeleton = k; } }); if (!k) return;
  for (const m of mats) if (m.userData.u) { m.userData.u.uBQ = { value: Q }; m.userData.u.uBS = S; }
  const up = k.update.bind(k); k.update = () => { if (k.fresco) return; up(); const M = k.boneMatrices, n = k.bones.length; let sc = 1;
    for (let i = 0, e = 0, f = 0; i < n; i++, e += 16, f += 4) { sc = Math.sqrt(M[e] * M[e] + M[e + 1] * M[e + 1] + M[e + 2] * M[e + 2]); const h = 1 / sc, a = M[e] * h, b = M[e + 1] * h, c = M[e + 2] * h, d = M[e + 4] * h, g = M[e + 5] * h, l = M[e + 6] * h, p = M[e + 8] * h, q = M[e + 9] * h, r = M[e + 10] * h, t = a + g + r; let s;
      if (t > 0) { s = .5 / Math.sqrt(t + 1); Q[f + 3] = .25 / s; Q[f] = (l - q) * s; Q[f + 1] = (p - c) * s; Q[f + 2] = (b - d) * s; }
      else if (a > g && a > r) { s = 2 * Math.sqrt(1 + a - g - r); Q[f + 3] = (l - q) / s; Q[f] = .25 * s; Q[f + 1] = (d + b) / s; Q[f + 2] = (p + c) / s; }
      else if (g > r) { s = 2 * Math.sqrt(1 + g - a - r); Q[f + 3] = (p - c) / s; Q[f] = (d + b) / s; Q[f + 1] = .25 * s; Q[f + 2] = (q + l) / s; }
      else { s = 2 * Math.sqrt(1 + r - a - g); Q[f + 3] = (b - d) / s; Q[f] = (p + c) / s; Q[f + 1] = (q + l) / s; Q[f + 2] = .25 * s; } }
    S.value = sc; k.dopo?.(M, Q, sc); };
}
