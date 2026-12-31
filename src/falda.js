// La parte dell'armatura che pende sotto la vita: il telo del grembiule e la falda della giacca. Sopra la vita ci pensa src/veste.js.
// Stoffa a punti e molle (Verlet) appesa al bacino, che appoggia su cosce e polpacci veri: camminando si apre, da fermo ricade, non entra nelle gambe.
import * as T from 'three'; import { lit } from './world.js';
const RAD = Math.PI / 180;
// da, a: angolo attorno al bacino (0 davanti, 180 dietro); su, giu: quote nella posa di riposo; n, m: colonne e righe; svasa: quanto si allarga in basso
const FORME = {
  grembiule: { da: -74, a: 74, su: .957, giu: .515, n: 19, m: 15, svasa: .10, rx: .222, rz: .166, giuco: .0 },
  giacca: { da: 6, a: 354, su: .965, giu: .735, n: 41, m: 9, svasa: .075, rx: .218, rz: .168, giuco: 0 },
};
const GAMBE = [['thigh_', 'calf_', .138, .110], ['calf_', 'foot_', .100, .080]], ZC = -.017;
const tela = (w, h, f) => { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.wrapS = t.wrapT = T.ClampToEdgeWrapping; t.anisotropy = 4; return t; };
const caso = s => () => (s = (s * 16807) % 2147483647) / 2147483647;
const STOFFE = {
  grembiule: () => tela(512, 512, (x, w, h) => { x.fillStyle = '#1b2743'; x.fillRect(0, 0, w, h); const passo = w / 24; x.fillStyle = '#d9d6cb'; for (let i = 0; i < 24; i++) x.fillRect((i + .38) * passo, 0, passo * .24, h); const r = caso(41); x.globalCompositeOperation = 'multiply'; for (let i = 0; i < 26; i++) { const a = r() * w, b = r() ** 1.6 * h * .8, q = 8 + r() ** 2 * 62, g = x.createRadialGradient(a, b, 0, a, b, q); g.addColorStop(0, i % 3 ? 'rgba(120,34,20,.75)' : 'rgba(150,120,90,.6)'); g.addColorStop(.7, i % 3 ? 'rgba(120,34,20,.5)' : 'rgba(150,120,90,.4)'); g.addColorStop(1, 'rgba(120,34,20,0)'); x.fillStyle = g; x.fillRect(a - q, b - q, q * 2, q * 2.6); } x.globalCompositeOperation = 'source-over'; x.fillStyle = '#121a2e'; x.fillRect(0, h - 14, w, 14); x.fillRect(0, 0, 8, h); x.fillRect(w - 8, 0, 8, h); }),
  giacca: () => tela(1024, 128, (x, w, h) => { x.fillStyle = '#3a3d47'; x.fillRect(0, 0, w, h); x.strokeStyle = '#464a55'; x.lineWidth = 1; for (let i = 0; i < w; i += 4) { x.beginPath(); x.moveTo(i, 0); x.lineTo(i, h); x.stroke(); } x.fillStyle = '#1d1f25'; x.fillRect(0, h - 5, w, 5); x.fillRect(0, 0, 4, h); x.fillRect(w - 4, 0, 4, h); x.fillRect(w / 2 - 2, h * .15, 4, h); }), // spacco dietro
};
const P = new T.Vector3, Q = new T.Vector3, A = new T.Vector3, B = new T.Vector3, M = new T.Matrix4, I = new T.Matrix4;
export class Falda {
  constructor(G, rig) { this.G = G; this.rig = rig; this.tipi = {}; }
  tipo(k) {
    if (this.tipi[k]) return this.tipi[k]; const F = FORME[k], N = F.n * F.m, t = { F, N, r: new Float32Array(N * 3), p: new Float32Array(N * 3), v: new Float32Array(N * 3), L: [] }, uv = new Float32Array(N * 2), ix = [];
    for (let j = 0; j < F.m; j++) for (let i = 0; i < F.n; i++) { const c = j * F.n + i, u = i / (F.n - 1), w = j / (F.m - 1), a = (F.da + (F.a - F.da) * u) * RAD, s = 1 + F.svasa * w; t.r[c * 3] = Math.sin(a) * F.rx * s; t.r[c * 3 + 1] = F.su + (F.giu - F.su) * w; t.r[c * 3 + 2] = ZC + Math.cos(a) * F.rz * s; uv[c * 2] = u; uv[c * 2 + 1] = 1 - w; if (i < F.n - 1 && j < F.m - 1) ix.push(c, c + F.n, c + 1, c + 1, c + F.n, c + F.n + 1); }
    const lega = (a, b, k) => { let d = 0; for (let q = 0; q < 3; q++) d += (t.r[a * 3 + q] - t.r[b * 3 + q]) ** 2; t.L.push(a, b, Math.sqrt(d), k); };
    for (let j = 0; j < F.m; j++) for (let i = 0; i < F.n; i++) { const c = j * F.n + i; if (j < F.m - 1) lega(c, c + F.n, 1); if (i < F.n - 1) lega(c, c + 1, 1); if (j < F.m - 1 && i < F.n - 1) { lega(c, c + F.n + 1, .5); lega(c + 1, c + F.n, .5); } if (i < F.n - 2) lega(c, c + 2, .25); if (j < F.m - 2) lega(c, c + 2 * F.n, .25); }
    const g = new T.BufferGeometry; g.setIndex(ix); g.setAttribute('position', new T.BufferAttribute(t.p, 3).setUsage(T.DynamicDrawUsage)); g.setAttribute('normal', new T.BufferAttribute(t.nv = new Float32Array(N * 3), 3).setUsage(T.DynamicDrawUsage)); g.setAttribute('uv', new T.BufferAttribute(uv, 2));
    const m = t.o = new T.Mesh(g, new T.MeshStandardMaterial({ map: STOFFE[k](), roughness: .86, side: T.DoubleSide, shadowSide: T.DoubleSide })); lit(m.material); m.frustumCulled = false; m.castShadow = m.receiveShadow = true; m.visible = false; this.G.scene.add(m); t.q = t.p.slice(); return this.tipi[k] = t;
  }
  campioni() { return Object.keys(FORME).map(k => { const t = this.tipo(k); t.p.set(t.r); t.o.geometry.attributes.position.needsUpdate = true; return new T.Mesh(t.o.geometry, t.o.material); }); }
  metti(k) { const era = this.t; this.t = FORME[k] ? this.tipo(k) : null; if (era && era != this.t) era.o.visible = false; this.nuovo = true; }
  passo(dt) { // da chiamare quando le ossa sono al loro posto
    const t = this.t; if (!t) return; const g = this.rig.g, vis = g.visible, F = t.F, { p, q, r, N } = t; t.o.visible = vis; if (!vis) { this.nuovo = true; return; }
    if (t.o.parent != g.parent && g.parent) g.parent.add(t.o); g.updateMatrixWorld(true); const b = this.rig.bones, H = b.pelvis; I.copy(this.rig.inverse('pelvis')); M.multiplyMatrices(H.matrixWorld, I);
    const x0 = H.matrixWorld.elements[12], z0 = H.matrixWorld.elements[14]; if (this.nuovo || Math.hypot(x0 - this.x, z0 - this.z) > .6) { for (let i = 0; i < N; i++) { P.fromArray(r, i * 3).applyMatrix4(M).toArray(p, i * 3); } q.set(p); this.nuovo = false; } this.x = x0; this.z = z0;
    const C = []; for (const l of ['l', 'r']) for (const [a, e, ra, rb] of GAMBE) C.push([new T.Vector3().setFromMatrixPosition(b[a + l].matrixWorld), new T.Vector3().setFromMatrixPosition(b[e + l].matrixWorld), ra, rb]);
    const passi = Math.min(4, Math.max(1, Math.round(dt * 90))), h = Math.min(.05, dt) / passi, fr = Math.exp(-h * 3.2), fermi = F.n * 2;
    for (let s = 0; s < passi; s++) {
      for (let i = fermi * 3; i < N * 3; i += 3) for (let k = 0; k < 3; k++) { const v = (p[i + k] - q[i + k]) * fr; q[i + k] = p[i + k]; p[i + k] += Math.max(-.09, Math.min(.09, v)) - (k == 1 ? 9.8 * h * h : 0); }
      const w = (s + 1) / passi; for (let i = 0; i < fermi; i++) { P.fromArray(r, i * 3).applyMatrix4(M); for (let k = 0; k < 3; k++) { const e = P.getComponent(k), d = i * 3 + k; if (s == 0) q[d] = p[d]; p[d] = q[d] + (e - q[d]) * w; } } if (s == passi - 1) for (let i = 0; i < fermi * 3; i++) q[i] = p[i];
      for (let giro = 0; giro < 5; giro++) {
        const L = t.L; for (let i = 0; i < L.length; i += 4) { const a = L[i] * 3, e = L[i + 1] * 3, dx = p[e] - p[a], dy = p[e + 1] - p[a + 1], dz = p[e + 2] - p[a + 2], d = Math.sqrt(dx * dx + dy * dy + dz * dz) || 1e-6, wa = L[i] < fermi ? 0 : 1, we = L[i + 1] < fermi ? 0 : 1, m = wa + we; if (!m) continue; const f = (d - L[i + 2]) / d * L[i + 3] / m; if (wa) { p[a] += dx * f; p[a + 1] += dy * f; p[a + 2] += dz * f; } if (we) { p[e] -= dx * f; p[e + 1] -= dy * f; p[e + 2] -= dz * f; } }
        if (giro % 2 == 0) for (const [a, e, ra, rb] of C) { B.copy(e).sub(a); const l2 = B.lengthSq(); for (let i = fermi; i < N; i++) { const o = i * 3; A.set(p[o] - a.x, p[o + 1] - a.y, p[o + 2] - a.z); const u = Math.max(0, Math.min(1, A.dot(B) / l2)), ra_ = ra + (rb - ra) * u + .012; A.addScaledVector(B, -u); const d = A.length(); if (d < ra_ && d > 1e-5) { const k = (ra_ - d) / d; p[o] += A.x * k; p[o + 1] += A.y * k; p[o + 2] += A.z * k; } } }
      }
      for (let i = fermi; i < N; i++) if (p[i * 3 + 1] < .02) p[i * 3 + 1] = .02;
    }
    const n = t.nv, W = F.n; for (let j = 0; j < F.m; j++) for (let i = 0; i < W; i++) { const c = j * W + i, l = (i ? c - 1 : c) * 3, d = (i < W - 1 ? c + 1 : c) * 3, u = (j ? c - W : c) * 3, g_ = (j < F.m - 1 ? c + W : c) * 3; A.set(p[d] - p[l], p[d + 1] - p[l + 1], p[d + 2] - p[l + 2]); B.set(p[g_] - p[u], p[g_ + 1] - p[u + 1], p[g_ + 2] - p[u + 2]); Q.crossVectors(B, A).normalize(); n[c * 3] = Q.x; n[c * 3 + 1] = Q.y; n[c * 3 + 2] = Q.z; }
    t.o.geometry.attributes.position.needsUpdate = t.o.geometry.attributes.normal.needsUpdate = true;
  }
}
