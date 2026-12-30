// Ombre calcolate dei personaggi: niente mappa, un quadrato a terra per ciascuno e l'ombra di una capsula in piedi ricavata nel punto (come le capsule shadows di Unreal, in piccolo).
// Da vicino sono solo il contatto dei piedi, sotto l'ombra vera; dove quella finisce prendono il suo posto, piu' larghe e sfumate. Una chiamata sola per tutti.
import * as T from 'three';
import { ipo } from './mate.js';
const M = new T.Matrix4, L = new T.Vector3;
export class Ombre {
  constructor(scene, n) {
    const g = new T.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), m = this.m = new T.ShaderMaterial({ transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2, blending: T.CustomBlending, blendSrc: T.ZeroFactor, blendDst: T.SrcColorFactor, blendSrcAlpha: T.ZeroFactor, blendDstAlpha: T.OneFactor, uniforms: { uVerso: { value: new T.Vector2 }, uNebbia: { value: .042 } },
      vertexShader: 'attribute vec2 k; varying vec2 vP, vK; varying float vD; void main() { vK = k; vec4 q = modelMatrix * instanceMatrix * vec4(position, 1.); vP = position.xz * 3.4; vec4 v = viewMatrix * q; vD = -v.z; gl_Position = projectionMatrix * v; }',
      // k.x quanto e' lontana (0 contatto, 1 ombra intera), k.y forza
      fragmentShader: 'varying vec2 vP, vK; varying float vD; uniform vec2 uVerso; uniform float uNebbia; void main() { float t = clamp(dot(vP, uVerso) / max(dot(uVerso, uVerso), 1e-4), 0., 1.), d = length(vP - uVerso * t), r = mix(.26, .52, t); float corpo = (1. - smoothstep(r * .25, r * 1.45, d)) * mix(.62, .30, t), piede = (1. - smoothstep(.05, .46, length(vP))) * .42, a = mix(piede, max(corpo, piede), vK.x) * vK.y; float n = vD * uNebbia; a *= exp(-n * n); gl_FragColor = vec4(vec3(1. - a), 1.); }' });
    const o = this.o = new T.InstancedMesh(g, m, n); o.geometry.setAttribute('k', this.k = new T.InstancedBufferAttribute(new Float32Array(n * 2), 2)); o.frustumCulled = false; o.renderOrder = 2; o.count = 0; o.name = 'ombre'; this.n = n; scene.add(o);
  }
  update(gruppi, da, raggio, sole, stanza) {
    L.copy(sole.position).sub(sole.target.position); const q = Math.min(1.1, 1.5 / Math.max(.5, L.y)); this.m.uniforms.uVerso.value.set(-L.x * q, -L.z * q); this.m.uniforms.uNebbia.value = stanza?.nebbia ?? .042; let i = 0;
    for (const G_ of gruppi) for (const f of G_) { const r = f?.rig; if (!r || !r.g.visible || i >= this.n) continue; const p = r.g.position, s = r.scale ?? 1, d = Math.max(Math.abs(p.x - da.x), Math.abs(p.z - da.z)), giu = f.dead ? .55 : 1, l = Math.min(1, Math.max(0, (d - raggio * .68) / (raggio * .3))); M.makeScale(3.4 * s, 1, 3.4 * s).setPosition(p.x, p.y + .014, p.z); this.o.setMatrixAt(i, M); this.k.setXY(i++, l, giu); }
    if (!(this.o.visible = i > 0)) return; this.o.count = i; this.o.instanceMatrix.needsUpdate = this.k.needsUpdate = true;
  }
}
