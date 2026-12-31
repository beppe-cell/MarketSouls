// Armature del protagonista. Non sono un secondo modello: e' la felpa stessa che, dentro una sagoma, si gonfia lungo la normale e cambia materia.
// Cosi' segue le stesse ossa e la stessa stoffa simulata, non puo' bucarsi ne' farsi bucare, e non costa un triangolo in piu'.
export const VESTI = { divisa: 0, gilet: 1, giubbotto: 2, maglia: 3 };
// vVe: distanza dal bordo della sagoma (metri, dentro positiva) e punto nella posa di riposo
export const VESTE_VERT = `
#ifdef STOFFA
uniform float uVeste; varying vec4 vVe;
float sagoma(vec3 p) { float x = abs(p.x), g = smoothstep(-.055, .035, p.z);
  float giro = (p.y > 1.24 ? .168 + (1.48 - p.y) * .19 : .2136 + (1.24 - p.y) * .35) - x; // giromanica
  if (uVeste < 1.5) return min(giro, min(p.y - .905, mix(1.462, 1.335 + x * 1.55, g) - p.y)); // scollo a V davanti
  if (uVeste < 2.5) return min(giro + .006, p.y - .862);
  return min(giro - .004, min(p.y - .945, mix(1.462, 1.425 + x * .35, g) - p.y)); }
float imbottitura(float y) { return sqrt(abs(sin((y - .862) * 49.1))); } // un trapunto ogni 6,4 cm
#endif`;
export const VESTE_MUOVE = `
#ifdef STOFFA
vVe = vec4(-1., position); if (uVeste > .5 && floor(_cloth.y * 255. / 60. + .5) == 1.) { float d = sagoma(position), f = 1. - .6 * smoothstep(.125, .20, abs(position.x)) * smoothstep(1.36, 1.22, position.y); vVe.x = d; // sui fianchi e' piu' sottile: il braccio ci passa accanto
  float s = uVeste < 1.5 ? .0065 * smoothstep(-.001, .007, d) : uVeste < 2.5 ? (.008 + .012 * imbottitura(position.y) * smoothstep(.004, .03, d)) * smoothstep(-.002, .013, d) : .0075 * smoothstep(-.001, .008, d); transformed += normalize(objectNormal) * s * f; }
#endif`;
// materia: colore, ruvidezza, metallo e rilievo calcolati dal punto di riposo, quindi nitidi a ogni distanza. L'ombra delle pieghe resta quella dipinta sulla felpa
export const VESTE_COLORE = `
#ifdef STOFFA
if (vVe.x > 0.) { vec3 p = vVe.yzw; float x = abs(p.x), davanti = step(0., p.z), pu = length(fwidth(p)), li = clamp(dot(diffuseColor.rgb, vec3(.55, .25, .2)) / .30, .45, 1.12); vec3 up = normalize(vTy), dx = normalize(vTx), k; float ru = .8, me = 0., orlo = 1. - smoothstep(.007, .0085 + pu, vVe.x);
  if (uVeste < 1.5) { k = mix(vec3(.62, .74, .03), vec3(.30, .33, .05), smoothstep(.45, .8, .5 + .5 * sin(p.y * 17. + p.x * 9.) * sin(p.x * 23. - p.y * 5.)) * .35); // giallo fluo, sporco di turno
    float ba = max(max(step(abs(p.y - 1.13), .024), step(abs(p.y - 1.005), .024)), step(abs(x - .098), .021) * step(1.13, p.y)), cu = max(max(step(abs(abs(p.y - 1.13) - .024), .0016), step(abs(abs(p.y - 1.005) - .024), .0016)), step(abs(abs(x - .098) - .021), .0016) * step(1.154, p.y));
    float ro = .5 + .5 * sin((p.x + p.y) * 900.) * sin((p.x - p.y) * 900.) * (1. - smoothstep(.0008, .003, pu)); vec3 ar = vec3(.60, .62, .63) * (.82 + .25 * ro) + .35 * pow(saturate(dot(normal, normalize(vViewPosition))), 6.); // rifrange verso chi guarda
    k = mix(k, ar, ba); ru = mix(.82, .38, ba); k *= 1. - .45 * cu; k = mix(k, vec3(.05, .055, .05), max(orlo, davanti * step(x, .0065))); }
  else if (uVeste < 2.5) { k = mix(vec3(.030, .052, .092), vec3(.018, .030, .055), step(1.335, p.y)); float t = (p.y - .862) * 49.1, s = sin(t), cuc = 1. - smoothstep(.0, .10 + pu * 40., abs(s)); k *= 1. - .55 * cuc; // trapunto: la luce gira su ogni salsicciotto
    normal = normalize(normal + up * (-cos(t) * sign(s) * .55 * smoothstep(1.5, .2, abs(s) * 0. + pu * 60.))); ru = .46; float co = step(abs(p.y - 1.335), .004); k = mix(k, vec3(.62, .64, .65), co); ru = mix(ru, .35, co);
    float zi = davanti * step(x, .009), de = step(.5, fract(p.y * 210. + step(0., p.x) * .5)); k = mix(k, mix(vec3(.05), vec3(.55, .56, .58), mix(de, .5, smoothstep(.001, .004, pu)) * step(x, .0042)), zi); me = zi * .6;
    float to = davanti * step(abs(p.x - .085), .034) * step(abs(p.y - 1.285), .017); k = mix(k, vec3(.75, .27, .04), to); k = mix(k, vec3(.85), to * step(abs(p.y - 1.285), .0045) * step(abs(p.x - .085), .024)); k = mix(k, vec3(.02, .03, .05), orlo); }
  else { vec2 q = vec2(davanti > .5 ? p.x : -p.x, p.y) * 150.; q.x += step(1., mod(q.y, 2.)) * .5; vec2 c = fract(q) - .5; float r = length(c), an = 1. - smoothstep(.08, .16, abs(r - .36)), vi = 1. - smoothstep(.0011, .0042, pu); an = mix(.55, an, vi); // anelli da 7 mm, da lontano una grana sola
    k = mix(vec3(.030, .032, .036), vec3(.46, .54, .64), an); me = an * mix(.35, .8, vi); ru = .34; normal = normalize(normal + (dx * c.x + up * c.y) * (r < .36 ? -1. : 1.) * .9 * vi * an); float bi = .5 + .5 * sin(p.x * 31. + p.y * 47.); k *= .8 + .25 * bi;
    float cu = max(max(step(abs(x - .105), .019) * step(1.02, p.y), step(abs(p.y - 1.02), .021)), orlo), bo = max(step(abs(abs(x - .105) - .016), .0011) * step(1.04, p.y), step(abs(abs(p.y - 1.02) - .018), .0011)); vec3 pe = vec3(.115, .052, .022) * (.85 + .3 * bi); pe = mix(pe, vec3(.40, .28, .15), bo); k = mix(k, pe, cu); me *= 1. - cu; ru = mix(ru, .55, cu); normal = normalize(mix(normal, nonPerturbedNormal, cu * .7));
    float fi = davanti * step(abs(p.y - 1.02), .017) * step(x, .022) * (1. - step(abs(p.y - 1.02), .011) * step(x, .016)); k = mix(k, vec3(.62, .52, .30), fi); me = mix(me, .9, fi); ru = mix(ru, .3, fi); }
  diffuseColor.rgb = k * li; roughnessFactor = ru; metalnessFactor = me; }
else if (vVe.x > -.012) diffuseColor.rgb *= mix(.45, 1., smoothstep(0., -.012, vVe.x)); // l'ombra dell'armatura sulla felpa
#endif`;
