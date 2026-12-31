// Oggetti da raccogliere: i modelli di tools/blender/raccolta.py appoggiati nel mondo, il luccichio che li fa notare e il gesto con cui si prendono.
// Da lontano si vede l'alone, da vicino l'oggetto: l'alone si spegne sotto i tre metri. Tutto nasce insieme al mondo, cosi' i programmi si compilano prima del titolo.
import { ipo } from './mate.js';
import * as T from 'three'; import { LOOT } from './data.js'; import { light, LINEARE, blocked, collide, ostacoli } from './world.js';
const FOGLI = { n1: 'appunto', n2: 'volantino', n3: 'dattilo', n4: 'appunto', n5: 'dattilo', n6: 'tessera', n7: 'dattilo', n8: 'dattilo', n9: 'appunto', n10: 'volantino', n11: 'volantino' };
const TINTE = { ore: '#ffd08a', arma: '#ffd9a4', scudo: '#ffd9a4', pin: '#ff9f7c', nastro: '#f2d29c', caffe: '#ffbd84', note: '#efe6cf', drop: '#ff5030' }, VIA = .62, a1 = new T.Vector3, a2 = new T.Vector3, LONTANO = 24;
const PUNTO = `varying vec3 vN, vV, vW2; void main() { vec4 w = modelMatrix * vec4(position, 1.); vW2 = w.xyz; vN = normalize(mat3(modelMatrix) * normal); vV = cameraPosition - w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`;
// un filo di luce sui contorni e una lama che passa di traverso ogni tre secondi e mezzo
const LUCE = LINEARE + `varying vec3 vN, vV, vW2; uniform vec3 c; uniform float t, k; void main() { float f = pow(1. - clamp(dot(normalize(vN), normalize(vV)), 0., 1.), 2.6), s = dot(vW2, vec3(.55, 1., .35)), l = fract(s * .28 - t * .28), b = exp(-pow((l - .5) * 26., 2.)) + .35 * exp(-pow((l - .44) * 40., 2.)); gl_FragColor = vec4(lineare(c) * (f * .30 + b * .17) * k, 1.); }`;
const POZZO = LINEARE + `varying vec3 vN, vV, vW2; uniform vec3 c, o; uniform float t, k; void main() { float r = length(vW2.xz - o.xz) / .85; gl_FragColor = vec4(lineare(c) * pow(max(0., 1. - r), 2.2) * (.20 + .04 * sin(t * 2. + o.x)) * k, 1.); }`;
export class Raccoglibili {
  constructor(G) {
    this.G = G; this.L = []; this.volo = []; this.t = { value: 0 }; this.forme = new Map; this.disco = new T.CircleGeometry(.85, 28).rotateX(-Math.PI / 2);
    for (const l of LOOT) { const k = l.note ? 'note' : Object.keys(l.it)[0], o = this.monta(this.nomi(l, k), k, l.p, l.su); if (o) this.L.push(Object.assign(o, { id: l.id, note: l.note })); }
    this.perse = this.monta(['r_perse'], 'drop', [0, 0]); if (this.perse) { this.perse.g.visible = this.perse.d.visible = false; this.perse.os.r = 0; }
  }
  nomi(l, k) { return k == 'note' ? ['r_' + FOGLI[l.note]] : k == 'nastro' ? [l.it.nastro > 1 ? 'r_nastro2' : 'r_nastro'] : k == 'pin' ? ['r_felpa', 'spilla_' + l.it.pin] : k == 'corazza' ? ['r_felpa:blu'] : k == 'arma' ? l.it.arma == 'baguette' ? ['r_pane', 'baguette'] : [l.it.arma] : k == 'scudo' ? [l.it.scudo] : ['r_' + k]; }
  forma(n) { let f = this.forme.get(n); if (f) return f; const { world, props } = this.G; const [nome, tinta] = n.split(':'); f = props[n] ? props[n].clone() : world.modello(nome); if (f && tinta) f.traverse(m => { const c = m.isMesh && m.geometry.attributes.color; if (!c) return; m.geometry = m.geometry.clone(); const q = m.geometry.attributes.color; for (let i = 0; i < q.count; i++) { const r = q.getX(i), b = q.getZ(i); if (r > b * 1.5) { q.setX(i, r * .10); q.setY(i, r * .16); q.setZ(i, r * .26); } } }); /* il rosso della felpa diventa il blu scuro della cella, il logo resta bianco */ if (!f) return null; f.traverse(m => { if (m.isMesh) { m.castShadow = m.name.startsWith('cose') || m.name.startsWith('smalto') ? false : true; m.receiveShadow = true; } }); this.forme.set(n, f); return f; }
  monta(N, k, [x, z], su) { // su = [altezza, verso]: posato su un ripiano, con il verso scelto a mano
    const g = new T.Group, m = new T.Group, M = []; for (const n of N) { const f = this.forma(n)?.clone(); if (!f) return null; if (n.startsWith('spilla_')) { f.position.set(-.0777, .2590, .0391); f.rotation.set(-1.4486, 0, 0); f.rotation.z = -.0873; f.scale.setScalar(1.5); } if (n == 'baguette') { f.position.set(-.235, .1455, -.045); f.rotation.set(0, Math.PI / 2 - .16, 0); } if (n == 'spazzolone') { f.position.set(.03, 1.053, -.22); f.rotation.set(Math.PI / 2 - .30, 0, 0); } /* nel secchio, col manico contro il muro */ if (n == 'cestino') { f.position.y = .194; f.rotation.set(Math.PI / 2, 0, 0); } m.add(f); f.traverse(q => { if (q.isMesh) M.push(q); }); }
    const luce = new T.ShaderMaterial({ transparent: true, depthWrite: false, blending: T.AdditiveBlending, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -2, uniforms: { c: { value: new T.Color(TINTE[k]) }, t: this.t, k: { value: 1 }, uHdr: light.hdr }, vertexShader: PUNTO, fragmentShader: LUCE });
    for (const q of M) { if (N[0] == 'r_felpa' && q.name.startsWith('cose')) continue; const e = new T.Mesh(q.geometry, luce); e.renderOrder = 4; q.add(e); }
    const d = new T.Mesh(this.disco, new T.ShaderMaterial({ transparent: true, depthWrite: false, blending: T.AdditiveBlending, uniforms: { c: { value: new T.Color(TINTE[k]) }, o: { value: new T.Vector3(x, 0, z) }, t: this.t, k: { value: 1 }, uHdr: light.hdr }, vertexShader: PUNTO, fragmentShader: POZZO })); d.renderOrder = 2; g.add(m); this.G.world.root.add(g, d);
    const o = { g, m, d, luce, k, su, os: { x, z, r: 0 } }; if (su) d.scale.setScalar(1e-4); /* sul ripiano niente alone: sporgerebbe oltre il bordo */ this.posa(o, x, z); ostacoli.push(o.os); return o;
  }
  posa(o, x, z) { // appoggiato dove c'e' posto, di spalle al muro piu' vicino
    if (o.su) { const [h, ry] = o.su; o.g.position.set(x, h, z); o.g.rotation.y = ry; o.d.position.set(x, h + .008, z); o.d.material.uniforms.o.value.copy(o.d.position); return; }
    const p = { x, z }, r = o.k == 'drop' ? .30 : .36; o.os.r = 0; for (let i = 0; i < 4; i++) collide(p, r); let ax = 0, az = 0; for (let i = 0; i < 24; i++) for (const q of [.5, .8, 1.1]) { const a = i * Math.PI / 12; if (blocked(p.x + q * Math.cos(a), p.z + q * Math.sin(a))) { ax -= Math.cos(a) / q; az -= Math.sin(a) / q; } }
    const caso = Math.sin(x * 12.9898 + z * 78.233) * 43758.5453, u = caso - Math.floor(caso); o.g.position.set(p.x, 0, p.z); o.g.rotation.y = (ipo(ax, az) > .8 ? Math.atan2(ax, az) + (u - .5) * .7 : u * 6.283); o.d.position.set(p.x, .012, p.z); o.d.material.uniforms.o.value.copy(o.d.position); Object.assign(o.os, { x: p.x, z: p.z, r: o.k == 'drop' ? .14 : .21 });
  }
  prendi(id) { const o = id == 'drop' ? this.perse : this.L.find(q => q.id == id); if (!o || o.via) return; o.via = 1e-4; o.os.r = 0; this.volo.push(o); }
  update(dt, S, p) {
    const { fx: F, world: W, camera } = this.G, t = this.t.value += dt; const q = S.drop, P = this.perse;
    if (P) { const s = q ? q.p.join() : ''; if (s != this.dove) { this.dove = s; if (q) { P.via = 0; P.m.position.set(0, 0, 0); P.m.scale.setScalar(1); this.posa(P, ...q.p); } } if (!q && !P.via) P.os.r = 0; }
    for (const o of P ? [...this.L, P] : this.L) {
      const c = o.g.position, d = ipo(c.x - p.x, c.z - p.z), preso = o == P ? !q : !o.note && !!S.got[o.id]; if (preso && !o.via) { o.g.visible = o.d.visible = false; o.os.r = 0; continue; } if (o.via) continue;
      if (!o.os.r && !o.su) this.posa(o, c.x, c.z); const letta = o.note && S.got[o.id], vede = ipo(c.x - camera.position.x, c.z - camera.position.z) < LONTANO && W.vede(c.x, c.z, .5); o.g.visible = o.d.visible = vede; if (!vede) continue;
      const k = letta ? .22 : o.k == 'drop' ? 1.5 : 1, l = Math.min(1, Math.max(0, (d - 2.2) / 5)); o.luce.uniforms.k.value = k; o.d.material.uniforms.k.value = k; if (l > 0 && !letta) F.glow(a1.set(c.x, c.y + .34 + .03 * Math.sin(t * 2 + c.x), c.z), TINTE[o.k], .45 + .45 * l, .62 * l);
      if (d < 13 && !letta && Math.random() < dt * (o.k == 'drop' ? 9 : 4)) F.burst(a1.set(c.x, c.y + .16, c.z), 1, { k: 3, c: TINTE[o.k], v: .10, up: .42, size: .035, g: -.12, life: 2, spread: .24 }); if (o.k == 'drop' && Math.random() < dt * 5) F.burst(a1.set(c.x, .3, c.z), 1, { k: 1, c: '#efe0b8', v: .4, up: 1, size: .07, g: -.3, life: 1.4, spread: .3 });
    }
    for (let i = this.volo.length; i--;) { // si stacca da terra e finisce nella mano che lo ha preso
      const o = this.volo[i], k = Math.min(1, Math.max(0, (o.via += dt) - .16) / (VIA - .16)), e = k * k * (3 - 2 * k), R = this.G.player.rig; R.bones.hand_l ? R.bones.hand_l.getWorldPosition(a2) : a2.set(p.x, .9, p.z); o.g.worldToLocal(a2); o.m.position.copy(a2).multiplyScalar(e); o.m.position.y += .10 * Math.sin(k * Math.PI); o.m.scale.setScalar(Math.max(.02, 1 - e * .98)); o.m.rotation.y = e * 1.2; o.luce.uniforms.k.value = 1 + 5 * k; o.d.material.uniforms.k.value = 1 - k;
      if (k >= 1) { o.g.localToWorld(a1.copy(o.m.position)); F.burst(a1, 16, { k: 3, c: TINTE[o.k], v: .9, up: .6, size: .05, g: .6, life: .7, spread: .1 }); F.burst(a1, 1, { k: 4, c: TINTE[o.k], v: 0, up: 0, size: .5, g: 0, life: .35, spread: 0 }); o.g.visible = o.d.visible = false; o.m.position.set(0, 0, 0); o.m.scale.setScalar(1); o.m.rotation.y = 0; o.via = 0; this.volo.splice(i, 1); }
    }
  }
}
