// Materiali dei personaggi: trama dei tessuti, inerzia dei lembi, occhi accesi e dissolvenza.
import { ipo } from './mate.js';
import * as T from 'three';
import { ShaderChunk } from 'three';
import { LEGS_VERT, LEGS_MOVE } from './legs.js';
import { SKIN_VERT, SKIN_NORMAL, SKIN_MOVE } from './skin.js';
import { STOFFA_VERT, STOFFA_NORMALE, STOFFA_MUOVE } from './stoffa.js';
import { VESTE_VERT, VESTE_MUOVE, VESTE_COLORE } from './veste.js';
const N = 128;
function weave() { // quattro altezze: jersey fine, saia, feltro o spugna, maglia grossa -> normali in un DataArrayTexture
  const punto = (c, k, p) => (x, y) => { const u = (x * c) % 1, l = u < .5 ? -1 : 1, w = (u * 2) % 1, v = (y * c * 1.25 + (w - .5) * l * k + 9) % 1; return Math.sin(w * Math.PI) ** p * (.32 + .68 * Math.sin(v * Math.PI) ** .6); };
  const H = [punto(8, .9, .7), (x, y) => { const d = ((x + y) * 16) % 1; return .5 + .5 * Math.sin(d * 6.283) + .25 * Math.sin(x * 32 * 6.283); }, null, punto(4, 1.05, .55)];
  const w = []; for (let i = 0; i < 70; i++) w.push([Math.round((Math.random() - .5) * 46), Math.round((Math.random() - .5) * 46), Math.random() * 6.28]); H[2] = (x, y) => w.reduce((a, [f, g, p]) => a + Math.sin((x * f + y * g) * 6.283 + p), 0) * .10;
  // pelle: piastrine irregolari separate da solchi sottili, con i pori dove i solchi si incontrano (la guida di Epic tiene i pori fuori dalla normale del volto, in una trama ripetuta)
  { const M = 9, P = []; for (let j = 0; j < M; j++) for (let i = 0; i < M; i++) P.push([(i + .1 + Math.random() * .8) / M, (j + .1 + Math.random() * .8) / M, Math.random()]);
    H.push((x, y) => { let a = 9, b = 9, c = 9, k = 0; const ci = Math.floor(x * M), cj = Math.floor(y * M); for (let j = -2; j < 3; j++) for (let i = -2; i < 3; i++) { const q = P[((cj + j + M) % M) * M + (ci + i + M) % M]; let dx = Math.abs(q[0] - x), dy = Math.abs(q[1] - y); dx = Math.min(dx, 1 - dx); dy = Math.min(dy, 1 - dy); const e = Math.sqrt(dx * dx + dy * dy) * M; if (e < a) { c = b; b = a; a = e; k = q[2]; } else if (e < b) { c = b; b = e; } else if (e < c) c = e; }
      return .34 * Math.min(1, (b - a) * 3.2) + .10 * k - .62 * Math.max(0, 1 - (c - a) * 4.5) * (k > .3 ? 1 : .35); }); }
  // stropicciato: creste sottili e valli larghe, in versi diversi, come un capo di cotone portato tutto il giorno
  { const A = []; for (let i = 0; i < 9; i++) { const a = Math.random() * 6.283, f = 2 + i * .55; A.push([Math.round(Math.cos(a) * f), Math.round(Math.sin(a) * f), Math.random() * 6.283, .9 / (1 + i * .18)]); } H.push((x, y) => { const u = x + .035 * Math.sin(6.283 * (2 * y + .2)) + .02 * Math.sin(6.283 * (3 * x + 5 * y)), v = y + .035 * Math.sin(6.283 * (2 * x + .6)) + .02 * Math.sin(6.283 * (4 * x - 3 * y)); let s = 0; for (const [a, b, p, k] of A) s += k * (1 - Math.abs(Math.sin((u * a + v * b) * 3.1416 + p))) ** 3; return s * 1.5 - 1.1; }); }
  const d = new Uint8Array(N * N * 4 * H.length); H.forEach((h, l) => { const q = new Float32Array(N * N); for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) q[y * N + x] = h(x / N, y / N); for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const g = (a, b) => q[((b + N) % N) * N + (a + N) % N], dx = (g(x + 1, y) - g(x - 1, y)) * 1.5, dy = (g(x, y + 1) - g(x, y - 1)) * 1.5, k = 1 / ipo(dx, dy, 1), i = (l * N * N + y * N + x) * 4; d[i] = 127 - dx * k * 127; d[i + 1] = 127 - dy * k * 127; d[i + 2] = 127 + k * 127; d[i + 3] = Math.max(0, Math.min(255, 150 + q[y * N + x] * 80)); } });
  const t = new T.DataArrayTexture(d, N, N, H.length); t.wrapS = t.wrapT = T.RepeatWrapping; t.generateMipmaps = true; t.minFilter = T.LinearMipmapLinearFilter; t.magFilter = T.LinearFilter; t.anisotropy = 4; t.needsUpdate = true; return t;
}
// i pezzi cresciuti addosso ai boss girano attorno a un perno per lato, nella posa di riposo: uAli.x li apre, uAli.y li porta avanti. Vicino al corpo il peso e' nullo, quindi l'attacco non si stacca
const ALI = `uniform vec2 uAli, uDa; uniform vec4 uPerno; float aliW; mat3 aliM(vec3 p) { aliW = smoothstep(uDa.x, uDa.y, abs(p.x)) * smoothstep(uPerno.w - .12, uPerno.w + .12, p.y); float a = uAli.x * aliW * clamp(p.x * 12., -1., 1.), b = uAli.y * aliW, c = cos(a), s = sin(a), d = cos(b), e = sin(b); return mat3(1., 0., 0., 0., d, e, 0., -e, d) * mat3(c, s, 0., -s, c, 0., 0., 0., 1.); }\n`;
let W; export const shared = { time: { value: 0 } };
const VERT = `attribute vec4 _cloth; uniform vec3 uPull, uSpin; uniform float uTime, uArr; varying float vFab;` + LEGS_VERT + STOFFA_VERT + VESTE_VERT;
const MOVE = STOFFA_MUOVE + VESTE_MUOVE + `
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
const PELLE = ShaderChunk.lights_physical_pars_fragment.replace(DIFFUSA, 'vec3 gp = irradiance; if (gPelle > .5) { vec3 k = mix(vec3(.32, .13, .08), vec3(.62, .48, .42), gOrb), nl = vec3(dot(normalize(mix(geometryNormal, gLiscia, .8)), directLight.direction), dot(normalize(mix(geometryNormal, gLiscia, .45)), directLight.direction), dot(normalize(mix(geometryNormal, gLiscia, .2)), directLight.direction)), w = saturate((nl + k) / (1. + k)); gp = mix(w * w * (3. - 2. * w), w, .6) * directLight.color; } reflectedLight.directDiffuse += gp * diffuseBRDF')
  // due lobi di riflesso, stretto e largo (Kelemen e Szirmay-Kalos, GPU Gems 3 cap. 14): il velo di sebo sopra la pelle opaca; nei pori il riflesso si spegne
  .replace('reflectedLight.directSpecular += irradiance * specularBRDF', 'if (gPelle > .5) { PhysicalMaterial m2 = material; m2.roughness = max(.08, material.roughness * .75); specularBRDF = BRDF_GGX(directLight.direction, geometryViewDir, geometryNormal, m2) * .8; m2.roughness = min(1., material.roughness * 1.35); specularBRDF = (specularBRDF + BRDF_GGX(directLight.direction, geometryViewDir, geometryNormal, m2) * .2) * gPoro * .75; } reflectedLight.directSpecular += irradiance * specularBRDF');
// direzione del pelo dal modello (codifica ottaedrica in _cloth.yz); la radice, che non ondeggia, resta in ombra
const FILO = `
{ vec2 e = _cloth.yz * 2. - 1.; vec3 t = vec3(e, 1. - abs(e.x) - abs(e.y)); if (t.z < 0.) t.xy = (1. - abs(t.yx)) * vec2(t.x >= 0. ? 1. : -1., t.y >= 0. ? 1. : -1.); t = normalize(t);
#ifdef USE_SKINNING
  t = (bindMatrixInverse * skinMatrix * vec4((bindMatrix * vec4(t, 0.)).xyz, 0.)).xyz;
#endif
  vFilo = normalMatrix * t; vRadice = mix(.62, 1.1, smoothstep(0., .035, _cloth.x)); }`;
// capelli: il riflesso corre di traverso alla ciocca (Kajiya e Kay 1989), doppio e poco intenso
const CAPELLI = ShaderChunk.lights_physical_pars_fragment.replace(DIFFUSA, 'vec3 hv = normalize(directLight.direction + geometryViewDir); float ha = dot(normalize(gFilo + geometryNormal * .12), hv), hb = dot(normalize(gFilo - geometryNormal * .18), hv), up = smoothstep(-.1, .6, dot(geometryNormal, directLight.direction)); reflectedLight.directSpecular += directLight.color * up * (pow(1. - ha * ha, 60.) * .02 + pow(1. - hb * hb, 18.) * .10 * material.diffuseContribution); reflectedLight.directDiffuse += irradiance * diffuseBRDF');
if (!PELLE.includes('gPoro') || !PELLE.includes('gLiscia') || !CAPELLI.includes('gFilo')) console.warn('pelle: punto di innesto cambiato in three');
// occhi: sclera, iride e cornea calcolate dalla posizione sul bulbo (tools/blender/teste.py la scrive in _cloth), quindi nitide a ogni distanza. w = 0: occhio meccanico, resta la texture
const OCCHIO = `
if (vOcc.w > .5) { vec2 e = vOcc.xy * 2. - 1.; float r = length(e), a = atan(e.y, e.x), ir = 1. - smoothstep(.40, .455, r);
  vec3 sc = mix(vec3(.60, .52, .47), vec3(.46, .20, .16), smoothstep(.45, 1., abs(e.x)) * .55);
  float fi = .5 + .25 * sin(a * 31. + sin(a * 9.) * 2.5 + r * 14.) + .25 * sin(a * 53. - r * 22.); vec3 k = diffuse * (.85 + .75 * fi) * mix(1.6, .9, smoothstep(-.32, .34, e.y)); // la cornea raccoglie la luce dall'alto sul lato basso dell'iride
  k = mix(k * 1.5, k, smoothstep(.20, .30, r)) * (1. - .78 * smoothstep(.33, .425, r)); k *= smoothstep(.170, .195, r); diffuseColor.rgb = mix(sc, k, ir) * mix(1., .62, smoothstep(.12, .50, e.y)); }`;
// il riflesso della cornea: una finestra di luce in alto a sinistra, intensa quanto la luce che arriva sull'occhio
const CORNEA = `if (vOcc.w > .5) { vec3 ev = normalize(vViewPosition), er = reflect(-ev, normal); float li = dot(reflectedLight.directDiffuse + reflectedLight.indirectDiffuse, vec3(.33)) / max(dot(diffuseColor.rgb, vec3(.33)), .02); outgoingLight += vec3(1., .97, .92) * min(li, 1.6) * (smoothstep(.085, .05, length(vOcc.xy * 2. - 1. - vec2(-.11, .10))) * 1.3 + smoothstep(.925, .97, dot(er, normalize(vec3(-.27, .27, .92)))) * 1.1 + smoothstep(.90, .98, dot(er, normalize(vec3(.45, -.10, .88)))) * .10); }`;
// l'ombra segue la stessa deformazione del corpo
export function shade(mat) {
  const d = new T.MeshDepthMaterial; d.onBeforeCompile = s => { Object.assign(s.uniforms, mat.userData.u); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\n' + VERT + SKIN_VERT).replace('#include <begin_vertex>', 'vec3 objectNormal = vec3(normal);' + SKIN_NORMAL + '\n#include <begin_vertex>').replace('#include <skinning_vertex>', SKIN_MOVE + '\n vFab = _cloth.y;' + LEGS_MOVE + MOVE); };
  d.customProgramCacheKey = () => 'msd'; return d;
}
export function dress(mat, o = {}) {
  W ??= weave(); const u = mat.userData.u = { uPull: { value: new T.Vector3 }, uSpin: { value: new T.Vector3 }, uTime: shared.time, uArr: { value: 0 }, uWeave: { value: W }, uGone: { value: 0 }, uVeste: { value: 0 }, uHit: { value: 0 }, uRim: { value: new T.Color(o.rim ?? '#000') }, uOro: { value: new T.Vector3 }, uAlto: { value: new T.Vector2(1, 0) }, uLeg: { value: Array.from({ length: 6 }, () => new T.Vector4) } };
  const mostro = mat.name == 'mostro' && o.ali; if (mostro) { u.uAli = { value: new T.Vector2 }; u.uDa = { value: new T.Vector2(...o.ali.da) }; u.uPerno = { value: new T.Vector4(...o.ali.perno) }; } const hair = mat.name == 'hair', body = mat.name == 'body'; if (hair) { mat.alphaTest = .32; mat.side = T.DoubleSide; mat.alphaToCoverage = !!o.msaa; mat.roughness = .74; }
  if (mat.name == 'eyes' && o.glow) { mat.emissive = new T.Color(o.glow); mat.emissiveMap = mat.map; mat.emissiveIntensity = o.glowK ?? 2.2; }
  const eye = mat.name == 'eyes'; mat.normalScale?.set(1.15, 1.15 * Math.sign(mat.normalScale.y || 1)); // GLTFLoader inverte il verde quando mancano le tangenti: il segno va tenuto
  mat.onBeforeCompile = s => {
    Object.assign(s.uniforms, u);
    s.vertexShader = body ? moves(s.vertexShader) : s.vertexShader.replace('#include <common>', '#include <common>\n' + VERT + (hair ? '\nvarying vec3 vFilo; varying float vRadice;' : eye ? '\nvarying vec4 vOcc;' : '')).replace('#include <skinning_vertex>', '#include <skinning_vertex>\n vFab = 0.;' + (hair ? FILO : '') + (eye ? ' vOcc = _cloth;' : MOVE));
    if (mostro) s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\n' + ALI).replace('#include <beginnormal_vertex>', '#include <beginnormal_vertex>\n mat3 aM = aliM(position); objectNormal = aM * objectNormal;').replace('#include <begin_vertex>', '#include <begin_vertex>\n { vec3 pv = vec3(sign(position.x) * uPerno.x, uPerno.yz); transformed = aM * (transformed - pv) + pv; }');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\n uniform highp sampler2DArray uWeave; uniform float uGone, uHit; uniform vec3 uRim; varying float vFab; ${body ? "\n#ifdef STOFFA\n varying float vPiega;\n#endif\n#ifdef VESTE\n uniform float uVeste; varying vec4 vVe;\n#endif\n varying vec3 vRest, vRestN, vTx, vTy; float gPelle = 0., gOrb = 0., gPoro = 1.; vec3 gLiscia = vec3(0., 0., 1.);" : hair ? "vec3 gFilo; varying vec3 vFilo; varying float vRadice;" : eye ? "varying vec4 vOcc;" : ""} float h21(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}`)
      .replace('#include <clipping_planes_fragment>', `#include <clipping_planes_fragment>\n float gn = 1.; if (uGone > 0.) { gn = h21(floor(vMapUv * 210.)) * .55 + h21(floor(vMapUv * 60.)) * .45; if (gn < uGone) discard; }`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
        ${eye ? `if (vOcc.w > .5) { normal = nonPerturbedNormal; roughnessFactor = .22; metalnessFactor = 0.; }` : hair ? `gFilo = normalize(vFilo); diffuseColor.rgb *= vRadice;` : !body ? '' : `float fb = floor(vFab * 255. / 60. + .5); if (fb > .5) { float mt = fb < 1.5 ? 78. : fb < 2.5 ? 66. : fb < 3.5 ? 34. : 58.; vec3 q = vRest * mt, b = pow(abs(normalize(vRestN)), vec3(5.)); b /= b.x + b.y + b.z;
          vec4 wx = texture(uWeave, vec3(q.zy, fb - 1.)), wy = texture(uWeave, vec3(q.xz, fb - 1.)), wz = texture(uWeave, vec3(q.xy, fb - 1.)); vec2 nx = (wx.xy * 2. - 1.) * b.x, ny = (wy.xy * 2. - 1.) * b.y, nz = (wz.xy * 2. - 1.) * b.z;
          vec3 dl = vec3(ny.x + nz.x, nx.y + nz.y, nx.x + ny.y), tx = normalize(vTx), ty = normalize(vTy); normal = normalize(normal + (tx * dl.x + ty * dl.y + cross(tx, ty) * dl.z) * (fb > 3.5 ? .62 : fb > 2.5 ? .30 : .45));
          diffuseColor.rgb *= .74 + .42 * (wx.a * b.x + wy.a * b.y + wz.a * b.z);
          // grinze minute del cotone, nitide: le pieghe grandi stanno nella maglia, queste tolgono l'aria di plastica sfumata. Lana e maglia grossa non ne fanno
          float gz = fb < 1.5 ? .15 : fb < 2.5 ? .19 : 0.; if (gz > 0.) { vec3 g = vRest * vec3(4.3, 3.1, 4.3); vec4 cx = texture(uWeave, vec3(g.zy, 5.)), cy = texture(uWeave, vec3(g.xz, 5.)), cz = texture(uWeave, vec3(g.xy, 5.)); vec2 gx = (cx.xy * 2. - 1.) * b.x, gy = (cy.xy * 2. - 1.) * b.y, gk = (cz.xy * 2. - 1.) * b.z; vec3 dg = vec3(gy.x + gk.x, gx.y + gk.y, gx.x + gy.y); normal = normalize(normal + (tx * dg.x + ty * dg.y + cross(tx, ty) * dg.z) * gz); }
          #ifdef USE_AOMAP
            diffuseColor.rgb /= .62 + .38 * texture2D(aoMap, vAoMapUv, -1.).r; // l'ombra di contatto e' gia' nella luce: tolta dal colore, non resta stampata sulla manica quando il braccio si alza
          #endif
        }
        if (fb > .5) { float pg = .78;
        #ifdef STOFFA
          pg = clamp(.78 + vPiega * 1.1, .55, 1.); // dove la stoffa si raccoglie le pieghe si incidono, dove tira si spianano (Oat 2007); mai piu' profonde di quelle modellate
        #endif
          normal = normalize(mix(nonPerturbedNormal, normal, pg)); }
        ${VESTE_COLORE}
        if (fb < .5 && vFab > .05) { gPelle = 1.; gOrb = saturate((vFab * 255. - 20.) / 5.); normal = normalize(mix(normal, nonPerturbedNormal, gOrb * .45)); gLiscia = nonPerturbedNormal; vec3 q = vRest * 105., b = pow(abs(normalize(vRestN)), vec3(4.)); b /= b.x + b.y + b.z; vec4 px = texture(uWeave, vec3(q.zy, 4.)), py = texture(uWeave, vec3(q.xz, 4.)), pz = texture(uWeave, vec3(q.xy, 4.)); vec2 g = (px.xy * 2. - 1.) * b.x + (py.xy * 2. - 1.) * b.y + (pz.xy * 2. - 1.) * b.z; float al = px.a * b.x + py.a * b.y + pz.a * b.z, di = saturate(length(fwidth(vRest)) * 700.), ra = smoothstep(.05, .6, dot(normal, normalize(vViewPosition))); // i pori sfumano di taglio e da lontano, dove diventano ruvidezza
          normal = normalize(normal + (normalize(vTx) * g.x + normalize(vTy) * g.y) * .34 * ra * (1. - di)); gPoro = mix(1., smoothstep(.42, .70, al), .75 * (1. - di));
          float ma = (texture(uWeave, vec3(vRest.xy * 7. + vRest.z * 4., 2.)).a - .588) * 2.2 + (texture(uWeave, vec3(vRest.yx * 19. + vRest.z * 11., 2.)).a - .588) * 1.3; // sangue e melanina: chiazze larghe e fini, mai tinta unita
          float lu = dot(diffuseColor.rgb, vec3(.3, .59, .11)); diffuseColor.rgb = mix(vec3(lu), diffuseColor.rgb, .90) * (vec3(1.) + ma * vec3(.05, -.11, -.10)) * mix(.90, 1., gPoro);
          roughnessFactor = clamp(roughnessFactor * .86 + di * .07 + ma * .04, .28, 1.); }`}`)
      .replace('#include <lights_physical_pars_fragment>', body ? PELLE : hair ? CAPELLI : '#include <lights_physical_pars_fragment>')
      .replace('#include <map_fragment>', (body ? ShaderChunk.map_fragment.replace('texture2D( map, vMapUv )', 'texture2D( map, vMapUv, -1. )') : '#include <map_fragment>') + (eye ? OCCHIO : '')) /* un gradino piu' nitido: nei livelli ridotti i pezzi vicini dell'atlante sporcavano le cuciture, a tratti scuri attorno al logo */
      .replace('#include <aomap_fragment>', eye ? 'float cav = 1.;' : ShaderChunk.aomap_fragment.replace('* aoMapIntensity + 1.0;', '* aoMapIntensity + 1.0; if (vFab > .1) ambientOcclusion = max(ambientOcclusion, .42); /* la stoffa coperta a riposo resta in ombra, non nera, quando il movimento la scopre */') + `
        float cav = 1.;
        #ifdef USE_AOMAP
          cav = smoothstep(.10, .62, texture2D(aoMap, vAoMapUv, -1.).r); cav = mix(cav, .62 + .38 * cav, step(.1, vFab)); /* stoffa su stoffa: solo un'ombra di contatto */ reflectedLight.directDiffuse *= mix(.22, 1., cav); reflectedLight.directSpecular *= cav; ${body ? 'reflectedLight.indirectDiffuse *= 1. + gOrb * .5; reflectedLight.directDiffuse *= 1. + gOrb * .08;' : ''} // orbita: la luce rimbalzata da guance e naso, che la mappa d'ombra non conosce; bocca, orecchie, colletti: niente luce di taglio nelle cavita'
        #endif${body ? '\n if (!gl_FrontFacing && vFab > .1) { cav *= .15; reflectedLight.directDiffuse *= .10; reflectedLight.indirectDiffuse *= .16; reflectedLight.directSpecular *= 0.; reflectedLight.indirectSpecular *= .1; } // il rovescio dei vestiti: dentro gonne e maniche non arriva luce' : ''}`)
      .replace('#include <opaque_fragment>', `${eye ? CORNEA : ''} float rm = cav * pow(1. - saturate(dot(normal, normalize(vViewPosition))), 3.); outgoingLight += ${hair ? '' : `(vFab > .1 ? diffuseColor.rgb * rm * .55 : vFab > .05 ? diffuseColor.rgb * rm * .30 : vec3(0.)) +`} uRim * rm; { float lu = dot(outgoingLight, vec3(.3, .55, .15)); outgoingLight = mix(outgoingLight, vec3(.10, .004, .002) + vec3(1.25, .12, .07) * lu, uHit * .55) + vec3(.8, .035, .015) * uHit * rm * .55; } /* lampo rosso: tinge senza cancellare volume e pieghe, acceso sui bordi */ if (uGone > 0. && gn < uGone + .07) outgoingLight = vec3(2.2, .75, .18);
        #include <opaque_fragment>`);
  };
  mat.customProgramCacheKey = () => 'ms' + mat.name + (o.msaa ? 1 : 0) + (mostro ? 'a' : ''); return mat;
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
