// Colpo alle spalle e contrattacco dopo la parata perfetta: due corpi, una sola coreografia. Le clip nascono in tools/clip_critiche.py.
import { ipo } from './mate.js';
import { CONTATTI } from './contatti.js';
import { blocked, collide, sight } from './world.js';
// a: l'arma tocca; via: la spinta (o la pedata) stacca chi e' colpito. Secondi della clip di chi colpisce.
export const COLPI = {
  spalle: { punta: { clip: 'Critico_Spalle_Punta', a: .46, via: 1.02 }, taglio: { clip: 'Critico_Spalle_Taglio', a: .58, via: 1.14 } },
  fronte: { punta: { clip: 'Risposta_Punta', a: .42, via: .93 }, taglio: { clip: 'Risposta_Taglio', a: .50, via: 1.07 } } };
const TAGLIO = new Set(['mannaia', 'timbro', 'timone', 'formaggio', 'merluzzo']), ARMI = ['spazzolone', 'mannaia', 'baguette'], wrap = a => { a = (a + Math.PI) % (Math.PI * 2); return a < 0 ? a + Math.PI : a - Math.PI; };
export const colpo = (tipo, arma) => COLPI[tipo][TAGLIO.has(arma) ? 'taglio' : 'punta'];
// distanza fra i due bacini perche' la punta si fermi sul vestito e non dentro: misurata corpo per corpo da tools/test/critici.cjs
// le altre armi: stessa coreografia, spostata di quanto la punta e' piu' lunga o piu' corta di quella misurata (con le lame corte i corpi si accostano, ma non si toccano)
const PUNTE = { taglierino: .148 - .62, penna: 1.42 - .62, timbro: .895 - .319, timone: .78 - .319, formaggio: .482 - .319, merluzzo: .626 - .319, ombrello: .681 - .62 };
export const distanza = (key, tipo, arma) => { const C = CONTATTI[key]?.[tipo]; return C ? C[ARMI.indexOf(arma)] ?? Math.max(1.12, C[TAGLIO.has(arma) ? 1 : 2] + PUNTE[arma]) : 1.2; };
// chi si puo' prendere adesso: { f, tipo } oppure niente
export function bersaglio(p, foes, verso) {
  let best = null, bs = 1e9; for (const f of foes) {
    if (f.dead || !f.live || f.state == 'preso' || f.state == 'hurt') continue; const dx = f.pos.x - p.pos.x, dz = f.pos.z - p.pos.z, d = ipo(dx, dz) - f.r, to = Math.atan2(dx, dz), giro = Math.abs(wrap(to + Math.PI - f.ry)), mira = Math.abs(wrap(to - verso)); let tipo = null;
    if ((f.state == 'parried' || f.state == 'broken') && giro < 1.75 && d < 1.8 && mira < 1.3) tipo = 'fronte'; else if (giro > 2.2 && d < 1.3 && mira < 1.1 && f.state != 'atk' && !f.F.boss && !f.F.mini) tipo = 'spalle';
    if (tipo && d + mira * .5 < bs && sight(p.pos, f.pos)) { bs = d + mira * .5; best = { f, tipo }; }
  } return best;
}
// posti finali dei due, tenendo conto dei muri; niente se non c'e' spazio
export function posti(p, f, tipo, arma) {
  const a = tipo == 'spalle' ? f.ry : Math.atan2(f.pos.x - p.pos.x, f.pos.z - p.pos.z), D = distanza(f.key, tipo, arma), s = Math.sin(a) * D, c = Math.cos(a) * D, P = f.pos.clone(), F = f.pos.clone();
  for (let i = 0; i < 4; i++) { P.set(F.x - s, 0, F.z - c); collide(P, p.r); F.set(P.x + s, 0, P.z + c); collide(F, f.r); } const ok = ipo(F.x - P.x - s, F.z - P.z - c) < .06 && F.distanceTo(f.pos) < .8 && !blocked(P.x, P.z) && !blocked(F.x, F.z) && sight(P, F); return ok ? { a, P, F } : null;
}
