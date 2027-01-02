// Le gambe spingono fuori gonne, falde e orli: due catene anca-ginocchio-caviglia misurate sul modello. Stessa formula in tools/blender/compenetra.py.
import * as T from 'three';
export const LEGS_VERT = 'uniform vec4 uLeg[6]; uniform vec3 uOro; uniform vec2 uAlto;';
// pezzi rigidi appesi alla pancia (strati di _CLOTH, estremi compresi): la coscia che sale li solleva interi, senza piegarli
const RIGIDI = { direttore: [16, 18] };
// fin dove arriva la spinta (metri dal suolo a riposo) e quanto sale il telo mentre esce, a coscia alzata (da fermo niente): sulla pancia una coscia alzata solleva il gilet, non lo buca
const ALTO = { direttore: [1.14, 2.6] };
// il telo esce lungo il suo verso di fuori (raggio a riposo ruotato con la pelle, senza le pieghe): sopra la gamba segue il cilindro, ai lati scende a 45 gradi. Cosi' il ginocchio non lo buca e la stoffa non si stira.
// Vale la spinta piu' grande fra cosce e polpacci, non quella del pezzo piu' vicino: a ginocchio piegato il piu' vicino cambia di colpo fra due punti accanto e il telo si spezza
export const LEGS_MOVE = `
#ifdef USE_SKINNING
if (_cloth.w > .0 && uLeg[0].w > .0) { vec3 p = transformed; vec3 d = normalize((bindMatrixInverse * vec4(qrot(bq, (bindMatrix * vec4(position.x, uAlto.y * length(position.xz), position.z + .01001, 0.)).xyz), 0.)).xyz); float mg = .007 + _cloth.w * .04 - (dot(objectNormal, d) < 0. ? .003 : 0.);
  for (int it = 0; it < 3; it++) { float t = 0.; for (int k = 0; k < 5; k++) { if (k == 2) continue; vec4 A = uLeg[k], B = uLeg[k + 1]; vec3 ab = B.xyz - A.xyz; float h = clamp(dot(p - A.xyz, ab) / dot(ab, ab), 0., 1.); vec3 v = A.xyz + ab * h - p; float al = dot(v, d), pe = length(v - d * al), r = mix(A.w, B.w, h) + mg; t = max(t, al + (pe < r * .7071 ? sqrt(r * r - pe * pe) : r * 1.4142 - pe)); } p += d * t; }
  vec3 g = p - transformed; float n = length(g); transformed += g * min(1., .35 / max(n, 1e-4)) * smoothstep(uAlto.x, uAlto.x - .1, position.y); }
if (uOro != vec3(0.)) { float k = floor(_cloth.z * 31.875 + .01); if (k > 15.5 && k < 18.5) transformed += uOro; }
#endif`;
const M = new T.Matrix4, L = new T.Matrix4, S = new T.Matrix4, v = new T.Vector3, c = new T.Vector3, e = new T.Vector3, ab = new T.Vector3;
export class Legs {
  constructor(root, mats) { // misure prese in cottura (kit.py, gambe): osso, centro, raggio
    this.root = root; let d; root.traverse(o => { d ??= o.userData.gambe; }); if (!d) return;
    this.d = d.map(([b, x, y, z, r]) => ({ bone: root.getObjectByName(b), c: new T.Vector3(x, y, z), r })); this.u = Array.from({ length: 6 }, () => new T.Vector4); for (const q of mats) if (q.userData.u) q.userData.u.uLeg.value = this.u;
    let m; root.traverse(o => { if (RIGIDI[o.name]) m = o; }); if (m && ALTO[m.name]) { this.alto = new T.Vector2(...ALTO[m.name]); this.sale = this.alto.y; for (const q of mats) if (q.userData.u) q.userData.u.uAlto.value = this.alto; } if (m) this.appeso(m, RIGIDI[m.name], mats);
  }
  // punti del bordo basso del pezzo rigido, col loro peso sulle ossa della pancia
  appeso(o, [k0, k1], mats) {
    let m; o.traverse(x => { if (!m && x.isSkinnedMesh && x.material.name == 'body') m = x; }); if (!m) return; const P = m.geometry.attributes.position, C = m.geometry.attributes._cloth, L = []; for (let i = 0; i < P.count; i++) { const k = Math.floor(C.getZ(i) * 31.875 + .01); if (k >= k0 && k <= k1) L.push(i); }
    const y = L.map(i => P.getY(i)), mezzo = (Math.min(...y) + Math.max(...y)) / 2, B = L.filter(i => P.getY(i) < mezzo), s = Math.max(1, Math.floor(B.length / 40)), I = m.geometry.attributes.skinIndex, W = m.geometry.attributes.skinWeight; if (!B.length) return;
    this.ossa = []; for (let j = 0; j < 4; j++) if (W.getComponent(B[0], j) > 0) { const b = I.getComponent(B[0], j); this.ossa.push([m.skeleton.bones[b], W.getComponent(B[0], j), m.skeleton.boneInverses[b].clone().multiply(m.bindMatrix)]); }
    this.bordo = B.filter((_, i) => i % s == 0).map(i => new T.Vector3().fromBufferAttribute(P, i)); this.oro = new T.Vector3; for (const q of mats) if (q.userData.u) q.userData.u.uOro.value = this.oro;
  }
  // in su e un poco in fuori, di quanto serve perche' nessun punto del bordo resti nella coscia: stessa formula dei teli
  solleva() {
    S.elements.fill(0); for (const [o, w, i] of this.ossa) { M.identity(); for (let b = o; b && b != this.root; b = b.parent) { L.compose(b.position, b.quaternion, b.scale); M.premultiply(L); } M.multiply(i); for (let j = 0; j < 16; j++) S.elements[j] += M.elements[j] * w; } e.set(0, .85, .53).transformDirection(S); let t = 0;
    for (const p of this.bordo) { v.copy(p).applyMatrix4(S); for (const k of [0, 1, 3, 4]) { const A = this.u[k], B = this.u[k + 1]; ab.copy(B).sub(A); const h = Math.max(0, Math.min(1, c.copy(v).sub(A).dot(ab) / ab.lengthSq())), r = A.w + (B.w - A.w) * h + .03; c.copy(A).addScaledVector(ab, h).sub(v); const l = c.length(); if (l >= r) continue; const al = c.dot(e); t = Math.max(t, al + Math.sqrt(Math.max(0, r * r - l * l + al * al))); } } this.oro.copy(e).multiplyScalar(Math.min(t, .22));
  }
  update() { if (!this.d) return; let last = null; this.d.forEach((e, i) => { if (e.bone != last) { M.identity(); for (let b = e.bone; b && b != this.root; b = b.parent) { L.compose(b.position, b.quaternion, b.scale); M.premultiply(L); } last = e.bone; } v.copy(e.c).applyMatrix4(M); this.u[i].set(v.x, v.y, v.z, e.r); }); if (this.alto) { const su = k => 1 - (this.u[k].y - this.u[k + 1].y) / c.copy(this.u[k]).sub(this.u[k + 1]).length(); this.alto.y = this.sale * T.MathUtils.smoothstep(Math.max(su(0), su(3)), .12, .6); } if (this.oro) this.solleva(); }
}
