// Scorta: sulla scheda grafica c'e' solo quello che serve qui vicino. Un personaggio arriva prima di entrare in vista, un pezzo per quadro, e quando resta lontano se ne va.
// Prima arrivavano tutti insieme nel quadro in cui comparivano (fino a 110 MB in una volta): erano quelli gli scatti.
import * as T from 'three';
import { unaVolta, TEL } from './scarica.js';
import { Compatta } from './compatta.js';
import { tutteLe } from './lod.js';

// GLTFLoader tiene i vertici intrecciati e, se i numeri sono di tipi diversi, manda lo stesso blocco una volta per tipo: cinque copie. Qui ogni dato ha il suo, allineato a 4 byte.
// A fette di pochi millisecondi: un personaggio intero ne chiede trenta, e arrivano mentre si gioca.
export async function stendi(root) {
  const fatti = new Map, G = new Set, tutte = g => { if (!g || G.has(g)) return; G.add(g); for (const l of tutteLe(g)) tutte(l); }; root.traverse(o => o.isMesh && tutte(o.geometry));
  let t = performance.now(); for (const g of G) for (const k in g.attributes) { const a = g.attributes[k]; if (!a.isInterleavedBufferAttribute) continue; let n = fatti.get(a); if (!n) { const src = a.data.array, C = src.constructor, b = C.BYTES_PER_ELEMENT, c = a.itemSize, w = b < 4 ? Math.ceil(c * b / 4) * 4 / b : c, v = new C(a.count * w), s = a.data.stride; for (let da = 0; da < a.count; da += 8192) { copia(v, src, w, s, a.offset, c, da, Math.min(a.count, da + 8192)); if (performance.now() - t > 3) { await new Promise(r => setTimeout(r)); t = performance.now(); } } fatti.set(a, n = new T.BufferAttribute(v, w, a.normalized)); } g.setAttribute(k, n); }
  return root;
}
function copia(v, src, w, s, o, c, da, a) { for (let i = da; i < a; i++) for (let j = 0; j < c; j++) v[i * w + j] = src[i * s + o + j]; }
const piccolo = new T.BufferGeometry;
export class Scorta {
  constructor(R, atm, scene, cam) { Object.assign(this, { R, atm, scene, cam, tipi: {}, coda: [], subito: true }); this.banco = new T.Scene; this.pezzo = new T.Mesh(piccolo, new T.MeshBasicMaterial({ colorWrite: false, depthWrite: false })); this.pezzo.frustumCulled = false; this.banco.add(this.pezzo); this.occhio = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1); this.meta = new T.WebGLRenderTarget(4, 4, { depthBuffer: false }); this.comp = TEL ? new Compatta(R) : null; }
  // n: nome del modello, root: la sua scena. L'indice delle immagini rifatte sta in userData.rifai (main.js)
  tipo(n, root) { const t = this.tipi[n] = { n, su: false, tex: new Set, geo: new Set }, geo = g => { if (t.geo.has(g)) return; t.geo.add(g); for (const l of tutteLe(g)) geo(l); }; root.traverse(o => { if (!o.isMesh) return; geo(o.geometry); for (const k in o.material) if (o.material[k]?.isTexture) t.tex.add(o.material[k]); if (o.material.alphaTest > 0 || o.material.transparent || o.material.name == 'hair') t.alfa = o.material.map; }); return t; }
  su(n) { return !!this.tipi[n]?.su; }
  fai(f, mb = 1) { if (this.subito) { f(); return Promise.resolve(); } return new Promise((r, no) => this.coda.push([() => { try { f(); r(); } catch (e) { no(e); } }, mb])); }
  passo() { let mb = 0; const t = performance.now(); while (this.coda.length && mb < 3 && performance.now() - t < 2.5) { const [f, m] = this.coda.shift(); f(); mb += m; } } // una immagine per quadro, o qualche maglia
  manda(g) { const p = this.pezzo, R = this.R, t = R.getRenderTarget(), { start, count } = g.drawRange; p.geometry = g; g.setDrawRange(0, 3); R.setRenderTarget(this.meta); R.render(this.banco, this.occhio); R.setRenderTarget(t); g.setDrawRange(start, count); p.geometry = piccolo; }
  sali(n) { const t = this.tipi[n]; if (t.su) return Promise.resolve(); return t.sale ??= (async () => { try { for (const x of t.tex) { if (x.userData.via) { const b = await x.userData.rifai(); x.image = b; unaVolta(x, b); x.needsUpdate = true; x.userData.via = false; } await this.fai(() => this.R.initTexture(x), 3); if (this.comp?.buona) await this.fai(() => this.comp.applica(x, x == t.alfa), 3); /* un quadro per mandarla, il seguente per comprimerla */ } for (const g of t.geo) await this.fai(() => this.manda(g), 1); t.su = true; } finally { t.sale = null; } })(); }
  scendi(n) { const t = this.tipi[n]; if (!t?.su) return; t.su = false; for (const x of t.tex) { if (!x.userData.rifai) continue; x.dispose(); x.userData.via = true; } for (const g of t.geo) g.dispose(); }
  // I programmi dipendono da dove si disegna: compilati per lo schermo, e poi usati sul bersaglio della scena, si ricompilano al primo sguardo.
  compila(o) { const R = this.R, t = R.getRenderTarget(); R.setRenderTarget(this.atm.attiva ? this.atm.A : null); const q = R.compileAsync(o, this.cam, this.scene); R.setRenderTarget(t); this.trattieni(); return Promise.race([q.catch(() => {}), new Promise(r => setTimeout(r, 2e4))]); } // three aspetta all'infinito se la scheda non risponde: dopo venti secondi si va avanti, il programma si finisce al primo uso
  trattieni() { for (const p of this.R.info.programs) if (!p.tenuto) { p.tenuto = true; p.usedTimes++; } } // three butta un programma quando se ne va l'ultimo che lo usa: dopo ogni timbratura si ricompilava
  // Tutto il fermo e un esemplare di ogni effetto: disegnati davvero, a gruppi, in un'immagine minuscola. Dopo, giocando, non si compila e non si carica piu' niente di loro.
  async scalda(radici, extra, dopo) {
    const { R, scene, atm, cam } = this, gruppo = new T.Group; for (const e of extra) gruppo.add(e); scene.add(gruppo);
    if (this.comp?.buona) { const M = new Map; for (const r of [...radici, gruppo]) r.traverse(o => { const m = o.material; if (m) for (const k of ['map', 'normalMap', 'roughnessMap', 'metalnessMap', 'aoMap', 'emissiveMap']) if (m[k]) M.set(m[k], M.get(m[k]) || m[k].userData.alfa || k == 'map' && (m.alphaTest > 0 || m.transparent || m.alphaToCoverage)); }); let k = 0; for (const [t, a] of M) { if (!t.image) continue; this.R.initTexture(t); this.comp.applica(t, a); if (!(++k % 8)) await new Promise(r => setTimeout(r)); } this.comp.riposa(); } // una alla volta e prima di disegnare: la memoria non arriva mai al picco di tutte le immagini intere
    await this.compila(scene); const L = [...radici, gruppo].flatMap(r => r.children), era = L.map(o => [o, o.visible]), F = []; for (const r of [...radici, gruppo]) r.traverse(o => { if (o.frustumCulled) { o.frustumCulled = false; F.push(o); } });
    const peso = o => { let s = 0; o.traverse(m => { const g = m.geometry; if (g) for (const k in g.attributes) s += (g.attributes[k].array ?? g.attributes[k].data.array).byteLength; }); return s; }; for (const o of L) o.visible = false; let i = 0;
    while (i < L.length) { const da = i; let s = 0; while (i < L.length && s < 6e6) { L[i].visible = true; s += peso(L[i++]); } if (atm.attiva) R.setRenderTarget(atm.A); R.render(scene, cam); R.setRenderTarget(null); for (let j = da; j < i; j++) L[j].visible = false; dopo?.(i / L.length); await new Promise(r => setTimeout(r)); }
    for (const [o, v] of era) o.visible = v; for (const o of F) o.frustumCulled = true; scene.remove(gruppo); this.trattieni();
  }
}
