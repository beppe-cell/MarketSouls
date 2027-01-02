// Luce indiretta (global illumination): un volume di punti calcolato prima, con i raggi, sulla geometria vera del gioco (tools/luce). Ogni punto sa quanta luce rimbalzata riceve, di che colore e da che parte.
// La leggono pavimenti, scaffali, merce e personaggi: due letture per punto di schermo, nessuna lampada in piu'. Senza il file (o con uGiK = 0) resta la luce di prima.
import * as T from 'three'; import { dove, rete } from './scarica.js';
export const LATO = [136, 124, 6], QUOTA = [.35, .88]; // punti in x, z, y; prima quota e passo in altezza (gli stessi di tools/luce/cuoci.py)
const vuoto = new T.Data3DTexture(new Uint8Array(4), 1, 1, 1); vuoto.needsUpdate = true;
export const giro = { uGl: { value: vuoto }, uGiK: { value: 0 } };
export async function carica() {
  try { const [w, h, n] = LATO, b = new Blob([await rete(dove('ui/luce.webp'))], { type: 'image/webp' }), i = await createImageBitmap(b, { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }), c = document.createElement('canvas'); c.width = w; c.height = h * n * 2; if (i.width != w || i.height != c.height) throw Error('misure'); const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(i, 0, 0); i.close();
    const t = new T.Data3DTexture(new Uint8Array(g.getImageData(0, 0, w, c.height).data.buffer), w, h, n * 2); t.magFilter = t.minFilter = T.LinearFilter; t.needsUpdate = true; giro.uGl.value = t; giro.uGiK.value = 1; t.onUpdate = () => { t.image.data = null; t.onUpdate = null; }; } catch (e) { console.warn('luce indiretta non caricata:', e.message); }
}
// Colore medio per una curva che segue la direzione: piena da dove arriva la luce, mai sotto zero dalla parte opposta (Hazel, Geomerics).
export const RIMBALZO = `uniform highp sampler3D uGl; uniform float uGiK;
 vec3 rimbalzo(vec3 p, vec3 n, out vec3 medio) { vec3 q = p + n * .42; float y = (clamp((q.y - ${QUOTA[0]}) / ${QUOTA[1]}, 0., ${LATO[2] - 1}.) + .5) / ${LATO[2] * 2}.; vec2 l = (q.xz - uOrg.xy) * uOrg.zw; vec3 a = texture(uGl, vec3(l, y)).rgb, b = texture(uGl, vec3(l, y + .5)).rgb * 2. - 1.; medio = a * a * 4.;
  float r = min(.95, length(b)), k = .5 + .5 * dot(b, n) / max(r, 1e-3), s = (1. - r) / (1. + r), e = 1. + 2. * r; return medio * (s + (1. - s) * (e + 1.) * pow(clamp(k, 0., 1.), e)); }
`;
