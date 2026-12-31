// Il risveglio: l'armadietto 0417, le ante che cedono, tre passi fuori. Si riparte da qui finche' non si timbra per la prima volta.
import { RISVEGLIO as R0 } from './data.js';
import * as A from './audio.js';
const BUSSA = [.55, .95], CEDE = 1.25, PARTE = 1.5, V = 1.05, PI = Math.PI;
export class Armadietto {
  constructor(G) {
    this.G = G; this.t = 9; const s = Math.sin(R0.ry), c = Math.cos(R0.ry); this.ante = ['armadio_sx', 'armadio_dx'].map((n, i) => { const m = G.world.modello(n); if (!m) return null; const l = i ? .383 : -.383, f = .262, x = R0.p[0] + .03; m.traverse(o => { if (o.isMesh) o.castShadow = o.receiveShadow = true; }); m.position.set(x + l * c + f * s, 0, R0.p[1] - l * s + f * c); m.rotation.y = R0.ry; G.world.root.add(m); return { m, k: i ? 1 : -1, a: 0, v: 0, max: i ? 2.78 : 2.62 }; }).filter(Boolean);
    this.dove = { p: [R0.p[0] - .5, 1.16, R0.p[1]], yaw: R0.ry + .50, pitch: .06, d: 2.75 }; this.fuori = false;
  }
  // chi e' gia' uscito trova le ante spalancate
  spalanca() { for (const a of this.ante) { a.a = a.max; a.v = 0; a.m.rotation.y = R0.ry + a.k * a.a; } this.fuori = true; }
  comincia(p, subito) { this.t = subito ? .45 : 0; this.n = 0; this.ceduto = false; this.fuori = false; for (const a of this.ante) { a.a = a.v = 0; a.m.rotation.y = R0.ry; } p.pos.set(R0.p[0], 0, R0.p[1]); p.ry = R0.ry; p.kx = p.kz = p.sx = p.sz = 0; p.set('armadio', 'Stanco_Idle_Loop', { r: .8 }); }
  passo(dt, p) { // chiamato da Player.update mentre lo stato e' 'armadio'
    const t = this.t += dt, G = this.G; if (this.n < BUSSA.length && t > BUSSA[this.n]) { A.play('tonfo', p.pos, { r: 1.5 + this.n * .12, g: .55 + this.n * .2 }); G.shake(.10); for (const a of this.ante) a.v += .9 + this.n * .5; this.n++; }
    if (!this.ceduto && t > CEDE) { this.ceduto = true; A.play('calcio', p.pos); A.play('serranda', p.pos, { r: 1.7, g: .5 }); G.shake(.34); G.buzz(24); for (const [i, a] of this.ante.entries()) a.v = i ? 11 : 9.2; G.fx.dust({ x: p.pos.x - .7, y: 0, z: p.pos.z }, 8); }
    const f = Math.min(1, Math.max(0, (t - PARTE) / .35)) * Math.min(1, Math.max(0, (R0.esce - (R0.p[0] - p.pos.x) * -Math.sin(R0.ry)) / .28)); const v = V * f; p.pos.x += Math.sin(R0.ry) * v * dt; p.pos.z += Math.cos(R0.ry) * v * dt; return t > PARTE + .5 && f < .06 ? -1 : v;
  }
  update(dt) { // ante libere sul cardine: urtano il fermo e rimbalzano
    if (this.fuori) return; let q = 0; for (const a of this.ante) { if (!this.ceduto) { a.v -= a.a * 900 * dt; a.v *= Math.exp(-dt * 16); } else a.v *= Math.exp(-dt * 3.2); a.a += a.v * dt; if (a.a > a.max) { a.a = a.max; a.v *= -.13; if (a.v < -.5) A.play('tonfo', this.G.player.pos, { r: 1.9, g: .25 }); } if (a.a < 0) { a.a = 0; a.v = 0; } a.m.rotation.y = R0.ry + a.k * a.a; q += Math.abs(a.v); } if (this.ceduto && this.t > 8 && q < .02) this.fuori = true;
  }
}
