// Le parti vive delle timbratrici: lancette, leva e cartellino. Il corpo e' fuso con la stanza (world.js), qui c'e' solo cio' che si muove.
// L'orologio segna sempre le 19:55, cinque minuti alla chiusura: a ogni timbro la lancetta tenta il minuto dopo e ricade indietro.
import * as T from 'three'; import { ipo } from './mate.js'; import { CLOCKS } from './data.js'; import * as A from './audio.js';
const POSTI = { timbra_ore: [0, 1.52, .040], timbra_minuti: [0, 1.52, .044], timbra_leva: [.147, 1.175, .105], timbra_cartellino: [0, 1.322, .163] }, ORE = -(7 + 55 / 60) * Math.PI / 6, MIN = -55 * Math.PI / 30, TOCCO = .62;
const giu = (t, a, b) => { const k = Math.min(1, Math.max(0, (t - a) / (b - a))); return k * k * (3 - 2 * k); }, p0 = new T.Vector3;
export class Timbratrici {
  constructor(G) {
    this.G = G; this.L = CLOCKS.map(c => { const g = new T.Group, q = {}; g.position.set(c.p[0], 0, c.p[1]); g.rotation.y = c.ry; for (const n in POSTI) { const m = G.world.modello(n); if (!m) continue; m.position.set(...POSTI[n]); m.rotation.order = 'ZXY'; m.traverse(o => { if (o.isMesh) { o.castShadow = false; o.receiveShadow = n == 'timbra_leva'; } }); g.add(m); q[n.slice(7)] = m; } G.world.root.add(g); const o = { id: c.id, c, g, q, t: 9 }; this.posa(o); return o; });
  }
  timbra(id) { const o = this.L.find(o => o.id == id); if (o) { o.t = 0; o.suona = true; } }
  posa(o) {
    const { ore, minuti, leva, cartellino } = o.q, t = o.t, colpo = giu(t, TOCCO - .10, TOCCO) - giu(t, TOCCO + .10, TOCCO + .55), dentro = giu(t, .12, TOCCO - .12) - giu(t, TOCCO + .30, TOCCO + .75), r = t - TOCCO, scatto = r > 0 && r < 1.6 ? giu(r, 0, .05) * (r < .75 ? 1 + .35 * Math.exp(-r * 9) * Math.cos(r * 60) : Math.max(0, 1 - ((r - .75) / .12) ** 2) + .25 * Math.exp(-(r - .75) * 7) * Math.abs(Math.sin((r - .75) * 16))) : 0;
    if (ore) ore.rotation.z = ORE; if (minuti) minuti.rotation.z = MIN - scatto * Math.PI / 30; if (leva) leva.rotation.x = -.30 + .85 * colpo; if (cartellino) { cartellino.position.y = POSTI.timbra_cartellino[1] - .055 * dentro - .004 * colpo; cartellino.rotation.x = -.16; }
  }
  update(dt, p) {
    for (const o of this.L) {
      const [x, z] = o.c.p, d = ipo(x - p.x, z - p.z); o.g.visible = d < 18 && this.G.world.vede(x, z, 2); if (o.t > 4) continue; const prima = o.t; o.t += dt; this.posa(o);
      if (prima < TOCCO && o.t >= TOCCO) { p0.set(x + Math.sin(o.c.ry) * .26, 1.33, z + Math.cos(o.c.ry) * .26); A.play('timbro', p0); this.G.fx.lampo(p0, '#ffb45a', 2.6, .3); this.G.fx.burst(p0, 7, { k: 3, c: ['#ffcf8a', '#ff9a3c'], v: .5, up: .8, size: .03, g: 1.5, life: .7, spread: .05 }); this.G.buzz?.(18); }
    }
  }
}
