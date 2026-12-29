// Passo da anziano: le clip nascono su un atleta che si accoscia e spalanca le gambe. Qui il bacino non scende sotto una quota e i piedi
// restano entro una distanza: due ossa per gamba verso il piede nuovo, il piede tiene il suo orientamento. Stessa formula in tools/blender/compenetra.py.
import { Matrix4, Quaternion, Vector3 } from 'three';
export const STANCE = { open: .62, max: .78, low: .82, min: .72 }; // apertura libera e massima dei piedi, quota da cui il bacino frena e minima (metri)
export const FLOOR = /Knockback|Roll|Death|Lay|Kneel|Colto|Morte/; // qui il corpo va a terra apposta
const soft = (x, a, b) => x <= a ? x : a + (b - a) * (1 - Math.exp((a - x) / (b - a))), V = () => new Vector3;
const M = new Matrix4, q = new Quaternion, r = new Quaternion, A = V(), K = V(), u = V(), v = V(), d = V(), p = V();
export function stance(root) {
  const b = n => root.getObjectByName(n), pelvis = b('pelvis'), L = ['l', 'r'].map(s => ({ t: b('thigh_' + s), c: b('calf_' + s), f: b('foot_' + s), A: V(), K: V(), F: V(), Q: new Quaternion })); if (!pelvis || L.some(g => !g.f)) return () => {};
  const mat = n => { M.identity(); for (let x = n; x && x != root; x = x.parent) { x.updateMatrix(); M.premultiply(x.matrix); } return M; }, at = (n, o) => o.setFromMatrixPosition(mat(n)), rot = n => { q.identity(); for (let x = n; x && x != root; x = x.parent) q.premultiply(x.quaternion); return q; };
  const aim = (n, from, to) => { r.setFromUnitVectors(from, to); rot(n.parent); n.quaternion.premultiply(q).premultiply(r).premultiply(q.invert()); };
  return (k = 1, max = STANCE.max) => { const open = Math.min(STANCE.open, max * .8); // max: chi porta la gonna apre meno
    if (k < .001) return; for (const g of L) { at(g.t, g.A); at(g.c, g.K); at(g.f, g.F); g.Q.copy(rot(g.f)); }
    const y = at(pelvis, p).y, lift = k * (y < STANCE.low ? STANCE.low - soft(STANCE.low - y, 0, STANCE.low - STANCE.min) - y : 0), [l, o] = L; d.copy(l.F).sub(o.F).setY(0);
    const w = d.length(), s = w > open ? k * (1 - soft(w, open, max) / w) / 2 : 0; if (lift < 1e-4 && s < 1e-4) return;
    p.y += lift; pelvis.position.copy(p.applyMatrix4(mat(pelvis.parent).invert())); l.F.addScaledVector(d, -s); o.F.addScaledVector(d, s);
    for (const g of L) { // anca A, ginocchio K, piede F: il ginocchio resta nel suo piano
      const l1 = g.c.position.length(), l2 = g.f.position.length(); u.copy(g.K).sub(g.A); A.copy(g.A).setY(g.A.y + lift); v.copy(g.F).sub(A); const e = Math.min(v.length(), (l1 + l2) * .998); v.normalize();
      const h = (l1 * l1 + e * e - l2 * l2) / (2 * l1 * e); K.copy(A).addScaledVector(v, h * l1).addScaledVector(p.copy(u).addScaledVector(v, -u.dot(v)).normalize(), Math.sqrt(Math.max(0, 1 - h * h)) * l1);
      aim(g.t, u.normalize(), d.copy(K).sub(A).normalize()); at(g.f, u).sub(K).normalize(); aim(g.c, u, d.copy(A).addScaledVector(v, e).sub(K).normalize()); rot(g.f.parent); g.f.quaternion.copy(q.invert().multiply(g.Q));
    }
  };
}
