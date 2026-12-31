// Armature del protagonista. Non sono un secondo modello: e' la felpa stessa che, dentro una sagoma, si gonfia lungo la normale e cambia materia.
// Cosi' segue le stesse ossa e la stessa stoffa simulata, non puo' bucarsi ne' farsi bucare, e non costa un triangolo in piu'.
export const VESTI = { divisa: 0, gilet: 1, giubbotto: 2, maglia: 3, grembiule: 4, tuta: 5, giacca: 6 };
// vVe: distanza dal bordo della sagoma (metri, dentro positiva) e punto nella posa di riposo
export const VESTE_VERT = `
#ifdef STOFFA
uniform float uVeste; varying vec4 vVe;
float sagoma(vec3 p) { float x = abs(p.x), g = smoothstep(-.055, .035, p.z);
  float giro = (p.y > 1.24 ? .168 + (1.48 - p.y) * .19 : .2136 + (1.24 - p.y) * .35) - x; // giromanica
  if (uVeste > 3.5) { float br = (x - .17) * .70 + (1.42 - p.y) * .714, polso = mix(.05, .566 - br, step(.24, x)); // br: quanto si e' scesi lungo la manica
    if (uVeste < 4.5) { float w = mix(.205, .118, smoothstep(1.04, 1.30, p.y)), pet = min(min(w - x, p.z + .02), min(1.315 - p.y, p.y - .868)), // pettorina, tracolla attorno al collo, laccio in vita
      tr = min(min(.0125 - abs(x - .106 + (p.y - 1.30) * .16), p.y - 1.29), p.z + .035), nuca = min(min(.0125 - abs(p.y - 1.462), .10 - x), -.02 - p.z), lac = .0095 - abs(p.y - .985); return max(max(pet, tr), max(nuca, lac)); }
    if (uVeste < 5.5) return min(polso, min(max(mix(1.468, 1.425 + x * .35, g) - p.y, x - .098), p.y - .125));
    return min(polso, mix(max(1.468 - p.y, x - .098), p.y > 1.09 ? x - (p.y - 1.09) * .30 : .05, g)); }
  if (uVeste < 1.5) return min(giro, min(p.y - .905, mix(1.462, 1.335 + x * 1.55, g) - p.y)); // scollo a V davanti
  if (uVeste < 2.5) return min(giro + .006, p.y - .862);
  return min(giro - .004, min(p.y - .945, mix(1.462, 1.425 + x * .35, g) - p.y)); }
float imbottitura(float y) { return sqrt(abs(sin((y - .862) * 49.1))); } // un trapunto ogni 6,4 cm
#endif`;
export const VESTE_MUOVE = `
#ifdef STOFFA
vVe = vec4(-1., position); float fbV = floor(_cloth.y * 255. / 60. + .5); if (uVeste > .5 && (fbV == 1. || fbV == 2. && uVeste > 4.5 && uVeste < 5.5)) { float d = sagoma(position), f = 1. - .6 * smoothstep(.125, .20, abs(position.x)) * smoothstep(1.36, 1.22, position.y); vVe.x = d; // sui fianchi e' piu' sottile: il braccio ci passa accanto
  float s; if (uVeste > 3.5) { float x = abs(position.x), br = (x - .17) * .70 + (1.42 - position.y) * .714, man = step(.24, x), b = smoothstep(-.002, .010, d);
    if (uVeste < 4.5) s = .0045 * smoothstep(-.001, .004, d);
    else if (uVeste < 5.5) { float im = sqrt(abs(sin((man > .5 ? br : position.y - .862) * 49.1))); s = (fbV > 1.5 ? .003 + .009 * im : man > .5 ? .004 + .008 * im : .007 + .012 * im) * b; if (fbV > 1.5) s *= smoothstep(.0, .075, x) * smoothstep(.125, .16, position.y); }
    else { float e = x - (position.y - 1.09) * .30, lw = .072 * smoothstep(1.09, 1.31, position.y), rev = position.z > 0. && position.y > 1.09 ? smoothstep(lw, lw - .006, e) : 0.; s = ((man > .5 ? .0035 : .0065) + .0070 * rev) * smoothstep(-.001, .005, d); }
  } else s = uVeste < 1.5 ? .0065 * smoothstep(-.001, .007, d) : uVeste < 2.5 ? (.008 + .012 * imbottitura(position.y) * smoothstep(.004, .03, d)) * smoothstep(-.002, .013, d) : .0075 * smoothstep(-.001, .008, d); transformed += normalize(objectNormal) * s * f; }
#endif`;
// materia: colore, ruvidezza, metallo e rilievo calcolati dal punto di riposo, quindi nitidi a ogni distanza. L'ombra delle pieghe resta quella dipinta sulla felpa
export const VESTE_COLORE = `
#ifdef STOFFA
if (vVe.x > 0.) { vec3 p = vVe.yzw; float x = abs(p.x), davanti = step(0., p.z), pu = length(fwidth(p)), li = clamp(dot(diffuseColor.rgb, vec3(.55, .25, .2)) / .30, .45, 1.12); vec3 up = normalize(vTy), dx = normalize(vTx), k; float ru = .8, me = 0., orlo = 1. - smoothstep(.007, .0085 + pu, vVe.x);
  if (uVeste > 3.5) { float man = step(.24, x), br = (x - .17) * .70 + (1.42 - p.y) * .714, gr = .5 + .5 * sin(p.x * 23. + p.y * 31.) * sin(p.y * 19. - p.x * 11.);
    if (uVeste < 4.5) { float t = abs(fract(p.x * 56.) - .5), str = 1. - smoothstep(.115, .125 + pu * 56., t); str = mix(str, .24, smoothstep(.004, .012, pu)); k = mix(vec3(.011, .021, .057), vec3(.69, .67, .60), str); ru = .86; // riga da macellaio: blu con filo bianco
      float m1 = sin(p.x * 21. + 1.3) * sin(p.y * 17. + .4) + .5 * sin(p.x * 47. + p.y * 31.), mac = smoothstep(.55, .95, m1) * step(p.y, 1.28) * davanti; k = mix(k, k * vec3(.55, .16, .10) + vec3(.045, .008, .004), mac * .85); ru = mix(ru, .6, mac);
      float fas = max(step(abs(p.y - .985), .0105), step(1.315, p.y)); fas = max(fas, step(p.y, 1.316) * step(1.297, p.y) * step(x, .125)); k = mix(k, vec3(.012, .018, .040), fas); k *= 1. - .5 * step(vVe.x, .0022); }
    else if (uVeste < 5.5) { float alto = p.y > .87 ? step(1.235, p.y) : 0.; alto = mix(alto, step(br, .20), man); k = mix(vec3(.010, .017, .042), vec3(.60, .70, .02), alto); float a = (man > .5 ? br : p.y - .862) * 49.1, s = sin(a), cuc = 1. - smoothstep(.0, .10 + pu * 40., abs(s)); k *= 1. - .5 * cuc; vec3 giu_ = man > .5 ? normalize(dx * sign(p.x) * .70 - up * .714) : up; // blu notte, spalle gialle, trapunto anche su maniche e pantaloni
      normal = normalize(normal - giu_ * cos(a) * sign(s) * .5 * smoothstep(1.5, .2, pu * 60.)); ru = .5; float bd = max(step(abs(p.y - 1.215), .021) * (1. - man), max(step(abs(br - .225), .021) * man, step(abs(p.y - .335), .022)));
      float ro = .5 + .5 * sin((p.x + p.y) * 900.) * sin((p.x - p.y) * 900.) * (1. - smoothstep(.0008, .003, pu)); k = mix(k, vec3(.60, .62, .63) * (.82 + .25 * ro) + .35 * pow(saturate(dot(normal, normalize(vViewPosition))), 6.), bd); ru = mix(ru, .38, bd);
      float zi = davanti * step(x, .009) * step(.87, p.y); k = mix(k, mix(vec3(.05), vec3(.55), step(x, .004)), zi); me = zi * .5; float to = davanti * step(abs(p.x + .095), .032) * step(abs(p.y - 1.30), .015); k = mix(k, vec3(.80), to); k = mix(k, vec3(.02, .05, .16), to * step(abs(p.y - 1.30), .005) * step(abs(p.x + .095), .024)); k = mix(k, vec3(.02, .03, .05), orlo); }
    else { float sp = sin((p.x + p.y) * 520. * (1. - 2. * step(.5, fract(p.x * 31.)))) * (1. - smoothstep(.0009, .003, pu)); k = vec3(.042, .046, .060) * (1. + .30 * sp) * (.9 + .2 * gr); ru = .84; // lana spigata antracite
      float e = x - (p.y - 1.09) * .30, lw = .072 * smoothstep(1.09, 1.31, p.y), su = davanti * step(1.09, p.y), go = p.y - (1.368 - e * .32), denti = step(lw - .024, e) * step(abs(go + .004), .0065) * step(e, lw + .002), dentro = su * step(e, lw), fuori = su * (1. - step(e, lw)) * smoothstep(lw + .014, lw, e);
      k *= 1. - .72 * fuori; k *= 1. + .22 * dentro; k = mix(k, k * .22, su * max(denti, step(abs(go), .0013) * step(e, lw))); k *= 1. - .45 * su * step(abs(e - lw + .0035), .0008) * step(e, lw); ru = mix(ru, .72, dentro);
      float ch = davanti * step(p.y, 1.095) * step(abs(p.x + .020), .0015); k *= 1. - .8 * ch; for (int i = 0; i < 2; i++) { vec2 b = vec2(p.x, p.y - (i == 0 ? 1.070 : .955)); float r = length(b), bo = davanti * step(r, .0105); k = mix(k, vec3(.030, .017, .010) * (r > .0085 ? 1.9 : 1.), bo); k = mix(k, vec3(.004), bo * step(length(abs(b) - .0028), .0013)); ru = mix(ru, .32, bo); }
      vec2 ta = vec2(x - .118, p.y - .965); float pat = davanti * step(abs(ta.x), .046) * step(abs(ta.y), .020), bor = davanti * step(abs(ta.x), .0478) * step(abs(ta.y), .0218) * (1. - pat); k *= 1. - .65 * bor; float tsk = davanti * step(abs(p.x - .108), .040) * step(abs(p.y - 1.225), .0055); k *= 1. - .35 * tsk;
      float cd = davanti * step(abs(p.x - .110), .027) * step(abs(p.y - 1.190), .019); k = mix(k, vec3(.78, .76, .70), cd); k = mix(k, vec3(.45, .018, .012), cd * step(1.198, p.y)); k = mix(k, vec3(.03), cd * step(abs(p.y - 1.189), .0022) * step(abs(p.x - .110), .019)); k = mix(k, vec3(.03), cd * step(abs(p.y - 1.180), .0014) * step(abs(p.x - .115), .013)); ru = mix(ru, .28, cd);
      if (man > .5) for (int i = 0; i < 3; i++) { float r = length(vec2(br - .535 + float(i) * .017, p.z + .034)); k = mix(k, vec3(.045, .026, .015), step(r, .0062)); } k = mix(k, k * .4, orlo * (1. - su)); } }
  else if (uVeste < 1.5) { k = mix(vec3(.62, .74, .03), vec3(.30, .33, .05), smoothstep(.45, .8, .5 + .5 * sin(p.y * 17. + p.x * 9.) * sin(p.x * 23. - p.y * 5.)) * .35); // giallo fluo, sporco di turno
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
