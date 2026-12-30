// Le arene dei tre mini boss: laboratorio carni (Nando), baia di carico (Ivo), serra di notte (Wanda).
// Regole: il centro resta libero per un raggio di almeno sette metri; gli ostacoli stanno contro i muri e non fanno angoli in cui restare presi; ogni stanza ha una luce sola che comanda e un fondo scuro su cui le sagome si staccano.
import { ipo } from './mate.js';
import * as T from 'three';
import { ROOMS, DOORS } from './data.js';
import * as A from './audio.js';
const PI = Math.PI, H = PI / 2;
export function arene(w) {
  const { root, bag, put, pz, block, fix, q, HGT, sg, sign, rnd, rr, props, bx, adesivo, fila, moti, mezzene, foschia } = w;
  const posa = (n, x, z, r, a, b, h, o) => { pz(n, x, 0, z, r, o); const s = Math.abs(Math.sin(r)) > .7; block(x - (s ? b : a), x + (s ? b : a), z - (s ? a : b), z + (s ? a : b), h); };
  const lungo = (k, passo, fn, lati = 'NSOE', luce = .1) => { const [x0, x1, z0, z1] = ROOMS[k].r; for (const [l, ax, az, bx_, bz, ry] of [['N', x0, z0, x1, z0, 0], ['S', x1, z1, x0, z1, PI], ['O', x0, z1, x0, z0, H], ['E', x1, z0, x1, z1, -H]]) { if (!lati.includes(l)) continue; const L = ipo(bx_ - ax, bz - az), n = Math.round(L / passo), ux = (bx_ - ax) / L, uz = (bz - az) / L; for (let i = 0; i < n; i++) { const t = (i + .5) * L / n, x = ax + ux * t, z = az + uz * t, f = L / n / 2 + luce; if (DOORS.some(({ r: [a, b, c, d] }) => ux ? Math.abs(z - (c + d) / 2) < 1 && x > a - f && x < b + f : Math.abs(x - (a + b) / 2) < 1 && z > c - f && z < d + f)) continue; fn(x, z, ry, L / n / passo, i); } } };
  const muro = (k, n, passo, lati) => lungo(k, passo, (x, z, ry, s) => pz(n, x, 0, z, ry, { s: [s, 1, 1] }), lati);
  const lastra = (m, x, y, z, ry, L, h) => put(m, new T.PlaneGeometry(L, h).rotateY(ry).translate(x, y, z)); // rettangolo in piedi rivolto a ry
  const lampada = (n, x, z, y, lx, col, k, on = true, fl = false) => { pz(on ? n : n == 'plafoniera' ? 'plafoniera_rotta' : 'lampada_spenta', x, y, z, lx ? 0 : H, on ? { luce: col } : { rz: rr(-.12, .12) }); fix.push({ x, z, lx, on, col, k, fl }); };

  { // ---- laboratorio carni: piastrelle, carne appesa tutt'intorno, scoli che portano al centro
    const k = 'laboratorio', [x0, x1, z0, z1] = ROOMS[k].r, xm = 36.5, zm = -20;
    muro(k, 'battiscopa', 2.4); fila('scolo', 1.2, 30, zm, 43, zm, 0, 0); fila('scolo', 1.2, xm, -26, xm, -14, .001, H); pz('tombino', xm, .004, zm);
    const file = [[-27.6, 29, 34.6], [-27.6, 38.4, 44.4], [-26.5, 28.6, 33.4], [-26.5, 39.6, 44.6], [-12.4, 28.4, 40]]; for (const [z, a, b] of file) fila('rotaia', 2.4, a, z, b, z, 3.75, 0); mezzene(file, k);
    for (const [x, z, r] of [[28, -22.8, H], [28, -18.6, H], [45, -23.4, -H], [45, -17.6, -H]]) posa('banco_taglio', x, z, r, .92, .42, 1);
    posa('segaossa', 28, -15.4, H, .5, .55, 2); posa('ceppo', 45.2, -20.5, 0, .4, .4, 1); posa('carrello_ganci', 45.1, -14.6, H + .1, .55, .45, 2); for (const [x, z] of [[28.1, -25.3], [45.2, -25.6], [45.2, -26.3], [28, -20.7]]) posa('bidone_ossa', x, z, rr(0, 6), .3, .3, 1);
    pz('lavandino', 41, 0, z1 - .01, PI); block(40.6, 41.4, z1 - .5, z1, 1); posa('casse_e2', 27.5, -13.3, H, .3, .4, 2); posa('casse_e2', 27.5, -12.4, H + .1, .3, .4, 1); pz('cassa_e2', 29, 0, -25.6, .7); pz('cassa_e2', 43.8, 0, -12, 1.9);
    for (const [x, z] of [[33, -16], [40.6, -23.2], [38.2, -15.6]]) pz('cartacce', x, 0, z, rr(0, 6)); pz('lampada_rossa', xm, 3.2, z0 + .06, 0);
    sg(sign([['QUI SI LAVORA', .36, 120], ['CON IL CUORE', .70, 130, '#e3c98a']], { bg: '#5a1512', h: 420 }), 4.6, 1.9, xm, 1.95, z0 + .05, 0, { em: .3 }); adesivo('teschio', 27.03, 2.05, -15.4, H, .42, .42); adesivo('mezzena', 27.03, 1.9, -20.7, H, .8, .8); adesivo('mani', 45.97, 1.9, -20.5, -H, .5, .5); adesivo('attenti', 45.96, 2.4, -14.6, -H, 2.2, .28);
    for (let z = z0 + 2.4; z < z1; z += 4.6) fila('trave', 2.4, x0, z, x1, z, HGT, 0); fila('condotto', 2.4, 31, z0, 31, z1, 4.42, H); fila('tubi_cella', 2.4, x0 + .1, z0 + .4, x1 - .1, z0 + .4, 4.78, 0); for (const z of [-26, -15]) pz('bocchetta', 31, 4.42, z, H);
    for (const [x, z, a, on, fl] of [[34.6, -20, 1.7, 1], [38.4, -20, 1.7, 1], [xm, -16.4, 1.2, 1], [xm, -23.6, 1.2, 1, 1], [30, -24.5, .8, 0], [43, -24.5, .8, 0], [43, -14, 1.0, 1], [30, -14.4, .8, 0]]) lampada('lampada_cella', x, z, 4.4, 1, '#fff1dc', a, !!on, !!fl);
    sg(sign([['LABORATORIO CARNI', .44, 140], ['VIETATO AI VEGETARIANI', .84, 46, '#e3c98a', 600]], { bg: '#5a1512', h: 300 }), 3.4, .95, 43.5, 3.78, -9.94, 0, { em: .5 });
  }

  { // ---- baia di carico: portoni sulla pioggia, un rimorchio attraccato, i bancali spinti ai lati
    const k = 'baia', [x0, x1, z0, z1] = ROOMS[k].r;
    muro(k, 'paracolpi', 2.4, 'NE'); const vano = (x, z, r, cosa) => { const s = Math.sin(r), c = Math.cos(r), P = (a, b) => [x + a * c + b * s, z - a * s + b * c]; pz('dock_portale', x, 0, z, r); if (cosa != 'camion') lastra('fuori', x + s * .02, 1.72, z + c * .02, r, 3.04, 3.44); if (cosa == 'camion') { lastra('scuro', x + s * .015, 1.72, z + c * .015, r, 3.04, 3.44); pz('rimorchio', x + s * .06, 0, z + c * .06, r); } if (cosa == 'mezza') for (let i = 0; i < 3; i++) { const [a, b] = P(-1 + i, .05); pz('saracinesca', a, 1.75, b, r, { s: [.83, 1, 1], no: ['stampe'] }); }
      for (const q_ of [-1, 1]) { const [a, b] = P(q_ * 2.25, .62); block(a - .15, a + .15, b - .15, b + .15, 1); } };
    vano(-36.2, z1, PI, 'camion'); vano(-28, z1, PI); vano(-19.8, z1, PI, 'mezza'); vano(x0, 47.6, H); vano(x0, 55, H, 'mezza');
    [['1', -36.2, 4.35, z1 - .05, PI], ['2', -28, 4.35, z1 - .05, PI], ['3', -19.8, 4.35, z1 - .05, PI], ['4', x0 + .05, 4.35, 47.6, H], ['5', x0 + .05, 4.35, 55, H]].forEach(([t, x, y, z, r]) => sg(sign([[t, .54, 210, t == '2' ? '#17130f' : '#efe6cf']], { w: 256, bg: t == '2' ? '#ffb03a' : '#1c1a18' }), .62, .62, x, y, z, r, { em: t == '2' ? 1.3 : .12 })); pz('lampada_rossa', -28, 3.95 + .75, z1 - .06, PI);
    // corsia dipinta: dice dove si combatte e da dove parte la carica
    const riga = (x, z, L, lx) => put('giallo', bx(lx ? L : .11, .006, lx ? .11 : L, x, .004, z), { ruv: 1.4 }); riga(-28, 45.6, 21, 1); riga(-28, 58.4, 21, 1); riga(-38.4, 52, 12.8, 0); riga(-17.6, 52, 12.8, 0); for (const x of [-34, -28, -22]) riga(x, 59.7, 2.4, 0);
    // merce contro i muri
    const pila = (n, x, z, r, h = 2, sopra) => { posa(n, x, z, r, .44, .64, h); if (sopra) pz(sopra, x, 1.505, z, r + rr(-.05, .05)); }; pila('carico_a', -39.9, 43.2, H, 2, 'carico_e'); pila('carico_e', -38.4, 43, .04); pila('carico_c', -36.9, 42.9, -.05, 1); pila('carico_b', -35.4, 42.9, 0, 1); pila('carico_e', -26.6, 42.9, .03, 2, 'carico_a'); pila('carico_a', -25.4, 42.9, -.04, 2); pila('carico_d', -24.1, 42.9, .05, 1); posa('pallet_pila', -22.4, 42.8, .04, .62, .45, 2); posa('pneumatici', -20.8, 42.8, 0, .4, .4, 2);
    posa('muletto', -16.1, 53.6, -H, .55, 1.0, 2); posa('transpallet', -40.2, 51.4, H - .1, .3, .7, 1); posa('roll', -15.6, 59.2, H, .42, .38, 2); posa('roll', -15.6, 58.2, H + .1, .42, .38, 2); posa('balla', -15.6, 56.6, H, .62, .42, 1); pz('balla', -15.6, .765, 56.55, H + .05); posa('scala_ruote', -16.6, 43.4, -H, .36, .85, 2); posa('quadro_grande', x1 - .01, 45, -H, .6, .36, 2);
    for (const [x, z] of [[-24, 60.8], [-32.1, 60.8], [-40, 59.4]]) posa('segnale_baia', x, z, 0, .15, .15, 1); for (const [x, z] of [[-31, 50.4], [-23.4, 54.6], [-34.6, 56.2]]) pz('cartacce', x, 0, z, rr(0, 6)); pz('scatola_aperta', -37.2, 0, 44.9, .7); pz('scatola_b', -23, 0, 44.4, .3); pz('tombino', -28, 0, 57); pz('estintore', x1 - .02, 0, 51.4, -H); pz('telecamera', -20, 4.75, 44, 2.4); pz('altoparlante', x1 - .02, 3.2, 44, -H);
    for (let z = z0 + 2.5; z < z1; z += 5) fila('trave_ret', 2.4, x0, z, x1, z, HGT, 0); fila('condotto', 2.4, -37, z0, -37, z1, 4.42, H); fila('canalina', 2.4, x0, 46, x1, 46, 4.5, 0);
    for (const [x, z, a, on, fl] of [[-30.6, 52, 1.9, 1], [-25.4, 52, 1.9, 1], [-28, 47.4, 1.1, 1, 1], [-37, 47.5, .9, 0], [-19, 47.5, 1, 1], [-37, 57, .9, 0], [-19, 57, .9, 0]]) lampada('plafoniera', x, z, 4.05, 1, '#ffd39a', a, !!on, !!fl);
    sg(sign([['BAIA DI CARICO', .44, 150], ['SI CARICA A TESTA BASSA', .84, 46, '#e3c98a', 600]], { bg: '#1c1a18', h: 300 }), 3, .84, -30.5, 3.78, z0 - 1.04, PI, { em: .5 });
    // la pioggia rimbalza sulle soglie aperte
    let g = 0; const V = new T.Vector3; moti.push((dt, t, G) => { const p = G.mode == 'title' ? null : G.player?.pos; if (!p || G.room != 'baia' || (g -= dt) > 0) return; g = q.low ? .12 : .05; const [x, z] = [[-28, 61.6], [-19.8, 61.6], [-40.6, 47.6], [-40.6, 55]][Math.random() * 4 | 0], s = z > 61, d = (Math.random() - .5) * 2.7, e = Math.random() * 1.5; G.fx.burst(V.set(x + (s ? d : e), .03, z + (s ? -e : d)), 2, { k: 0, c: '#9fb4c8', v: .35, up: 1.0, size: .035, g: 7, life: .28, a: .5, spread: .1 }); });
  }

  { // ---- serra: vetri sulla notte, la luna disegna le capriate per terra, piante morte in piedi
    const k = 'serra', [x0, x1, z0, z1] = ROOMS[k].r, xm = 57, zm = 16; for (const x of [53, 57, 61]) fix.push({ x, z: zm, lx: 0, on: true, col: '#bcd8ff', k: 1.0, muta: 1 }); // il chiarore che entra dai vetri: senza, chi combatte e' una sagoma nera

    muro(k, 'serra_parete', 2, 'NSE'); for (const [a, b] of [[z0, 14.5], [17.5, z1]]) lastra('cemento', x0 + .012, HGT / 2, (a + b) / 2, H, b - a, HGT); lastra('cemento', x0 + .012, (HGT + 3.2) / 2, zm, H, 3, HGT - 3.2); fila('tubi_muro', 2.4, x0 + .02, z0, x0 + .02, 14.3, 3.86, H);
    for (let z = z0 + 2; z < z1; z += 2.67) fila('serra_trave', 4, x0, z, x1, z, HGT - .02, 0, { ombra: true }); for (let x = x0 + 1; x < x1; x += 1) put('verde', bx(.045, .05, z1 - z0, x, HGT - .04, zm), { ombra: true, tinta: '#5d6f64' });
    for (const [x, z, r] of [[48.3, 7.4, 0], [65.6, 7.5, 2], [65.6, 24.5, 4], [48.3, 24.6, 1], [65.8, 13, 5], [65.8, 19, 3]]) posa('albero_secco', x, z, r, .44, .44, 1);
    for (let i = 0; i < 6; i++) { posa('banco_vivaio', 51 + i * 2.3, z0 + .75, (i % 2) * PI, 1.0, .42, 1); posa('banco_vivaio', 51.2 + i * 2.3, z1 - .75, PI * ((i + 1) % 2), 1.0, .42, 1); }
    posa('terriccio', 65.9, 16, -H, .75, .5, 1); posa('terriccio', 47.9, 20.4, H, .75, .5, 1); posa('carrello_pulizie', 47.8, 11.8, H, .55, .28, 1);
    const car = props.carrello?.clone(); if (car) { car.position.set(63.9, .02, 23.1); car.rotation.set(0, 2.2, 0); car.traverse(m => { if (m.isMesh) m.castShadow = m.receiveShadow = true; }); root.add(car); block(63.5, 64.3, 22.7, 23.5, 1); }
    for (let i = 0; i < (q.low ? 90 : 240); i++) { const a = rr(0, 6.28), r = 3 + 6.6 * Math.sqrt(rnd()), s = rr(.03, .06), g = new T.PlaneGeometry(s, s * 1.9).rotateX(-H + rr(-.35, .35)).rotateY(rr(0, 6)).translate(xm + Math.cos(a) * r, .012 + rnd() * .012, zm + Math.sin(a) * r); put('scuro', g, { tinta: ['#6a5a2c', '#4f4a26', '#7a5b30', '#3f4424'][i % 4], ruv: 1.6 }); }
    for (const [x, z, on] of [[53, 12, 1], [61, 12, 0], [53, 20, 0], [61, 20, 1], [57, 7.2, 1], [57, 24.8, 1]]) { pz('lampada_vivaio', x, HGT - .1, z, 0, on ? { luce: '#b6ffb0' } : { luce: '#20301f' }); if (on) fix.push({ x, z, lx: 1, on: true, col: '#9dffa6', k: z < 8 || z > 24 ? .9 : .8, fl: x == 61 }); } fix.push({ x: xm, z: zm, lx: 0, on: true, col: '#a9c8ff', k: 1.0, muta: 1 }); fix.push({ x: 48.6, z: zm, lx: 0, on: true, col: '#a9c8ff', k: .8, muta: 1 });
    sg(sign([['PIANTE', .34, 170], ['-50%', .70, 210, '#e3c98a']], { bg: '#23442f', h: 520 }), 2.0, 1.0, x0 + .06, 2.6, 20.4, H, { em: .3 }); sg(sign([['NON PARLATE', .36, 120], ['ALLE PIANTE', .70, 120, '#e3c98a']], { bg: '#23442f', h: 420 }), 1.8, .75, x0 + .06, 2.5, 9.4, H, { em: .3 });
    sg(sign([['SERRA', .44, 190], ['ARTICOLI STAGIONALI', .84, 60, '#e3c98a', 600]], { bg: '#23442f', h: 320 }), 2.8, .88, 45.94, 3.8, zm, -H, { em: .5 }); foschia(x0, x1, z0, z1);
  }
}
