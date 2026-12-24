// Spalle rilassate: le clip nascono su un manichino atletico, con le clavicole alte. Qui la clavicola resta giu'
// finche' il braccio pende e sale solo quando il braccio sale davvero. Stessa formula in tools/blender/compenetra.py.
import { Quaternion, Vector3 } from 'three';
const q = new Quaternion, c0 = new Quaternion, r = new Quaternion, v = new Vector3, w = new Vector3, a = new Vector3, D = Math.PI / 180, ss = (x, y, t) => { t = Math.max(0, Math.min(1, (t - x) / (y - x))); return t * t * (3 - 2 * t); };
export const SHOULDER = { rest: -16 * D, keep: .10, adduct: .70, back: -20 * D }; // back: quanto la clavicola puo' puntare all'indietro
const NO = { l: 0, r: 0 };
export function shoulders(root) {
  const L = []; root.updateMatrixWorld(true); root.getWorldQuaternion(c0).invert();
  for (const s of 'lr') {
    const c = root.getObjectByName('clavicle_' + s), u = root.getObjectByName('upperarm_' + s), e = root.getObjectByName('lowerarm_' + s); if (!c || !u || !e) continue;
    c.parent.getWorldQuaternion(q).premultiply(c0).invert(); L.push({ s, c, u, k: s == 'l' ? 1 : -1, up: new Vector3(0, 1, 0).applyQuaternion(q), fw: new Vector3(0, 0, 1).applyQuaternion(q), sd: new Vector3(1, 0, 0).applyQuaternion(q), d: u.position.clone().normalize(), f: e.position.clone().normalize() });
  }
  return (amount = 1, apri = NO) => { // apri: gradi in piu' fra braccio e fianco, per chi porta un cappotto largo o un cestino
    for (const { s, c, u, k, up, fw, sd, d, f } of L) {
      v.copy(d).applyQuaternion(c.quaternion); a.copy(f).applyQuaternion(u.quaternion).applyQuaternion(c.quaternion); // direzioni nello spazio del torace
      const e = Math.asin(Math.max(-1, Math.min(1, v.dot(up)))), lift = Math.acos(Math.max(-1, Math.min(1, -a.dot(up)))), g = SHOULDER.keep + (.9 - SHOULDER.keep) * ss(55 * D, 125 * D, lift);
      const z0 = Math.atan2(v.dot(fw), k * v.dot(sd)), z1 = z0 + Math.max(0, SHOULDER.back - z0) * .85 * amount * (1 - ss(60 * D, 120 * D, lift)), t = e > SHOULDER.rest ? SHOULDER.rest + (e - SHOULDER.rest) * (1 - amount * (1 - g)) : e;
      if (t != e || z1 != z0) { w.copy(sd).multiplyScalar(k * Math.cos(z1)).addScaledVector(fw, Math.sin(z1)).multiplyScalar(Math.cos(t)).addScaledVector(up, Math.sin(t)); c0.copy(c.quaternion); c.quaternion.premultiply(q.setFromUnitVectors(v, w)); u.quaternion.premultiply(c0).premultiply(r.copy(c.quaternion).invert()); }
      const o = Math.atan2(k * a.dot(sd), -a.dot(up)); // il braccio che pende sta piu' vicino al fianco
      if (o > -20 * D && o < 70 * D) { const z = -k * Math.max(0, o) * (1 - SHOULDER.adduct) * (1 - ss(35 * D, 70 * D, o)) * (1 - ss(45 * D, 80 * D, lift)) * amount + k * apri[s] * D * (1 - ss(35 * D, 70 * D, o)) * (1 - ss(45 * D, 80 * D, lift)); r.copy(c.quaternion); u.quaternion.premultiply(r).premultiply(q.setFromAxisAngle(fw, z)).premultiply(r.invert()); }
    }
  };
}
// Gobba: curva dorsale, collo proteso, testa che torna su a guardare. h in radianti; hang = quanto le braccia restano a piombo.
export const CURVE = { spine_01: .10, spine_02: .62, spine_03: .80, neck_01: .38, Head: -1.36 };
export function hunch(root) {
  root.updateMatrixWorld(true); root.getWorldQuaternion(c0).invert(); const L = [], X = b => { b.parent.getWorldQuaternion(q).premultiply(c0).invert(); return new Vector3(1, 0, 0).applyQuaternion(q); };
  for (const n in CURVE) { const b = root.getObjectByName(n); if (b) L.push([b, X(b), CURVE[n]]); } const sum = CURVE.spine_01 + CURVE.spine_02 + CURVE.spine_03, A = 'lr'.split('').map(s => ['clavicle_' + s, 'upperarm_' + s].map(n => root.getObjectByName(n))).filter(a => a[0] && a[1]), ax = A.map(a => X(a[0]));
  return (h, hang = 1) => { if (Math.abs(h) < .001) return; for (const [b, x, k] of L) b.quaternion.premultiply(q.setFromAxisAngle(x, k * h)); if (hang) A.forEach(([c, u], i) => { r.copy(c.quaternion); u.quaternion.premultiply(r).premultiply(q.setFromAxisAngle(ax[i], -sum * h * hang)).premultiply(r.invert()); }); };
}
