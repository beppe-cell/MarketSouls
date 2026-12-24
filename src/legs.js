// Le gambe spingono fuori gonne, falde e orli: due catene anca-ginocchio-caviglia misurate sul modello. Stessa formula in tools/blender/compenetra.py.
import * as T from 'three';
export const LEGS_VERT = 'uniform vec4 uLeg[6];';
const NEAR = `for (int s = 0; s < 2; s++) { float best = 1e9; for (int k = 0; k < 2; k++) { vec4 A = uLeg[s * 3 + k], B = uLeg[s * 3 + k + 1]; vec3 ab = B.xyz - A.xyz; float h = clamp(dot(p - A.xyz, ab) / dot(ab, ab), 0., 1.); vec3 q = A.xyz + ab * h; float e = distance(p, q); if (e < best) { best = e; c[s] = q; R[s] = mix(A.w, B.w, h); up[s] = abs(ab.y) / length(ab); } } }`;
// 1) gambe dritte: il telo si allarga in orizzontale e resta teso fra le due; 2) sempre: fuori da ogni gamba lungo il raggio
export const LEGS_MOVE = `
#ifdef USE_SKINNING
if (_cloth.w > .0 && uLeg[0].w > .0) { vec3 p = transformed, c[2]; float R[2], up[2]; ${NEAR}
  vec3 m = (c[0] + c[1]) * .5; m.y = p.y; vec3 d = p - m; float l = length(d), o; d /= max(l, 1e-4); o = l; float mg = _cloth.w * .04 - (dot(objectNormal, d) < 0. ? .003 : 0.);
  for (int s = 0; s < 2; s++) { vec3 v = c[s] - m; float al = dot(v, d), pe = length(v - d * al), r = R[s] + mg; o = max(o, mix(l, pe < r ? al + sqrt(r * r - pe * pe) : al - (pe - r) * 1.6, smoothstep(.45, .85, up[s]))); }
  p += d * (o - l);
  for (int it = 0; it < 2; it++) { ${NEAR} for (int s = 0; s < 2; s++) { vec3 v = p - c[s]; float e = max(length(v), 1e-4); p += v / e * max(0., R[s] + mg - e); } }
  vec3 g = p - transformed; float n = length(g); transformed += g * min(1., .35 / max(n, 1e-4)) * smoothstep(1., .9, position.y); }
#endif`;
const M = new T.Matrix4, L = new T.Matrix4, v = new T.Vector3;
export class Legs {
  constructor(root, mats) { // misure prese in cottura (kit.py, gambe): osso, centro, raggio
    this.root = root; let d; root.traverse(o => { d ??= o.userData.gambe; }); if (!d) return;
    this.d = d.map(([b, x, y, z, r]) => ({ bone: root.getObjectByName(b), c: new T.Vector3(x, y, z), r })); this.u = Array.from({ length: 6 }, () => new T.Vector4); for (const q of mats) if (q.userData.u) q.userData.u.uLeg.value = this.u;
  }
  update() { if (!this.d) return; let last = null; this.d.forEach((e, i) => { if (e.bone != last) { M.identity(); for (let b = e.bone; b && b != this.root; b = b.parent) { L.compose(b.position, b.quaternion, b.scale); M.premultiply(L); } last = e.bone; } v.copy(e.c).applyMatrix4(M); this.u[i].set(v.x, v.y, v.z, e.r); }); }
}
