// Dalla scena all'immagine: la scena si disegna in luce lineare su un bersaglio a parte, poi si aggiungono nebbia illuminata dai neon, bagliori, tinta della stanza, bordi scuri e grana.
// Costo sul telefono: un passaggio pieno, uno a un sedicesimo dei punti (nebbia) e otto piccoli (bagliori). Con "Grafica: Leggera" non si usa e si disegna diretto.
import * as T from 'three';
import { light } from './world.js';

const VS = 'varying vec2 u; void main() { u = position.xy * .5 + .5; gl_Position = vec4(position.xy, 0., 1.); }';
const pass = (fragmentShader, uniforms) => new T.ShaderMaterial({ vertexShader: VS, fragmentShader, uniforms, depthTest: false, depthWrite: false, toneMapped: false }); // disegna un triangolo che copre lo schermo

// Nebbia: il raggio attraversa l'aria a passi e raccoglie la luce delle plafoniere (uFx, la stessa mappa dei riflessi: piu' si scende, piu' la macchia si allarga) e quella diffusa della stanza (uLm).
// Il rumore cambia punto di partenza a ogni pixel in un disegno di 4x4 che la sfocatura finale media via.
const NEBBIA = `varying vec2 u; uniform sampler2D tD, uLm, uFx, uSp; uniform mat4 uInv; uniform vec3 uC, uKey, uPc, uFc; uniform vec4 uOrg, uPl, uFa, uN; uniform float uFlick, uT, uAlta;
float bayer(vec2 p) { p = mod(floor(p), 4.); vec2 a = mod(p, 2.), b = floor(p / 2.); return (4. * mod(2. * a.x + 3. * a.y, 4.) + mod(2. * b.x + 3. * b.y, 4.) + .5) / 16.; }
float faro(vec3 V, float L, vec3 q) { float b = dot(V, q), s = inversesqrt(max(dot(q, q) - b * b, .03)); return s * (atan((L + b) * s) - atan(b * s)); } // luce di un punto raccolta lungo il raggio, in forma chiusa
void main() {
  float d = texture2D(tD, u).x; vec4 h = uInv * vec4(vec3(u, d) * 2. - 1., 1.); vec3 V = h.xyz / h.w - uC; float R = length(V), L = min(R, 30.); V /= max(R, 1e-4);
  float j = bayer(gl_FragCoord.xy), t0 = 0., tr = 1.; vec3 s = vec3(0.); vec2 g = vec2(cos(j * 6.283), sin(j * 6.283));
  for (int i = 0; i < PASSI; i++) {
    float k = (float(i) + 1.) / float(PASSI), t1 = L * k * mix(k, 1., .45), dt = t1 - t0, t = t0 + dt * j; t0 = t1; vec3 q = uC + V * t;
    float giu = max(0., uAlta - q.y), lod = 1.2 + giu * .72, r = exp2(lod) * .125; vec2 uv = (q.xz - uOrg.xy) * uOrg.zw; vec4 lm = textureLod(uLm, uv, 0.);
    vec3 fx = textureLod(uFx, uv + g * r * .55 * uOrg.zw, lod).rgb * (1.4 + giu * 1.9);
    float n = textureLod(uSp, q.xz * .045 + vec2(uT * .008, q.y * .06 - uT * .005), 0.).r, den = uN.x * (.35 + 1.3 * n) * (1. + uN.y * exp(-max(q.y, 0.) * 1.7)) * smoothstep(uAlta + 1., uAlta - .2, q.y);
    s += tr * den * dt * (fx * uN.z + uKey * lm.r * lm.r * uN.w) * mix(1., uFlick, lm.a); tr *= exp(-den * dt * .8);
  }
  s += uPc * uPl.w * faro(V, L, uC - uPl.xyz) * uN.x * .55 + uFc * uFa.w * faro(V, L, uC - uFa.xyz) * uN.x * .32;
  gl_FragColor = vec4(min(s, vec3(6.)), min(R, 60.));
}`;
// Quattro letture sugli angoli coprono 4x4 punti, cioe' un giro intero del rumore; chi sta a profondita' diversa pesa poco.
const LISCIA = 'varying vec2 u; uniform sampler2D t; uniform vec2 e; void main() { float z = texture2D(t, u).a; vec4 s = vec4(0.); float p = 0.; for (int j = 0; j < 4; j++) for (int i = 0; i < 4; i++) { vec4 c = texelFetch(t, clamp(ivec2(gl_FragCoord.xy) + ivec2(i - 2, j - 2), ivec2(0), textureSize(t, 0) - 1), 0); float w = 1. / (.04 + abs(c.a - z) / (.3 + z * .12)); s += vec4(c.rgb * w, 0.); p += w; } gl_FragColor = vec4(s.rgb / p, z); }';
// Bagliori: doppio filtro (Bjørge, Arm 2015). Il primo passaggio pesa i punti accesi secondo la loro luce, cosi' una scintilla isolata non sfarfalla.
const PRIMA = `varying vec2 u; uniform sampler2D t; uniform vec2 e; uniform float uSo; vec3 k(vec2 o) { vec3 c = min(texture2D(t, u + o * e).rgb, vec3(12.)); float l = max(c.r, max(c.g, c.b)), w = max(0., l - uSo); c *= w * w / (w * w + .35 * l + 1e-3); return c; }
void main() { vec3 a = k(vec2(-1.)), b = k(vec2(1., -1.)), c = k(vec2(-1., 1.)), d = k(vec2(1.)); vec4 w = 1. / (1. + vec4(dot(a, vec3(.33)), dot(b, vec3(.33)), dot(c, vec3(.33)), dot(d, vec3(.33)))); gl_FragColor = vec4((a * w.x + b * w.y + c * w.z + d * w.w) / dot(w, vec4(1.)), 1.); }`;
const GIU = 'varying vec2 u; uniform sampler2D t; uniform vec2 e; void main() { vec3 c = texture2D(t, u).rgb * 4.; c += texture2D(t, u - e).rgb + texture2D(t, u + e).rgb + texture2D(t, u + vec2(e.x, -e.y)).rgb + texture2D(t, u + vec2(-e.x, e.y)).rgb; gl_FragColor = vec4(c / 8., 1.); }';
const SU = 'varying vec2 u; uniform sampler2D t; uniform vec2 e; uniform float m; void main() { vec3 c = texture2D(t, u + vec2(-2., 0.) * e).rgb + texture2D(t, u + vec2(2., 0.) * e).rgb + texture2D(t, u + vec2(0., 2.) * e).rgb + texture2D(t, u + vec2(0., -2.) * e).rgb; c += 2. * (texture2D(t, u + e).rgb + texture2D(t, u - e).rgb + texture2D(t, u + vec2(e.x, -e.y)).rgb + texture2D(t, u + vec2(-e.x, e.y)).rgb); gl_FragColor = vec4(c / 12. * m, 1.); }'; // si somma sul livello piu' grande
// Composizione: ACES (Narkowicz/Hill, la stessa curva di three), poi tinta separata per ombre e luci.
const FINE = `varying vec2 u; uniform sampler2D tA, tV, tB, tD; uniform vec4 uP, uG; uniform vec3 uOm, uLu, uRo; uniform vec2 eV, uNF; uniform float uEsp, uAb, uT, uBo;
vec3 aces(vec3 c) { const mat3 A = mat3(.59719, .07600, .02840, .35458, .90834, .13383, .04823, .01566, .83777), B = mat3(1.60475, -.10208, -.00327, -.53108, 1.10813, -.07276, -.07367, -.00605, 1.07602); c = A * (c / .6); c = (c * (c + .0245786) - .000090537) / (c * (.983729 * c + .4329510) + .238081); return clamp(B * c, 0., 1.); }
void main() {
  vec2 r = u - .5; float rr = dot(r, r) * 4.; vec3 c; if (uAb > 0.) { vec2 a = r * rr * uAb; c = vec3(texture2D(tA, u + a).r, texture2D(tA, u).g, texture2D(tA, u - a).b); } else c = texture2D(tA, u).rgb;
  #ifdef NEBBIA
  { float d = texture2D(tD, u).x, z = uNF.x * uNF.y / (uNF.y - d * (uNF.y - uNF.x)); vec4 a = texture2D(tV, u + eV * vec2(-1., -1.)), b = texture2D(tV, u + eV * vec2(1., -1.)), e = texture2D(tV, u + eV * vec2(-1., 1.)), f = texture2D(tV, u + eV); vec4 w = 1. / (.02 + abs(vec4(a.a, b.a, e.a, f.a) - z) / (.25 + z * .12)); c += (a.rgb * w.x + b.rgb * w.y + e.rgb * w.z + f.rgb * w.w) / dot(w, vec4(1.)); }
  #endif
  #ifdef BAGLIORI
  c += texture2D(tB, u).rgb * uBo;
  #endif
  c = aces(c * uEsp); float l = dot(c, vec3(.2126, .7152, .0722)); c = mix(vec3(l), c, uG.x); c *= mix(uOm, uLu, smoothstep(.02, .62, l)); c = mix(c, c * c * (3. - 2. * c), uG.y);
  float v = smoothstep(.30, 1.75, rr * uP.w); c *= 1. - v * uP.x; c = mix(c, uRo * (.25 + l), clamp(v * 1.5, 0., 1.) * uP.y);
  c = mix(c * 12.92, 1.055 * pow(max(c, vec3(1e-5)), vec3(.41666)) - .055, step(.0031308, c));
  vec3 h = fract(vec3(gl_FragCoord.xyx) * .1031 + fract(uT * 7.13)); h += dot(h, h.yzx + 33.33); float n = fract((h.x + h.y) * h.z) - .5; c += n * uG.z * (1.15 - l) + n / 255.; gl_FragColor = vec4(c, 1.);
}`;
const TINTA = { ombre: '#8f9aa0', luci: '#fff6e8', sat: .92, con: .28 }; // chi non dice altro
export class Atmosfera {
  constructor(R, scene, cam) {
    this.R = R; this.scene = scene; this.cam = cam; this.quad = new T.Mesh(new T.BufferGeometry().setAttribute('position', new T.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3))); this.quad.frustumCulled = false; this.q = new T.Scene; this.q.add(this.quad); this.qc = new T.Camera;
    const gl = R.getContext(); this.puo = !!(R.extensions.has('EXT_color_buffer_float') || R.extensions.has('EXT_color_buffer_half_float')); if (this.puo) { const s = gl.getInternalformatParameter(gl.RENDERBUFFER, gl.RGBA16F, gl.SAMPLES); this.campioni = Math.min(4, s?.length ? Math.max(...s) : 0); }
    this.livello = 2; this.dolore = 0; this.morte = 0; this.botta = 0; this.ombre = new T.Color(TINTA.ombre); this.luci = new T.Color(TINTA.luci); this.sat = TINTA.sat; this.con = TINTA.con; this.aria = 1; this.C = new T.Color; this.inv = new T.Matrix4;
  }
  get attiva() { return this.puo && this.livello >= 0 && !!this.A; } // livello: -1 diretto, 0 solo tinta, 1 anche bagliori, 2 anche nebbia
  dispose() { for (const k of ['A', 'N', 'V']) { this[k]?.dispose(); this[k] = null; } this.D?.dispose(); for (const b of this.B ?? []) b.dispose(); this.B = null; }
  misura(w, h) { // in punti veri
    if (!this.puo) return; if (this.livello < 0) return this.dispose(); w = Math.max(16, Math.round(w)); h = Math.max(16, Math.round(h)); if (this.A && this.A.width == w && this.A.height == h && this.fatto == this.livello) return; this.dispose(); this.fatto = this.livello;
    const H = { type: T.HalfFloatType, depthBuffer: false, generateMipmaps: false, minFilter: T.LinearFilter, magFilter: T.LinearFilter }, rt = (a, b, o) => new T.WebGLRenderTarget(Math.max(2, a), Math.max(2, b), { ...H, ...o });
    this.D = new T.DepthTexture(w, h, T.UnsignedIntType); this.A = rt(w, h, { depthBuffer: true, depthTexture: this.D, samples: this.campioni });
    if (this.livello > 1) { this.N = rt(w >> 2, h >> 2, { minFilter: T.NearestFilter, magFilter: T.NearestFilter }); this.V = rt(w >> 2, h >> 2); } if (this.livello > 0) { this.B = []; let a = w >> 1, b = h >> 1; for (let i = 0; i < 5 && b > 8; i++, a >>= 1, b >>= 1) this.B.push(rt(a, b)); }
    const L = light, V = this.V; this.mV ??= pass(NEBBIA.replaceAll('PASSI', '10'), { tD: {}, uLm: L.lm, uFx: L.fx, uSp: L.sp, uInv: { value: this.inv }, uC: { value: new T.Vector3 }, uKey: { value: new T.Color }, uPc: L.pc, uFc: L.fc, uOrg: L.org, uPl: L.pl, uFa: L.fa, uN: { value: new T.Vector4 }, uFlick: L.flick, uT: { value: 0 }, uAlta: { value: 4.1 } });
    this.mL ??= pass(LISCIA, { t: {}, e: { value: new T.Vector2 } }); this.mP ??= pass(PRIMA, { t: {}, e: { value: new T.Vector2 }, uSo: { value: .85 } }); this.mG ??= pass(GIU, { t: {}, e: { value: new T.Vector2 } }); this.mS ??= Object.assign(pass(SU, { t: {}, e: { value: new T.Vector2 }, m: { value: .8 } }), { transparent: true, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneFactor });
    this.mF ??= pass(FINE, { tA: {}, tV: {}, tB: {}, tD: {}, uP: { value: new T.Vector4 }, uG: { value: new T.Vector4 }, uOm: { value: new T.Vector3 }, uLu: { value: new T.Vector3 }, uRo: { value: new T.Color('#5a0c06') }, eV: { value: new T.Vector2 }, uNF: { value: new T.Vector2 }, uEsp: { value: 1 }, uAb: { value: 0 }, uT: { value: 0 }, uBo: { value: .1 } });
    const d = {}; if (V) d.NEBBIA = 1; if (this.B) d.BAGLIORI = 1; if (JSON.stringify(d) != JSON.stringify(this.mF.defines ?? {})) { this.mF.defines = d; this.mF.needsUpdate = true; } this.mV.uniforms.tD.value = this.mF.uniforms.tD.value = this.D;
  }
  disegna(m, su) { this.quad.material = m; this.R.setRenderTarget(su); this.R.render(this.q, this.qc); }
  // stanza b: { ombre, luci, sat, con, aria } da data.js; s = stato del giocatore
  tono(b, dt, ora) { const g = b?.tinta ?? TINTA, k = ora ? 1 : Math.min(1, dt * 1.6); this.ombre.lerp(this.C.set(g.ombre ?? TINTA.ombre), k); this.luci.lerp(this.C.set(g.luci ?? TINTA.luci), k); this.sat += ((g.sat ?? TINTA.sat) - this.sat) * k; this.con += ((g.con ?? TINTA.con) - this.con) * k; this.aria += ((g.aria ?? 1) - this.aria) * k; this.bassa = (this.bassa ?? 1) + ((g.bassa ?? 1) - (this.bassa ?? 1)) * k; }
  render(t, sole, quota) {
    const R = this.R, cam = this.cam; if (!this.attiva) return R.render(this.scene, cam);
    light.hdr.value = 1; R.setRenderTarget(this.A); R.render(this.scene, cam); R.info.autoReset = false; // i conteggi restano quelli della scena piu' i passaggi finali
    if (this.V) { const m = this.mV.uniforms, q = m.uAlta; this.inv.multiplyMatrices(cam.matrixWorld, cam.projectionMatrixInverse); m.uC.value.setFromMatrixPosition(cam.matrixWorld); m.uKey.value.copy(sole); m.uT.value = t; q.value += (Math.min(4.15, quota - .15) - q.value) * .06; m.uN.value.set(.030 * this.aria, 1.5 * this.bassa, 3.6, .018); this.disegna(this.mV, this.N); this.mL.uniforms.t.value = this.N.texture; this.disegna(this.mL, this.V); }
    const B = this.B; if (B) { const P = this.mP.uniforms, G = this.mG.uniforms, S = this.mS.uniforms; P.t.value = this.A.texture; P.e.value.set(1 / this.A.width, 1 / this.A.height); this.disegna(this.mP, B[0]); for (let i = 1; i < B.length; i++) { G.t.value = B[i - 1].texture; G.e.value.set(1 / B[i - 1].width, 1 / B[i - 1].height); this.disegna(this.mG, B[i]); } R.autoClear = false; for (let i = B.length - 1; i > 0; i--) { S.t.value = B[i].texture; S.e.value.set(.5 / B[i].width, .5 / B[i].height); this.disegna(this.mS, B[i - 1]); } R.autoClear = true; }
    const f = this.mF.uniforms, n = (c, v) => { const l = c.r * .2126 + c.g * .7152 + c.b * .0722; v.set(c.r / l, c.g / l, c.b / l); }; f.tA.value = this.A.texture; if (this.V) { f.tV.value = this.V.texture; f.eV.value.set(1 / this.V.width, 1 / this.V.height); } if (B) f.tB.value = B[0].texture; f.uNF.value.set(cam.near, cam.far); f.uT.value = t; f.uBo.value = .12; f.uEsp.value = R.toneMappingExposure * (1 - .5 * this.morte); n(this.ombre, f.uOm.value); n(this.luci, f.uLu.value);
    f.uP.value.set(.78 + .2 * this.morte, this.dolore, 0, 1 + .25 * this.dolore); f.uG.value.set(this.sat * (1 - .5 * this.dolore) * (1 - .9 * this.morte), this.con, .030, 0); f.uAb.value = .0025 + .022 * this.botta + .006 * this.dolore; this.disegna(this.mF, null); R.info.autoReset = true; light.hdr.value = 0;
  }
}
// Pulviscolo: granelli fermi nel mondo, ripetuti in una scatola attorno alla camera. Si vedono solo dove passa la luce di una plafoniera.
export function pulviscolo(n = 420) {
  const g = new T.BufferGeometry, p = new Float32Array(n * 3), k = new Float32Array(n); for (let i = 0; i < n; i++) { p[i * 3] = Math.random(); p[i * 3 + 1] = Math.random(); p[i * 3 + 2] = Math.random(); k[i] = Math.random(); } g.setAttribute('position', new T.BufferAttribute(p, 3)); g.setAttribute('k', new T.BufferAttribute(k, 1));
  const m = new T.ShaderMaterial({ transparent: true, depthWrite: false, blending: T.AdditiveBlending, uniforms: { uFx: light.fx, uLm: light.lm, uOrg: light.org, uFlick: light.flick, uHdr: light.hdr, uT: { value: 0 }, uS: { value: 500 }, uQ: { value: 1 } },
    vertexShader: `attribute float k; uniform float uT, uS, uFlick, uQ; uniform vec4 uOrg; uniform sampler2D uFx, uLm; varying vec3 c;
void main() { vec3 B = vec3(11., 3.6, 11.), d = vec3(sin(uT * .21 + k * 40.) * .35 + uT * .03, sin(uT * .17 + k * 71.) * .22 - uT * .012, cos(uT * .19 + k * 23.) * .35), o = cameraPosition - B * .5; o.y = .1; vec3 w = o + mod(position * B + d - o, B);
 vec2 uv = (w.xz - uOrg.xy) * uOrg.zw; vec4 lm = textureLod(uLm, uv, 0.); c = (textureLod(uFx, uv, 2.8).rgb * 1.5 + lm.r * lm.r * .05) * mix(1., uFlick, lm.a) * (.35 + .65 * sin(uT * (.6 + k) + k * 90.) * sin(uT * (.6 + k) + k * 90.));
 vec4 m = viewMatrix * vec4(w, 1.); float z = -m.z; c *= smoothstep(.5, 1.3, z) * smoothstep(5.8, 3.6, z) * uQ; gl_Position = projectionMatrix * m; gl_PointSize = clamp((.006 + .010 * k * k) * uS / max(z, .3), 1.2, 9.); }`,
    fragmentShader: `varying vec3 c; uniform float uHdr; void main() { float r = length(gl_PointCoord * 2. - 1.); float a = smoothstep(1., .1, r); gl_FragColor = vec4(c * a * (uHdr > .5 ? .55 : .5), 1.); }` });
  const o = new T.Points(g, m); o.frustumCulled = false; o.renderOrder = 7; return o;
}
