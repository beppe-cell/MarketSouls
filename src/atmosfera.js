// Dalla scena all'immagine: la scena si disegna in luce lineare su un bersaglio a parte, poi si aggiungono occlusione, riflessi del pavimento, nebbia illuminata dai neon, bagliori, tinta della stanza e bordi scuri.
// La scena ha una risoluzione sua, che scende quando il telefono fatica; l'ultimo passaggio la porta ai punti veri dello schermo con un filtro nitido e aggiunge la grana, cosi' la tela non cambia mai misura.
// Costo sul telefono: un passaggio pieno, uno a un quarto dei punti (occlusione e riflessi), uno a un sedicesimo (nebbia), otto piccoli (bagliori) e uno sullo schermo. Con "Grafica: Leggera" non si usa e si disegna diretto.
import * as T from 'three';
import { light, POZZA } from './world.js';

const VS = 'varying vec2 u; void main() { u = position.xy * .5 + .5; gl_Position = vec4(position.xy, 0., 1.); }';
const pass = (fragmentShader, uniforms) => new T.ShaderMaterial({ vertexShader: VS, fragmentShader, uniforms, depthTest: false, depthWrite: false, toneMapped: false }); // disegna un triangolo che copre lo schermo

// Nebbia: il raggio attraversa l'aria a passi e raccoglie la luce delle plafoniere (uFx, la stessa mappa dei riflessi: piu' si scende, piu' la macchia si allarga) e quella diffusa della stanza (uLm).
// Le ombre vere (la mappa della luce principale) tagliano i fasci dietro scaffali e persone; insegne, schermi e spie lasciano un alone del loro colore (uEm); guardando verso una lampada la nebbia e' piu' chiara (Henyey e Greenstein 1941). La bruma bassa e' a grumi, scorre e si apre attorno a chi cammina.
// Il rumore cambia punto di partenza a ogni pixel in un disegno di 4x4 che la sfocatura finale media via.
const NEBBIA = `varying vec2 u; uniform sampler2D tD, uLm, uFx, uSp, uEm; uniform highp sampler2DShadow uSh; uniform mat4 uInv, uShM; uniform vec3 uC, uKey, uPc, uFc, uGi, uSole; uniform float uOmbra; uniform vec4 uOrg, uPl, uFa, uN; uniform float uFlick, uT, uAlta;
float bayer(vec2 p) { p = mod(floor(p), 4.); vec2 a = mod(p, 2.), b = floor(p / 2.); return (4. * mod(2. * a.x + 3. * a.y, 4.) + mod(2. * b.x + 3. * b.y, 4.) + .5) / 16.; }
float faro(vec3 V, float L, vec3 q) { float b = dot(V, q), s = inversesqrt(max(dot(q, q) - b * b, .03)); return s * (atan((L + b) * s) - atan(b * s)); } // luce di un punto raccolta lungo il raggio, in forma chiusa
void main() {
  float d = texture2D(tD, u).x; vec4 h = uInv * vec4(vec3(u, d) * 2. - 1., 1.); vec3 V = h.xyz / h.w - uC; float R = length(V), L = min(R, 30.); V /= max(R, 1e-4);
  float j = bayer(gl_FragCoord.xy), t0 = 0., tr = 1., g2 = .36, su = V.y * .72, fase = .55 + .45 * (1. - g2 * g2) / pow(1. + g2 * g2 - 2. * g2 * su, 1.5), sl = max(0., dot(V, uSole)), raggio = .7 + 1.5 * sl * sl * sl; vec3 s = vec3(0.); vec2 g = vec2(cos(j * 6.283), sin(j * 6.283));
  for (int i = 0; i < PASSI; i++) {
    float k = (float(i) + 1.) / float(PASSI), t1 = L * k * mix(k, 1., .45), dt = t1 - t0, t = t0 + dt * j; t0 = t1; vec3 q = uC + V * t;
    float giu = max(0., uAlta - q.y), lod = 1.2 + giu * .72, r = exp2(lod) * .125; vec2 uv = (q.xz - uOrg.xy) * uOrg.zw; vec4 lm = textureLod(uLm, uv, 0.);
    vec3 fx = textureLod(uFx, uv + g * r * .55 * uOrg.zw, lod).rgb * (1.4 + giu * 1.9);
    vec2 pg = q.xz - uGi.xz; float dg = length(pg), scia = exp(-dg * dg * 1.5) * smoothstep(1.7, .3, q.y); // chi cammina apre la bruma e se la arriccia intorno
    vec3 o1 = textureLod(uSp, q.xz * .021 + vec2(uT * .0035, -uT * .0021), 2.).rgb - .5; vec2 giro = o1.rb * .34 + vec2(-pg.y, pg.x) * scia * .10;
    float n = textureLod(uSp, q.xz * .045 + giro + vec2(uT * .008, q.y * .06 - uT * .005), 1.).r, m = textureLod(uSp, q.xz * .11 - giro * 1.7 + vec2(-uT * .013, q.y * .16 + uT * .006), 1.).r, grumi = smoothstep(.22, .74, n * .62 + m * .38);
    float den = uN.x * (.22 + 1.45 * grumi + uN.y * exp(-max(q.y - grumi * .55, 0.) * 2.1) * (.30 + 1.25 * grumi) * (1. - .85 * scia)) * smoothstep(uAlta + 1., uAlta - .2, q.y);
    vec3 sc = (uShM * vec4(q, 1.)).xyz; float om = 1.; if (uOmbra > .5 && all(greaterThan(sc, vec3(.01))) && all(lessThan(sc, vec3(.99)))) om = texture(uSh, vec3(sc.xy, sc.z - .002));
    vec4 em = textureLod(uEm, uv, 0.); float hy = q.y - em.a * 6.; vec3 alone = em.rgb * em.rgb * 2. * exp(-hy * hy * .62);
    s += tr * den * dt * (fx * uN.z * fase * mix(.42, 1., om) * mix(1., uFlick, lm.a) + uKey * lm.r * lm.r * (uN.w + .30 * raggio * om * exp(-t * .10)) * mix(1., uFlick, lm.a) + alone * 1.15); tr *= exp(-den * dt * .8);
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
// Profondita' in metri a meta' risoluzione: la leggono occlusione, riflessi e le loro sfocature.
const META = 'uniform highp sampler2D tD; uniform vec2 uNF; void main() { float d = texelFetch(tD, ivec2(gl_FragCoord.xy) * 2, 0).x; gl_FragColor = vec4(uNF.x * uNF.y / (uNF.y - d * (uNF.y - uNF.x)), 0., 0., 1.); }';
// Occlusione (GTAO, Jimenez e altri 2016): per ogni punto una fetta di emisfero, cercando l'orizzonte dai due lati; la direzione cambia in un disegno di 4x4 che la sfocatura ricompone in sedici fette.
// Riflessi: solo sul pavimento, che e' piano. Il raggio riflesso avanza a passi sempre piu' lunghi finche' passa dietro a qualcosa che si vede; il lucido viene da light.pv (r = finitura, g = bagnato).
const RASO = `uniform highp sampler2D tZ; uniform sampler2D tA, tV, uPv, uSp; uniform mat4 uVi, uPV; uniform vec3 uK; uniform vec2 uPi; uniform vec4 uOrg; uniform float uRa;
${POZZA}
float bayer(vec2 p) { p = mod(floor(p), 4.); vec2 a = mod(p, 2.), b = floor(p / 2.); return (4. * mod(2. * a.x + 3. * a.y, 4.) + mod(2. * b.x + 3. * b.y, 4.) + .5) / 16.; }
float Z(ivec2 p) { return texelFetch(tZ, clamp(p, ivec2(0), textureSize(tZ, 0) - 1), 0).r; }
vec3 P(ivec2 p, float z) { return vec3(((vec2(p * 2) + .5) * uPi * 2. - vec2(1. - uK.z, 1.)) * uK.xy * z, -z); }
void main() {
  ivec2 p = ivec2(gl_FragCoord.xy); float z = Z(p); if (z > 50.) { gl_FragColor = vec4(0., 0., 0., 1.); return; } vec3 c = P(p, z);
  float l = Z(p - ivec2(1, 0)), r = Z(p + ivec2(1, 0)), b = Z(p - ivec2(0, 1)), t = Z(p + ivec2(0, 1));
  vec3 dx = abs(l - z) < abs(r - z) ? c - P(p - ivec2(1, 0), l) : P(p + ivec2(1, 0), r) - c, dy = abs(b - z) < abs(t - z) ? c - P(p - ivec2(0, 1), b) : P(p + ivec2(0, 1), t) - c, N = normalize(cross(dx, dy)), V = normalize(-c);
  float j = bayer(gl_FragCoord.xy), j2 = bayer(gl_FragCoord.yx + vec2(1., 2.)), ao = 1., H = float(textureSize(tZ, 0).y), rp = min(uRa / z * H * .5 / uK.y, H * .22);
  if (rp > 1.5) { float f = j * 3.14159265; vec2 d = vec2(cos(f), sin(f)); vec3 D = vec3(d, 0.), ax = normalize(cross(D, V)), pn = N - ax * dot(N, ax); float pl = length(pn), cn = clamp(dot(pn, V) / max(pl, 1e-4), 0., 1.), n = sign(dot(D - V * dot(D, V), pn)) * acos(cn); vec2 h = vec2(cos(n + 1.5708), cos(n - 1.5708)), lo = h;
    for (int i = 0; i < 4; i++) { float s = (float(i) + j2) * .25; vec2 o = d * (1. + rp * s * s); for (int k = 0; k < 2; k++) { ivec2 q = p + ivec2(round(k == 0 ? o : -o)); vec3 w = P(q, Z(q)) - c; float L = length(w), a = mix(k == 0 ? lo.x : lo.y, dot(w, V) / max(L, 1e-4), clamp(1.6 - 1.6 * L / uRa, 0., 1.) * smoothstep(.02, .14, dot(w, N) / max(L, 1e-4))); /* chi sta sul piano del punto non copre: toglie i puntini da arrotondamento */ if (k == 0) h.x = max(h.x, a); else h.y = max(h.y, a); } }
    float h1 = n + min(acos(clamp(h.x, -1., 1.)) - n, 1.5708), h0 = n + max(-acos(clamp(h.y, -1., 1.)) - n, -1.5708), sn = sin(n); ao = .25 * (2. * cn + 2. * (h0 + h1) * sn - cos(2. * h0 - n) - cos(2. * h1 - n)) / max(cn + n * sn, .05); ao = clamp(ao, 0., 1.); /* diviso per il valore della fetta libera: un piano sgombro vale 1 in ogni direzione, senza rumore */ ao = mix(1., ao, smoothstep(34., 18., z)); }
  vec3 rf = vec3(0.), W = (uVi * vec4(c, 1.)).xyz, Nw = mat3(uVi) * N; vec2 uv = (W.xz - uOrg.xy) * uOrg.zw; vec2 pv = W.y < .06 && Nw.y > .75 ? texture2D(uPv, uv).rg : vec2(0.);
  if (pv.x + pv.y > .03) { vec3 g1 = texture2D(uSp, W.xz * .127).rgb, g2 = texture2D(uSp, W.xz * .53 + .37).rgb; float acqua = pozza(uSp, W.xz, pv.y), pulito = 1. - smoothstep(.44, .80, g1.r * .62 + g2.r * .38), lu = mix(pv.x * (.25 + .75 * pulito), 1., acqua), ru = mix(.075, .006, acqua);
    if (lu > .02) { vec3 E = uVi[3].xyz, I = normalize(W - E), R = normalize(reflect(I, vec3(0., 1., 0.)) + vec3((g2.rg - .5) * .03 * (1. - acqua), 0.).xzy + (vec3(fract(j * 7.31), fract(j2 * 5.17), fract(j * 3.7 + j2)) - .5) * ru); R.y = max(R.y, .01);
      vec4 A = uPV * vec4(W + vec3(0., .01, 0.), 1.), B = uPV * vec4(R, 0.); float ta = 0., tb = 0., ok = 0.; vec2 q; vec2 S = vec2(textureSize(tZ, 0));
      for (int i = 0; i < 16; i++) { float s = (float(i) + j2) / 16.; ta = tb; tb = .06 + 24. * s * s * s; vec4 e = A + B * tb; if (e.w < .1) break; q = e.xy / e.w * .5 + .5; if (q.x < 0. || q.x > 1. || q.y > 1. || q.y < 0.) break; float dz = e.w - texelFetch(tZ, ivec2(q * S), 0).r; if (dz > .015 && dz < max(.30, (tb - ta) * 1.4)) { ok = 1.; break; } }
      if (ok > .5) { for (int i = 0; i < 4; i++) { float tm = (ta + tb) * .5; vec4 e = A + B * tm; q = e.xy / e.w * .5 + .5; if (e.w > texelFetch(tZ, ivec2(q * S), 0).r + .015) tb = tm; else ta = tm; }
        vec2 m = min(q, 1. - q); float fr = .07 + .90 * pow(1. - max(0., -I.y), 3.); rf = (min(textureLod(tA, q, 0.).rgb, vec3(6.)) + textureLod(tV, q, 0.).rgb) * smoothstep(0., .07, m.x) * smoothstep(0., .10, m.y) * smoothstep(23., 12., tb) * fr * lu * (1. + .7 * acqua); } } }
  gl_FragColor = vec4(rf, ao);
}`;
// L'inverso della profondita' e' lineare sui piani: ogni vicino si confronta col piano del punto, non col punto, cosi' i pavimenti in fuga restano lisci.
const LISCIA2 = 'uniform highp sampler2D tZ; uniform sampler2D t; float I(ivec2 p) { return texelFetch(tZ, clamp(p, ivec2(0), textureSize(tZ, 0) - 1), 0).r; } void main() { ivec2 p = ivec2(gl_FragCoord.xy), m = textureSize(t, 0) - 1; float z = 1. / I(p), n = 0., l = 1. / I(p - ivec2(1, 0)) - z, r = 1. / I(p + ivec2(1, 0)) - z, b = 1. / I(p - ivec2(0, 1)) - z, a = 1. / I(p + ivec2(0, 1)) - z; vec2 g = vec2(abs(l) < abs(r) ? -l : r, abs(b) < abs(a) ? -b : a); vec4 s = vec4(0.); for (int j = 0; j < 4; j++) for (int i = 0; i < 4; i++) { ivec2 q = clamp(p + ivec2(i - 2, j - 2), ivec2(0), m); float w = 1. / (.05 + abs(1. / I(q) - z - dot(g, vec2(q - p))) / (z * .012)); s += texelFetch(t, q, 0) * w; n += w; } gl_FragColor = s / n; }';
// Composizione: ACES (Narkowicz/Hill, la stessa curva di three), poi tinta separata per ombre e luci. Esce gia' nei colori dello schermo.
const TONO = `varying vec2 u; uniform highp sampler2D tD, tZ; uniform sampler2D tA, tV, tB, tS; uniform vec4 uP, uG; uniform vec3 uOm, uLu, uRo; uniform vec2 eV, uNF; uniform float uEsp, uT, uBo;
vec3 aces(vec3 c) { const mat3 A = mat3(.59719, .07600, .02840, .35458, .90834, .13383, .04823, .01566, .83777), B = mat3(1.60475, -.10208, -.00327, -.53108, 1.10813, -.07276, -.07367, -.00605, 1.07602); c = A * (c / .6); c = (c * (c + .0245786) - .000090537) / (c * (.983729 * c + .4329510) + .238081); return clamp(B * c, 0., 1.); }
void main() {
  ivec2 p = ivec2(gl_FragCoord.xy); vec2 r = u - .5; float rr = dot(r, r) * 4.; vec3 c = texelFetch(tA, p, 0).rgb;
  #if defined(NEBBIA) || defined(RASO)
  float z = uNF.x * uNF.y / (uNF.y - texelFetch(tD, p, 0).x * (uNF.y - uNF.x));
  #endif
  #ifdef RASO
  { ivec2 h = p >> 1, m = textureSize(tS, 0) - 1; vec2 f = vec2(p & 1) * .5; vec4 s = vec4(0.); float n = 0.; for (int k = 0; k < 4; k++) { ivec2 o = ivec2(k & 1, k >> 1), q = min(h + o, m); float w = (o.x == 0 ? 1. - f.x : f.x) * (o.y == 0 ? 1. - f.y : f.y) / (.01 + abs(texelFetch(tZ, q, 0).r - z) / (.05 + z * .04)); s += texelFetch(tS, q, 0) * w; n += w; } s /= max(n, 1e-5);
    float l = dot(c, vec3(.2126, .7152, .0722)), a = mix(pow(s.a, 1.35), 1., smoothstep(.8, 3., l)); c = c * mix(vec3(a), vec3(1.), vec3(.10, .05, .03) * (1. - a)) + s.rgb; }
  #endif
  #ifdef NEBBIA
  { vec4 a = texture2D(tV, u + eV * vec2(-1., -1.)), b = texture2D(tV, u + eV * vec2(1., -1.)), e = texture2D(tV, u + eV * vec2(-1., 1.)), f = texture2D(tV, u + eV); vec4 w = 1. / (.02 + abs(vec4(a.a, b.a, e.a, f.a) - z) / (.25 + z * .12)); c += (a.rgb * w.x + b.rgb * w.y + e.rgb * w.z + f.rgb * w.w) / dot(w, vec4(1.)); }
  #endif
  #ifdef BAGLIORI
  c += texture2D(tB, u).rgb * uBo;
  #endif
  c = aces(c * uEsp); float l = dot(c, vec3(.2126, .7152, .0722)); c = mix(vec3(l), c, uG.x); c *= mix(uOm, uLu, smoothstep(.02, .62, l)); c = mix(c, c * c * (3. - 2. * c), uG.y);
  float v = smoothstep(.30, 1.75, rr * uP.w); c *= 1. - v * uP.x; c = mix(c, uRo * (.25 + l), clamp(v * 1.5, 0., 1.) * uP.y);
  c = mix(c * 12.92, 1.055 * pow(max(c, vec3(1e-5)), vec3(.41666)) - .055, step(.0031308, c));
  gl_FragColor = vec4(c + (fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))) - .5) / 255., 1.);
}`;
// Dalla scena allo schermo: Catmull-Rom in cinque letture (le croci del filtro, gli angoli pesano pochissimo), poi nitidezza misurata sul contrasto dei vicini (RCAS, AMD FSR 1), senza mai uscire dai loro valori.
const FINE = `varying vec2 u; uniform sampler2D t; uniform vec2 uS; uniform float uAb, uT, uNi, uGr;
void main() {
  vec2 r = u - .5, p = u * uS, b = floor(p - .5) + .5, f = p - b, w0 = f * (-.5 + f * (1. - .5 * f)), w1 = 1. + f * f * (-2.5 + 1.5 * f), w2 = f * (.5 + f * (2. - 1.5 * f)), w3 = f * f * (-.5 + .5 * f), w = w1 + w2, e = 1. / uS, m = (b + w2 / w) * e, a = (b - 1.) * e, d = (b + 2.) * e;
  vec3 M = texture2D(t, m).rgb, N = texture2D(t, vec2(m.x, a.y)).rgb, O = texture2D(t, vec2(a.x, m.y)).rgb, E = texture2D(t, vec2(d.x, m.y)).rgb, S = texture2D(t, vec2(m.x, d.y)).rgb; vec4 k = vec4(w.x * w0.y, w0.x * w.y, w3.x * w.y, w.x * w3.y);
  vec3 c = (M * w.x * w.y + N * k.x + O * k.y + E * k.z + S * k.w) / (w.x * w.y + dot(k, vec4(1.))), lo = min(M, min(min(N, O), min(E, S))), hi = max(M, max(max(N, O), max(E, S)));
  vec3 q = max(-lo / (4. * hi + 1e-3), (hi - 1.) / (4. - 4. * lo + 1e-3)); float g = clamp(max(q.r, max(q.g, q.b)), -.1875, 0.) * uNi; c = clamp((c + g * (N + O + E + S)) / (1. + 4. * g), lo, hi);
  if (uAb > 0.) { vec2 s = r * dot(r, r) * 4. * uAb; c.r = texture2D(t, u + s).r; c.b = texture2D(t, u - s).b; }
  float l = dot(c, vec3(.2126, .7152, .0722)); vec3 h = fract(vec3(gl_FragCoord.xyx) * .1031 + fract(uT * 7.13)); h += dot(h, h.yzx + 33.33); float n = fract((h.x + h.y) * h.z) - .5; gl_FragColor = vec4(c + n * uGr * (1.15 - l) + n / 255., 1.);
}`;
const TINTA = { ombre: '#8f9aa0', luci: '#fff6e8', sat: .92, con: .28 }; // chi non dice altro
export class Atmosfera {
  constructor(R, scene, cam) {
    this.R = R; this.scene = scene; this.cam = cam; this.quad = new T.Mesh(new T.BufferGeometry().setAttribute('position', new T.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3))); this.quad.frustumCulled = false; this.q = new T.Scene; this.q.add(this.quad); this.qc = new T.Camera;
    const gl = R.getContext(), ha = n => R.extensions.has(n); this.puo = ha('EXT_color_buffer_float') | ha('EXT_color_buffer_half_float'); this.preciso = ha('EXT_color_buffer_float'); // chi non disegna su numeri a 32 bit resta senza occlusione e riflessi
    this.poco = this.preciso && matchMedia('(pointer: coarse)').matches; if (this.puo) { const s = gl.getInternalformatParameter(gl.RENDERBUFFER, this.poco ? gl.R11F_G11F_B10F : gl.RGBA16F, gl.SAMPLES); this.campioni = Math.min(4, s?.length ? Math.max(...s) : 0); } // poco: sul telefono la scena sta in 4 byte per punto invece di 8, meta' del traffico di memoria
    this.livello = 3; this.dolore = 0; this.morte = 0; this.botta = 0; this.ombre = new T.Color(TINTA.ombre); this.luci = new T.Color(TINTA.luci); this.sat = TINTA.sat; this.con = TINTA.con; this.aria = 1; this.C = new T.Color; this.inv = new T.Matrix4; this.pv = new T.Matrix4;
  }
  get attiva() { return !!this.puo && this.livello >= 0 && !!this.A; } // livello: -1 diretto, 0 solo tinta, 1 anche bagliori, 2 anche nebbia, 3 anche occlusione e riflessi
  dispose() { for (const k of ['A', 'N', 'V', 'Z', 'Q', 'S', 'L']) { this[k]?.dispose(); this[k] = null; } this.D?.dispose(); for (const b of this.B ?? []) b.dispose(); this.B = null; }
  misura(w, h) { // punti della scena; lo schermo lo decide main.js
    if (!this.puo) return; if (this.livello < 0) return this.dispose(); w = Math.max(16, Math.round(w)); h = Math.max(16, Math.round(h)); if (this.A && this.A.width == w && this.A.height == h && this.fatto == this.livello) return; this.dispose(); this.fatto = this.livello;
    const H = { type: T.HalfFloatType, depthBuffer: false, generateMipmaps: false, minFilter: T.LinearFilter, magFilter: T.LinearFilter }, P = { minFilter: T.NearestFilter, magFilter: T.NearestFilter }, X = this.poco ? { format: T.RGBFormat, type: T.UnsignedInt101111Type } : {}, rt = (a, b, o) => new T.WebGLRenderTarget(Math.max(2, a), Math.max(2, b), { ...H, ...o });
    this.D = new T.DepthTexture(w, h, T.UnsignedIntType); this.A = rt(w, h, { ...X, depthBuffer: true, depthTexture: this.D, samples: this.campioni }); this.L = rt(w, h, { type: T.UnsignedByteType });
    if (this.livello > 2 && this.preciso) { const a = (w + 1) >> 1, b = (h + 1) >> 1; this.Z = rt(a, b, { ...P, format: T.RedFormat, type: T.FloatType }); this.Q = rt(a, b, P); this.S = rt(a, b, P); }
    if (this.livello > 1) { this.N = rt(w >> 2, h >> 2, P); this.V = rt(w >> 2, h >> 2); } if (this.livello > 0) { this.B = []; let a = w >> 1, b = h >> 1; for (let i = 0; i < 5 && b > 8; i++, a >>= 1, b >>= 1) this.B.push(rt(a, b, X)); }
    const L = light, V = this.V, v2 = () => ({ value: new T.Vector2 }); this.mV ??= pass(NEBBIA.replaceAll('PASSI', '10'), { tD: {}, uLm: L.lm, uFx: L.fx, uSp: L.sp, uInv: { value: this.inv }, uC: { value: new T.Vector3 }, uKey: { value: new T.Color }, uPc: L.pc, uFc: L.fc, uOrg: L.org, uPl: L.pl, uFa: L.fa, uN: { value: new T.Vector4 }, uFlick: L.flick, uT: { value: 0 }, uAlta: { value: 4.1 }, uEm: L.em, uGi: L.gi, uSh: { value: null }, uShM: { value: new T.Matrix4 }, uSole: { value: new T.Vector3(0, 1, 0) }, uOmbra: { value: 0 } });
    this.mZ ??= pass(META, { tD: {}, uNF: v2() }); this.mR ??= pass(RASO, { tZ: {}, tA: {}, tV: {}, uPv: L.pv, uSp: L.sp, uOrg: L.org, uVi: { value: null }, uPV: { value: this.pv }, uK: { value: new T.Vector3 }, uPi: v2(), uRa: { value: .62 } }); this.mQ ??= pass(LISCIA2, { tZ: {}, t: {} });
    this.mL ??= pass(LISCIA, { t: {}, e: v2() }); this.mP ??= pass(PRIMA, { t: {}, e: v2(), uSo: { value: .85 } }); this.mG ??= pass(GIU, { t: {}, e: v2() }); this.mS ??= Object.assign(pass(SU, { t: {}, e: v2(), m: { value: .8 } }), { transparent: true, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneFactor });
    this.mT ??= pass(TONO, { tA: {}, tV: {}, tB: {}, tD: {}, tZ: {}, tS: {}, uP: { value: new T.Vector4 }, uG: { value: new T.Vector4 }, uOm: { value: new T.Vector3 }, uLu: { value: new T.Vector3 }, uRo: { value: new T.Color('#5a0c06') }, eV: v2(), uNF: v2(), uEsp: { value: 1 }, uT: { value: 0 }, uBo: { value: .12 } });
    this.mF ??= pass(FINE, { t: {}, uS: v2(), uAb: { value: 0 }, uT: { value: 0 }, uNi: { value: .8 }, uGr: { value: .026 } });
    const d = {}; if (V) d.NEBBIA = 1; if (this.B) d.BAGLIORI = 1; if (this.S) d.RASO = 1; { const k = Object.keys(d).join(), U = this.mT.uniforms; this.toni ??= {}; this.mT = this.toni[k] ??= Object.assign(pass(TONO, U), { defines: d }); } /* un programma pronto per ogni livello: cambiare qualita' non ricompila */ this.mV.uniforms.tD.value = this.mT.uniforms.tD.value = this.mZ.uniforms.tD.value = this.D;
  }
  // prova tutti i livelli in piccolo, per avere i programmi pronti
  scalda(t, sole) { if (!this.puo) return; const l = this.livello; for (const k of [0, 1, 2, 3]) { this.livello = k; this.misura(96, 48); this.render(t, sole, 4); } this.livello = l; this.dispose(); }
  disegna(m, su) { this.quad.material = m; this.R.setRenderTarget(su); this.R.render(this.q, this.qc); }
  // stanza b: { ombre, luci, sat, con, aria } da data.js; s = stato del giocatore
  tono(b, dt, ora) { const g = b?.tinta ?? TINTA, k = ora ? 1 : Math.min(1, dt * 1.6); this.ombre.lerp(this.C.set(g.ombre ?? TINTA.ombre), k); this.luci.lerp(this.C.set(g.luci ?? TINTA.luci), k); this.sat += ((g.sat ?? TINTA.sat) - this.sat) * k; this.con += ((g.con ?? TINTA.con) - this.con) * k; this.aria += ((g.aria ?? 1) - this.aria) * k; this.bassa = (this.bassa ?? 1) + ((g.bassa ?? 1) - (this.bassa ?? 1)) * k; }
  render(t, sole, quota) {
    const R = this.R, cam = this.cam, k = Math.tan(cam.fov * Math.PI / 360); if (!this.attiva) return R.render(this.scene, cam);
    light.hdr.value = 1; R.setRenderTarget(this.A); R.render(this.scene, cam); R.info.autoReset = false; // i conteggi restano quelli della scena piu' i passaggi finali
    if (this.V) { const m = this.mV.uniforms, q = m.uAlta; this.inv.multiplyMatrices(cam.matrixWorld, cam.projectionMatrixInverse); m.uC.value.setFromMatrixPosition(cam.matrixWorld); m.uKey.value.copy(sole); m.uT.value = t; { const f = this.faro, d = f?.shadow.map?.depthTexture; m.uOmbra.value = d ? 1 : 0; m.uSh.value = d ?? null; if (d) { m.uShM.value.copy(f.shadow.matrix); m.uSole.value.copy(f.position).sub(f.target.position).normalize(); } } q.value += (Math.min(4.15, quota - .15) - q.value) * .06; m.uN.value.set(.030 * this.aria, 1.5 * this.bassa, 3.6, .018); this.disegna(this.mV, this.N); this.mL.uniforms.t.value = this.N.texture; this.disegna(this.mL, this.V); }
    if (this.S) { const r = this.mR.uniforms; this.mZ.uniforms.uNF.value.set(cam.near, cam.far); this.disegna(this.mZ, this.Z); r.tZ.value = this.mQ.uniforms.tZ.value = this.mT.uniforms.tZ.value = this.Z.texture; r.tA.value = this.A.texture; r.tV.value = this.V.texture; r.uVi.value = cam.matrixWorld; this.pv.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse); r.uK.value.set(k * cam.aspect, k, cam.view?.enabled ? 2 * cam.view.offsetX / cam.view.fullWidth : 0); /* nei menu l'obiettivo e' decentrato */ r.uPi.value.set(1 / this.A.width, 1 / this.A.height); this.disegna(this.mR, this.Q); this.mQ.uniforms.t.value = this.Q.texture; this.disegna(this.mQ, this.S); this.mT.uniforms.tS.value = this.S.texture; }
    const B = this.B; if (B) { const P = this.mP.uniforms, G = this.mG.uniforms, S = this.mS.uniforms; P.t.value = this.A.texture; P.e.value.set(1 / this.A.width, 1 / this.A.height); this.disegna(this.mP, B[0]); for (let i = 1; i < B.length; i++) { G.t.value = B[i - 1].texture; G.e.value.set(1 / B[i - 1].width, 1 / B[i - 1].height); this.disegna(this.mG, B[i]); } R.autoClear = false; for (let i = B.length - 1; i > 0; i--) { S.t.value = B[i].texture; S.e.value.set(.5 / B[i].width, .5 / B[i].height); this.disegna(this.mS, B[i - 1]); } R.autoClear = true; }
    const f = this.mT.uniforms, o = this.mF.uniforms, n = (c, v) => { const l = c.r * .2126 + c.g * .7152 + c.b * .0722; v.set(c.r / l, c.g / l, c.b / l); }; f.tA.value = this.A.texture; if (this.V) { f.tV.value = this.V.texture; f.eV.value.set(1 / this.V.width, 1 / this.V.height); } if (B) f.tB.value = B[0].texture; f.uNF.value.set(cam.near, cam.far); f.uT.value = t; f.uEsp.value = R.toneMappingExposure * (1 - .5 * this.morte); n(this.ombre, f.uOm.value); n(this.luci, f.uLu.value);
    f.uP.value.set(.78 + .2 * this.morte, this.dolore, 0, 1 + .25 * this.dolore); f.uG.value.set(this.sat * (1 - .5 * this.dolore) * (1 - .9 * this.morte), this.con, 0, 0); this.disegna(this.mT, this.L);
    const s = .022 * this.botta + .006 * this.dolore; o.t.value = this.L.texture; o.uS.value.set(this.L.width, this.L.height); o.uT.value = t; o.uAb.value = s > .0006 ? s : 0; this.disegna(this.mF, null); R.info.autoReset = true; light.hdr.value = 0; // i colori si separano solo quando si prende o si da' un colpo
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
