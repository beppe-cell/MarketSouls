// Materiali dei personaggi: trama dei tessuti, inerzia dei lembi, occhi accesi e dissolvenza.
import * as T from 'three';
import { LEGS_VERT, LEGS_MOVE } from './legs.js';
import { SKIN_VERT, SKIN_NORMAL, SKIN_MOVE } from './skin.js';
const N = 128;
function weave() { // tre altezze: maglia, saia, lana -> normali in un DataArrayTexture
  const H = [(x, y) => { const u = (x * 8) % 1, v = (y * 8 + Math.abs(u - .5) * 1.1) % 1; return Math.sin(u * Math.PI) ** .7 * (.45 + .55 * Math.sin(v * Math.PI)); }, (x, y) => { const d = ((x + y) * 16) % 1; return .5 + .5 * Math.sin(d * 6.283) + .25 * Math.sin(x * 32 * 6.283); }, null];
  const w = []; for (let i = 0; i < 70; i++) w.push([Math.round((Math.random() - .5) * 46), Math.round((Math.random() - .5) * 46), Math.random() * 6.28]); H[2] = (x, y) => w.reduce((a, [f, g, p]) => a + Math.sin((x * f + y * g) * 6.283 + p), 0) * .10;
  const d = new Uint8Array(N * N * 4 * 3); H.forEach((h, l) => { const q = new Float32Array(N * N); for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) q[y * N + x] = h(x / N, y / N); for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const g = (a, b) => q[((b + N) % N) * N + (a + N) % N], dx = (g(x + 1, y) - g(x - 1, y)) * 1.5, dy = (g(x, y + 1) - g(x, y - 1)) * 1.5, k = 1 / Math.hypot(dx, dy, 1), i = (l * N * N + y * N + x) * 4; d[i] = 127 - dx * k * 127; d[i + 1] = 127 - dy * k * 127; d[i + 2] = 127 + k * 127; d[i + 3] = Math.max(0, Math.min(255, 150 + q[y * N + x] * 80)); } });
  const t = new T.DataArrayTexture(d, N, N, 3); t.wrapS = t.wrapT = T.RepeatWrapping; t.generateMipmaps = true; t.minFilter = T.LinearMipmapLinearFilter; t.magFilter = T.LinearFilter; t.anisotropy = 4; t.needsUpdate = true; return t;
}
let W; export const shared = { time: { value: 0 } };
const VERT = `attribute vec4 _cloth; uniform vec3 uPull, uSpin; uniform float uTime; varying float vFab;` + LEGS_VERT;
const MOVE = `
#ifdef USE_SKINNING
{ float a = _cloth.x * .25; if (a > .0) { vec3 q = transformed; vec3 s = uPull + cross(uSpin, vec3(q.x, 0., q.z)); float f = sin(uTime * 1.7 + q.x * 7. + q.y * 5.) + .5 * sin(uTime * 3.1 + q.z * 9.); vec3 o = s * a + vec3(f * .05, 0., cos(uTime * 1.3 + q.y * 6.) * .05) * a; float in_ = dot(o, objectNormal); o -= objectNormal * in_ * (in_ < 0. ? .85 : _cloth.w > .0 && _cloth.w < .5 ? .7 : 0.); // il capo esterno non rientra, quello interno non sporge
 float m = length(o); transformed += o * min(1., a * 1.15 / max(m, 1e-4)) + vec3(0., .35 * m * min(1., m * 4.), 0.); } }
#endif`;
// lo strato esterno vince sulla profondita' di quanto sta staccato dalle gambe: i lembi sovrapposti non si bucano
const DEPTH = `
#ifdef USE_SKINNING
if (_cloth.w > .0) { vec4 b = projectionMatrix * (mvPosition + vec4(0., 0., _cloth.w * .06, 0.)); gl_Position.z = b.z / b.w * gl_Position.w; }
#endif`;
const moves = v => v.replace('#include <common>', '#include <common>\n' + VERT + SKIN_VERT).replace('#include <skinnormal_vertex>', SKIN_NORMAL).replace('#include <skinning_vertex>', SKIN_MOVE + '\n vFab = _cloth.y;' + LEGS_MOVE + MOVE).replace('#include <project_vertex>', '#include <project_vertex>' + DEPTH);
// l'ombra segue la stessa deformazione del corpo
export function shade(mat) {
  const d = new T.MeshDepthMaterial; d.onBeforeCompile = s => { Object.assign(s.uniforms, mat.userData.u); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\n' + VERT + SKIN_VERT).replace('#include <begin_vertex>', 'vec3 objectNormal = vec3(normal);' + SKIN_NORMAL + '\n#include <begin_vertex>').replace('#include <skinning_vertex>', SKIN_MOVE + '\n vFab = _cloth.y;' + LEGS_MOVE + MOVE); };
  d.customProgramCacheKey = () => 'msd'; return d;
}
export function dress(mat, o = {}) {
  W ??= weave(); const u = mat.userData.u = { uPull: { value: new T.Vector3 }, uSpin: { value: new T.Vector3 }, uTime: shared.time, uWeave: { value: W }, uGone: { value: 0 }, uHit: { value: 0 }, uRim: { value: new T.Color(o.rim ?? '#000') }, uLeg: { value: Array.from({ length: 6 }, () => new T.Vector4) } };
  const hair = mat.name == 'hair', body = mat.name == 'body'; if (hair) { mat.alphaTest = .32; mat.side = T.DoubleSide; mat.alphaToCoverage = !!o.msaa; mat.roughness = .74; }
  if (mat.name == 'eyes' && o.glow) { mat.emissive = new T.Color(o.glow); mat.emissiveMap = mat.map; mat.emissiveIntensity = o.glowK ?? 2.2; }
  mat.normalScale?.set(1.15, 1.15 * Math.sign(mat.normalScale.y || 1)); // GLTFLoader inverte il verde quando mancano le tangenti: il segno va tenuto
  mat.onBeforeCompile = s => {
    Object.assign(s.uniforms, u);
    s.vertexShader = body ? moves(s.vertexShader) : s.vertexShader.replace('#include <common>', '#include <common>\n' + VERT).replace('#include <skinning_vertex>', '#include <skinning_vertex>\n vFab = _cloth.y;' + MOVE);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\n uniform highp sampler2DArray uWeave; uniform float uGone, uHit; uniform vec3 uRim; varying float vFab; float h21(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}`)
      .replace('#include <clipping_planes_fragment>', `#include <clipping_planes_fragment>\n float gn = 1.; if (uGone > 0.) { gn = h21(floor(vMapUv * 210.)) * .55 + h21(floor(vMapUv * 60.)) * .45; if (gn < uGone) discard; }`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
        ${hair ? '' : `float fb = vFab * 255. / 60.; if (fb > .5) { vec4 wv = texture(uWeave, vec3(vMapUv * (fb < 1.5 ? 78. : fb < 2.5 ? 104. : 58.), floor(fb + .5) - 1.)); vec3 wn = wv.xyz * 2. - 1.;
          #ifdef USE_NORMALMAP_TANGENTSPACE
            normal = normalize(normal + (tbn * vec3(wn.xy, 0.)) * .42);
          #endif
          diffuseColor.rgb *= .76 + .39 * wv.a; }`}`)
      .replace('#include <aomap_fragment>', `#include <aomap_fragment>
        float cav = 1.;
        #ifdef USE_AOMAP
          cav = smoothstep(.10, .62, texture2D(aoMap, vAoMapUv).r); cav = mix(cav, .62 + .38 * cav, step(.1, vFab)); /* stoffa su stoffa: solo un'ombra di contatto */ reflectedLight.directDiffuse *= mix(.22, 1., cav); reflectedLight.directSpecular *= cav; // bocca, orecchie, colletti: niente luce di taglio nelle cavita'
        #endif`)
      .replace('#include <opaque_fragment>', `float rm = cav * pow(1. - saturate(dot(normal, normalize(vViewPosition))), 3.); outgoingLight += ${hair ? '' : `(vFab > .1 ? diffuseColor.rgb * rm * .55 : vec3(0.)) +`} uRim * rm; outgoingLight = mix(outgoingLight, vec3(1., .62, .42), uHit * (.25 + rm)); if (uGone > 0. && gn < uGone + .07) outgoingLight = vec3(2.2, .75, .18);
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
