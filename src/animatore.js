// Strato di animazione sopra le clip: transizioni con inerzia, piedi piantati, corpo che si inclina, braccia in ritardo, respiro.
// Fonti: Bollo, "Inertialization" (GDC 2018) e Holden, theorangeduck.com (molla critica sullo scarto fra posa vecchia e nuova);
// Epic, "Pose Warping" (il passo si allunga o si accorcia sulla velocita' vera).
import { ipo } from './mate.js';
import { Quaternion, Vector3 } from 'three';
const q = new Quaternion, q1 = new Quaternion, q2 = new Quaternion, V = () => new Vector3, LN2 = Math.log(2), clamp = (v, a, b) => v < a ? a : v > b ? b : v, wrap = a => { a = (a + Math.PI) % (2 * Math.PI); return a < 0 ? a + Math.PI : a - Math.PI; };
const log = (a, o, i) => { let { x, y, z, w } = a; if (w < 0) { x = -x; y = -y; z = -z; w = -w; } const s = ipo(x, y, z), k = s < 1e-6 ? 2 : 2 * Math.atan2(s, w) / s; o[i] = x * k; o[i + 1] = y * k; o[i + 2] = z * k; };
const exp = (o, i, a) => { const x = o[i], y = o[i + 1], z = o[i + 2], t = ipo(x, y, z), k = t < 1e-6 ? .5 : Math.sin(t / 2) / t; return a.set(x * k, y * k, z * k, Math.cos(t / 2)); };
const BUSTO = /^(spine|neck|Head|clavicle|upperarm|lowerarm|hand)/;

// Una sola clip suona per canale. Al cambio si misura lo scarto fra cio' che si vedeva e la nuova posa, con la sua velocita', e lo si spegne: nessun fotogramma e' la media di due gesti.
export class Inerzia {
  constructor(raw) { const n = raw.length; this.raw = raw; this.su = raw.map(e => BUSTO.test(e.b.name)); this.o = new Float32Array(n * 3); this.v = new Float32Array(n * 3); this.w = new Float32Array(n * 3); this.t = new Float32Array(3); this.out = raw.map(e => e.q.clone()); this.pel = raw.findIndex(e => e.b.name == 'pelvis'); this.po = V(); this.pv = V(); this.pw = V(); this.pout = V(); this.h = [.05, .05]; this.vivo = [0, 0]; this.pronto = false; }
  // salto: per canale (0 gambe, 1 busto) la durata della dissolvenza chiesta, o 0
  passo(dt, salto) {
    const { raw, su, o, v, w, t, out } = this; dt = Math.max(1e-4, dt); const buco = dt > .15 || !this.pronto; if (buco) { this.vivo[0] = this.vivo[1] = 0; o.fill(0); v.fill(0); w.fill(0); this.po.set(0, 0, 0); this.pv.set(0, 0, 0); }
    for (let c = 0; c < 2; c++) if (salto[c] && !buco) { this.h[c] = Math.max(.004, salto[c] * .32); this.vivo[c] = salto[c] * 5; } else this.vivo[c] -= dt;
    const y = this.h.map(h => 2 * LN2 / h), e = y.map(y => Math.exp(-y * dt)), pel = raw[this.pel];
    for (let i = 0, k = 0; i < raw.length; i++, k += 3) {
      const c = su[i] ? 1 : 0, b = raw[i].b, n = b.quaternion;
      if (salto[c] && !buco) { log(q.copy(n).invert().premultiply(out[i]), o, k); for (let j = 0; j < 3; j++) v[k + j] = clamp(w[k + j] * .55, -5, 5); }
      if (this.vivo[c] > 0) { for (let j = k; j < k + 3; j++) { const J = v[j] + o[j] * y[c]; o[j] = e[c] * (o[j] + J * dt); v[j] = e[c] * (v[j] - J * y[c] * dt); } n.premultiply(exp(o, k, q)); }
      log(q.copy(out[i]).invert().premultiply(n), t, 0); for (let j = 0; j < 3; j++) w[k + j] = buco ? 0 : t[j] / dt; out[i].copy(n);
    }
    if (pel) { const p = pel.b.position, { po, pv, pw, pout } = this; if (salto[0] && !buco) { po.copy(pout).sub(p); pv.copy(pw).multiplyScalar(.55).clampLength(0, 1.5); } if (this.vivo[0] > 0) for (const a of ['x', 'y', 'z']) { const J = pv[a] + po[a] * y[0]; po[a] = e[0] * (po[a] + J * dt); pv[a] = e[0] * (pv[a] - J * y[0] * dt); p[a] += po[a]; } if (buco) pw.set(0, 0, 0); else pw.copy(p).sub(pout).divideScalar(dt); pout.copy(p); }
    this.pronto = true;
  }
}

// Peso del corpo: inclinazione in partenza, frenata e curva; braccia e testa che arrivano dopo; respiro che cresce con la fatica.
export class Peso {
  constructor() { this.p = V(); this.v = V(); this.a = V(); this.ry = 0; this.i = [0, 0]; this.iv = [0, 0]; this.m = [0, 0]; this.mv = [0, 0]; this.f = Math.random() * 6; this.on = false; }
  misura(dt, pos, ry) {
    const { p, v, a } = this, vx = (pos.x - p.x) / dt, vz = (pos.z - p.z) / dt, salto = !this.on || ipo(vx, vz) > 12 || dt > .15, k = 1 - Math.exp(-dt * 22); this.salto = salto; if (salto) { p.copy(pos); v.set(0, 0, 0); a.set(0, 0, 0); this.ry = ry; this.on = true; return this; }
    const ox = v.x, oz = v.z; v.x += (vx - v.x) * k; v.z += (vz - v.z) * k; a.x = (v.x - ox) / dt; a.z = (v.z - oz) / dt; p.copy(pos); this.w = wrap(ry - this.ry) / dt; this.ry = ry; return this;
  }
  // forza: 0 mentre si e' a terra o legati a un altro corpo
  muovi(dt, turn, forza, braccia, fatica) {
    const s = Math.sin(this.ry), c = Math.cos(this.ry), { v, a } = this, av = a.x * s + a.z * c, al = a.x * c - a.z * s, vel = ipo(v.x, v.z), w = clamp(this.w ?? 0, -7, 7), T = [clamp(av * .0055, -.12, .13) * forza, clamp(-w * vel * .0075 - al * .004, -.15, .15) * forza];
    for (let n = Math.max(1, Math.ceil(dt / .017)), h = dt / n; n--;) for (let j = 0; j < 2; j++) { this.iv[j] += (95 * (T[j] - this.i[j]) - 15.5 * this.iv[j]) * h; this.i[j] += this.iv[j] * h; const e = j ? clamp(w * .05 + al * .010, -.22, .22) : clamp(-av * .011, -.22, .22); this.mv[j] += (62 * (e * forza - this.m[j]) - 7.5 * this.mv[j]) * h; this.m[j] = clamp(this.m[j] + this.mv[j] * h, -.24, .24); }
    const [x, z] = this.m, b = braccia; turn('spine_02', 0, -this.i[0] * .25); turn('spine_03', 1, -z * .30); turn('neck_01', 0, -this.i[0] * .35); turn('Head', 0, -this.i[0] * .35); turn('Head', 2, -this.i[1] * .55);
    if (b > .01) for (const l of ['l', 'r']) { turn('upperarm_' + l, 0, -x * .55 * b); turn('upperarm_' + l, 2, z * .30 * b); turn('lowerarm_' + l, 0, -Math.abs(x) * .45 * b); }
    this.f += dt * (1.5 + 3.2 * fatica); const r = Math.sin(this.f) * (.010 + .026 * fatica) * forza; turn('spine_02', 0, -r); turn('spine_03', 0, -r * 1.2); turn('neck_01', 0, r * 1.3); turn('Head', 0, r * .7); for (const [l, k] of [['l', 1], ['r', -1]]) { turn('clavicle_' + l, 2, k * Math.max(0, r) * .9); turn('upperarm_' + l, 0, r * 1.6 * b); }
  }
}

// Piedi piantati: quando la punta tocca terra il piede si ferma nel mondo e la gamba (due ossa) lo raggiunge; il bacino scende quanto basta. Da fermi, chi gira fa un passetto invece di strisciare.
const A = V(), K = V(), F = V(), P = V(), D = V(), U = V(), N = V(), B = V(), G0 = V();
export class Piedi {
  constructor(rig) { const b = rig.bones; this.rig = rig; this.L = ['l', 'r'].map(s => ({ s, t: b['thigh_' + s], c: b['calf_' + s], f: b['foot_' + s], p: b['ball_' + s], off: V(), vel: V(), L: V(), giu: false, yaw: 0, ly: 0, A: V(), K: V(), F: V(), Q: new Quaternion, libero: 0, su: 0, y: 9 })); this.k = 0; this.cala = 0; this.ok = this.L.every(l => l.t && l.c && l.f && l.p); }
  azzera() { for (const l of this.L) { l.off.set(0, 0, 0); l.vel.set(0, 0, 0); l.giu = false; l.yaw = 0; l.su = 0; } this.k = 0; this.cala = 0; }
  // forza 0..1; passo: quanto allungare la falcata lungo (dx, dz); raggio: quanto il piede puo' restare indietro prima di staccarsi; inc: inclinazione del corpo
  aggiorna(dt, forza, passo, dx, dz, raggio, inc, fermo) {
    const g = this.rig.g, sc = this.rig.scale; if (!this.ok) return; this.k += (forza - this.k) * Math.min(1, dt * (forza ? 9 : 22)); const k = this.k; if (k < .01) { if (forza < .01) this.azzera(); return this.inclina(g, inc); }
    const ry = g.rotation.y, pv = this.rig.bones.pelvis; g.updateWorldMatrix(true, false); pv.updateWorldMatrix(true, false); P.setFromMatrixPosition(pv.matrixWorld);
    for (const l of this.L) { // posa della clip, prima dell'inclinazione
      l.t.updateWorldMatrix(true, false); l.c.updateWorldMatrix(false, false); l.f.updateWorldMatrix(false, false); l.p.updateWorldMatrix(false, false); l.K.setFromMatrixPosition(l.c.matrixWorld); l.F.setFromMatrixPosition(l.f.matrixWorld); l.f.getWorldQuaternion(l.Q); const y = l.p.matrixWorld.elements[13], sale = (y - l.y) / dt; l.y = y;
      if (passo != 1) { const d = ((l.F.x - P.x) * dx + (l.F.z - P.z) * dz) * (passo - 1); l.F.x += dx * d; l.F.z += dz * d; } if (y < -.012 * sc) l.F.y -= y + .012 * sc; /* la punta non entra nel pavimento quando due pose si mescolano */ l.tocca = y < .045 * sc && (l.giu ? sale < 1.1 : sale < .35); l.dist = l.off.length();
    }
    this.L.forEach((l, i) => {
      const altro = this.L[1 - i]; if (l.tocca && !l.giu && !l.su && l.libero <= 0) { l.giu = true; l.L.copy(l.F).add(l.off); l.ly = ry + l.yaw; } l.libero -= dt;
      if (l.giu) { const yy = wrap(l.ly - ry); D.copy(l.L).sub(l.F).setY(0); if (!l.tocca) l.giu = false; else if (D.length() > raggio * sc || Math.abs(yy) > .62) { if (!altro.su || D.length() > raggio * 1.7 * sc) { l.giu = false; if (fermo) { l.su = .26; l.da = D.clone(); l.dy = yy; } else l.libero = .12; } } if (l.giu) { l.vel.copy(D).sub(l.off).divideScalar(dt).clampLength(0, 2); l.off.copy(D); l.yaw = yy; } }
      if (l.su > 0) { l.su = Math.max(0, l.su - dt); const u = 1 - l.su / .26, e = 1 - u * u * (3 - 2 * u); l.off.copy(l.da).multiplyScalar(e); l.off.y = Math.sin(u * Math.PI) * .055 * sc; l.yaw = l.dy * e; l.vel.set(0, 0, 0); if (!l.su) l.off.y = 0; }
      else if (!l.giu) { const y = 2 * LN2 / .055, e = Math.exp(-y * dt); for (const a of ['x', 'y', 'z']) { const J = l.vel[a] + l.off[a] * y; l.off[a] = e * (l.off[a] + J * dt); l.vel[a] = e * (l.vel[a] - J * y * dt); } l.off.clampLength(0, raggio * 1.7 * sc); l.yaw *= e; }
    });
    this.inclina(g, inc); g.updateWorldMatrix(true, false); let manca = 0; for (const l of this.L) { l.t.updateWorldMatrix(true, false); l.A.setFromMatrixPosition(l.t.matrixWorld); l.F.addScaledVector(l.off, k); const m = (l.c.position.length() + l.f.position.length()) * sc * .992; D.copy(l.F).sub(l.A); const o = D.x * D.x + D.z * D.z, h = Math.sqrt(Math.max(.01, m * m - o)); manca = Math.max(manca, -D.y - h); }
    this.cala += (clamp(manca, 0, .13 * sc) * k - this.cala) * Math.min(1, dt * 20); g.position.y -= this.cala; g.updateWorldMatrix(true, false);
    for (const l of this.L) { // anca A, ginocchio K, piede F: il ginocchio resta nel suo piano
      l.t.updateWorldMatrix(true, false); l.c.updateWorldMatrix(false, false); l.f.updateWorldMatrix(false, false); A.setFromMatrixPosition(l.t.matrixWorld); K.setFromMatrixPosition(l.c.matrixWorld); B.setFromMatrixPosition(l.f.matrixWorld); const l1 = A.distanceTo(K), l2 = K.distanceTo(B); D.copy(l.F).sub(A); const e = clamp(D.length(), Math.abs(l1 - l2) + .02, (l1 + l2) * .9985); D.normalize(); U.copy(K).sub(A); P.copy(B).sub(A).normalize(); N.copy(U).addScaledVector(P, -U.dot(P)).applyQuaternion(q1.setFromUnitVectors(P, D)); /* il piano del ginocchio della clip, girato insieme alla gamba: misurato sulla gamba nuova ruotava di scatto */ G0.set(Math.sin(ry), 0, Math.cos(ry)); G0.addScaledVector(D, -G0.dot(D)); N.addScaledVector(G0, .035).normalize(); /* a gamba quasi dritta il piano del ginocchio e' incerto: decide il verso del corpo */
      const h = (l1 * l1 + e * e - l2 * l2) / (2 * l1 * e), G = B.clone(); N.multiplyScalar(Math.sqrt(Math.max(0, 1 - h * h)) * l1).addScaledVector(D, h * l1); // N: dal fianco al ginocchio nuovo
      this.mira(l.t, U.normalize(), F.copy(N).normalize()); l.t.updateWorldMatrix(false, false); l.c.updateWorldMatrix(false, false); l.f.updateWorldMatrix(false, false); K.setFromMatrixPosition(l.c.matrixWorld); G.setFromMatrixPosition(l.f.matrixWorld).sub(K).normalize(); F.copy(A).addScaledVector(D, e).sub(K).normalize(); this.mira(l.c, G, F); l.c.updateWorldMatrix(false, false);
      l.c.getWorldQuaternion(q).invert(); q2.setFromAxisAngle(U.set(0, 1, 0), l.yaw * k).multiply(l.Q); l.f.quaternion.copy(q.multiply(q2));
    }
  }
  inclina(g, [x, z]) { g.rotation.order = 'YXZ'; g.rotation.x = x; g.rotation.z = z; }
  mira(b, da, a) { b.parent.getWorldQuaternion(q); q1.setFromUnitVectors(da, a); b.quaternion.premultiply(q).premultiply(q1).premultiply(q.invert()); }
}
