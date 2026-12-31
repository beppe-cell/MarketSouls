// Scaffali a campate: ogni pezzo e ogni fila di merce sta una volta sola in memoria, e tutto cio' che ha lo stesso materiale parte in una chiamata sola (BatchedMesh). A ogni passo si disegnano solo le campate nella visuale,
// rivolte verso la telecamera e non coperte dalla nebbia: da vicino la versione fitta, da lontano la leggera (nome_l).
import { ipo } from './mate.js';
import * as T from 'three';
import { copia, ombraDi } from './lod.js';
import { pezzo } from './superfici.js';
import { posaPezzo } from './urto.js';
const dito = matchMedia('(pointer: coarse)').matches; // sul telefono meno triangoli per la merce fitta: le campate piu' vicine passano per prime
const Y = new T.Vector3(0, 1, 0), U = new T.Vector3(1, 1, 1), A = new T.Vector3;
export class Schiere {
  constructor(root, bag, low) { Object.assign(this, { root, bag, low, B: [], tipi: {}, px: 1e9, pz: 0, py: 0, ph: 0, st: '' }); }
  // campata: elenco di [nome, x, y, z] nel suo riferimento, fronte +Z
  campata(stanza, x, z, ry, pezzi, o = {}) {
    const q = new T.Quaternion().setFromAxisAngle(Y, ry), c = Math.cos(ry), s = Math.sin(ry), k = o.k ?? 1, L = [];
    for (const [n, a, b, d] of pezzi) { if (!pezzo(n)) continue; this.bag.accendi?.(n, x + a * k * c + d * s, b, z - a * k * s + d * c, ry); const M = new T.Matrix4().compose(new T.Vector3(x + a * k * c + d * s, b, z - a * k * s + d * c), q, k == 1 && !o.kz ? U : new T.Vector3(k, 1, o.kz ?? 1)); L.push([n, M]); if (!n.startsWith('f_')) posaPezzo(n, M); for (const t of [n, n + '_l']) if (pezzo(t)) (this.tipi[t] ??= { n: 0, m: null }).n++; }
    const righe = pezzi.map(([n, , b, d], i) => [n, b, d]).filter(p => pezzo(p[0])); const f = o.due ? 0 : .3; let h = 0; for (const [n, , b] of pezzi) for (const m of pezzo(n) ?? []) for (let i = 1; i < m.p.length; i += 3) h = Math.max(h, b + m.p[i]); this.B.push({ righe, x, z, nx: s, nz: c, stanza, L, due: o.due, q: [x + s * f - .55, x + s * f + .55, z + c * f - .55, z + c * f + .55, h] });
  }
  crea() {
    const per = new Map; // materiale -> maglie di tutti i pezzi che lo usano
    for (const n in this.tipi) { const R = new T.Group, B = new this.bag.constructor; B.pezzo(n, 0, 0, 0); B.fondi(R, this.bag.cotti, () => false); this.tipi[n].g = R.children.map(c => { const v = per.get(c.material) ?? { g: [], n: 0, v: 0, i: 0 }; per.set(c.material, v); v.g.push(c.geometry); v.n += this.tipi[n].n; v.v += c.geometry.attributes.position.count; v.i += c.geometry.index.count; return [c.material, c.geometry]; }); }
    for (const [m, v] of per) { const b = v.b = new T.BatchedMesh(v.n, v.v, v.i, copia(m)); ombraDi(b); b.perObjectFrustumCulled = b.sortObjects = b.frustumCulled = false; b.receiveShadow = true; b.name = 'schiere'; b.userData.stanza = ''; this.root.add(b); }
    for (const n in this.tipi) { this.tipi[n].t = this.tipi[n].g.reduce((a, [, g]) => a + g.index.count / 3, 0); this.tipi[n].id = this.tipi[n].g.map(([m, g]) => [per.get(m).b, per.get(m).b.addGeometry(g)]); for (const [, g] of this.tipi[n].g) g.dispose(); delete this.tipi[n].g; }
    for (const b of this.B) { b.st = 0; b.t = 0; const copia = (n, M) => this.tipi[n].id.map(([q, g]) => { const k = q.addInstance(g); q.setMatrixAt(k, M); q.setVisibleAt(k, false); return [q, k]; }); b.V = []; b.F = []; b.S = []; b.R = []; b.L.forEach(([n, M], i) => { if (n.startsWith('f_') && this.tipi[n + '_l']) { const r = { n, da: n, y: b.righe[i][1], z: b.righe[i][2], V: copia(n, M), F: copia(n + '_l', M) }; b.R.push(r); b.t += this.tipi[n].t - this.tipi[n + '_l'].t; b.V.push(...r.V); b.F.push(...r.F); } else if (this.tipi[n + '_l']) { b.t += this.tipi[n].t - this.tipi[n + '_l'].t; b.V.push(...copia(n, M)); b.F.push(...copia(n + '_l', M)); } else b.S.push(...copia(n, M)); }); delete b.L; delete b.righe; }
  }
  // una fila di merce ne prende un'altra al suo posto (n) o sparisce (null): stessa copia, altra forma
  cambia(b, r, n) {
    const g = n && this.tipi[n]?.id, l = n && this.tipi[n + '_l']?.id, ok = g && l && g.length == 1 && r.V.length == 1 && r.F.length == 1 && g[0][0] == r.V[0][0] && l[0][0] == r.F[0][0]; r.n = ok ? n : null; b.toccata = true;
    if (ok) { r.V[0][0].setGeometryIdAt(r.V[0][1], g[0][1]); r.F[0][0].setGeometryIdAt(r.F[0][1], l[0][1]); } for (const [L, k] of [[b.V, r.V], [b.F, r.F]]) for (const q of k) { const i = L.indexOf(q); if (ok && i < 0) L.push(q); if (!ok) { if (i >= 0) L.splice(i, 1); q[0].setVisibleAt(q[1], false); } }
  }
  rifornisci() { for (const b of this.B) if (b.toccata) { for (const r of b.R) if (r.n != r.da) this.cambia(b, r, r.da); for (const q of [...b.V, ...b.F, ...b.S]) q[0].setVisibleAt(q[1], false); b.st = 0; b.toccata = false; this.px = 1e9; } }
  aggiorna(cam, stanze) {
    cam.getWorldDirection(A); const l = ipo(A.x, A.z) || 1, fx = A.x / l, fz = A.z / l, yaw = Math.atan2(fx, fz), P = cam.position, ox = cam.view?.enabled ? 2 * cam.view.offsetX / cam.view.fullWidth : 0, st = Object.keys(stanze).filter(k => stanze[k]).join();
    if (ipo(P.x - this.px, P.z - this.pz) < .15 && Math.abs(P.y - this.ph) < .03 && Math.abs(Math.atan2(Math.sin(yaw - this.py), Math.cos(yaw - this.py))) < .05 && Math.abs(ox - this.ox) < .03 && st == this.st) return; this.ox = ox; this.px = P.x; this.ph = P.y; this.pz = P.z; this.py = yaw; this.st = st;
    const vicino = this.low ? 4.6 : 7, mezzo = Math.atan(Math.tan(cam.fov * Math.PI / 360) * cam.aspect * (1 + Math.abs(ox))) + .10, cm = Math.cos(Math.min(1.5, mezzo)), vedi = (L, v) => { for (const [q, k] of L) q.setVisibleAt(k, v); };
    const fitte = []; for (const b of this.B) { let s = 0; const q = stanze[b.stanza]; if (q && (q === true || q(b.x, b.z, 1.7))) { const dx = b.x - P.x, dz = b.z - P.z, d = ipo(dx, dz); if (d < 40 && (b.due || dx * b.nx + dz * b.nz < .1) && !(d > 2.2 && dx * fx + dz * fz < d * cm - 1.6) && (!this.occhio || d < 2.5 || this.occhio.vede(...b.q))) { s = 2; if (d <= vicino && (!this.occhio || d < 2.5 || this.occhio.vede(b.q[0], b.q[1], b.q[2], b.q[3], Math.min(1.3, b.q[4])))) fitte.push([d, b]); /* di chi spunta solo la cima basta la leggera */ } } b.sn = s; } // 0 nascosta, 1 fitta, 2 leggera
    let resto = this.low ? 40e3 : dito ? 70e3 : 110e3; fitte.sort((a, b) => a[0] - b[0]); for (const [d, b] of fitte) if (d < 2.6 || (resto -= b.t) > 0) b.sn = 1; // la versione fitta va alle piu' vicine, finche' c'e' margine
    this.spese = [fitte.length, fitte.filter(q => q[1].sn == 1).length, resto];
    for (const b of this.B) { const s = b.sn; if (s != b.st) { if (!s != !b.st) vedi(b.S, !!s); if (b.st == 1 || s == 1) vedi(b.V, s == 1); if (b.st == 2 || s == 2) vedi(b.F, s == 2); b.st = s; } }
  }
}
