// Arma impugnata a due mani (senza scudo). La destra tiene l'arma come sempre; la sinistra stringe piu' in basso con la stessa presa allo specchio (src/prese.js).
// In guardia e in parata l'arma va in una posa scelta qui; nei colpi segue la clip, e se la sinistra non ci arriva e' l'arma ad avvicinarsi, mai la mano a staccarsi.
import * as T from 'three';
import { PRESE } from './prese.js';
const n = v => { const l = Math.hypot(...v); return v.map(x => x / l); };
// passo: distanza fra le mani; slitta: quanto la mano destra risale sull'arma; guardia e parata: dove sta la mano destra (davanti al bacino, x verso la sinistra di chi guarda avanti) e dove punta l'arma
const ARMI = {
  spazzolone: { passo: .34, slitta: 0, guardia: [[-.17, 1.04, .37], n([-.74, .62, .26])], parata: [[-.21, 1.31, .41], n([-.90, .40, .12])] },
  mannaia: { passo: .102, slitta: 0, guardia: [[-.10, 1.05, .36], n([-.24, .82, .52])], parata: [[-.10, 1.27, .40], n([-.62, .76, .14])] },
  baguette: { passo: .102, slitta: -.045, guardia: [[-.10, 1.03, .36], n([-.26, .78, .57])], parata: [[-.13, 1.27, .40], n([-.72, .67, .14])] },
};
ARMI.penna = { ...ARMI.spazzolone, passo: .20 }; ARMI.timbro = { ...ARMI.spazzolone, passo: .30 };
for (const k in ARMI) { const r = PRESE[`tobia:${k}:r`]; PRESE[`tobia:${k}:l`] ??= { d: r.d, p: [-r.p[0], r.p[1], r.p[2]], q: [r.q[0], -r.q[1], -r.q[2], r.q[3]], c: r.c, a: r.a }; }
const V = () => new T.Vector3, P = V(), D = V(), Y = V(), X = V(), F = V(), C = V(), sc = V(), P0 = V(), P1 = V(), Q0 = new T.Quaternion, Q1 = new T.Quaternion, M = new T.Matrix4, M1 = new T.Matrix4, R = new T.Matrix4;
const OSSA = ['upperarm_', 'lowerarm_', 'hand_'], morbido = (x, v, k) => x + (v - x) * k;
export class DueMani {
  constructor(rig) { this.rig = rig; this.k = 0; this.g = 0; this.pa = 0; this.o = new T.Object3D; this.o.matrixAutoUpdate = false; this.q = [...OSSA.map(b => rig.bones[b + 'l']), ...OSSA.map(b => rig.bones[b + 'r'])].map(b => ({ b, q: new T.Quaternion })); this.palo = { l: V(), r: V() }; }
  arma(k, h) { this.nome = k; this.A = ARMI[k]; this.h = h; this.inv = new T.Matrix4; }
  attiva(si) { const o = this.h?.children[0]; this.si = si && !!this.A; if (o && this.A) o.position.z = (this.h.slitta ?? 0) + (this.si ? this.A.slitta : 0); if (!this.si) this.k = 0; }
  dita() { return this.k > .5 ? PRESE[`tobia:${this.nome}:l`].d : null; }
  dir(a, b, out) { return out.setFromMatrixPosition(this.rig.bones[b].matrixWorld).sub(F.setFromMatrixPosition(this.rig.bones[a].matrixWorld)).normalize(); }
  // rotazione attorno al manico che allinea le dita (asse -y dell'oggetto) all'avambraccio: il polso resta dritto
  polso(lato, asse, out) { this.dir('lowerarm_' + lato, 'hand_' + lato, out); out.addScaledVector(asse, -out.dot(asse)); return out.lengthSq() < .02 ? null : out.normalize().negate(); }
  passo(dt, { stretta, guardia, parata }) { // da chiamare dopo Rig.update
    const r = this.rig; if (!this.si) return; this.k = morbido(this.k, stretta ? 1 : 0, 1 - Math.exp(-dt * (stretta ? 16 : 13))); this.g = morbido(this.g, guardia ? 1 : 0, 1 - Math.exp(-dt * (guardia ? 8 : 26))); this.pa = morbido(this.pa, parata ? 1 : 0, 1 - Math.exp(-dt * 20)); if (this.k < .01) { this.y = null; return; }
    const g = r.g, A = this.A, z0 = PRESE[`tobia:${this.nome}:r`].c[2]; g.updateMatrixWorld(true); for (const x of this.q) x.q.copy(x.b.quaternion);
    g.getWorldQuaternion(Q1); this.palo.l.set(.75, -1, -.25).applyQuaternion(Q1); this.palo.r.set(-.75, -1, -.25).applyQuaternion(Q1);
    // dove va l'arma: posa della clip, poi guardia e parata
    this.h.matrixWorld.decompose(P, Q0, sc); C.set(0, 0, z0).applyMatrix4(this.h.matrixWorld);
    if (this.g > .005) { const [a, d] = A.guardia, [b, e] = A.parata, k = this.pa; P0.fromArray(a).lerp(P1.fromArray(b), k).applyMatrix4(g.matrixWorld); D.fromArray(d).lerp(P1.fromArray(e), k).normalize().applyQuaternion(Q1); Y.set(0, 0, 0); r.reach('r', P1.copy(P0).addScaledVector(this.palo.r, .05), this.palo.r); if (!this.polso('r', D, Y)) Y.set(0, 1, 0); X.crossVectors(Y, D).normalize(); Y.crossVectors(D, X); M.makeBasis(X, Y, D); const w = this.g * this.g * (3 - 2 * this.g); C.lerp(P0, w); Q0.slerp(Q1.setFromRotationMatrix(M), w); }
    // la sinistra deve arrivarci
    D.set(0, 0, 1).applyQuaternion(Q0); const L = r.bones.upperarm_l, E = r.bones.lowerarm_l, H = r.bones.hand_l; P0.setFromMatrixPosition(L.matrixWorld); const l = P0.distanceTo(F.setFromMatrixPosition(E.matrixWorld)) + F.distanceTo(P1.setFromMatrixPosition(H.matrixWorld)); P1.copy(C).addScaledVector(D, -A.passo).sub(P0); const m = P1.length() - (l * .965 + .035); if (m > 0) C.addScaledVector(P1.normalize(), -m); this.m = m;
    this.posa(C, Q0, sc, z0); r.grasp('r', this.o, this.nome, this.palo.r); this.h.updateWorldMatrix(true, false);
    // mano sinistra sull'arma dov'e' davvero
    this.h.matrixWorld.decompose(P, Q0, sc); C.set(0, 0, z0 - A.passo).applyMatrix4(this.h.matrixWorld); D.set(0, 0, 1).applyQuaternion(Q0); r.reach('l', P1.copy(C).addScaledVector(this.palo.l, .03), this.palo.l); if (this.polso('l', D, Y)) { if (this.y) { Y.lerp(P0.copy(this.y).applyQuaternion(Q0), Math.exp(-dt * 18)); Y.addScaledVector(D, -Y.dot(D)).normalize(); } (this.y ??= V()).copy(Y).applyQuaternion(Q1.copy(Q0).invert()); X.crossVectors(Y, D).normalize(); M.makeBasis(X, Y, D); Q0.setFromRotationMatrix(M); }
    this.posa(C, Q0, sc, z0); r.grasp('l', this.o, this.nome, this.palo.l);
    if (this.k < .995) { const w = this.k * this.k * (3 - 2 * this.k); for (const x of this.q) x.b.quaternion.slerpQuaternions(x.q, Q1.copy(x.b.quaternion), w); r.untwist(); g.updateMatrixWorld(true); }
  }
  posa(c, q, s, z) { this.o.matrixWorld.compose(P1.set(0, 0, -z * s.z).applyQuaternion(q).add(c), q, s); }
}
