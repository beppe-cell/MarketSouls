// La scheda grafica tiene la sua copia dell'immagine: quella decodificata si libera appena caricata, meta' della memoria.
export const unaVolta = (t, b) => { t.userData.lati = [b.width, b.height]; t.onUpdate = () => { t.onUpdate = null; b.close?.(); }; return t; };
// Modelli e pezzi: nella versione pubblicata sono compressi (tools/pubblica.mjs) ma tengono lo stesso nome; si riconoscono dai primi byte. In sviluppo passano come sono.
// Il computer prende da hd/ i file con le immagini grandi; il telefono quelli gia' della sua misura.
import { apri } from './filo.js';
import Filo from './filo.js?worker&inline';
export const TEL = matchMedia('(pointer: coarse)').matches; const HD = new Set(TEL ? [] : (document.documentElement.dataset.hd ?? '').split(' '));
export const dove = f => HD.has(f) ? './hd/' + f : './' + f;
const attese = new Map; let filo, num = 0; try { filo = new Filo; filo.onmessage = e => { const [id, r, x] = e.data, q = attese.get(id); attese.delete(id); r ? q.si(r) : q.no(Error(x)); }; filo.onerror = () => { filo = null; for (const q of attese.values()) q.no(Error('filo')); attese.clear(); }; } catch { filo = null; }
const inFilo = b => new Promise((si, no) => { const id = ++num, t = setTimeout(() => { attese.delete(id); no(Error('filo fermo')); }, 25e3), q = f => x => { clearTimeout(t); f(x); }; attese.set(id, { si: q(si), no: q(no) }); filo.postMessage([id, b]); }); // si manda una copia: se il filo muore il file c'e' ancora
// La rete del telefono cade, rallenta, si ferma a meta'. Ogni file: pochi alla volta, abbandonato se non arriva niente per venti secondi, richiesto da capo fino a cinque volte con attese crescenti; senza rete si aspetta che torni.
const INSIEME = TEL ? 8 : 12, coda = []; let aperti = 0, avviso = () => {}; export const alRallentare = f => { avviso = f; };
const entra = () => aperti < INSIEME ? (aperti++, null) : new Promise(r => coda.push(r)), esce = () => { const r = coda.shift(); r ? r() : aperti--; }, pausa = ms => new Promise(r => setTimeout(r, ms));
async function una(u, fresco) { const c = new AbortController; let t; const vivo = () => { clearTimeout(t); t = setTimeout(() => c.abort(), una.fermo); }; vivo(); try { const r = await fetch(u, { signal: c.signal, ...fresco ? { cache: 'reload' } : {} }); if (!r.ok) throw Object.assign(Error(`${u} ${r.status}`), { http: r.status }); if (!r.body?.getReader) return await r.arrayBuffer(); const g = r.body.getReader(), P = []; let n = 0; for (;;) { const { done, value } = await g.read(); if (done) break; vivo(); P.push(value); n += value.length; } const b = new Uint8Array(n); let o = 0; for (const p of P) { b.set(p, o); o += p.length; } return b.buffer; } finally { clearTimeout(t); } }
una.fermo = 2e4; export const prova = una;
export async function rete(u, fresco = false) { for (let k = 0; ; k++) { await entra(); try { return await una(u, fresco || k > 1); } catch (e) { if (k >= (e.http >= 400 && e.http < 500 && e.http != 408 && e.http != 429 ? 1 : 5)) throw e; if (k) avviso(k); } finally { esce(); } if (navigator.onLine === false) await Promise.race([new Promise(r => addEventListener('online', r, { once: true })), pausa(3e4)]); await pausa(400 * 2 ** k * (.7 + Math.random() * .6)); } }
export async function scarica(f, fresco) {
  const b = await rete(dove(f), fresco); if (filo) try { return await inFilo(b); } catch {} return apri(b);
}
