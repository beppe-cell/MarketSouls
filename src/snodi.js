// Braccio con i limiti di un braccio vero. Data la mano (posto e verso), l'unica liberta' che resta e' il giro del gomito attorno alla retta spalla-polso:
// si sceglie il giro che tiene omero, avambraccio e polso dentro la loro escursione (Tolani, Goswami e Badler 2000, "Real-time inverse kinematics techniques for anthropomorphic limbs").
// Il gomito piega su un cardine solo: la torsione dell'omero si ricava da li', cosi' l'avambraccio non esce mai di lato. Se la mano chiede troppo, e' la mano (con l'arma) a cedere.
// Convenzione a T: braccio di lato, palmo in giu', incavo del gomito in avanti = tutto a zero. Angoli in radianti, segni uguali per i due lati.
import * as T from 'three';
const D = Math.PI / 180;
// escursione attiva di riferimento (tabelle cliniche in docs/FRAMEWORK.md); omero: esterna negativa, interna positiva; torce: pronazione positiva; flette: verso il palmo; devia: verso il pollice
export const LIMITI = { omero: [-80 * D, 85 * D], torce: [-82 * D, 82 * D], flette: [-62 * D, 66 * D], devia: [-34 * D, 24 * D], gomito: [0, 145 * D] };
const V = () => new T.Vector3, Q = () => new T.Quaternion, clamp = (x, a, b) => x < a ? a : x > b ? b : x, wrap = a => a > Math.PI ? a - 2 * Math.PI : a < -Math.PI ? a + 2 * Math.PI : a;
const S = V(), E = V(), W = V(), dir = V(), n = V(), b = V(), u = V(), f = V(), X = V(), Y = V(), Z = V(), t = V(), m = V(), w = V(), Hd = Q(), H1 = Q(), U = Q(), Fq = Q(), C = Q(), rel = Q(), q = Q(), q1 = Q(), q2 = Q(), M = new T.Matrix4, best = {}, prova = {};
const torsione = r => wrap(2 * Math.atan2(r.x, r.w)); // giro attorno all'osso (asse x)
const soglia = (x, [a, z]) => { const c = (a + z) / 2, h = (z - a) / 2, e = (x - c) / h, o = Math.abs(e) - .82; return e * e * .22 + (o > 0 ? o * o * 60 : 0); };
export class Snodi {
  constructor(rig) {
    const R = this.R = {}; this.rig = rig; for (const s of 'lr') for (const o of ['clavicle_', 'upperarm_', 'lowerarm_', 'hand_']) { const z = Q(); new T.Matrix4().copy(rig.rest[o + s]).invert().decompose(V(), z, V()); R[o + s] = { q: z, i: z.clone().invert() }; }
    const c = Q(); this.petto = { i: Q() }; new T.Matrix4().copy(rig.rest.spine_03).invert().decompose(V(), c, V()); this.petto.i.copy(c).invert();
    // due memorie: la posa finale e la presa a due mani, che durante il passaggio dall'una all'altra vanno per conto loro
    this.m = {}; for (const c of ['posa', 'due']) { const b = this.m[c] = {}; for (const s of 'lr') { const k = s == 'l' ? 1 : -1, giu = Q().setFromUnitVectors(X.set(k, 0, 0), Y.set(k * .30, -.95, 0).normalize()), av = Q().setFromAxisAngle(Z.set(1, 0, 0), -.62), rif = av.multiply(giu); b[s] = { k, rif, d: V().set(k, 0, 0).applyQuaternion(rif), n: V(), y: V(), vivo: false }; } } this.b = this.m.posa;
  }
  usa(c) { this.b = this.m[c]; }
  azzera(c = 'posa') { this.m[c].l.vivo = this.m[c].r.vivo = false; }
  copia(da, a) { for (const s of 'lr') { const x = this.m[da][s], y = this.m[a][s]; y.n.copy(x.n); y.y.copy(x.y); y.vivo = x.vivo; } }
  delta(o, out) { this.rig.bones[o].getWorldQuaternion(out).multiply(this.R[o].i); return out; }
  // costo di un giro del gomito (a) e di un giro della mano attorno al manico (g)
  costo(B, a, g, o) {
    const k = B.k; H1.copy(Hd); w.copy(W); if (this.asse) { q.setFromAxisAngle(this.asse, g); H1.premultiply(q); w.sub(this.centro).applyQuaternion(q).add(this.centro); }
    dir.copy(w).sub(S); const L = this.l1 + this.l2; let d = dir.length(); o.manca = Math.max(0, d - L * .9965); dir.multiplyScalar(1 / d); d = clamp(d, this.corto * L, L * .9965); /* piu' in la' il gomito si blocca, piu' in qua l'avambraccio entra nel braccio */
    // normale di prima, riportata sul piano di adesso
    n.copy(this.n0).addScaledVector(dir, -this.n0.dot(dir)); if (n.lengthSq() < 1e-4) n.set(0, -1, 0).addScaledVector(dir, dir.y); n.normalize(); b.crossVectors(dir, n); n.multiplyScalar(Math.cos(a)).addScaledVector(b, Math.sin(a)); o.n.copy(n);
    const c = (this.l1 * this.l1 + d * d - this.l2 * this.l2) / (2 * this.l1 * d), h = Math.sqrt(Math.max(0, 1 - c * c)); u.copy(dir).multiplyScalar(c).addScaledVector(n, h); f.copy(dir).multiplyScalar(d).addScaledVector(u, -this.l1).normalize();
    X.copy(u).multiplyScalar(k); Z.copy(n).addScaledVector(u, -n.dot(u)).normalize().negate(); Y.crossVectors(Z, X); o.u.setFromRotationMatrix(M.makeBasis(X, Y, Z)); X.copy(f).multiplyScalar(k); Z.crossVectors(X, Y); o.f.setFromRotationMatrix(M.makeBasis(X, Y, Z)); o.piega = Math.acos(clamp(u.dot(f), -1, 1));
    rel.copy(o.f).invert().multiply(H1); o.torce = torsione(rel); q.set(Math.sin(o.torce / 2), 0, 0, Math.cos(o.torce / 2)); q1.copy(q).invert().multiply(rel); t.set(k, 0, 0).applyQuaternion(q1); o.flette = Math.atan2(-t.y, t.x * k); o.devia = Math.asin(clamp(t.z, -1, 1));
    q.copy(C).invert().multiply(o.u); t.set(k, 0, 0).applyQuaternion(q); q1.setFromUnitVectors(B.d, t).multiply(B.rif).invert().multiply(q); o.omero = torsione(q1);
    m.copy(u).multiplyScalar(this.l1).applyQuaternion(this.pi); const alto = m.y / this.l1, dentro = -k * m.x / this.l1; // gomito nel busto: basso e' riposo, verso l'interno e' fatica
    let urto = 0; if (this.corpo) for (const [x, y] of [[0, .035], [.55, .040]]) { m.copy(S).addScaledVector(u, this.l1).addScaledVector(f, this.l2 * x); for (const c of this.corpo.L) if (c.parte == 'busto' || c.parte == 'gamba') { const e = this.corpo.dentro(c, m, y); if (e > 0) urto += e * e; } if (k < 0) for (const c of this.corpo.scatole) { const e = this.corpo.scatola(c, m, y); if (e > 0) urto += e * e; } }
    const L_ = LIMITI; o.c = 900 * urto + soglia(o.omero, L_.omero) + 4000 * Math.max(0, Math.abs(o.omero - 2.5 * D) - 84 * D) ** 2 + soglia(o.torce, L_.torce) + 1.5 * soglia(o.flette, L_.flette) + 1.5 * soglia(o.devia, L_.devia) + .30 * Math.max(0, alto + .35) ** 2 + 5 * Math.max(0, dentro + .02) ** 2 + (o.manca / L * 40) ** 2 + this.cont * (a * a * .9 + g * g * .5); o.urto = urto; o.a = a; o.g = g; return o.c;
  }
  // mano: quaternione nel mondo dell'osso della mano, dove: polso nel mondo. asse e centro: il manico, se la mano puo' girarci attorno. Torna quanto la mano ha dovuto cedere (radianti).
  risolvi(s, dove, mano, dt, asse, centro) {
    const r = this.rig, B = this.b[s], bo = r.bones, ua = bo['upperarm_' + s], la = bo['lowerarm_' + s], ha = bo['hand_' + s]; ha.updateWorldMatrix(true, false); S.setFromMatrixPosition(ua.matrixWorld); E.setFromMatrixPosition(la.matrixWorld); t.setFromMatrixPosition(ha.matrixWorld); this.l1 = S.distanceTo(E); this.l2 = E.distanceTo(t); this.corto = Math.sqrt(this.l1 ** 2 + this.l2 ** 2 + 2 * this.l1 * this.l2 * Math.cos(LIMITI.gomito[1])) / (this.l1 + this.l2); W.copy(dove); this.asse = asse; this.centro = centro;
    this.delta('clavicle_' + s, C); bo.spine_03.getWorldQuaternion(this.pq ??= Q()); (this.pi ??= Q()).copy(this.pq).multiply(this.petto.i); q2.copy(this.pi); this.pi.invert(); Hd.copy(mano).multiply(this.R['hand_' + s].i); if (this.fedele) { (this.nc ??= V()).copy(E).sub(S); dir.copy(t).sub(S).normalize(); this.nc.addScaledVector(dir, -this.nc.dot(dir)); if (this.nc.lengthSq() < 1e-5) this.nc.set(B.k * .3, -.3, -1).applyQuaternion(this.pq); this.nc.normalize(); }
    // memoria nel busto: da un quadro all'altro il gomito non salta
    if (B.vivo) (this.n0 ??= V()).copy(B.n).applyQuaternion(q2); else { (this.n0 ??= V()).copy(E).sub(S); dir.copy(W).sub(S).normalize(); this.n0.addScaledVector(dir, -this.n0.dot(dir)); if (this.n0.lengthSq() < 1e-5) this.n0.set(B.k * .4, -1, -.3).applyQuaternion(q2); }
    if (asse && B.vivo && !this.fedele) { t.copy(B.y).applyQuaternion(q2); t.addScaledVector(asse, -t.dot(asse)); Y.set(0, 1, 0).applyQuaternion(Hd); Y.addScaledVector(asse, -Y.dot(asse)); if (t.lengthSq() > .02 && Y.lengthSq() > .02) { t.normalize(); Y.normalize(); const g = Math.atan2(X.crossVectors(Y, t).dot(asse), Y.dot(t)); q.setFromAxisAngle(asse, g); Hd.premultiply(q); W.sub(centro).applyQuaternion(q).add(centro); } }
    for (const o of [best, prova]) { o.n ??= V(); o.u ??= Q(); o.f ??= Q(); }
    // clip disegnate apposta (anziani): il gomito parte da dove l'ha messo l'animazione e se ne scosta di poco, senza memoria che lo tenga dal lato sbagliato
    if (this.fedele) { if (B.vivo && B.nc) { /* a braccio quasi teso il verso del gomito e' incerto: ci va girando, non di colpo */ dir.copy(W).sub(S).normalize(); this.nc.addScaledVector(dir, -this.nc.dot(dir)).normalize(); n.copy(B.nc).applyQuaternion(q2); n.addScaledVector(dir, -n.dot(dir)); if (n.lengthSq() > 1e-4) { n.normalize(); const g = Math.atan2(X.crossVectors(n, this.nc).dot(dir), n.dot(this.nc)), v = dt * 10; if (Math.abs(g) > v) this.nc.copy(n).applyQuaternion(q.setFromAxisAngle(dir, g > 0 ? v : -v)); } } (B.nc ??= V()).copy(this.nc).applyQuaternion(this.pi); this.n0.copy(this.nc); this.cont = 1; let c = this.costo(B, 0, 0, best), a = 0, g = 0; const P = asse ? 2 : 0; for (let i = -3; i <= 3; i++) for (let j = -P; j <= P; j++) { const z = this.costo(B, i * .2, j * .4, prova); if (z < c - 1e-6) { c = z; a = i * .2; g = j * .4; } } for (let p = .1; p > .02; p *= .5) for (const [x, y] of asse ? [[p, 0], [-p, 0], [0, p * 2], [0, -p * 2]] : [[p, 0], [-p, 0]]) { const z = this.costo(B, clamp(a + x, -.6, .6), g + y, prova); if (z < c - 1e-6) { c = z; a = prova.a; g = prova.g; } } const v = B.vivo && B.a != null; B.a = v ? B.a + clamp(a - B.a, -dt * 4, dt * 4) : a; B.g = v ? B.g + clamp(g - B.g, -dt * 5, dt * 5) : g; this.costo(B, B.a, B.g, best); this.dt = dt; const y = this.scrivi(s, B, best, q2); this.dt = 0; return y; } B.a = null;
    this.cont = B.vivo ? 1 : .02; const va = B.vivo ? dt * 15 : 9, vg = B.vivo ? dt * 18 : 9; let c = this.costo(B, 0, 0, best), a = 0, g = 0;
    const tenta = (x, y) => { x = clamp(x, -va, va); y = clamp(y, -vg, vg); const z = this.costo(B, x, y, prova); if (z < c - 1e-6) { c = z; a = x; g = y; } };
    if (!B.vivo || c > .9) { const N = B.vivo ? 5 : 12, P = asse ? N : 0, x1 = Math.min(va, Math.PI), y1 = Math.min(vg, Math.PI); for (let i = -N; i <= N; i++) for (let j = -P; j <= P; j++) tenta(i / N * x1, P ? j / P * y1 : 0); }
    for (let p = Math.min(.30, va); p > .012; p *= .5) { const a0 = a, g0 = g; tenta(a0 + p, g0); tenta(a0 - p, g0); if (asse) { tenta(a, g0 + p); tenta(a, g0 - p); } }
    this.costo(B, a, g, best);
    // braccio incastrato nel corpo: il giro buono e' dall'altra parte. Si cerca su tutto il giro e ci si va alla velocita' di sempre, passando fuori
    if (B.vivo && best.urto > 1.2e-4) { const k = this.cont; this.cont = .02; let z = this.costo(B, a, g, prova) * .8, x1 = a, y1 = g; const Pg = asse ? 4 : 0; for (let i = -9; i <= 9; i++) for (let j = -Pg; j <= Pg; j++) { const x = i / 9 * Math.PI, y = Pg ? g + j / 4 * 1.6 : 0, e = this.costo(B, x, y, prova); if (e < z) { z = e; x1 = x; y1 = y; } } this.cont = k; a = clamp(x1, -va, va); g = clamp(y1, -vg, vg); this.costo(B, a, g, best); }
    return this.scrivi(s, B, best, q2);
  }
  scrivi(s, B, o, pq) {
    const r = this.rig, bo = r.bones, L = LIMITI, k = B.k; let tz = clamp(o.torce, ...L.torce), fl = clamp(o.flette, ...L.flette), de = clamp(o.devia, ...L.devia);
    if (this.fedele && this.dt) { const v = this.dt * 13, z = (x, p) => clamp(x, p - v, p + v); if (B.vivo && B.tz != null) { tz = z(tz, B.tz); fl = z(fl, B.fl); de = z(de, B.de); } B.tz = tz; B.fl = fl; B.de = de; } else B.tz = null; // un braccio vero non gira di scatto
    const cede = Math.abs(tz - o.torce) + Math.abs(fl - o.flette) + Math.abs(de - o.devia); B.n.copy(o.n).applyQuaternion(this.pi); B.vivo = true; this.o = o;
    const metti = (nome, mondo) => { const x = bo[nome]; x.parent.getWorldQuaternion(q1).invert(); x.quaternion.copy(q1.multiply(mondo)); x.updateWorldMatrix(false, false); };
    metti('upperarm_' + s, q.copy(o.u).multiply(this.R['upperarm_' + s].q)); Fq.copy(o.f).multiply(q.set(Math.sin(tz / 2), 0, 0, Math.cos(tz / 2))); metti('lowerarm_' + s, q.copy(Fq).multiply(this.R['lowerarm_' + s].q));
    if (cede > 1e-4) { const cd = Math.cos(de); t.set(k * Math.cos(fl) * cd, -Math.sin(fl) * cd, Math.sin(de)); X.set(k, 0, 0); H1.copy(Fq).multiply(q.setFromUnitVectors(X, t)); }
    B.y.set(0, 1, 0).applyQuaternion(H1).applyQuaternion(this.pi); /* dorso della mano: il pollice sta lungo il manico e non dice quanto e' girata */ metti('hand_' + s, q.copy(H1).multiply(this.R['hand_' + s].q)); bo['hand_' + s].updateWorldMatrix(false, true); return cede;
  }
  // la posa com'e' (clip, critici, puntamento): stessa mano, braccio in ordine
  ordina(s, dt) { const h = this.rig.bones['hand_' + s]; h.updateWorldMatrix(true, false); return this.risolvi(s, Pw.setFromMatrixPosition(h.matrixWorld), h.getWorldQuaternion(Qw), dt); }
}
const Pw = V(), Qw = Q();
