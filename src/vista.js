// Chi si vede davvero: oltre all'inquadratura, si scarta cio' che sta tutto dietro un muro o dietro uno scaffale. Senza, nelle corsie due triangoli su tre finivano su cose coperte.
// La pianta basta: attorno alla telecamera un giro di 480 raggi. Ogni raggio sa a che distanza trova un muro (alto fino al soffitto) e a quali distanze passa sopra uno schienale di scaffale.
// Metodo: portali fra le stanze (world.js) piu' orizzonte di occlusione; nel dubbio si disegna. Lo controlla tools/test/coperti.cjs.
import * as T from 'three';
const N = 480, K = 6, PASSO = 2 * Math.PI / N, SX = new Float32Array(N), SZ = new Float32Array(N); for (let i = 0; i < N; i++) { SX[i] = Math.sin(i * PASSO); SZ[i] = Math.cos(i * PASSO); }
const ALTO = 1e3, AGIO = .4, VICINO = 2.2; // metri di scarto: copre lo spazio fra due raggi a 40 metri
export class Vista {
  // stanze: {r:[x0,x1,z0,z1]}, varchi: rettangoli aperti fra due stanze, pannelli: [larghezza, altezza, profondita', x, z]
  constructor(stanze, varchi, pannelli) {
    this.S = []; this.muro = new Float32Array(N); this.scaf = new Float32Array(N * K); this.n = new Uint8Array(N); this.x = 1e9; this.y = this.z = this.yaw = this.mezzo = 0; const R = Object.values(stanze).map(s => s.r);
    for (const r of R) for (const [asse, q, a, b] of [[0, r[0], r[2], r[3]], [0, r[1], r[2], r[3]], [1, r[2], r[0], r[1]], [1, r[3], r[0], r[1]]]) { // ogni parete meno i vani
      const buchi = []; for (const v of varchi) { const [c0, c1, l0, l1] = asse ? [v[2], v[3], v[0], v[1]] : [v[0], v[1], v[2], v[3]]; if (q > c0 - .6 && q < c1 + .6) buchi.push([l0 - .15, l1 + .15]); } for (const o of R) { if (o == r) continue; const [c0, c1, l0, l1] = asse ? [o[2], o[3], o[0], o[1]] : [o[0], o[1], o[2], o[3]]; if (Math.abs(q - c0) < .01 || Math.abs(q - c1) < .01) buchi.push([l0, l1]); }
      let t = a; for (const [u, v] of buchi.filter(h => h[1] > a && h[0] < b).sort((h, k) => h[0] - k[0])) { if (u > t) this.S.push([asse, q, t, u, ALTO]); t = Math.max(t, v); } if (t < b) this.S.push([asse, q, t, b, ALTO]); }
    for (const [w, h, d, x, z] of pannelli) if (Math.max(w, d) > 1) this.S.push(w < d ? [0, x, z - d / 2, z + d / 2, h] : [1, z, x - w / 2, x + w / 2, h]);
    this.alt = Math.min(...this.S.map(s => s[4]));
  }
  // c: punto di vista; cam: se c'e', i raggi fuori dal suo campo (piu' tre gradi) valgono chiusi. True se qualcosa e' cambiato.
  guarda(c, cam) {
    let yaw = 0, mezzo = 9; if (cam) { const e = cam.matrixWorld.elements, ky = Math.tan(cam.fov * Math.PI / 360), kx = ky * cam.aspect, ox = cam.view?.enabled ? 2 * cam.view.offsetX / cam.view.fullWidth : 0; yaw = Math.atan2(-e[8], -e[10]); mezzo = 0; for (const s of [-1, 1]) for (const t of [-1, 1]) { let a = Math.atan2(e[0] * kx * (s + ox) + e[4] * ky * t - e[8], e[2] * kx * (s + ox) + e[6] * ky * t - e[10]) - yaw; if (a > Math.PI) a -= 2 * Math.PI; if (a < -Math.PI) a += 2 * Math.PI; mezzo = Math.max(mezzo, Math.abs(a)); } mezzo += .055; }
    let gy = Math.abs(yaw - this.yaw); if (gy > Math.PI) gy = 2 * Math.PI - gy; if (Math.abs(c.x - this.x) + Math.abs(c.y - this.y) + Math.abs(c.z - this.z) < .06 && gy < .02 && Math.abs(mezzo - this.mezzo) < .02) return false; this.yaw = yaw; this.mezzo = mezzo; this.x = c.x; this.y = c.y; this.z = c.z; const { muro, scaf, n } = this; muro.fill(1e9); n.fill(0);
    for (const [asse, q, a, b, h] of this.S) { const d = asse ? q - c.z : q - c.x, u = asse ? a - c.x : a - c.z, v = asse ? b - c.x : b - c.z; if (Math.abs(d) < .02) continue; // di taglio non copre
      let i0 = asse ? Math.atan2(u, d) : Math.atan2(d, u), i1 = asse ? Math.atan2(v, d) : Math.atan2(d, v); let g = i1 - i0; if (g > Math.PI) g -= 2 * Math.PI; if (g < -Math.PI) g += 2 * Math.PI; if (g < 0) { i0 = i1; g = -g; } const da = Math.ceil(i0 / PASSO), fin = Math.floor((i0 + g) / PASSO);
      for (let j = da; j <= fin; j++) { const i = (j % N + N) % N, t = d / (asse ? SZ[i] : SX[i]); if (!(t > 0)) continue; if (h == ALTO) { if (t < muro[i]) muro[i] = t; } else if (n[i] < K) scaf[i * K + n[i]++] = t; } }
    if (mezzo < Math.PI) for (let i = 0; i < N; i++) { let a = Math.abs(i * PASSO - yaw) % (2 * Math.PI); if (a > Math.PI) a = 2 * Math.PI - a; if (a > mezzo) muro[i] = -1; }
    return true;
  }
  // scatola in pianta con la sua cima: falso solo se ogni raggio che la incontra e' fermato prima
  vede(x0, x1, z0, z1, cima) {
    const { x, y, z, muro, scaf, n } = this; x0 -= AGIO + x; x1 += AGIO - x; z0 -= AGIO + z; z1 += AGIO - z; cima += .004; if (x0 < VICINO && x1 > -VICINO && z0 < VICINO && z1 > -VICINO) return true; // a due passi si tiene sempre: puo' far ombra in campo
    const m = Math.atan2((x0 + x1) / 2, (z0 + z1) / 2); let lo = 0, hi = 0; for (let k = 0; k < 4; k++) { let a = Math.atan2(k & 1 ? x1 : x0, k & 2 ? z1 : z0) - m; if (a > Math.PI) a -= 2 * Math.PI; if (a < -Math.PI) a += 2 * Math.PI; if (a < lo) lo = a; if (a > hi) hi = a; }
    for (let j = Math.floor((m + lo) / PASSO), f = Math.ceil((m + hi) / PASSO); j <= f; j++) { const i = (j % N + N) % N, sx = SX[i] || 1e-9, sz = SZ[i] || 1e-9; let a = x0 / sx, b = x1 / sx, c = z0 / sz, d = z1 / sz; if (a > b) { const t = a; a = b; b = t; } if (c > d) { const t = c; c = d; d = t; } const te = Math.max(a, c), tu = Math.min(b, d); if (tu < te || tu < 0) continue;
      if (te > muro[i]) continue; let cop = false; for (let k = 0; k < n[i]; k++) { const t = scaf[i * K + k]; if (t < te && cima < y + (this.alt - y) * (y < this.alt ? te : tu) / t) { cop = true; break; } } if (!cop) return true; }
    return false;
  }
}
// pianta e altezza di un oggetto fermo, piu' la scatola per l'inquadratura: larga un metro e mezzo in piu', perche' la sua ombra puo' entrare in campo prima di lui
export const ingombro = b => ({ q: [b.min.x, b.max.x, b.min.z, b.max.z, b.max.y], larga: new T.Box3(b.min.clone().addScalar(-1.5), b.max.clone().addScalar(1.5)), cop: false });
