// Mani vive: ogni falange piega attorno al proprio asse X. Gradi in aggiunta alla curva naturale della mano; RIPOSO e' la posa di bind (tools/blender/human.py).
import { Quaternion, Vector3 } from 'three';
const RIPOSO = [[8, 8, 12], [5, 16, 5], [9, 21, 7], [13, 25, 9], [16, 27, 9]]; // pollice, indice, medio, anulare, mignolo
// Quarto e quinto numero: rotazione del dito sul proprio asse e apertura laterale.
export const MANO = {
  riposo: RIPOSO,
  semi: [[8, 14, 18, 4, -8], [30, 38, 16], [33, 44, 18], [36, 47, 20], [38, 48, 20]],              // pugno molle: braccio con il cestino infilato
  artiglio: [[-6, 14, 26], [-8, 42, 28], [-6, 46, 30], [-4, 46, 30], [0, 42, 28]],                 // mani nude, dita ad uncino
  tesa: [[-6, 0, 0], [-10, 2, 0], [-10, 2, 0], [-8, 4, 0], [-6, 6, 0]],                            // palmo che spinge
  pugno: [[-2, 15, 41, 11, 7], [67, 70, 66], [83, 79, 70, -11], [81, 79, 54, -19], [66, 69, 43, -24]],          // risolto sul contatto, come le impugnature di src/prese.js
};
const LARGO = { artiglio: 7, tesa: 4 }, X = new Vector3(1, 0, 0), Y = new Vector3(0, 1, 0), Z = new Vector3(0, 0, 1), a = new Quaternion, b = new Quaternion, RAD = Math.PI / 180;
export class Dita {
  constructor(root) {
    this.L = {}; this.t = Math.random() * 60;
    for (const s of 'lr') { const F = []; for (let n = 1; n < 6; n++) for (let q = 1; q < 4; q++) { const o = root.getObjectByName(`f${n}${q}_${s}`); if (o) F.push({ o, n: n - 1, q: q - 1, r: o.quaternion.clone(), v: RIPOSO[n - 1][q - 1], y: 0, z: 0 }); } if (F.length) this.L[s] = F; }
    this.posa = { l: 'riposo', r: 'riposo' };
  }
  update(dt, k = 14) {
    this.t += dt; const e = 1 - Math.exp(-dt * k);
    for (const s in this.L) { const nome = this.posa[s], P = MANO[nome] ?? nome, larga = LARGO[nome] ?? 0, viva = nome == 'riposo' || nome == 'artiglio' ? 1 : .15, lato = s == 'l' ? 1 : -1;
      for (const f of this.L[s]) {
        const ritardo = 1 - .07 * f.n; f.v += (P[f.n][f.q] - f.v) * e * ritardo; // dal pollice al mignolo, mai tutte insieme
        const g = f.v - RIPOSO[f.n][f.q] + viva * (1.6 * Math.sin(this.t * .9 + f.n * .8 + lato) + .9 * Math.sin(this.t * 2.3 + f.n * 2.1));
        f.o.quaternion.copy(f.r).multiply(a.setFromAxisAngle(X, g * RAD)); if (f.q) continue;
        const l = P[f.n]; f.y += ((l[3] ?? 0) - f.y) * e; f.z += ((l[4] ?? 0) + (f.n ? (f.n - 2.4) * larga : 0) - f.z) * e;
        if (Math.abs(f.y) + Math.abs(f.z) > .05) f.o.quaternion.multiply(b.setFromAxisAngle(Z, f.z * lato * RAD)).multiply(b.setFromAxisAngle(Y, f.y * lato * RAD));
      } }
  }
}
