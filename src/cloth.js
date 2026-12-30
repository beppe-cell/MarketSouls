// Materiali dei personaggi: trama dei tessuti, inerzia dei lembi, occhi accesi e dissolvenza.
import { ipo } from './mate.js';
import * as T from 'three';
import { ShaderChunk } from 'three';
import { LEGS_VERT, LEGS_MOVE } from './legs.js';
import { SKIN_VERT, SKIN_NORMAL, SKIN_MOVE } from './skin.js';
import { STOFFA_VERT, STOFFA_NORMALE, STOFFA_MUOVE } from './stoffa.js';
const N = 128;
function weave() { // quattro altezze: jersey fine, saia, feltro o spugna, maglia grossa -> normali in un DataArrayTexture
  const punto = (c, k, p) => (x, y) => { const u = (x * c) % 1, l = u < .5 ? -1 : 1, w = (u * 2) % 1, v = (y * c * 1.25 + (w - .5) * l * k + 9) % 1; return Math.sin(w * Math.PI) ** p * (.32 + .68 * Math.sin(v * Math.PI) ** .6); };
  const H = [punto(8, .9, .7), (x, y) => { const d = ((x + y) * 16) % 1; return .5 + .5 * Math.sin(d * 6.283) + .25 * Math.sin(x * 32 * 6.283); }, null, punto(4, 1.05, .55)];
  const w = []; for (let i = 0; i < 70; i++) w.push([Math.round((Math.random() - .5) * 46), Math.round((Math.random() - .5) * 46), Math.random() * 6.28]); H[2] = (x, y) => w.reduce((a, [f, g, p]) => a + Math.sin((x * f + y * g) * 6.283 + p), 0) * .10;
  const d = new Uint8Array(N * N * 4 * H.length); H.forEach((h, l) => { const q = new Float32Array(N * N); for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) q[y * N + x] = h(x / N, y / N); for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const g = (a, b) => q[((b + N) % N) * N + (a + N) % N], dx = (g(x + 1, y) - g(x - 1, y)) * 1.5, dy = (g(x, y + 1) - g(x, y - 1)) * 1.5, k = 1 / ipo(dx, dy, 1), i = (l * N * N + y * N + x) * 4; d[i] = 127 - dx * k * 127; d[i + 1] = 127 - dy * k * 127; d[i + 2] = 127 + k * 127; d[i + 3] = Math.max(0, Math.min(255, 150 + q[y * N + x] * 80)); } });
  const t = new T.DataArrayTexture(d, N, N, H.length); t.wrapS = t.wrapT = T.RepeatWrapping; t.generateMipmaps = true; t.minFilter = T.LinearMipmapLinearFilter; t.magFilter = T.LinearFilter; t.anisotropy = 4; t.needsUpdate = true; return t;
}
let W; export const shared = { time: { value: 0 } };
const VERT = `attribute vec4 _cloth; uniform vec3 uPull, uSpin; uniform float uTime, uArr; varying float vFab;` + LEGS_VERT + STOFFA_VERT;
const MOVE = STOFFA_MUOVE + `
#if defined(USE_SKINNING) && !defined(STOFFA)
{ float a = _cloth.x * .25; if (a > .0) { vec3 q = transformed; vec3 s = uPull + cross(uSpin, vec3(q.x, 0., q.z)); float f = sin(uTime * 1.7 + q.x * 7. + q.y * 5.) + .5 * sin(uTime * 3.1 + q.z * 9.); vec3 o = s * a + vec3(f * .05, 0., cos(uTime * 1.3 + q.y * 6.) * .05) * a; float in_ = dot(o, objectNormal); o -= objectNormal * in_ * (in_ < 0. ? .85 : _cloth.w > .0 && _cloth.w < .5 ? .7 : 0.); // il capo esterno non rientra, quello interno non sporge
 float m = length(o); transformed += o * min(1., a * 1.15 / max(m, 1e-4)) + vec3(0., .35 * m * min(1., m * 4.), 0.); } }
#endif`;
// lo strato esterno vince sulla profondita' di quanto sta staccato dalle gambe, e cio' che a riposo sta coperto arretra (kit.py, profondita): i lembi sovrapposti non si bucano, la gola non buca il colletto
const DEPTH = `
#ifdef USE_SKINNING
float zz = _cloth.w * .06 - mod(floor(_cloth.z * 255. + .5), 8.) * uArr; if (zz != 0.) { vec4 b = projectionMatrix * (mvPosition + vec4(0., 0., zz, 0.)); gl_Position.z = b.z / b.w * gl_Position.w; }
#endif`;
// trama in millimetri veri: proiezione sui tre piani nella posa di riposo, con le maniche raddrizzate; niente salti alle cuciture della texture
const TRAMA_VERT = '\nvarying vec3 vRest, vRestN, vTx, vTy;';
const TRAMA = `
#ifdef USE_SKINNING
{ float w = step(.21 + max(0., 1.25 - position.y) * .35, abs(position.x)) * sign(position.x) * .8727; vec2 k = vec2(cos(w), sin(w)); mat3 G = mat3(k.x, k.y, 0., -k.y, k.x, 0., 0., 0., 1.);
  vRest = G * position; vRestN = G * normal; vec3 ax = vec3(k.x, -k.y, 0.), ay = vec3(k.y, k.x, 0.);
  vTx = normalMatrix * (bindMatrixInverse * vec4(qrot(bq, (bindMatrix * vec4(ax, 0.)).xyz), 0.)).xyz; vTy = normalMatrix * (bindMatrixInverse * vec4(qrot(bq, (bindMatrix * vec4(ay, 0.)).xyz), 0.)).xyz; }
#endif`;
const moves = v => v.replace('#include <common>', '#include <common>\n' + VERT + SKIN_VERT + TRAMA_VERT).replace('#include <skinnormal_vertex>', SKIN_NORMAL + STOFFA_NORMALE).replace('#include <skinning_vertex>', SKIN_MOVE + '\n vFab = _cloth.y;' + LEGS_MOVE + MOVE).replace('#include <project_vertex>', TRAMA + '\n#include <project_vertex>' + DEPTH);
// diffusione sotto pelle senza texture: il terminatore si allarga per canale, molto il rosso, poco il blu (dopo Penner 2011)
const DIFFUSA = 'reflectedLight.directDiffuse += irradiance * diffuseBRDF'; // il riflesso resta quello di three: allargarlo oltre l'ombra lo fa esplodere sui bordi
const PELLE = ShaderChunk.lights_physical_pars_fragment.replace(DIFFUSA, 'vec3 gp = irradiance; if (gPelle > .5) { vec3 k = vec3(.32, .13, .08), w = saturate((dot(geometryNormal, directLight.direction) + k) / (1. + k)); gp = mix(w * w * (3. - 2. * w), w, .6) * directLight.color; } reflectedLight.directDiffuse += gp * diffuseBRDF');
// direzione del pelo dal modello (codifica ottaedrica in _cloth.yz); la radice, che non ondeggia, resta in ombra
const FILO = `
{ vec2 e = _cloth.yz * 2. - 1.; vec3 t = vec3(e, 1. - abs(e.x) - abs(e.y)); if (t.z < 0.) t.xy = (1. - abs(t.yx)) * vec2(t.x >= 0. ? 1. : -1., t.y >= 0. ? 1. : -1.); t = normalize(t);
#ifdef USE_SKINNING
  t = (bindMatrixInverse * skinMatrix * vec4((bindMatrix * vec4(t, 0.)).xyz, 0.)).xyz;
#endif
  vFilo = normalMatrix * t; vRadice = mix(.62, 1.1, smoothstep(0., .035, _cloth.x)); }`;
// capelli: il riflesso corre di traverso alla ciocca (Kajiya e Kay 1989), doppio e poco intenso
const CAPELLI = ShaderChunk.lights_physical_pars_fragment.replace(DIFFUSA, 'vec3 hv = normalize(directLight.direction + geometryViewDir); float ha = dot(normalize(gFilo + geometryNormal * .12), hv), hb = dot(normalize(gFilo - geometryNormal * .18), hv), up = smoothstep(-.1, .6, dot(geometryNormal, directLight.direction)); reflectedLight.directSpecular += directLight.color * up * (pow(1. - ha * ha, 60.) * .02 + pow(1. - hb * hb, 18.) * .10 * material.diffuseContribution); reflectedLight.directDiffuse += irradiance * diffuseBRDF');
if (!PELLE.includes('gPelle') || !CAPELLI.includes('gFilo')) console.warn('pelle: punto di innesto cambiato in three');
// l'ombra segue la stessa deformazione del corpo
export function shade(mat) {
  const d = new T.MeshDepthMaterial; d.onBeforeCompile = s => { Object.assign(s.uniforms, mat.userData.u); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\n' + VERT + SKIN_VERT).replace('#include <begin_vertex>', 'vec3 objectNormal = vec3(normal);' + SKIN_NORMAL + '\n#include <begin_vertex>').replace('#include <skinning_vertex>', SKIN_MOVE + '\n vFab = _cloth.y;' + LEGS_MOVE + MOVE); };
  d.customProgramCacheKey = () => 'msd'; return d;
}
export function dress(mat, o = {}) {
  W ??= weave(); const u = mat.userData.u = { uPull: { value: new T.Vector3 }, uSpin: { value: new T.Vector3 }, uTime: shared.time, uArr: { value: 0 }, uWeave: { value: W }, uGone: { value: 0 }, uHit: { value: 0 }, uRim: { value: new T.Color(o.rim ?? '#000') }, uLeg: { value: Array.from({ length: 6 }, () => new T.Vector4) } };
  const hair = mat.name == 'hair', body = mat.name == 'body'; if (hair) { mat.alphaTest = .32; mat.side = T.DoubleSide; mat.alphaToCoverage = !!o.msaa; mat.roughness = .74; }
  if (mat.name == 'eyes' && o.glow) { mat.emissive = new T.Color(o.glow); mat.emissiveMap = mat.map; mat.emissiveIntensity = o.glowK ?? 2.2; }
  mat.normalScale?.set(1.15, 1.15 * Math.sign(mat.normalScale.y || 1)); // GLTFLoader inverte il verde quando mancano le tangenti: il segno va tenuto
  mat.onBeforeCompile = s => {
    Object.assign(s.uniforms, u);
    s.vertexShader = body ? moves(s.vertexShader) : s.vertexShader.replace('#include <common>', '#include <common>\n' + VERT + (hair ? '\nvarying vec3 vFilo; varying float vRadice;' : '')).replace('#include <skinning_vertex>', '#include <skinning_vertex>\n vFab = 0.;' + (hair ? FILO : '') + MOVE);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\n uniform highp sampler2DArray uWeave; uniform float uGone, uHit; uniform vec3 uRim; varying float vFab; ${body ? "\n#ifdef STOFFA\n varying float vPiega;\n#endif\n varying vec3 vRest, vRestN, vTx, vTy; float gPelle = 0.;" : hair ? "vec3 gFilo; varying vec3 vFilo; varying float vRadice;" : ""} float h21(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}`)
      .replace('#include <clipping_planes_fragment>', `#include <clipping_planes_fragment>\n float gn = 1.; if (uGone > 0.) { gn = h21(floor(vMapUv * 210.)) * .55 + h21(floor(vMapUv * 60.)) * .45; if (gn < uGone) discard; }`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
        ${hair ? `gFilo = normalize(vFilo); diffuseColor.rgb *= vRadice;` : !body ? '' : `float fb = floor(vFab * 255. / 60. + .5); if (fb > .5) { float mt = fb < 1.5 ? 78. : fb < 2.5 ? 66. : fb < 3.5 ? 34. : 58.; vec3 q = vRest * mt, b = pow(abs(normalize(vRestN)), vec3(5.)); b /= b.x + b.y + b.z;
          vec4 wx = texture(uWeave, vec3(q.zy, fb - 1.)), wy = texture(uWeave, vec3(q.xz, fb - 1.)), wz = texture(uWeave, vec3(q.xy, fb - 1.)); vec2 nx = (wx.xy * 2. - 1.) * b.x, ny = (wy.xy * 2. - 1.) * b.y, nz = (wz.xy * 2. - 1.) * b.z;
          vec3 dl = vec3(ny.x + nz.x, nx.y + nz.y, nx.x + ny.y), tx = normalize(vTx), ty = normalize(vTy); normal = normalize(normal + (tx * dl.x + ty * dl.y + cross(tx, ty) * dl.z) * (fb > 3.5 ? .62 : fb > 2.5 ? .30 : .45));
          diffuseColor.rgb *= .74 + .42 * (wx.a * b.x + wy.a * b.y + wz.a * b.z); }
        #ifdef STOFFA
          if (fb > .5) normal = normalize(mix(nonPerturbedNormal, normal, clamp(1. + vPiega * 3.2, .55, 1.9))); // dove la stoffa si raccoglie le pieghe si incidono, dove tira si spianano (Oat 2007)
        #endif
        if (fb < .5 && vFab > .05) { gPelle = 1.; vec3 q = vRest * 95., b = pow(abs(normalize(vRestN)), vec3(4.)); b /= b.x + b.y + b.z; vec2 g = (texture(uWeave, vec3(q.zy, 2.)).xy * 2. - 1.) * b.x + (texture(uWeave, vec3(q.xz, 2.)).xy * 2. - 1.) * b.y + (texture(uWeave, vec3(q.xy, 2.)).xy * 2. - 1.) * b.z; normal = normalize(normal + (normalize(vTx) * g.x + normalize(vTy) * g.y) * .10);
          roughnessFactor = clamp(roughnessFactor + g.x * .05, .3, 1.); }`}`)
      .replace('#include <lights_physical_pars_fragment>', body ? PELLE : hair ? CAPELLI : '#include <lights_physical_pars_fragment>')
      .replace('#include <aomap_fragment>', `#include <aomap_fragment>
        float cav = 1.;
        #ifdef USE_AOMAP
          cav = smoothstep(.10, .62, texture2D(aoMap, vAoMapUv).r); cav = mix(cav, .62 + .38 * cav, step(.1, vFab)); /* stoffa su stoffa: solo un'ombra di contatto */ reflectedLight.directDiffuse *= mix(.22, 1., cav); reflectedLight.directSpecular *= cav; // bocca, orecchie, colletti: niente luce di taglio nelle cavita'
        #endif`)
      .replace('#include <opaque_fragment>', `float rm = cav * pow(1. - saturate(dot(normal, normalize(vViewPosition))), 3.); outgoingLight += ${hair ? '' : `(vFab > .1 ? diffuseColor.rgb * rm * .55 : vec3(0.)) +`} uRim * rm; { float lu = dot(outgoingLight, vec3(.3, .55, .15)); outgoingLight = mix(outgoingLight, vec3(.10, .004, .002) + vec3(1.25, .12, .07) * lu, uHit * .55) + vec3(.8, .035, .015) * uHit * rm * .55; } /* lampo rosso: tinge senza cancellare volume e pieghe, acceso sui bordi */ if (uGone > 0. && gn < uGone + .07) outgoingLight = vec3(2.2, .75, .18);
        #include <opaque_fragment>`);
  };
  mat.customProgramCacheKey = () => 'ms' + mat.name + (o.msaa ? 1 : 0); return mat;
}
// molla smorzata: i lembi inseguono il corpo in ritardo
export class Sway {
  constructor(mats) { this.m = mats.map(m => m.userData.u).filter(Boolean); this.v = new T.Vector3; this.p = new T.Vector3; this.s = 0; this.sv = 0; this.last = null; this.ry = 0; this.q = new T.Vector3; }
  update(pos, ry, dt) {
    if (!this.last) { this.last = pos.clone(); this.ry = ry; } dt = Math.min(dt, .05); if (dt < 1e-4) return; const q = this.q.copy(pos).sub(this.last).divideScalar(dt); this.last.copy(pos); if (q.length() > 14) q.set(0, 0, 0); let w = ry - this.ry; w = Math.atan2(Math.sin(w), Math.cos(w)) / dt; this.ry = ry; w = Math.max(-9, Math.min(9, w));
    const c = Math.cos(ry), s = Math.sin(ry), lx = q.x * c - q.z * s, lz = q.x * s + q.z * c, K = 70, D = 7; // bersaglio: opposto alla velocita', in spazio locale
    this.v.x += ((-lx * .24 - this.p.x) * K - this.v.x * D) * dt; this.v.z += ((-lz * .24 - this.p.z) * K - this.v.z * D) * dt; this.v.y += ((-q.y * .1 - this.p.y) * K - this.v.y * D) * dt; this.p.addScaledVector(this.v, dt); this.p.clampLength(0, 2); this.sv += ((-w * .55 - this.s) * K - this.sv * D) * dt; this.s = Math.max(-4, Math.min(4, this.s + this.sv * dt));
    for (const u of this.m) { u.uPull.value.copy(this.p); u.uSpin.value.set(0, this.s, 0); }
  }
}
