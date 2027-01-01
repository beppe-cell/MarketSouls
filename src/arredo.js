// Allestimento delle stanze con i pezzi modellati in Blender (tools/blender/ambiente.py). Ogni stanza ha la sua funzione; `update` muove cio' che si muove.
import { mobile } from './urto.js';
import { ipo } from './mate.js';
import * as T from 'three';
import { copia, ombraDi } from './lod.js';
import { ROOMS } from './data.js';
import FIG from './stampe.json';
import * as A from './audio.js';
import { reparti } from './reparti.js';
import { arene } from './arene.js';
import { luoghi } from './luoghi.js';
const PI = Math.PI;
export function arreda(w) {
  const { root, bag, put, pz, block, fix, q, lit, light, HGT, sg, sign, rnd, rr, props } = w, moti = [], lastre = [];
  // adesivo piatto dal foglio delle stampe, rivolto a +Z e poi girato di ry
  const adesivo = (n, x, y, z, ry, L, h, rz = 0) => { const [a, b, c, d] = FIG[n].map(v => v / 2048), g = new T.PlaneGeometry(L, h), u = g.attributes.uv; for (let i = 0; i < 4; i++) u.setXY(i, a + c * u.getX(i), b + d * (1 - u.getY(i))); put('stampe', g.rotateZ(rz).rotateY(ry).translate(x, y, z)); };
  // pezzi in fila da un punto all'altro, stirati quanto basta per chiudere
  const fila = (n, passo, x0, z0, x1, z1, y, ry, o = {}) => { const L = ipo(x1 - x0, z1 - z0), k = Math.max(1, Math.round(L / passo)); for (let i = 0; i < k; i++) { const t = (i + .5) / k; pz(n, x0 + (x1 - x0) * t, y, z0 + (z1 - z0) * t, ry, { ...o, s: [L / k / passo, 1, 1] }); } };
  const M0 = new T.Matrix4, Q = new T.Quaternion, Q2 = new T.Quaternion, V = new T.Vector3, S1 = new T.Vector3(1, 1, 1), X = new T.Vector3(1, 0, 0), Yv = new T.Vector3(0, 1, 0), Zv = new T.Vector3(0, 0, 1);

  function cella() {
    const [x0, x1, z0, z1] = ROOMS.cella.r, W = 'west';
    // passaggio dai Freschi: due tende di strisce
    pz('tenda', 31, 0, 26.25); pz('tenda', 31, 0, 29.7); adesivo('gelo', 28.3, 1.9, 25.93, PI, .6, .6); adesivo('mani', 33.8, 1.9, 25.93, PI, .5, .5); for (const z of [28]) { pz('lampada_cella', 31, 3.06, z, 0, { s: [1, .9, 1] }); fix.push({ x: 31, z, lx: 1, on: true, k: 1.5, col: '#cfeaff' }); } pz('ghiaccioli', 30.2, 3.1, 29.86, 0, { s: [1, .6, 1] }); pz('mucchio', 29.5, 0, 28.9, 1.5, { s: [.6, .5, .6] });
    sg(sign([['CELLA FRIGORIFERA', .42, 150], ['SI ENTRA. POI SI VEDE.', .82, 48, '#cfe0ea', 600]], { bg: '#1d3444', h: 320 }), 4.2, 1.3, 31, 4.0, 25.94, PI, { em: .5 });
    // paracolpi e zoccolo, esclusa la corsa della porta
    for (const [a, b, c, d, r] of [[x0, z0, 22.2, z0, 0], [25.3, z0, 29, z0, 0], [33, z0, x1, z0, 0], [x0, z1, x1, z1, PI], [x1, z0, x1, z1, -PI / 2], [x0, z0, x0, 32.6, PI / 2], [x0, 39.3, x0, z1, PI / 2]]) fila('paracolpi', 2.4, a, b, c, d, 0, r, {});
    // struttura: travi trasversali, binari, tubi
    for (const x of [17.4, 22.2, 27, 31.8, 36.6]) fila('trave', 2.4, x, z0, x, z1, HGT, PI / 2);
    const file = [[33.6, 17.4, 28.2], [33.6, 33, 37.8], [36, 19.8, 28.2], [36, 33, 37.8], [41.2, 16.2, 28.2], [41.2, 33.4, 37.8], [43.4, 18.6, 28.2], [34.7, 21, 28.2], [42.3, 21, 28.2]]; for (const [z, a, b] of file) fila('rotaia', 2.4, a, z, b, z, 3.75, 0);
    fila('tubi_cella', 2.4, x0 + .1, 30.42, 28.9, 30.42, 4.78, 0); fila('tubi_cella', 2.4, 33.1, 30.42, x1 - .1, 30.42, 4.78, 0);
    for (const [x, y, z, r, s] of [[17, 4.7, 30.5, 0, 1], [23, 4.72, 30.5, 0, .8], [35, 4.7, 30.5, 0, 1.1], [22.2, 5, 38.4, PI / 2, .9], [27, 5, 34.8, PI / 2, .7], [31.8, 5, 42.6, PI / 2, 1.25], [31, 4.32, 45.2, 0, 1.5], [30.2, 4.32, 45.35, 0, 1.1], [36.6, 5, 39, PI / 2, .8]]) pz('ghiaccioli', x, y, z, r, { s: [1, s, 1] });
    // raffreddatori con le ventole vere; il terzo e' guasto e ha fatto il blocco
    const pale = []; for (const [x, ok] of [[18.6, 1], [25, 1], [31, 0], [36.2, 1]]) { pz('evaporatore', x, HGT, 45.55, PI, ok ? {} : { rz: .035 }); for (const s of [-1, 1]) pale.push([x + s * .525, HGT - .47, 45.55 - .235, ok ? 13 + rnd() * 5 : 0]); }
    const pala = bag.sciolto('pala', 'zinco'); if (pala) { const m = new T.InstancedMesh(pala.g, copia(pala.m), pale.length); m.receiveShadow = true; const gira = t => { pale.forEach((p, i) => m.setMatrixAt(i, M0.compose(V.set(p[0], p[1], p[2]), Q.setFromAxisAngle(Zv, p[3] ? p[3] * t : .4 * Math.sin(t * 1.7) * (i & 1)), S1))); m.instanceMatrix.needsUpdate = true; }; gira(0); m.computeBoundingSphere(); root.add(m); moti.push((dt, t, G, vicino) => vicino && gira(t)); }
    // luci
    for (const [z, off] of [[34.8, 0], [38.6, .5], [42.3, 0]]) for (let i = 0; i < 4; i++) { const x = 18.4 + i * 5.3 + off, on = !(z > 42 && i > 1) && rnd() > .18; pz(on ? 'lampada_cella' : 'lampada_spenta', x, 4.85, z, 0, on ? {} : { rz: rr(-.12, .12) }); fix.push({ x, z, lx: 1, on, k: 1.9, col: '#cfeaff', fl: on && (i == 2 || rnd() < .15) }); }
    // macelleria: segaossa, banco, bascula, ganci, casse
    pz('tavolo_inox', 17.6, 0, 30.62); block(16.6, 18.6, 30, 31.1, 1); pz('segaossa', 20.2, 0, 30.72); block(19.75, 20.75, 30, 31.25, 2); pz('bilancia', 26.2, 0, 30.95, 0); block(25.8, 26.6, 30.3, 30.9, 1); pz('carrello_ganci', 28.1, 0, 30.9, .12); block(27.55, 28.65, 30.4, 31.3, 2); pz('tenda', 23.75, 0, 29.72, 0, { s: [.62, 1, 1] }); adesivo('gelo', 21.7, 1.9, 28.95, PI, .6, .6);
    pz('casse_e2', 15.62, 0, 31.3, PI / 2 + .06); pz('casse_e2', 15.66, 0, 32, PI / 2 - .08, { s: [1, .69, 1] }); block(15, 16.1, 30.9, 32.4, 2); pz('cassa_e2', 21.5, 0, 31.5, .5); pz('cassa_e2', 20.9, 0, 31.9, -.2); pz('cassa_e2', 20.95, .186, 31.92, .05); pz('tombino', 20.4, 0, 32.5); pz('tombino', 29.6, 0, 38.6);
    adesivo('mani', 18.4, 2.05, z0 + .05, 0, .4, .4); adesivo('mezzena', 16.9, 2, z0 + .05, 0, .36, .36, -.05); adesivo('foglio2', 17.35, 1.98, z0 + .05, 0, .26, .33, .04); adesivo('teschio', 21.4, 2, z0 + .05, 0, .42, .42);
    // scorte: scaffali a filo pieni, bancali fasciati
    const ripiani = [.245, .785, 1.325, 1.845]; for (const [x, z, r] of [[34.1, 30.62, 0], [35.45, 30.62, 0], [36.8, 30.62, 0], [37.5, 32.6, -PI / 2]]) { pz('scaffale_filo', x, 0, z, r); for (const [l, y] of ripiani.entries()) { let a = -.58; while (a < .3) { const k = rnd(), [n, L] = l == 3 && k < .5 ? ['', .3] : k < .4 ? ['scatola_gelo', .5] : k < .62 ? ['scatola_b', .44] : k < .84 ? ['cassa_e2', .6] : ['', .22]; if (n && a + L < .62) { const u = a + L / 2, d = rr(-.03, .03); pz(n, x + Math.cos(r) * u + Math.sin(r) * d, y, z - Math.sin(r) * u + Math.cos(r) * d, r + rr(-.09, .09)); } a += L + rr(.02, .07); } } const s = Math.abs(Math.sin(r)) > .5; block(x - (s ? .3 : .66), x + (s ? .3 : .66), z - (s ? .66 : .3), z + (s ? .66 : .3), 2); }
    const pila = (n, x, z, r, h) => { pz(n, x, 0, z, r); const s = Math.abs(Math.sin(r)) > .5; block(x - (s ? .45 : .65), x + (s ? .45 : .65), z - (s ? .65 : .45), z + (s ? .65 : .45), h); }; pila('bancale_gelo', 37.3, 35.1, PI / 2 + .03, 2); pila('bancale_gelo', 37.25, 38.5, PI / 2 - .05, 2); pila('bancale_scatole', 37.2, 40.1, PI / 2, 2); pila('bancale_gelo', 15.75, 44.9, PI / 2, 2); pila('bancale_scatole', 17.4, 45.3, .04, 2);
    pz('casse_e2', 19.1, 0, 45.4, .1); block(18.75, 19.45, 45, 46, 2); pz('scatola_c', 36.9, 0, 44.6, .5); pz('scatola_a', 36.3, 0, 45.3, -.3); pz('scatola_aperta', 35.4, 0, 45.2, .9); block(35.2, 38, 44.3, 46, 1); pz('scatola_gelo', 24, 0, 45.3, .3); pz('scatola_gelo', 24.5, 0, 45.1, 1.4); pz('pallet', 27.6, 0, 45.5, .1); block(27, 28.2, 45.1, 46, 1);
    // il carrello nel ghiaccio: punto di riferimento, in asse con l'ingresso, sotto la luce d'emergenza
    const car = props.carrello?.clone(); if (car) { car.position.set(31, .10, 42.3); car.rotation.set(.05, .35, -.10); root.add(car); mobile(car, 'metallo'); } pz('blocco', 31, 0, 42.3, .35, { s: [1.05, 1.02, 1.0] }); pz('colata', 31, 0, z1 - .04, PI); pz('mucchio', 30.1, 0, 43.3, 2, { s: 1.2 }); pz('mucchio', 32, 0, 43.1, 4, { s: 1.1 }); pz('mucchio', 31, 0, 41.5, 3.3, { s: [1.1, .7, .9] }); block(30.4, 31.7, 41.5, 43.1, 1); block(29.7, 32.3, 44.9, 46, 2);
    pz('lampada_rossa', 31, 3.35, z1 - .06, PI); adesivo('uomo', 29.4, 1.9, z1 - .05, PI, 1.0, .5);
    // porta: quadro, ascia, insegna
    pz('quadro_cella', x0 + .04, 0, 40.1, PI / 2); pz('ascia', x0 + .04, 0, 41.3, PI / 2); sg(sign([['USCITA', .4, 170], ['SOLO DALL’INTERNO', .82, 52, '#dff0e6', 600]], { bg: '#1c6b48', h: 320 }), 1.9, .6, x0 + .06, 3.95, 37.5, PI / 2, { em: .95 }); pz('binario_porta', x0 + .2, 3.27, 35.95, PI / 2);
    // ghiaccio a terra: dove si scivola
    for (const [x, z, r, s] of [[24.6, 38.7, .3, 1.15], [31, 40.2, 1.2, 1.2], [19.4, 38.2, 2, .95], [34.8, 38, 4, 1], [27.4, 42.6, 5, .8]]) { pz('lastra', x, 0, z, r, { s: [s, 1, s] }); lastre.push([x, z, 1.25 * s]); } for (const [x, z, r, a, h] of [[15.7, 43.3, 1, .5, .22], [37.4, 42.4, 2, .55, .3], [28.4, 45.6, 3, .6, .28], [33.6, 45.6, 5, .7, .4], [15.6, 35.2, 0, .3, .10]]) pz('mucchio', x, 0, z, r, { s: [a * 1.7, h * 3, a * 1.7] });
    mezzene(file); foschia(x0, x1, z0, z1);
  }
  // Mezzene appese: ognuna e' un pendolo. Chi passa le sposta, i colpi le fanno girare. Non fermano nessuno, ma nascondono.
  const VICINE = matchMedia('(pointer: coarse)').matches ? [3, 8] : [6.5, 16]; // fin dove la maglia fitta e fin dove la media
  function mezzene(file, stanza = 'cella') {
    const P = []; for (const [z, a, b] of file) { let x = a + rr(.35, .7); while (x < b - .3) { if (rnd() > (q.low ? .34 : .10)) P.push({ x, z, ry: (rnd() < .55 ? 0 : PI) + PI / 2 * (rnd() < .22) + rr(-.35, .35), s: rr(.93, 1.05), g: rnd() < .2, ax: 0, az: 0, vx: 0, vz: 0, w: rr(5, 6.6), sv: 0 }); x += rr(.62, 1.02) + (rnd() < .13 ? 1 : 0); } }
    // da vicino la maglia fitta, da lontano la leggera; nell'ombra sempre la piu' leggera (stessi vertici, tratti diversi dell'indice)
    const gruppi = [['mezzena', P.filter(p => !p.g)], ['mezzena_garza', P.filter(p => p.g)]].map(([nome, L]) => { let src; props[nome]?.traverse(o => { if (o.isMesh) src ??= o; }); if (!src || !L.length) return null; const lod = src.geometry.userData.lod ?? [src.geometry], om = lod.at(-1).index, vere = [lod[0], lod[1] ?? lod[0], lod.at(-1)].map(g0 => { const g = new T.BufferGeometry; for (const k in src.geometry.attributes) g.setAttribute(k, src.geometry.attributes[k]); const a = g0.index.count, I = new Uint32Array(a + om.count); I.set(g0.index.array); I.set(om.array, a); g.setIndex(new T.BufferAttribute(I, 1)); g.setDrawRange(0, a); const m = new T.InstancedMesh(g, copia(src.material), L.length); ombraDi(m); m.castShadow = m.receiveShadow = true; m.count = 0; m.frustumCulled = false; m.boundingBox = L.reduce((b, p) => b.expandByPoint(V.set(p.x - .8, .4, p.z - .8)).expandByPoint(V.set(p.x + .8, 3.8, p.z + .8)), new T.Box3); m.boundingSphere = m.boundingBox.getBoundingSphere(new T.Sphere); m.userData.stanza = stanza; /* ingombro dichiarato: a costruzione le copie non sono ancora al loro posto */ m.onBeforeShadow = () => g.setDrawRange(a, om.count); m.onAfterShadow = () => g.setDrawRange(0, a); root.add(m); return m; }); for (const p of L) { p.M = new T.Matrix4; posa(p); } return { L, vere }; }).filter(Boolean);
    for (const p of P) pz('gancio', p.x, 3.75, p.z, p.ry + PI / 2); let zitto = 0; const avanti = new T.Vector3;
    function posa(p) { Q.setFromAxisAngle(X, -p.az).multiply(Q2.setFromAxisAngle(Zv, p.ax)).multiply(Q2.setFromAxisAngle(Yv, p.ry)); p.M.compose(V.set(p.x, 3.30, p.z), Q, S1.setScalar(p.s)); S1.setScalar(1); }
    const smista = c => { if (!gruppi.some(g => g.vere[0].visible)) return; /* tutte dietro un muro */ c.getWorldDirection(avanti); for (const { L, vere } of gruppi) { const n = [0, 0, 0]; for (const p of L) { const dx = p.x - c.position.x, dz = p.z - c.position.z, d = ipo(dx, dz), lato = (dx * avanti.x + dz * avanti.z) / (ipo(avanti.x, avanti.z) || 1); if (lato < -5 || (d > 6 && lato < d * .42)) continue; if (d > 34) continue; const k = d < VICINE[0] ? 0 : d < VICINE[1] ? 1 : 2; vere[k].setMatrixAt(n[k]++, p.M); } n.forEach((n, i) => { vere[i].count = n; if (n) vere[i].instanceMatrix.needsUpdate = true; }); } };
    moti.push((dt, t, G, vicino) => { if (!vicino || !G.player) return; zitto -= dt; const pl = G.player, corpi = [pl, ...G.foes.filter(f => f.live && !f.dead && f.pos.x > 14)], colpo = pl.fende;
      for (const p of P) { if (!p.M) continue; for (const c of corpi) { const dx = p.x + p.ax * 1.6 - c.pos.x, dz = p.z + p.az * 1.6 - c.pos.z, d = ipo(dx, dz), r = .27 + (c.r ?? .34); if (d < r && d > .001) { const k = (r - d) / 1.6; p.ax += dx / d * k * Math.min(1, dt * 16); p.az += dz / d * k * Math.min(1, dt * 16); p.vx += dx / d * k * 14 * dt; p.vz += dz / d * k * 14 * dt; if (zitto < 0 && c == pl) { zitto = 1.1; A.play('catena', c.pos); } } }
        if (colpo && !pl.hitSet.has(p)) { const dx = p.x - pl.pos.x, dz = p.z - pl.pos.z, d = ipo(dx, dz); if (d < pl.W.reach + .1 && Math.cos(Math.atan2(dx, dz) - pl.ry) > Math.cos(pl.W.arc)) { pl.hitSet.add(p); p.vx += dx / d * 1.5; p.vz += dz / d * 1.5; A.play('carne', { x: p.x, z: p.z }); G.fx.burst(V.set(p.x - dx / d * .25, 1.35, p.z - dz / d * .25), 7, { k: 0, c: '#5a1512', v: 1.3, up: 1, size: .06, g: 6, life: .5, a: .9 }); } }
        if (Math.abs(p.ax) + Math.abs(p.az) + Math.abs(p.vx) + Math.abs(p.vz) < .0015) continue; p.vx -= p.ax * p.w * dt; p.vz -= p.az * p.w * dt; const k = Math.exp(-dt * .75); p.vx *= k; p.vz *= k; p.ax = Math.max(-.45, Math.min(.45, p.ax + p.vx * dt)); p.az = Math.max(-.45, Math.min(.45, p.az + p.vz * dt)); posa(p); } });
    moti.push((dt, t, G) => G.camera && smista(G.camera)); // anche da un'altra stanza: attraverso una porta aperta si vedono
  }
  // Aria fredda che resta bassa: due veli larghi, con vortici lenti. Sui telefoni in grafica bassa non c'e'.
  function foschia(x0, x1, z0, z1) {
    if (q.low) return; const m = new T.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { t: { value: 0 }, r: { value: new T.Vector4(x0, x1, z0, z1) }, sp: light.sp }, vertexShader: 'varying vec3 w; void main(){ vec4 q = modelMatrix * vec4(position, 1.); w = q.xyz; gl_Position = projectionMatrix * viewMatrix * q; }',
      fragmentShader: 'varying vec3 w; uniform float t; uniform vec4 r; uniform sampler2D sp; void main(){ vec2 p = w.xz * .055; float a = texture2D(sp, p + vec2(t * .006, w.y * .3)).r, b = texture2D(sp, p * 1.9 - vec2(t * .009, -t * .004)).r; float e = min(min(w.x - r.x, r.y - w.x), min(w.z - r.z, r.w - w.z)); float d = distance(w, cameraPosition); float v = abs(normalize(w - cameraPosition).y); gl_FragColor = vec4(vec3(.62, .74, .80), smoothstep(.34, .95, a * .6 + b * .6) * .34 * smoothstep(0., 1.5, e) * smoothstep(1.2, 4., d) * smoothstep(24., 12., d) * smoothstep(.0, .22, v)); }' });
    for (const y of [.22, .62]) { const g = new T.Mesh(new T.PlaneGeometry(x1 - x0, z1 - z0).rotateX(-PI / 2), m); g.position.set((x0 + x1) / 2, y, (z0 + z1) / 2); g.renderOrder = 4; root.add(g); } moti.push((dt, t, G) => { m.uniforms.t.value = t; m.visible = !G?.atm?.V; });
  }
  if (ROOMS.cella) cella();
  let fiato = 2; const occhi = new T.Vector3;
  const schiere = reparti({ ...w, adesivo, fila, moti });
  arene({ ...w, adesivo, fila, moti, mezzene, foschia }); const altrove = luoghi({ ...w, adesivo, fila, moti, foschia });
  return { schiere, lastre, altrove, ghiaccio: (x, z) => lastre.some(l => (x - l[0]) ** 2 + (z - l[1]) ** 2 < l[2] ** 2),
    update(dt, t, G) { const p = G.mode == 'title' ? G.camera?.position : G.player?.pos ?? G.camera?.position; if (!p) return; const c = ROOMS.cella.r, vicino = p.x > c[0] - 14 && p.x < c[1] + 14 && p.z > c[2] - 18 && p.z < c[3] + 12 || p.x > 24 && p.z < -4; for (const f of moti) f(dt, t, G, vicino);
      if (G.room == 'cella' && G.mode == 'play' && G.player && (fiato -= dt) < 0) { fiato = G.player.sprint > .3 ? 1 : 2.3; const y = G.player.ry; G.fx.burst(occhi.set(p.x + Math.sin(y) * .24, 1.56, p.z + Math.cos(y) * .24), 4, { k: 0, c: '#dfeaf0', v: .22, up: .12, size: .10, grow: 1.5, g: -.06, drag: 1.6, life: 1.4, a: .17, spread: .05 }); } } };
}
