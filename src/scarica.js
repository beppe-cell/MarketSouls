// La scheda grafica tiene la sua copia dell'immagine: quella decodificata si libera appena caricata, meta' della memoria.
export const unaVolta = (t, b) => { t.userData.lati = [b.width, b.height]; t.onUpdate = () => { t.onUpdate = null; b.close?.(); }; return t; };
// Modelli e pezzi: nella versione pubblicata sono compressi (tools/pubblica.mjs) ma tengono lo stesso nome; si riconoscono dai primi byte. In sviluppo passano come sono.
// Il computer prende da hd/ i file con le immagini grandi; il telefono quelli gia' della sua misura.
import { apri } from './filo.js';
import Filo from './filo.js?worker&inline';
export const TEL = matchMedia('(pointer: coarse)').matches; const HD = new Set(TEL ? [] : (document.documentElement.dataset.hd ?? '').split(' '));
export const dove = f => HD.has(f) ? './hd/' + f : './' + f;
const attese = new Map; let filo, num = 0; try { filo = new Filo; filo.onmessage = e => { const [id, r, x] = e.data, q = attese.get(id); attese.delete(id); r ? q.si(r) : q.no(Error(x)); }; filo.onerror = () => { filo = null; for (const q of attese.values()) q.no(Error('filo')); attese.clear(); }; } catch { filo = null; }
const inFilo = b => new Promise((si, no) => { const id = ++num; attese.set(id, { si, no }); filo.postMessage([id, b]); }); // si manda una copia: se il filo muore il file c'e' ancora
export async function scarica(f) {
  const r = await fetch(dove(f)); if (!r.ok) throw Error(`${f} ${r.status}`); const b = await r.arrayBuffer(); if (filo) try { return await inFilo(b); } catch {} return apri(b);
}
