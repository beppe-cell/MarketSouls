// Salvataggi: un posto per ogni dipendente, mai uno che ne copre un altro.
// Sul dispositivo ogni posto ha due copie che si alternano, ciascuna con la sua somma di controllo: se la pagina muore a meta' di una scrittura resta buona l'altra.
// Nella pagina pubblicata c'e' anche la copia privata del profilo (capacita' db): Safari cancella i dati locali dei siti non toccati per sette giorni. Vince sempre la copia piu' recente.
const BASE = 'marketsouls.pg.', VECCHIO = 'marketsouls', posti = new Map, vie = new Map; let L = null, db = null, uid = null, letta = false, guasto = false;
try { L = window.localStorage; L.setItem(BASE + 'prova', '1'); L.removeItem(BASE + 'prova'); } catch { L = null; }
const somma = t => { let h = 0x811c9dc5; for (let i = 0; i < t.length; i++) h = Math.imul(h ^ t.charCodeAt(i), 0x01000193); return (h >>> 0).toString(36); };
const chiudi = d => { const t = JSON.stringify(d); return somma(t) + '|' + t; }, apri = t => { try { const i = t.indexOf('|'), q = t.slice(i + 1); if (i < 1 || somma(q) != t.slice(0, i)) return null; const d = JSON.parse(q); return d.id && (d.via || d.S?.v == 2) ? d : null; } catch { return null; } };
const nuovo = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 6), prendi = d => { const q = posti.get(d.id) ?? vie.get(d.id); if (q && q.t >= d.t) return false; posti.delete(d.id); vie.delete(d.id); (d.via ? vie : posti).set(d.id, d); return true; };
function metti(d) { if (!L) return false; try { L.setItem(`${BASE}${d.id}.${d.n % 2}`, chiudi(d)); guasto = false; return true; } catch { guasto = true; return false; } }

if (L) { const K = []; try { for (let i = 0; i < L.length; i++) K.push(L.key(i)); } catch {} for (const k of K) if (k?.startsWith(BASE)) { const d = apri(L.getItem(k) ?? ''); if (d) prendi(d); }
  // la partita di prima, quando ce n'era una sola: entra come primo dipendente, l'originale resta dov'e'
  try { const S = JSON.parse(L.getItem(VECCHIO)); if (S?.v == 2 && S.time && !posti.has('primo') && !vie.has('primo')) { const d = { id: 'primo', n: 1, t: 1, S, qui: null }; prendi(d); metti(d); } } catch {} }

export const elenco = () => [...posti.values()].sort((a, b) => b.t - a.t), posto = id => posti.get(id);
export const assumi = () => { let id; do id = nuovo(); while (posti.has(id) || vie.has(id)); return id; };
export function scrivi(id, S, qui) { // S intero e il punto esatto (null = si riparte dalla timbratrice)
  if (!id || vie.has(id)) return false; const v = posti.get(id), d = { id, n: (v?.n ?? 0) + 1, t: Math.max(Date.now(), (v?.t ?? 0) + 1), S: JSON.parse(JSON.stringify(S)), qui }; posti.set(id, d); const ok = metti(d); if (!chiesto) { chiesto = true; try { navigator.storage?.persist?.().catch(() => {}); } catch {} } manda(id); return ok; }
let chiesto = false;
export function cancella(id) { const v = posti.get(id); if (!v) return; const d = { id, n: v.n + 1, t: Math.max(Date.now(), v.t + 1), via: 1 }; posti.delete(id); vie.set(id, d); if (metti(d)) try { L.removeItem(`${BASE}${id}.${(d.n + 1) % 2}`); } catch {} manda(id, true); }
export const stato = () => db && letta ? 'profilo' : guasto || !L ? 'no' : 'qui';

// ---- copia del profilo: prima si legge, poi si scrive; una scrittura per volta per posto, al massimo ogni venti secondi
const inviati = new Map, fila = new Map; const RITMO = 2e4;
function manda(id, subito) { if (!db || !letta) return; const f = fila.get(id) ?? { t: 0, va: false, timer: 0 }; fila.set(id, f); if (f.va) { f.poi = true; return; } if (f.timer) { if (!subito) return; clearTimeout(f.timer); f.timer = 0; }
  const via = async () => { f.timer = 0; const d = posti.get(id) ?? vie.get(id); if (!d || (inviati.get(id) ?? 0) >= d.t) return; f.va = true; f.t = Date.now(); try { await db.doc(`data/users/${uid}/${id}`).set({ t: d.t, via: !!d.via, dati: chiudi(d) }); inviati.set(id, d.t); f.ko = 0; } catch { f.ko = (f.ko ?? 0) + 1; f.poi = f.ko < 6; } f.va = false; if (f.poi) { f.poi = false; manda(id); } };
  const att = subito ? 0 : f.t + RITMO * (1 + (f.ko ?? 0)) - Date.now(); if (att <= 0) via(); else f.timer = setTimeout(via, att); }
export const spedisci = id => { if (id) manda(id, true); };
// cambiato(): chiamata quando arrivano dal profilo dipendenti piu' recenti. inUso(): il posto in cui si sta giocando, che non si tocca
export async function profilo(cambiato = () => {}, inUso = () => null) {
  try { const c = window.claude; if (!c?.use) return false; const [d, u] = await Promise.all([c.use('db'), c.use('user')]); uid = d && u && await u.id(); if (!uid) return false; const r = await d.collection('data/users/' + uid).get(); if (r.metadata?.fromCache && !r.docs.length) return false; db = d; let n = 0;
    for (const s of r.docs) { const q = apri(s.data()?.dati ?? ''); if (!q) continue; inviati.set(q.id, q.t); if (q.id == inUso()) continue; if (prendi(q)) { metti(q); if (q.via) try { L?.removeItem(`${BASE}${q.id}.${(q.n + 1) % 2}`); } catch {} n++; } }
    letta = true; for (const q of [...posti.values(), ...vie.values()]) if ((inviati.get(q.id) ?? 0) < q.t) manda(q.id); cambiato(n); return true; } catch { return false; }
}
