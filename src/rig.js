// Scheletro condiviso: due canali (gambe e busto), moto della radice estratto, IK delle braccia, sguardo e curvatura.
import { ipo } from './mate.js';
import * as T from 'three';
import { clone } from 'three/addons/utils/SkeletonUtils.js';
import { dress, shade, Sway } from './cloth.js';
import { skin } from './skin.js';
import { lit } from './world.js';
import { twister } from './twist.js';
import { Legs } from './legs.js';
import { shoulders, hunch } from './shoulders.js';
import { stance, STANCE, FLOOR } from './stance.js';
import { detail, level, ombraLieve } from './lod.js';
import { prepara, Stoffa } from './stoffa.js';
import { Inerzia, Peso, Piedi } from './animatore.js';
import { Dita } from './dita.js';
import { PRESE } from './prese.js';

const UP = /^(spine|neck|Head|clavicle|upperarm|lowerarm|hand)/, clips = {}, roots = {};
export const env = { msaa: true };
export function setClips(list) {
  for (const a of list) {
    const up = [], lo = [];
    for (const t of a.tracks) { const [b, p] = t.name.split('.'); if (b == 'root') { if (p == 'position') roots[a.name] = t; continue; } (UP.test(b) ? up : lo).push(t); }
    clips[a.name] = { d: a.duration, up: new T.AnimationClip(a.name + '^', a.duration, up), lo: new T.AnimationClip(a.name + '_', a.duration, lo) };
  }
}
export const dur = n => clips[n].d;
const rootZ = (n, t) => { const k = roots[n]; if (!k) return 0; const { times: s, values: v } = k; let i = 0; while (i < s.length - 2 && s[i + 1] < t) i++; const f = Math.max(0, Math.min(1, (t - s[i]) / (s[i + 1] - s[i] || 1))); return v[i * 3 + 2] + (v[i * 3 + 5] - v[i * 3 + 2]) * f; };

class Channel { // una clip per volta; il passaggio lo fa l'inerzia (src/animatore.js)
  constructor(m, part) { this.m = m; this.part = part; this.L = []; this.cur = null; this.salto = 0; }
  play(n, r, fade, at, restart) {
    let e = this.L.find(e => e.n == n);
    if (e && e == this.cur && !restart) { e.a.timeScale = r; return e; }
    const loop = /Loop|Idle/.test(n) && n != 'LayToIdle' && n != 'Idle_Shield_Break';
    if (!e) { e = { n, a: this.m.clipAction(clips[n][this.part]), w: 0 }; this.L.push(e); }
    const a = e.a; a.reset(); a.setLoop(loop ? T.LoopRepeat : T.LoopOnce); a.clampWhenFinished = true; a.timeScale = r; a.time = at; a.enabled = true; a.play();
    for (const x of this.L) if (x != e) x.a.stop(); this.L = [e]; a.setEffectiveWeight(e.w = 1); if (this.cur) this.salto = Math.max(.001, fade); this.cur = e; return e;
  }
  prendi() { const s = this.salto; this.salto = 0; return s; }
}
const q1 = new T.Quaternion, q2 = new T.Quaternion, q3 = new T.Quaternion, v1 = new T.Vector3, v2 = new T.Vector3, v3 = new T.Vector3, v4 = new T.Vector3, X = new T.Vector3(1, 0, 0), Y = new T.Vector3(0, 1, 0);
export const presa = (chi, cosa, lato) => PRESE[`${chi}:${cosa}:${lato}`] ?? PRESE[`tobia:${cosa}:${lato}`] ?? PRESE[Object.keys(PRESE).find(k => k.endsWith(`:${cosa}:${lato}`))]; // risolte da tools/blender/prese.py
const g1 = new T.Vector3, g2 = new T.Vector3, g6 = new T.Vector3, qw = new T.Quaternion, m1 = new T.Matrix4;
export class Rig {
  constructor(src, { scale = 1, glow, glowK, rim } = {}) {
    this.chi = src.userData.chi;
    this.g = new T.Group; this.g.updateMatrixWorld = function (f) { if (f || this.visible && !this.fermo) T.Group.prototype.updateMatrixWorld.call(this, f); }; /* chi non si vede non aggiorna sessanta ossa */ this.debito = 0; const o = this.o = clone(src); this.g.add(o); this.scale = scale; this.bones = {}; this.mats = []; this.meshes = []; this.ax = {}; const M = new Map;
    o.traverse(b => { if (b.isBone || /^(root|pelvis|spine|neck|Head|clavicle|upperarm|lowerarm|hand|thigh|calf|foot|ball|fore)/.test(b.name)) this.bones[b.name] = b; if (b.isMesh) { let m = M.get(b.material); if (!m) { m = b.material.clone(); m.userData = {}; m.name = b.material.name; if (m.name != 'eyes') { if (m.normalMap) m.normalMap.anisotropy = 2; } if (m.map) m.map.anisotropy = 4; lit(dress(m, { glow, glowK, rim, msaa: env.msaa })); if (m.name == 'body') m.userData.shade = shade(m); M.set(b.material, m); this.mats.push(m); } b.material = m; if (m.userData.shade) b.customDepthMaterial = m.userData.shade; b.castShadow = m.name != 'eyes'; b.receiveShadow = true; b.boundingSphere = new T.Sphere(new T.Vector3(0, 1, 0), 2.2); this.meshes.push(b); } });
    skin(o, this.mats); this.arr = 0; o.traverse(b => { if (b.userData.arretra == 2) this.arr = .005 * this.scale; }); this.arretra(0); o.updateMatrixWorld(true); this.rest = {}; this.untwist = twister(o); this.dita = new Dita(o); this.posa0 = { l: o.getObjectByName('hand_l').quaternion.clone(), r: o.getObjectByName('hand_r').quaternion.clone() }; this.shoulders = shoulders(o); this.bend = hunch(o); this.step = stance(o); this.old = 0; this.gonna = 0; this.open = STANCE.max; this.floorK = 1; this.hk = 1; this.relax = 1; for (const n in this.bones) { this.rest[n] = this.bones[n].matrixWorld.clone().invert(); const p = this.bones[n].parent; p.getWorldQuaternion(q1).invert(); this.ax[n] = [X.clone().applyQuaternion(q1), Y.clone().applyQuaternion(q1), new T.Vector3(0, 0, 1).applyQuaternion(q1)]; }
    for (const m of this.meshes) ombraLieve(m);
    this.sk = this.meshes.find(m => m.isSkinnedMesh)?.skeleton; this.mixer = new T.AnimationMixer(o); this.raw = Object.values(this.bones).map(b => ({ b, q: b.quaternion.clone(), p: b.position.clone() })); this.inerzia = new Inerzia(this.raw); this.peso = new Peso; this.piedi = new Piedi(this); this.passo = 1; this.pianta = 0; this.raggio = .2; this.sciolto = 0; this.fatica = 0; this.lo = new Channel(this.mixer, 'lo'); this.up = new Channel(this.mixer, 'up'); this.sway = new Sway(this.mats); this.legs = new Legs(o, this.mats); this.apri = this.legs.d ? { l: 3, r: 3 } : { l: 0, r: 0 }; this.hunch = 0; this.twist = 0; this.look = 0; this.lookP = 0; this.n = null; this.t = 0; this.r = 1; this.props = []; this.cose = [];
    const eyes = this.meshes.find(m => m.material.name == 'eyes'); if (eyes && this.sk) { const p = eyes.geometry.attributes.position, L = [0, 0, 0, 0], R = [0, 0, 0, 0]; for (let i = 0; i < p.count; i++) { const x = p.getX(i), S = x > 0 ? L : R; S[0] += x; S[1] += p.getY(i); S[2] = Math.max(S[2], p.getZ(i)); S[3]++; } const inv = this.inverse('Head'); this.eyes = [L, R].filter(s => s[3]).map(s => new T.Vector3(s[0] / s[3], s[1] / s[3], s[2] + .015).applyMatrix4(inv)); }
    this.g.scale.setScalar(scale); // solo alla fine: le misure a riposo (impugnature, occhi) valgono a scala uno
  }
  detail(px) { const l = this.stoffa ? px < 800 * (this.lod ? 1.12 : 1) ? 1 : 0 : level(px, this.lod ?? 0); /* il protagonista ha tre volte i triangoli degli altri: la versione piena serve solo quando un triangolo e' piu' grande di un punto dello schermo */ if (l != (this.lod ?? 0)) { this.lod = l; detail(this.meshes, l); detail(this.cose, l); this.arretra(l); } } // px: altezza a schermo
  // stoffa simulata (src/stoffa.js) al posto dell'ondeggiamento dei soli orli: per chi si guarda sempre da vicino
  vesti() {
    if (this.stoffa) return; const c = this.meshes.find(m => m.material.name == 'body' && m.isSkinnedMesh), S = c && prepara(c.geometry.userData.lod?.[0] ?? c.geometry, this.sk.bones.map(b => b.name)); if (!S) return; const f = this.stoffa = new Stoffa(S), m = c.material;
    m.userData.u.uStoffa = { value: f.t }; for (const q of [m, m.userData.shade]) { q.defines = { ...q.defines, STOFFA: 1 }; q.needsUpdate = true; } this.sk.dopo = (M, Q, s) => f.passo(M, Q, s);
  }
  arretra(l) { for (const m of this.mats) m.userData.u.uArr.value = this.arr * [1, 2, 4][l]; } // gli strati coperti stanno piu' indietro in profondita': da lontano i triangoli sono grossi e tagliano le curve, serve piu' margine
  ombra(v) { if (v == (this.om ?? true)) return; this.om = v; for (const m of this.meshes) if (m.material.name != 'eyes') m.castShadow = v; for (const h of this.props) h.traverse(m => { if (m.isMesh) m.castShadow = v; }); }
  porta(obj) { obj.traverse(m => { if (!m.isMesh) return; m.castShadow = true; m.frustumCulled = false; if (!m.geometry.userData.lod) return; ombraLieve(m); detail([m], this.lod ?? 0); this.cose.push(m); }); return obj; } // l'oggetto in mano si alleggerisce insieme a chi lo tiene
  inverse(n) { return this.rest[n]; } // posa a T dei nodi: le maglie hanno un'altra posa di bind (tools/blender/posa.py)
  // impugnatura: punto nella posa a T + rotazione propria
  attach(obj, bone, grip, rot = [0, 0, 0], s = 1) { const h = new T.Group; h.matrixAutoUpdate = false; h.matrix.copy(this.inverse(bone)).multiply(new T.Matrix4().compose(new T.Vector3(...grip), q1.setFromEuler(new T.Euler(...rot)), new T.Vector3(s, s, s))); h.add(obj); this.porta(obj); this.bones[bone].add(h); this.props.push(h); return h; }
  // oggetto stretto in mano: posa e dita risolte sul contatto; gira() lo fa ruotare attorno al proprio manico, senza muovere le dita
  impugna(obj, cosa, lato) {
    const p = presa(this.chi, cosa, lato), h = new T.Group, c = new T.Vector3(...p.c), a = new T.Vector3(...p.a), M = new T.Matrix4().copy(this.inverse('hand_' + lato)).multiply(new T.Matrix4().compose(new T.Vector3(...p.p), new T.Quaternion(...p.q), new T.Vector3(1, 1, 1))), o = new T.Vector3;
    const w = { cestino: 7, tazza: 0 }[cosa] ?? 5; if (w) this.apri[lato] = (this.legs.d ? 3 : 0) + w; h.matrixAutoUpdate = false; h.dita = p.d; h.gira = t => { q1.setFromAxisAngle(a, t); h.matrix.compose(o.copy(c).applyQuaternion(q1).negate().add(c), q1, v1.set(1, 1, 1)).premultiply(M); h.matrixWorldNeedsUpdate = true; }; h.gira(0);
    h.add(obj); this.porta(obj); this.bones['hand_' + lato].add(h); this.props.push(h); return h;
  }
  // Il bastone ha due prese: a clava per colpire (a) e palmo sul manico per camminarci (b). passa(k) lo gira nella mano dall'una all'altra.
  presaDoppia(h, a, b, lato) {
    const inv = this.inverse('hand_' + lato), M = n => { const p = presa(this.chi, n, lato), m = new T.Matrix4().copy(inv).multiply(new T.Matrix4().compose(new T.Vector3(...p.p), new T.Quaternion(...p.q), new T.Vector3(1, 1, 1))), o = { p: new T.Vector3, q: new T.Quaternion, s: new T.Vector3 }; m.decompose(o.p, o.q, o.s); return o; }, A = M(a), B = M(b);
    h.dita2 = presa(this.chi, b, lato).d; h.passa = k => { k = k * k * (3 - 2 * k); h.matrix.compose(v1.lerpVectors(A.p, B.p, k), q1.slerpQuaternions(A.q, B.q, k), v2.set(1, 1, 1)); h.matrixWorldNeedsUpdate = true; }; h.passa(1); this.ap = { t: new T.Vector3, o: new T.Object3D, q: ['upperarm_', 'lowerarm_', 'hand_'].map(n => this.bones[n + lato]).map(b => ({ b, q: new T.Quaternion })) }; this.ap.o.matrixAutoUpdate = false;
  }
  // La punta tocca terra insieme al piede opposto alla mano, resta ferma con lui e si stacca con lui: e' il passo a due punti di chi usa davvero un bastone.
  appoggia(h, k, pos, ry, dt, vicino) {
    h.passa(k); const A = this.ap, F = this.piedi.L[0], sc = this.scale; if (k < .02 || !vicino || this.g.fermo || !F.p) { A.vivo = false; return; }
    F.p.updateWorldMatrix(true, false); const e = F.p.matrixWorld.elements, s = Math.sin(ry), c = Math.cos(ry), z = Math.max(-.16 * sc, Math.min(.42 * sc, (e[12] - pos.x) * s + (e[14] - pos.z) * c + .10 * sc)), su = Math.max(0, e[13] - .030 * sc) * .9, L = .753 * sc, lx = .275 * sc, hx = .245 * sc, hz = (.13 + .35 * (z / sc - .13)) * sc;
    const t = v1.set(pos.x - c * lx + s * z, this.g.position.y * 0 + .004 + su, pos.z + s * lx + c * z), dx = lx - hx, dz = z - hz, y = t.y + Math.sqrt(Math.max(.01, L * L - dx * dx - dz * dz)), H = v2.set(pos.x - c * hx + s * hz, y, pos.z + s * hx + c * hz);
    const Zc = v3.copy(t).sub(H).normalize(), Yc = v4.set(-s, 0, -c).addScaledVector(Zc, s * Zc.x + c * Zc.z).normalize(), Xc = g6.crossVectors(Yc, Zc); A.o.matrixWorld.makeBasis(Xc, Yc, Zc).scale(g2.set(sc, sc, sc)).setPosition(H);
    for (const x of A.q) x.q.copy(x.b.quaternion); this.grasp('r', A.o, 'appoggio', new T.Vector3(-c * .15 - s, -.2, s * .15 - c)); if (k < 1) { const w = k * k * (3 - 2 * k); for (const x of A.q) x.b.quaternion.slerpQuaternions(x.q, q1.copy(x.b.quaternion), w); this.untwist(); }
  }
  // Chi muore lascia il bastone: scivola dalla mano, cade e si ferma steso a terra, un po' di rimbalzo.
  lascia(h, dt) {
    let c = h.cade; if (!c) { this.g.updateMatrixWorld(true); h.matrix.copy(m1.copy(this.g.matrixWorld).invert().multiply(h.matrixWorld)); this.g.add(h); c = h.cade = { p: new T.Vector3, q: new T.Quaternion, s: new T.Vector3, a: new T.Quaternion, b: new T.Quaternion, t: 0, v: 0 }; h.matrix.decompose(c.p, c.q, c.s); c.a.copy(c.q); const d = v1.set(0, 0, 1).applyQuaternion(c.q), l = Math.hypot(d.x, d.z); if (l < .1) d.set(-1, 0, .4); else if (d.x > -.2 * l) d.x = -.5; d.y = 0; d.normalize(); const y = v2.set(0, 1, 0), x = v3.crossVectors(d, y); /* manico di piatto */ c.b.setFromRotationMatrix(m1.makeBasis(y, x.negate(), d)); }
    if (c.t > 1.4) return; c.t += dt; c.v -= 9.8 * dt; c.p.y += c.v * dt; const y = .014 / this.scale; if (c.p.y < y) { c.p.y = y; c.v = c.v < -.6 ? -c.v * .22 : 0; } const k = Math.min(1, c.t / .5); h.matrix.compose(c.p, q1.slerpQuaternions(c.a, c.b, k * k * (1.4 - .4 * k)), c.s); h.matrixWorldNeedsUpdate = true;
  }
  // il cestino pende dall'incavo del gomito: manico di traverso al braccio, fondo in basso, mai dentro il fianco
  appendi(obj, side) {
    const g = this.g; g.updateMatrixWorld(true); m1.copy(g.matrixWorld).invert(); const p = n => new T.Vector3().setFromMatrixPosition(this.bones[n + side].matrixWorld).applyMatrix4(m1), e = p('lowerarm_'), f = p('hand_').sub(e).normalize(), u = p('upperarm_').sub(e).normalize(), k = side == 'l' ? 1 : -1;
    const x = new T.Vector3().crossVectors(f, u).setY(0), h = Math.sqrt(Math.max(.05, (1 - f.dot(u)) / 2)); if (x.lengthSq() < .02) x.set(0, 0, 1); x.normalize(); if (x.z < 0) x.negate(); const z = new T.Vector3(0, -1, 0), y = new T.Vector3().crossVectors(z, x); e.addScaledVector(f.add(u).normalize(), Math.min(.13, .052 / h + .014)); e.x = k * Math.max(k * e.x, .33);
    obj.matrix.makeBasis(x, y, z).setPosition(e.x, e.y - .100, e.z); obj.matrixWorldNeedsUpdate = true;
  }
  // porta la tazzina alle labbra: k da 0 (dov'e' la clip) a 1 (bordo sulla bocca). Le labbra si trovano dagli occhi
  bevi(k, cup) {
    if (!this.eyes?.length || k <= 0) return; const H = this.bones.Head, g = this.g; g.updateMatrixWorld(true);
    if (!this.bocca) { const r = this.inverse('Head').clone().invert(); this.bocca = this.eyes[0].clone().add(this.eyes[1] ?? this.eyes[0]).multiplyScalar(.5).applyMatrix4(r); this.bocca.y -= .067; this.bocca.z += .010; this.bocca.applyMatrix4(this.inverse('Head')); this.finta = new T.Object3D; this.finta.matrixAutoUpdate = false; }
    g.getWorldQuaternion(q2); const a = .15 + .75 * k, z = new T.Vector3(0, Math.cos(a), -Math.sin(a)).applyQuaternion(q2), y = new T.Vector3(1, 0, 0).applyQuaternion(q2), x = new T.Vector3().crossVectors(y, z), rr = new T.Vector3(0, -Math.sin(a), -Math.cos(a)).applyQuaternion(q2), c = this.bocca.clone().applyMatrix4(H.matrixWorld).addScaledVector(z, -.0375).addScaledVector(rr, -.034);
    const Q = new T.Quaternion().setFromRotationMatrix(m1.makeBasis(x, y, z)), P0 = new T.Vector3, Q0 = new T.Quaternion, S0 = new T.Vector3; cup.matrixWorld.decompose(P0, Q0, S0); P0.lerp(c, k); Q0.slerp(Q, k); this.finta.matrixWorld.compose(P0, Q0, S0.set(1, 1, 1)); this.grasp('l', this.finta, 'tazza', new T.Vector3(1, -.55, .1).applyQuaternion(q2)); g.updateMatrixWorld(true);
  }
  mani(l, r = l) { this.dita.posa.l = l; this.dita.posa.r = r; } // pose in src/dita.js
  play(n, { r = 1, fade = .15, at = 0, restart = false, part } = {}) {
    if (!clips[n]) throw Error('clip ' + n); if (part == 'up') { this.over = n; return this.up.play(n, r, fade, at, restart); }
    this.lo.play(n, r, fade, at, restart); if (!this.over) this.up.play(n, r, fade, at, restart); if (this.n != n || restart) { this.t = at; this.n = n; } this.r = r; this.d = clips[n].d;
  }
  free(fade = .18) { if (!this.over) return; this.over = null; const e = this.up.play(this.n, this.r, fade, this.t, true); e.a.time = this.t % this.d; } // il busto torna a seguire le gambe
  rate(r) { this.r = r; if (this.lo.cur) this.lo.cur.a.timeScale = r; if (!this.over && this.up.cur) this.up.cur.a.timeScale = r; }
  root(dt) { const a = Math.min(this.d, this.t), b = Math.min(this.d, this.t + dt * this.r); return roots[this.n] ? (rootZ(this.n, b) - rootZ(this.n, a)) * this.scale : 0; }
  update(dt, pos, ry) { // il mixer non riscrive un osso se la clip e' ferma: si riparte sempre dalla posa pulita, o spalle, gobba e passo si sommano a ogni fotogramma
    this.t += dt * this.r; if (/Loop|Idle/.test(this.n) && this.n != 'LayToIdle') this.t %= this.d; if (this.fuori) { this.debito += dt; this.g.position.copy(pos); this.g.rotation.y = ry; this.g.fermo = true; return; } this.g.fermo = false; if (this.lod > 1 && !this.stoffa && this.g.visible && dt < .04 && this.debito < .02 && this.g.position.distanceToSquared(pos) < .04) { this.debito += dt; this.g.fermo = true; return; } /* da lontano, sotto gli 85 punti di altezza, la posa si rifa' un quadro si' e uno no */ if (this.debito) { dt += this.debito; this.debito = 0; } // lontano e fuori inquadratura: si tiene il tempo, la posa si recupera quando rientra
    for (const e of this.raw) { e.b.quaternion.copy(e.q); e.b.position.copy(e.p); } this.mixer.update(dt); for (const e of this.raw) { e.q.copy(e.b.quaternion); e.p.copy(e.b.position); } this.inerzia.passo(dt, [this.lo.prendi(), this.up.prendi()]); if (this.relax) this.shoulders(this.relax, this.apri); const B = this.bones, turn = (n, i, a) => { if (B[n] && Math.abs(a) > .001) B[n].quaternion.premultiply(q1.setFromAxisAngle(this.ax[n][i], a)); };
const calm = /^Stanco/.test(this.n) && !this.over; this.hk += ((calm ? 1 : /^Anziano/.test(this.n) ? .5 : .45) - this.hk) * Math.min(1, dt * 7); this.bend(this.hunch * this.hk, Math.max(0, (this.hk - .45) / .55)); // chi attacca si raddrizza un poco
    if (this.old) { this.floorK += ((FLOOR.test(this.n) ? 0 : 1) - this.floorK) * Math.min(1, dt * 9); const w = this.gonna && !/Loop/.test(this.n) ? this.gonna : STANCE.max; this.open += (w - this.open) * Math.min(1, dt * 9); this.step(this.old * this.floorK, this.open); }
    if (this.twist) for (const n of ['spine_01', 'spine_02', 'spine_03']) turn(n, 1, this.twist / 3);
    if (this.look || this.lookP) { turn('neck_01', 1, this.look * .4); turn('Head', 1, this.look * .55); turn('Head', 0, this.lookP); }
    if (this.mo) this.rinculo(dt, turn);
    const terra = FLOOR.test(this.n) ? 0 : 1, vero = ry + this.twist; if (this.peso.misura(Math.max(.001, dt), pos, vero).salto) this.piedi.azzera(); if (this.pianta) this.peso.muovi(dt, turn, terra * this.pianta, this.sciolto, this.fatica);
    this.untwist(); if (!(this.lod > 1)) this.dita.update(dt); this.g.position.copy(pos); this.g.rotation.y = ry;
    if (this.pianta) { const v = this.peso.v, l = ipo(v.x, v.z), c = Math.cos(this.twist), s = Math.sin(this.twist), [ix, iz] = this.peso.i; this.piedi.aggiorna(Math.max(.001, dt), this.lod > 1 && !this.stoffa ? 0 : terra * this.pianta, this.passo, l > .3 ? v.x / l : Math.sin(ry), l > .3 ? v.z / l : Math.cos(ry), this.raggio, [ix * c - iz * s, iz * c + ix * s], l < .25); } this.legs.update(); if (this.trema > 0) { const s = Math.min(.03, this.trema) * Math.sin(performance.now() * .14); this.g.position.x += Math.cos(ry) * s; this.g.position.z -= Math.sin(ry) * s; this.trema -= dt * .45; } this.sway.update(pos, ry, dt); if (this.stoffa) this.stoffa.dt += dt;
  }
  // Reazione al colpo: si somma a qualunque clip. Una molla per il busto e una piu' lenta per la testa, che resta indietro e poi segue; l'angolo e' limitato e diviso su cinque ossa, cosi' ne' pelle ne' stoffa si torcono.
  // a = verso della spinta nel mondo, k = forza (1 = colpo leggero). Una parte arriva subito, cosi' si legge gia' nel fermo del colpo; trema = vibrazione mentre tutto e' fermo.
  colpo(a, k = 1, trema = 0) { const l = a - this.g.rotation.y, z = Math.cos(l), x = Math.sin(l), m = this.mo ??= { p: [0, 0, 0], v: [0, 0, 0], h: [0, 0, 0], w: [0, 0, 0] }; [z, x * .55 * (Math.abs(x) > .3 ? 1 : .4), -x].forEach((d, i) => { m.p[i] += d * .11 * k; m.v[i] += d * 3.4 * k; }); this.trema = Math.max(this.trema ?? 0, trema); }
  rinculo(dt, turn) {
    const m = this.mo, n = Math.max(1, Math.ceil(dt / .012)), h = dt / n; let vivo = 0; for (let s = 0; s < n; s++) for (let i = 0; i < 3; i++) { m.v[i] += (-300 * m.p[i] - 15 * m.v[i]) * h; m.p[i] = Math.max(-.34, Math.min(.34, m.p[i] + m.v[i] * h)); m.w[i] += (150 * (m.p[i] * .75 - m.h[i]) - 13 * m.w[i]) * h; m.h[i] = Math.max(-.30, Math.min(.30, m.h[i] + m.w[i] * h)); }
    for (let i = 0; i < 3; i++) { vivo += Math.abs(m.p[i]) + Math.abs(m.h[i]) + Math.abs(m.v[i]) * .02; turn('spine_01', i, m.p[i] * .26); turn('spine_02', i, m.p[i] * .37); turn('spine_03', i, m.p[i] * .37); turn('neck_01', i, m.h[i] * .45); turn('Head', i, m.h[i] * .55); } if (vivo < .004) this.mo = null;
  }
  point(bone, v, out) { this.bones[bone].updateWorldMatrix(true, false); return out.copy(v).applyMatrix4(this.bones[bone].matrixWorld); }
  reach(side, target, pole) { // braccio a due ossa verso un punto del mondo
    const a = this.bones['upperarm_' + side], b = this.bones['lowerarm_' + side], c = this.bones['hand_' + side]; c.updateWorldMatrix(true, false); const A = v1.setFromMatrixPosition(a.matrixWorld), Bp = v2.setFromMatrixPosition(b.matrixWorld), Cp = v3.setFromMatrixPosition(c.matrixWorld), l1 = A.distanceTo(Bp), l2 = Bp.distanceTo(Cp), dir = v4.copy(target).sub(A), d = Math.min(dir.length(), (l1 + l2) * .998); dir.normalize(); const k = (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), h = Math.sqrt(Math.max(0, 1 - k * k)) * l1, pl = pole.clone().addScaledVector(dir, -pole.dot(dir)).normalize(), E = A.clone().addScaledVector(dir, k * l1).addScaledVector(pl, h), tip = A.clone().addScaledVector(dir, d);
    const aim = (bone, from, to) => { bone.parent.getWorldQuaternion(q2); q3.copy(q2).invert(); bone.quaternion.premultiply(q3.multiply(q1.setFromUnitVectors(from, to)).multiply(q2)); bone.updateWorldMatrix(false, false); };
    aim(a, Bp.clone().sub(A).normalize(), E.clone().sub(A).normalize()); b.updateWorldMatrix(false, false); c.updateWorldMatrix(false, false); const B2 = new T.Vector3().setFromMatrixPosition(b.matrixWorld), C2 = new T.Vector3().setFromMatrixPosition(c.matrixWorld); aim(b, C2.sub(B2).normalize(), tip.sub(B2).normalize()); this.untwist();
  }
  // Quanto manca (metri) al braccio per arrivare alla presa: chi tiene l'oggetto lo riavvicina, cosi' la mano non si stacca mai.
  manca(side, obj, cosa) {
    const p = presa(this.chi, cosa, side), B = this.bones, a = B['upperarm_' + side], b = B['lowerarm_' + side], c = B['hand_' + side]; c.updateWorldMatrix(true, false);
    const A = v1.setFromMatrixPosition(a.matrixWorld), E = v2.setFromMatrixPosition(b.matrixWorld), l = A.distanceTo(E) + E.distanceTo(v3.setFromMatrixPosition(c.matrixWorld));
    (p.inv ??= new T.Matrix4().compose(new T.Vector3(...p.p), new T.Quaternion(...p.q), new T.Vector3(1, 1, 1)).invert()); m1.copy(this.rest['hand_' + side]).invert().premultiply(p.inv).premultiply(obj.matrixWorld);
    return Math.max(0, v3.setFromMatrixPosition(m1).distanceTo(A) - l * .975);
  }
  // La mano va a prendere un oggetto fermo nel mondo (la manopola del deambulatore). Il rollio va all'avambraccio, cosi' il polso non si strozza.
  grasp(side, obj, cosa, pole) {
    const p = presa(this.chi, cosa, side), hand = this.bones['hand_' + side], fa = this.bones['lowerarm_' + side]; (p.inv ??= new T.Matrix4().compose(new T.Vector3(...p.p), new T.Quaternion(...p.q), new T.Vector3(1, 1, 1)).invert());
    m1.copy(this.rest['hand_' + side]).invert().premultiply(p.inv).premultiply(obj.matrixWorld).decompose(g1, qw, g2); this.reach(side, g1, pole);
    fa.getWorldQuaternion(q2).invert().multiply(qw); const h = this.posa0[side], x = g6.copy(hand.position).normalize(); q3.copy(h).invert().premultiply(q2); const d = q3.x * x.x + q3.y * x.y + q3.z * x.z; q1.set(x.x * d, x.y * d, x.z * d, q3.w); if (q1.lengthSq() < 1e-9) q1.identity(); else q1.normalize(); if (q1.w < 0) q1.set(-q1.x, -q1.y, -q1.z, -q1.w);
    fa.quaternion.multiply(q1); hand.quaternion.copy(q1.invert().multiply(q2)); this.untwist(); fa.parent.updateWorldMatrix(false, true); return p.d;
  }
  set gone(v) { for (const m of this.mats) m.userData.u.uGone.value = v; } set flash(v) { for (const m of this.mats) m.userData.u.uHit.value = v; }
  dispose() { this.stoffa?.butta(); this.g.removeFromParent(); this.mixer.stopAllAction(); for (const m of this.mats) m.dispose(); this.sk?.dispose(); }
}
