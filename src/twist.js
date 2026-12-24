// Torsione dell'avambraccio distribuita: dal gomito (nessuna) al polso (piena), cosi' maniche e pelle non si strozzano.
import { Quaternion } from 'three';
const d = new Quaternion, tw = new Quaternion, id = new Quaternion;
export function twister(root) {
  const L = [];
  for (const s of 'lr') {
    const b = root.getObjectByName('lowerarm_' + s), f0 = root.getObjectByName('fore0_' + s), f1 = root.getObjectByName('fore1_' + s); if (!f0) continue;
    const h = root.getObjectByName('hand_' + s); L.push({ b, f0, f1, r: b.quaternion.clone(), i: b.quaternion.clone().invert(), a: h.position.clone().normalize() });
  }
  return () => {
    for (const { b, f0, f1, r, i, a } of L) { // rotazione = riposo * piega * torsione
      d.copy(i).multiply(b.quaternion); const k = d.x * a.x + d.y * a.y + d.z * a.z; tw.set(a.x * k, a.y * k, a.z * k, d.w); if (tw.lengthSq() < 1e-9) tw.identity(); else tw.normalize(); if (tw.w < 0) tw.set(-tw.x, -tw.y, -tw.z, -tw.w);
      f0.quaternion.copy(tw).invert().premultiply(d).premultiply(r); f1.quaternion.copy(f0.quaternion).multiply(id.identity().slerp(tw, .5));
    }
  };
}
