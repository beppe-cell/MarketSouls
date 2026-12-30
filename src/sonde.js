// Sonde di riflesso: per ogni stanza una versione semplificata (pareti, pavimento, soffitto, scaffali, plafoniere e insegne accese, coi colori medi delle superfici vere) si fotografa una volta all'avvio.
// Metalli, vernici, piastrelle e vetri riflettono cosi' la stanza in cui stanno. Costa una manciata di triangoli e nessuna immagine da scaricare; fotografare la stanza vera vorrebbe dire caricarla tutta.
import * as T from 'three';
import { ROOMS } from './data.js'; import { tex } from './superfici.js';
const MEDIA = .62; // luminosita' media di ogni sonda
const uno = document.createElement('canvas'); uno.width = uno.height = 1; const g1 = uno.getContext('2d', { willReadFrequently: true }), medie = {};
const media = k => medie[k] ??= (() => { const t = tex(k + '_c'); if (!t?.image) return new T.Color(.3, .3, .3); g1.clearRect(0, 0, 1, 1); g1.drawImage(t.image, 0, 0, 1, 1); const d = g1.getImageData(0, 0, 1, 1).data; return new T.Color().setRGB(d[0] / 255, d[1] / 255, d[2] / 255, T.SRGBColorSpace); })();
const NOMI = { soffitto: ['solaio', '#a4aaa6'], boiserie: ['legnoscuro', '#b58a68'] };
const colore = k => { const [m, t] = NOMI[k] ?? [k, '#fff']; return media(m).clone().multiply(new T.Color(t)); };
export class Sonde {
  constructor(R, light, dati) { this.R = R; this.light = light; this.dati = dati; this.S = {}; this.attuale = null; }
  crea() {
    const pm = new T.PMREMGenerator(this.R), m = new T.MeshBasicMaterial({ vertexColors: true, side: T.DoubleSide, toneMapped: false }); // i valori sopra 1 restano: la foto e' in luce lineare
    for (const k in ROOMS) if (ROOMS[k].r) { const s = new T.Scene, g = this.stanza(k); s.add(new T.Mesh(g, m)); const c = this.centro(k); this.S[k] = { t: pm.fromScene(s, .012, .05, 130, { position: c }).texture, c }; g.dispose(); }
    m.dispose(); pm.dispose(); return this;
  }
  centro(k) { const [a, b, c, d] = ROOMS[k].r; return new T.Vector3((a + b) / 2, 1.9, (c + d) / 2); }
  stanza(k) {
    const q = ROOMS[k], b = q.like ? ROOMS[q.like] : q, [x0, x1, z0, z1] = q.r, Q = b.quota ?? 5.2, P = [], C = [], chiave = new T.Color(b.key).lerp(new T.Color('#fff'), .35), { fix, blocchi, accesi } = this.dati, dentro = (x, z, m = .5) => x > x0 - m && x < x1 + m && z > z0 - m && z < z1 + m;
    const faccia = (a, u, v, c, c2 = c) => { const p = [a, a.map((x, i) => x + u[i]), a.map((x, i) => x + u[i] + v[i]), a.map((x, i) => x + v[i])]; for (const i of [0, 1, 2, 0, 2, 3]) { P.push(...p[i]); const h = i < 2 ? c : c2; C.push(h.r, h.g, h.b); } };
    const L = (c, k_) => c.clone().multiply(chiave).multiplyScalar(k_), muro = colore(b.wall), pav = L(colore(b.floor), .85), gri = (c => (c.r + c.g + c.b) / 3)(pav), sof = L(colore(b.ceil ?? 'soffitto'), .24), lx = x1 - x0, lz = z1 - z0;
    pav.lerp(new T.Color(gri, gri, gri), .45); // un tappeto rosso acceso non deve tingere tutto il soffitto
    faccia([x0, 0, z0], [lx, 0, 0], [0, 0, lz], pav); faccia([x0, Q, z0], [lx, 0, 0], [0, 0, lz], sof);
    for (const [a, u] of [[[x0, 0, z0], [lx, 0, 0]], [[x0, 0, z1], [lx, 0, 0]], [[x0, 0, z0], [0, 0, lz]], [[x1, 0, z0], [0, 0, lz]]]) faccia(a, u, [0, Q, 0], L(muro, .62), L(muro, .26));
    const scuro = L(new T.Color('#5a4c40'), .42), base = L(new T.Color('#2c2a28'), .3); for (const [a, c, d, e, h] of blocchi) if (h == 2 && dentro((a + c) / 2, (d + e) / 2, 0) && c - a + e - d > 1.6) { const H = 2.1, w = c - a, l = e - d; for (const [o, u] of [[[a, 0, d], [w, 0, 0]], [[a, 0, e], [w, 0, 0]], [[a, 0, d], [0, 0, l]], [[c, 0, d], [0, 0, l]]]) faccia(o, u, [0, H, 0], base, scuro); faccia([a, H, d], [w, 0, 0], [0, 0, l], base); }
    for (const f of fix) if (f.on && dentro(f.x, f.z)) { const c = new T.Color(f.col).multiplyScalar(15 * (f.k ?? 1)), w = f.lx ? 1.5 : .22, l = f.lx ? .22 : 1.5; faccia([f.x - w / 2, Q - .75, f.z - l / 2], [w, 0, 0], [0, 0, l], c); }
    for (const s of accesi) if (dentro(s.x, s.z)) { const c = new T.Color(...s.c).multiplyScalar(1.4 * s.k), w = Math.min(4, s.r * .8), h = .5, tx = s.nz || 0, tz = -s.nx || 0, u = s.nx || s.nz ? [tx * w, 0, tz * w] : [w * .4, 0, 0]; faccia([s.x - u[0] / 2 + s.nx * .03, s.y - h / 2, s.z - u[2] / 2 + s.nz * .03], u, [0, h, 0], c); }
    // Luminosita' media portata a un valore uguale per tutte le stanze (pesata sull'angolo visto dal centro): la sonda decide colori e forme, non quanto e' chiara la stanza, che resta alla mappa di luce.
    const o = this.centro(k), v = [0, 1, 2].map(() => new T.Vector3), n = new T.Vector3; let tot = 0, som = 0; for (let i = 0; i < P.length; i += 9) { for (let j = 0; j < 3; j++) v[j].set(P[i + j * 3], P[i + j * 3 + 1], P[i + j * 3 + 2]).sub(o); n.copy(v[1]).sub(v[0]).cross(v[2].clone().sub(v[0])); const m = v[0].clone().add(v[1]).add(v[2]).divideScalar(3), d = Math.max(.5, m.length()), w = Math.min(2, Math.abs(n.dot(m)) / 2 / d ** 3); tot += w; som += w * (C[i] * .3 + C[i + 1] * .55 + C[i + 2] * .15); }
    const f = MEDIA / Math.max(.01, som / tot); for (let i = 0; i < C.length; i++) C[i] *= f; this.f ??= {}; this.f[k] = +f.toFixed(2);
    const g = new T.BufferGeometry; g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setAttribute('color', new T.Float32BufferAttribute(C, 3)); return g;
  }
  mostra(k, scene) { const s = this.S[k]; if (!s || k == this.attuale) return; this.attuale = k; const [a, b, c, d] = ROOMS[k].r, q = ROOMS[k].like ? ROOMS[ROOMS[k].like] : ROOMS[k]; scene.environment = s.t; this.light.ba.value.set(a, 0, c); this.light.bb.value.set(b, (q.quota ?? 5.2) - .7, d); this.light.bc.value.copy(s.c); }
}
