// Immagini compresse sulla scheda grafica: si scaricano come WebP (piccole da scaricare), ma in memoria diventano ASTC 4x4, un quarto dello spazio e meno traffico a ogni lettura. Lo fa la scheda stessa, senza passare dal processore.
// Formato: blocchi 4x4, una sola coppia di colori. Senza trasparenza: colori a 8 bit e pesi a 3 bit (modo 0x53, CEM 8). Con: colori a 8 bit e pesi a 2 bit (modo 0x42, CEM 12).
// Riferimenti: specifica Khronos Data Format, capitolo ASTC; github.com/niepp/astc_encoder; github.com/unitycoder/UnityAstcGpuEncoder.
const VS = `#version 300 es
void main() { gl_Position = vec4(vec2((gl_VertexID << 1) & 2, gl_VertexID & 2) * 2. - 1., 0., 1.); }`;
const FS = `#version 300 es
precision highp float; precision highp int; precision highp sampler2D;
uniform sampler2D t; uniform int lv; uniform ivec2 dim; uniform bool srgb, alfa; out uvec4 o;
vec4 c[16];
uvec4 q8(vec4 v) { return uvec4(clamp(floor(v + .5), 0., 255.)); }
void main() {
  ivec2 b = ivec2(gl_FragCoord.xy) * 4; vec4 m = vec4(0.), lo = vec4(1e3), hi = vec4(-1e3);
  for (int i = 0; i < 16; i++) { vec4 v = texelFetch(t, min(b + ivec2(i & 3, i >> 2), dim - 1), lv); if (srgb) v.rgb = mix(v.rgb * 12.92, 1.055 * pow(max(v.rgb, 1e-5), vec3(1. / 2.4)) - .055, step(vec3(.0031308), v.rgb)); if (!alfa) v.a = 1.; v *= 255.; c[i] = v; m += v; lo = min(lo, v); hi = max(hi, v); }
  m /= 16.; vec4 ax = hi - lo; mat4 K = mat4(0.); for (int i = 0; i < 16; i++) { vec4 d = c[i] - m; K += outerProduct(d, d); }
  // il segno di partenza dell'asse conta: si parte dalla riga piu' forte della covarianza
  { float k = max(max(K[0][0], K[1][1]), max(K[2][2], K[3][3])); ax = k == K[0][0] ? K[0] : k == K[1][1] ? K[1] : k == K[2][2] ? K[2] : K[3]; }
  for (int i = 0; i < 5; i++) { float l = max(max(abs(ax.x), abs(ax.y)), max(abs(ax.z), abs(ax.w))); if (l < 1e-6) break; ax = K * (ax / l); } float l = length(ax); ax = l < 1e-6 ? vec4(.5) : ax / l;
  float a0 = 1e9, a1 = -1e9; for (int i = 0; i < 16; i++) { float d = dot(c[i] - m, ax); a0 = min(a0, d); a1 = max(a1, d); }
  vec4 e0 = clamp(m + ax * a0, 0., 255.), e1 = clamp(m + ax * a1, 0., 255.); float Q = alfa ? 3. : 7.;
  for (int g = 0; g < 2; g++) { // due giri di minimi quadrati: gli estremi si aggiustano sui pesi arrotondati
    vec4 d = e1 - e0; float dd = dot(d, d); if (dd < .5) break; float A = 0., B = 0., C = 0.; vec4 X = vec4(0.), Y = vec4(0.);
    for (int i = 0; i < 16; i++) { float w = floor(clamp(dot(c[i] - e0, d) / dd, 0., 1.) * Q + .5) / Q; A += (1. - w) * (1. - w); B += w * (1. - w); C += w * w; X += c[i] * (1. - w); Y += c[i] * w; }
    float D = A * C - B * B; if (abs(D) < 1e-3) break; e0 = clamp((X * C - Y * B) / D, 0., 255.); e1 = clamp((Y * A - X * B) / D, 0., 255.); }
  uvec4 u0 = q8(e0), u1 = q8(e1); if (u1.r + u1.g + u1.b < u0.r + u0.g + u0.b) { uvec4 s = u0; u0 = u1; u1 = s; } // l'ordine inverso vorrebbe dire "contrazione del blu"
  vec4 p = vec4(u0), d = vec4(u1) - p; float dd = max(dot(d, d), 1e-3); int nb = alfa ? 2 : 3; o = uvec4(0u);
  for (int i = 0; i < 16; i++) { uint w = uint(floor(clamp(dot(c[i] - p, d) / dd, 0., 1.) * Q + .5)); for (int k = 0; k < nb; k++) if (((w >> k) & 1u) != 0u) { int s = 127 - (i * nb + k); if (s >= 96) o.w |= 1u << (s - 96); else o.z |= 1u << (s - 64); } }
  o.x = (alfa ? 0x18042u : 0x10053u) | u0.r << 17 | u1.r << 25; o.y = u1.r >> 7 | u0.g << 1 | u1.g << 9 | u0.b << 17 | u1.b << 25; o.z |= u1.b >> 7; if (alfa) o.z |= u0.a << 1 | u1.a << 9;
}`;
const FILTRI = { 1000: 10497, 1001: 33071, 1002: 33648, 1003: 9728, 1004: 9984, 1005: 9986, 1006: 9729, 1007: 9985, 1008: 9987 }; // da three.js a WebGL
export class Compatta {
  constructor(R) {
    this.R = R; const gl = this.gl = R.getContext(); this.fatte = 0; this.risparmio = 0; this.per = new WeakMap; this.x = gl.getExtension('WEBGL_compressed_texture_astc'); if (!this.x || !gl.texStorage2D) return;
    try { const sh = (k, s) => { const q = gl.createShader(k); gl.shaderSource(q, s); gl.compileShader(q); return q; }, p = this.p = gl.createProgram(); gl.attachShader(p, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(p, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(p)); this.u = {}; for (const k of ['t', 'lv', 'dim', 'srgb', 'alfa']) this.u[k] = gl.getUniformLocation(p, k); this.va = gl.createVertexArray(); this.fb = gl.createFramebuffer(); this.pbo = gl.createBuffer(); this.buona = this.prova(); } catch (e) { console.warn('compatta', e.message); } finally { R.resetState(); }
  }
  bersaglio(w, h) { const gl = this.gl; if (this.bw >= w && this.bh >= h) return; if (this.tb) gl.deleteTexture(this.tb); this.bw = Math.max(w, this.bw ?? 0); this.bh = Math.max(h, this.bh ?? 0); this.tb = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, this.tb); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.RGBA32UI, this.bw, this.bh); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST); gl.bindFramebuffer(gl.FRAMEBUFFER, this.fb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, this.tb, 0); if (gl.checkFramebufferStatus(gl.FRAMEBUFFER) != gl.FRAMEBUFFER_COMPLETE) throw Error('bersaglio'); }
  // da: immagine gia' sulla scheda, con le sue riduzioni. Rende la compressa, con gli stessi filtri.
  stringi(da, w, h, n, srgb, alfa, t) {
    const gl = this.gl, L = []; let tot = 0; for (let i = 0; i < n; i++) { const a = Math.max(1, w >> i), b = Math.max(1, h >> i), x = (a + 3) >> 2, y = (b + 3) >> 2; L.push([a, b, x, y, tot]); tot += x * y * 16; }
    for (const c of [gl.BLEND, gl.DEPTH_TEST, gl.SCISSOR_TEST, gl.STENCIL_TEST, gl.CULL_FACE, gl.RASTERIZER_DISCARD, gl.SAMPLE_ALPHA_TO_COVERAGE]) gl.disable(c); gl.colorMask(true, true, true, true); gl.activeTexture(gl.TEXTURE0); this.bersaglio(L[0][2], L[0][3]); gl.useProgram(this.p); gl.bindVertexArray(this.va); gl.bindFramebuffer(gl.FRAMEBUFFER, this.fb); gl.bindTexture(gl.TEXTURE_2D, da); gl.uniform1i(this.u.t, 0); gl.uniform1i(this.u.srgb, srgb ? 1 : 0); gl.uniform1i(this.u.alfa, alfa ? 1 : 0);
    const P = [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER, gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T], V = t ? [FILTRI[t.minFilter], FILTRI[t.magFilter], FILTRI[t.wrapS], FILTRI[t.wrapT]] : P.map(q => gl.getTexParameter(gl.TEXTURE_2D, q)), an = this.R.extensions.get('EXT_texture_filter_anisotropic'), va = !an ? 0 : t ? Math.min(t.anisotropy, this.R.capabilities.getMaxAnisotropy()) : gl.getTexParameter(gl.TEXTURE_2D, an.TEXTURE_MAX_ANISOTROPY_EXT); // chiesti alla scheda, i filtri fermano il gioco finche' non ha finito tutto il resto
    gl.pixelStorei(gl.PACK_ALIGNMENT, 4); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, this.pbo); if ((this.cap ?? 0) < tot) { gl.bufferData(gl.PIXEL_PACK_BUFFER, tot, gl.STREAM_COPY); this.cap = tot; }
    L.forEach(([a, b, x, y, o], i) => { gl.viewport(0, 0, x, y); gl.uniform1i(this.u.lv, i); gl.uniform2i(this.u.dim, a, b); gl.drawArrays(gl.TRIANGLES, 0, 3); gl.readPixels(0, 0, x, y, gl.RGBA_INTEGER, gl.UNSIGNED_INT, o); }); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, null);
    const f = srgb ? this.x.COMPRESSED_SRGB8_ALPHA8_ASTC_4x4_KHR : this.x.COMPRESSED_RGBA_ASTC_4x4_KHR, su = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, su); gl.texStorage2D(gl.TEXTURE_2D, n, f, w, h); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.bindBuffer(gl.PIXEL_UNPACK_BUFFER, this.pbo); L.forEach(([a, b, x, y, o], i) => gl.compressedTexSubImage2D(gl.TEXTURE_2D, i, 0, 0, a, b, f, x * y * 16, o)); gl.bindBuffer(gl.PIXEL_UNPACK_BUFFER, null);
    P.forEach((q, i) => gl.texParameteri(gl.TEXTURE_2D, q, V[i])); if (va) gl.texParameterf(gl.TEXTURE_2D, an.TEXTURE_MAX_ANISOTROPY_EXT, va); return su;
  }
  riposa() { const gl = this.gl; if (!this.tb) return; gl.deleteTexture(this.tb); gl.deleteBuffer(this.pbo); this.tb = null; this.pbo = gl.createBuffer(); this.bw = this.bh = this.cap = 0; } // finito l'avvio il banco grande non serve piu'
  // Prima di fidarsi: un'immagine nota va e torna. Se la scheda o il browser sbagliano, si resta alle immagini normali.
  prova() {
    const gl = this.gl, N = 32, D = [N, N / 2].map(n => { const d = new Uint8Array(n * n * 4); for (let i = 0; i < n * n; i++) d.set(n == N ? [(i % n) * 8, (i / n | 0) * 8, 128, 255] : [40, 255 - (i % n) * 8, 60 + (i / n | 0) * 8, 255], i * 4); return d; }); // due misure diverse: si controlla anche che ognuna finisca al suo posto
    while (gl.getError()); const a = gl.createTexture(); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, a); gl.texStorage2D(gl.TEXTURE_2D, 2, gl.RGBA8, N, N); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.bindBuffer(gl.PIXEL_UNPACK_BUFFER, null); D.forEach((d, i) => gl.texSubImage2D(gl.TEXTURE_2D, i, 0, 0, N >> i, N >> i, gl.RGBA, gl.UNSIGNED_BYTE, d)); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST_MIPMAP_NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST);
    const c = this.stringi(a, N, N, 2, false, false), p = gl.createProgram(), sh = (k, s) => { const q = gl.createShader(k); gl.shaderSource(q, s); gl.compileShader(q); gl.attachShader(p, q); }; sh(gl.VERTEX_SHADER, VS); sh(gl.FRAGMENT_SHADER, '#version 300 es\nprecision highp float; uniform sampler2D t; uniform int l; out vec4 o; void main() { o = texelFetch(t, ivec2(gl_FragCoord.xy), l); }'); gl.linkProgram(p);
    const r = gl.createTexture(), fb = gl.createFramebuffer(); gl.bindTexture(gl.TEXTURE_2D, r); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.RGBA8, N, N); gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, r, 0); gl.bindTexture(gl.TEXTURE_2D, c); gl.useProgram(p); let m = 0; D.forEach((d, l) => { const n = N >> l, e = new Uint8Array(n * n * 4); gl.viewport(0, 0, n, n); gl.uniform1i(gl.getUniformLocation(p, 'l'), l); gl.drawArrays(gl.TRIANGLES, 0, 3); gl.readPixels(0, 0, n, n, gl.RGBA, gl.UNSIGNED_BYTE, e); for (let i = 0; i < d.length; i++) m = Math.max(m, Math.abs(d[i] - e[i])); });
    const er = gl.getError(); for (const q of [a, c, r]) gl.deleteTexture(q); gl.deleteFramebuffer(fb); gl.deleteProgram(p); this.scarto = m; if (m > 26 || er) throw Error(`prova fallita: scarto ${m}, errore ${er}`); return true;
  }
  // t: immagine di three gia' caricata. Three continua a crederla la stessa.
  applica(t, alfa) {
    const q = this.R.properties.get(t); if (!this.buona || !q.__webglTexture || q.compatta || t.isDataTexture || t.isRenderTargetTexture || t.isCubeTexture) return; const [w, h] = t.userData.lati ?? [t.image?.width, t.image?.height], P = this.per.get(t.source) ?? {}, gia = P[q.__cacheKey]; if (gia && !this.gl.isTexture(q.__webglTexture)) { q.__webglTexture = gia; q.compatta = true; return; } if (!(w >= 256 && h >= 128)) return; const gl = this.gl, n = t.generateMipmaps && t.minFilter > 1005 ? Math.floor(Math.log2(Math.max(w, h))) + 1 : 1;
    let c; try { c = this.stringi(q.__webglTexture, w, h, n, t.colorSpace == 'srgb', alfa, t); } catch (e) { this.buona = false; console.warn('compatta', e.message); } this.R.resetState(); if (!c) return; gl.deleteTexture(q.__webglTexture); q.__webglTexture = c; q.compatta = true; P[q.__cacheKey] = c; this.per.set(t.source, P); /* chi ha la stessa immagine con gli stessi filtri riceve questa, non quella cancellata */ this.fatte++; this.risparmio += w * h * (n > 1 ? 4 : 3);
  }
}
