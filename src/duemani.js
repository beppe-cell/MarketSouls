// Arma impugnata a due mani (senza scudo). La destra tiene l'arma come sempre; la sinistra stringe piu' in basso con la stessa presa allo specchio (src/prese.js).
// In guardia e in parata l'arma va in una posa scelta qui. Nei colpi le clip nascono per una mano sola: la seconda ci arriverebbe solo rompendosi il polso. Quindi la clip muove
// gambe, bacino e busto, e le braccia portano l'arma lungo un arco proprio, sempre davanti allo sterno: e' il busto che taglia, le mani lo accompagnano (come insegna la scherma a due mani).
// Tutto passa da src/snodi.js: spalle, gomiti, avambracci e polsi restano nella loro escursione; se qualcosa non torna cede l'arma, mai il braccio.
import * as T from 'three';
import { PRESE } from './prese.js';
import { punti } from './ingombro.js';
const n = v => { const l = Math.hypot(...v); return v.map(x => x / l); };
// passo: distanza fra le mani; slitta: quanto la mano destra risale sull'arma; guardia e parata: dove sta la mano destra (davanti al bacino, x verso la sinistra di chi guarda avanti) e dove punta l'arma
const ARMI = {
  spazzolone: { passo: .34, slitta: 0, guardia: [[-.17, 1.04, .37], n([-.74, .62, .26])], parata: [[-.21, 1.31, .41], n([-.90, .40, .12])] },
  mannaia: { passo: .102, slitta: 0, guardia: [[-.10, 1.05, .36], n([-.24, .82, .52])], parata: [[-.10, 1.27, .40], n([-.62, .76, .14])] },
  baguette: { passo: .102, slitta: -.045, guardia: [[-.10, 1.03, .36], n([-.26, .78, .57])], parata: [[-.13, 1.27, .40], n([-.72, .67, .14])] },
  timone: { passo: .27, slitta: 0, guardia: [[-.18, 1.07, .40], n([-.70, .66, .26])], parata: [[-.21, 1.29, .41], n([-.90, .40, .12])] },
  ombrello: { passo: .095, slitta: -.050, guardia: [[-.10, 1.03, .36], n([-.26, .78, .57])], parata: [[-.02, 1.04, .36], n([.06, .50, .90])] }, // in parata si apre: la tela sta davanti al busto
  merluzzo: { passo: .102, slitta: -.030, guardia: [[-.10, 1.03, .36], n([-.26, .78, .57])], parata: [[-.13, 1.27, .40], n([-.72, .67, .14])] },
  // due manici: la sinistra sta in fondo alla lama, col pollice verso l'altra (gira)
  formaggio: { passo: -.566, slitta: 0, gira: 1, guardia: [[-.27, 1.03, .34], n([1, .10, .08])], parata: [[-.28, 1.30, .36], n([1, .06, .05])] },
};
ARMI.penna = { ...ARMI.spazzolone, passo: .20 }; ARMI.timbro = { ...ARMI.spazzolone, passo: .30 };
for (const k of ['sponda', 'vassoio']) PRESE[`tobia:${k}:l`] = PRESE['tobia:coperchio:l']; // stessa maniglia
for (const k in ARMI) { const r = PRESE[`tobia:${k}:r`]; PRESE[`tobia:${k}:l`] ??= { d: r.d, p: [-r.p[0], r.p[1], r.p[2]], q: [r.q[0], -r.q[1], -r.q[2], r.q[3]], c: r.c, a: r.a }; }
// Archi dei colpi, nel riferimento del torace (origine a meta' fra le spalle, x verso la sinistra, y in su, z in avanti; metri di un corpo di scala 1): [istante della clip, mano destra, punta: gradi a sinistra dell'avanti, gradi in su].
// Le tappe stanno dentro la mappa di quello che due braccia sanno fare insieme: la punta non scende sotto i 20-30 gradi dal petto, a portarla in basso e' il busto che si piega.
const LUNGA = { // aste: mani larghe. La destra sta avanti, quindi la punta resta a destra dello sterno e il fondo passa accanto all'anca sinistra, mai davanti alla pancia. A spazzare da un lato all'altro sono bacino e busto
  Sword_Regular_A: [[0, [-.12, -.10, .36], -95, 42], [.11, [-.12, .0, .30], -120, 40], [.20, [-.08, -.14, .42], -70, 28], [.29, [-.02, -.14, .45], -34, 22], [.43, [.0, -.10, .42], -20, 48]],
  Sword_Regular_B: [[0, [-.02, -.09, .42], -22, 50], [.13, [-.02, .02, .40], -24, 68], [.24, [-.02, -.12, .45], -30, 28], [.33, [-.07, -.14, .43], -48, 23], [.53, [-.13, -.10, .40], -84, 36]],
  Sword_Regular_C: [[0, [-.10, -.08, .42], -40, 62], [.32, [-.08, .06, .32], -112, 54], [.55, [-.01, .10, .25], -140, 60], [.66, [-.03, .0, .44], -55, 52], [.74, [-.03, -.16, .45], -34, 22], [1.2, [-.08, -.18, .42], -50, 30]],
  Sword_Attack: [[0, [-.12, -.12, .36], -85, 46], [.18, [-.04, .06, .29], -122, 56], [.34, [.0, .10, .24], -142, 60], [.42, [-.03, .0, .44], -55, 52], [.50, [-.03, -.16, .45], -34, 22], [1.0, [-.08, -.18, .42], -50, 30]],
  Sword_Dash_RM: [[0, [-.08, -.10, .40], -50, 50], [.15, [-.02, .02, .40], -26, 68], [.26, [-.02, -.12, .45], -30, 28], [.36, [-.07, -.14, .43], -48, 24], [.7, [-.12, -.12, .41], -76, 38]] };
const CORTA = { // mani unite
  Sword_Regular_A: [[0, [-.10, -.10, .36], -80, 50], [.11, [-.10, .06, .32], -130, 42], [.20, [-.04, -.27, .36], -55, 30], [.29, [.0, -.34, .33], 10, 27], [.43, [.04, -.24, .36], 45, 48]],
  Sword_Regular_B: [[0, [.04, -.20, .37], 50, 52], [.13, [.07, -.05, .39], 88, 60], [.24, [.0, -.22, .42], 4, 38], [.33, [-.03, -.20, .42], -42, 38], [.53, [-.10, -.16, .42], -88, 38]],
  Sword_Regular_C: [[0, [-.10, -.16, .42], -88, 38], [.32, [-.10, .0, .34], -130, 50], [.55, [-.04, .08, .26], -155, 58], [.66, [-.01, -.12, .42], -25, 58], [.74, [.0, -.34, .35], -5, 24], [1.2, [-.02, -.32, .33], -15, 32]],
  Sword_Attack: [[0, [-.10, -.14, .36], -70, 58], [.18, [-.06, .06, .30], -140, 56], [.34, [-.03, .10, .24], -158, 56], [.42, [-.01, -.10, .42], -25, 60], [.50, [.0, -.34, .35], -5, 24], [1.0, [-.02, -.32, .33], -15, 32]],
  Sword_Dash_RM: [[0, [-.08, -.16, .36], -50, 60], [.15, [.03, -.07, .43], 58, 60], [.26, [.0, -.26, .40], 8, 34], [.36, [-.03, -.22, .41], -42, 38], [.7, [-.09, -.18, .40], -80, 40]] };
const MANICI = { // due manici: la lama resta di traverso davanti al petto e le braccia la spingono, come si fa sulla forma
  Sword_Regular_A: [[0, [-.27, -.26, .34], 88, 6], [.12, [-.27, -.06, .27], 92, -14], [.24, [-.27, -.16, .47], 88, -6], [.43, [-.27, -.26, .43], 88, 4]],
  Sword_Regular_B: [[0, [-.27, -.26, .43], 88, 4], [.15, [-.27, -.24, .28], 92, 15], [.27, [-.27, -.14, .47], 94, 5], [.53, [-.27, -.22, .40], 90, 0]],
  Sword_Regular_C: [[0, [-.27, -.22, .38], 90, 0], [.50, [-.28, .10, .28], 90, 2], [.73, [-.28, -.27, .46], 90, 0], [1.2, [-.28, -.28, .40], 90, 0]],
  Sword_Attack: [[0, [-.27, -.26, .34], 90, 4], [.32, [-.28, .11, .27], 90, 1], [.48, [-.28, -.27, .46], 90, 0], [1.0, [-.28, -.28, .40], 90, 0]],
  Sword_Dash_RM: [[0, [-.27, -.24, .34], 90, 4], [.16, [-.27, -.10, .32], 90, -2], [.27, [-.28, -.14, .48], 90, 1], [.7, [-.28, -.22, .42], 90, 2]] };
// timone: in fondo ha l'ansa larga un palmo, quindi sta piu' avanti e piu' alto, e si carica meno dietro la testa (pesa)
const ANSA = {}; for (const c in LUNGA) ANSA[c] = LUNGA[c].map(([t, [x, y, z], az, el]) => [t, [x - .035, y + .035, Math.min(.47, z + .03)], Math.max(-112, az - 6), el < 40 ? el - 3 : az > -60 && el < 60 ? 60 : el]); ANSA.Sword_Dash_RM = [[0, [-.10, -.04, .43], -56, 56], [.15, [-.06, .05, .44], -46, 66], [.26, [-.10, -.04, .47], -62, 32], [.36, [-.14, -.05, .47], -68, 38], [.7, [-.13, .0, .45], -66, 56]]; for (const c of ['Sword_Regular_C', 'Sword_Attack']) for (const m of ANSA[c]) if (m[2] < -90) { m[2] = -90; m[3] = 52; m[1][2] = Math.max(.32, m[1][2]); } ANSA.Sword_Regular_A[4] = [.43, [-.10, -.06, .45], -56, 40]; ANSA.Sword_Regular_B[0] = [0, [-.10, -.04, .46], -54, 46];
const GR = Math.PI / 180, ARCHI = { ansa: ANSA, asta: LUNGA, corta: CORTA, manici: MANICI };
for (const F of Object.values(ARCHI)) for (const c in F) F[c] = F[c].map(([t, p, az, el]) => ({ t, p: new T.Vector3(...p), d: new T.Vector3(Math.sin(az * GR) * Math.cos(el * GR), Math.sin(el * GR), Math.cos(az * GR) * Math.cos(el * GR)) }));
for (const k in ARMI) ARMI[k].archi = ARCHI[ARMI[k].gira ? 'manici' : k == 'timone' ? 'ansa' : ARMI[k].passo > .15 ? 'asta' : 'corta'];
const V = () => new T.Vector3, P = V(), D = V(), Dl = V(), C = V(), Cl = V(), O = V(), sc = V(), P0 = V(), P1 = V(), W = V(), X = V(), Y = V(), Q0 = new T.Quaternion, Q1 = new T.Quaternion, QH = new T.Quaternion, Q0b = new T.Quaternion, Qp = new T.Quaternion, M = new T.Matrix4;
const L_colpo = (guardia, A, n) => !guardia && A.archi[n], solo = k => k.parte.startsWith('braccio'), morbido = (x, v, k) => x + (v - x) * k, ss = x => x * x * (3 - 2 * x);
// quanto il busto resta piegato in un colpo a due mani: oltre questi gradi le braccia davanti al petto finirebbero nelle cosce
const PIEGA = 14 * Math.PI / 180, RESTO = .22;
// punto dell'arco all'istante t: Catmull-Rom non uniforme (tangenti alle differenze finite), quindi niente spigoli fra una tappa e l'altra
function arco(L, t, p, d) {
  let i = 0; while (i < L.length - 2 && t > L[i + 1].t) i++; const a = L[i], b = L[i + 1], z = L[i - 1] ?? a, y = L[i + 2] ?? b, h = b.t - a.t, x = Math.max(0, Math.min(1, (t - a.t) / h)), x2 = x * x, x3 = x2 * x, h0 = 2 * x3 - 3 * x2 + 1, h1 = x3 - 2 * x2 + x, h2 = 3 * x2 - 2 * x3, h3 = x3 - x2;
  for (const [o, k] of [[p, 'p'], [d, 'd']]) for (const e of 'xyz') { const ma = a == z ? 0 : (b[k][e] - z[k][e]) / (b.t - z.t) * h, mb = b == y ? 0 : (y[k][e] - a[k][e]) / (y.t - a.t) * h; o[e] = h0 * a[k][e] + h1 * ma + h2 * b[k][e] + h3 * mb; } d.normalize();
}
export class DueMani {
  constructor(rig) { this.rig = rig; this.k = 0; this.g = 1; this.pa = 0; this.ar = { p: V(), d: V() }; this.di = { p: V(), d: V() }; this.fu = { p: V(), d: V() }; this.fine = { l: { p: V(), q: new T.Quaternion }, r: { p: V(), q: new T.Quaternion } }; this.o = new T.Object3D; this.o.matrixAutoUpdate = false; }
  arma(k, h) { this.nome = k; this.A = ARMI[k]; this.pt = null; this.h = h; this.k = 0; }
  attiva(si) { const o = this.h?.children[0]; this.si = si && !!this.A; if (o && this.A) o.position.z = (this.h.slitta ?? 0) + (this.si ? this.A.slitta : 0); if (!this.si) this.k = 0; }
  dita() { return this.k > .5 ? PRESE[`tobia:${this.nome}:l`].d : null; }
  passo(dt, { stretta, guardia, parata }) { // da chiamare dopo Rig.update
    const r = this.rig, B = r.bones; if (!this.si) return; this.k = morbido(this.k, stretta ? 1 : 0, 1 - Math.exp(-dt * (stretta ? 16 : 13))); if (guardia) this.g = morbido(this.g, 1, 1 - Math.exp(-dt * 9)); this.pa = morbido(this.pa, parata ? 1 : 0, 1 - Math.exp(-dt * 16)); if (this.k < .01) { this.k0 = 0; this.n = null; return; }
    const g = r.g, A = this.A, z0 = PRESE[`tobia:${this.nome}:r`].c[2], s = r.scale, S = r.snodi; g.updateMatrixWorld(true); if (!this.k0) S.azzera('due'); for (const l of 'lr') { const m = B['hand_' + l].matrixWorld, F = this.fine[l]; F.p.setFromMatrixPosition(m); B['hand_' + l].getWorldQuaternion(F.q); } this.h.matrixWorld.decompose(P, Q0, sc);
    r.dritto(L_colpo(guardia, A, r.n) ? ss(this.k) : 0, dt, PIEGA, RESTO);
    // torace: origine a meta' fra le spalle
    O.setFromMatrixPosition(B.upperarm_l.matrixWorld).add(P1.setFromMatrixPosition(B.upperarm_r.matrixWorld)).multiplyScalar(.5); B.spine_03.getWorldQuaternion(Qp).multiply(S.petto.i); g.getWorldQuaternion(Q1);
    const G = A.guardia, H = A.parata, k = ss(this.pa); C.fromArray(G[0]).lerp(P1.fromArray(H[0]), k).applyMatrix4(g.matrixWorld); D.fromArray(G[1]).lerp(P1.fromArray(H[1]), k).normalize().applyQuaternion(Q1);
    // nei colpi: l'arco. Quando la clip cambia si parte da dove l'arma si trova, e lo scarto si consuma in un decimo di secondo
    const L = !guardia && A.archi[r.n], I = Q0b.copy(Qp).invert(); if (L) { arco(L, r.t, this.ar.p, this.ar.d); if (this.n != r.n) { this.fu.p.copy(this.k0 ? this.di.p : this.ar.p).sub(this.ar.p); this.fu.d.copy(this.k0 ? this.di.d : this.ar.d).sub(this.ar.d); this.tf = 0; this.g = 0; } this.tf += dt; const w = 1 - ss(Math.min(1, this.tf / .13)); this.ar.p.addScaledVector(this.fu.p, w); this.ar.d.addScaledVector(this.fu.d, w).normalize(); } this.n = L ? r.n : null;
    if (this.g < .995) { const w = ss(this.g); P0.copy(this.ar.p).multiplyScalar(s).applyQuaternion(Qp).add(O); P1.copy(this.ar.d).applyQuaternion(Qp); C.lerpVectors(P0, C, w); D.lerp(P1, 1 - w).normalize(); }
    // negli affondi il bacino scende e la coscia sale: il fondo dell'arma e le mani restano sopra
    if (!this.pt) { this.pt = punti(this.h).map(u => ({ ...u, p: u.p.clone().setZ(u.p.z - z0) })); this.retro = Math.max(.06, A.passo); for (const z of [0, -A.passo]) this.pt.push({ p: new T.Vector3(0, 0, z), r: .052, mano: true }); }
    { const x = B.pelvis.getWorldPosition(P1).y + .19 * s - (C.y - Math.max(0, D.y) * this.retro * s), m = .05 * s; if (x > -m) C.y += Math.min(.12 * s, x > m ? x : (x + m) ** 2 / (4 * m)); }
    this.di.p.copy(C).sub(O).applyQuaternion(I).divideScalar(s); this.di.d.copy(D).applyQuaternion(I); this.k0 = 1;
    // ne' l'arma ne' le mani entrano in busto, testa e gambe: l'arco si allarga quanto serve, dalla stessa parte di un attimo prima
    const I2 = r.corpo; I2.avanti = (this.av ??= V()).set(0, 0, 1).applyQuaternion(Qp); I2.su = (this.sv ??= V()).copy(this.av).multiplyScalar(.7); this.sv.y += .7; this.sv.normalize(); I2.posa();
    this.gira(D, Q0); I2.corregge('due', C, Q0, this.pt, solo, s, dt, Qp); D.set(0, 0, 1).applyQuaternion(Q0);
    // tutte e due le mani devono arrivarci: se una non ci arriva l'arma si avvicina, se una e' addosso alla spalla l'arma si scosta
    for (let i = 0; i < 4; i++) { for (const [lato, z] of [['l', A.passo], ['r', 0]]) { P0.setFromMatrixPosition(B['upperarm_' + lato].matrixWorld); P1.copy(C).addScaledVector(D, -z * s).sub(P0); const l = P1.length(), m = Math.max(0, l - r.braccio * .985) + Math.min(0, l - r.braccio * .40); if (m) C.addScaledVector(P1.normalize(), -m); } if (I2.scansa(C, Q0, this.pt, solo, s, 4) < .004) break; D.set(0, 0, 1).applyQuaternion(Q0); }
    // la destra porta l'arma: attorno al manico puo' girare quanto vuole il polso
    S.usa('due'); S.corpo = I2; D.set(0, 0, 1).applyQuaternion(Q0); this.posa(C, Q0, sc, z0); r.mano('r', this.o, this.nome, W, QH); S.risolvi('r', W, QH, dt, D, C); this.h.updateWorldMatrix(true, false);
    // la sinistra va sul manico dov'e' davvero
    this.h.matrixWorld.decompose(P, Q0, sc); Cl.set(0, 0, z0 - A.passo).applyMatrix4(this.h.matrixWorld); Dl.set(0, 0, 1).applyQuaternion(Q0); if (A.gira) Q0.multiply(Q1.setFromAxisAngle(Y.set(0, 1, 0), Math.PI)); this.posa(Cl, Q0, sc, z0); r.mano('l', this.o, this.nome, W, QH); S.risolvi('l', W, QH, dt, Dl, Cl);
    // mentre la seconda mano arriva o se ne va: ogni mano sta fra la clip e il manico, e il braccio si risolve li'
    if (this.k < .995) { const w = ss(this.k); for (const l of 'rl') { const F = this.fine[l], h = B['hand_' + l]; F.p.lerp(P1.setFromMatrixPosition(h.matrixWorld), w); F.q.slerp(h.getWorldQuaternion(Q1), w); } S.usa('posa'); for (const l of 'rl') S.risolvi(l, this.fine[l].p, this.fine[l].q, dt); } else S.copia('due', 'posa'); S.usa('posa'); I2.avanti = null; r.untwist(); g.updateMatrixWorld(true);
  }
  // un verso qualsiasi attorno al manico, vicino a quello che aveva
  gira(d, q) { Y.set(0, 1, 0).applyQuaternion(q); Y.addScaledVector(d, -Y.dot(d)); if (Y.lengthSq() < .02) Y.set(1, 0, 0).applyQuaternion(q).addScaledVector(d, -X.set(1, 0, 0).applyQuaternion(q).dot(d)); Y.normalize(); X.crossVectors(Y, d).normalize(); q.setFromRotationMatrix(M.makeBasis(X, Y, d)); }
  posa(c, q, s, z) { this.o.matrixWorld.compose(P1.set(0, 0, -z * s.z).applyQuaternion(q).add(c), q, s); }
}
