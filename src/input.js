// Un solo stato per tocco, tastiera, mouse e gamepad.
import { ipo } from './mate.js';
import { S, px, py } from './schermo.js';
export const I = { mx: 0, my: 0, lx: 0, ly: 0, run: false, block: false, tieni: false, touch: false, on: false, sens: 1, inv: false };
const q = new Map, keys = new Set; let padPrev = [], stick = null, look = null;
export const press = a => q.set(a, performance.now()); // resta valido per un attimo: buffer dei comandi
export const take = (a, ms = 380) => { const t = q.get(a); if (t && performance.now() - t < ms) { q.delete(a); return true; } return false; };
export const flush = () => q.clear();
const KEY = { KeyJ: 'light', Space: 'roll', KeyE: 'use', Enter: 'use', KeyQ: 'lock', Tab: 'weapon', KeyR: 'heal', KeyF: 'heal', Escape: 'pause', KeyP: 'pause', KeyX: 'weapon' };
const show = t => { if (I.touch != t) { I.touch = t; document.body.classList.toggle('touch', t); } };
export function init(cv, onTap) {
  const $ = s => document.querySelector(s), base = $('#stick'), nub = $('#nub'), R = () => base.offsetWidth / 2;
  if (matchMedia('(pointer: coarse)').matches) show(true);
  addEventListener('keydown', e => { if (e.target.tagName == 'INPUT') return; if (e.code == 'Tab' || (e.code == 'Space' && I.on)) e.preventDefault(); if (e.repeat) return; keys.add(e.code); if (e.code.startsWith('Shift')) I.shift = true; show(false); if (KEY[e.code]) press(KEY[e.code]); });
  addEventListener('keyup', e => { keys.delete(e.code); if (e.code.startsWith('Shift')) I.shift = false; });
  addEventListener('blur', () => { keys.clear(); I.shift = I.mb = I.ml = I.tl = false; });
  addEventListener('contextmenu', e => { if (I.on) e.preventDefault(); });
  // mouse
  cv.addEventListener('pointerdown', e => { if (e.pointerType != 'mouse') return; show(false); onTap?.(); if (!I.on) return; if (!document.pointerLockElement) { try { cv.requestPointerLock()?.catch?.(() => {}); } catch {} } if (e.button == 0) { I.ml = true; press('light'); }; if (e.button == 1) press('lock'); if (e.button == 2) I.mb = true; });
  addEventListener('pointerup', e => { if (e.pointerType != 'mouse') return; if (e.button == 2) I.mb = false; if (e.button == 0) I.ml = false; });
  addEventListener('mousemove', e => { if (I.on && document.pointerLockElement) { I.lx += e.movementX * .0024 * I.sens; I.ly += e.movementY * .0022 * I.sens * (I.inv ? -1 : 1); } });
  addEventListener('wheel', e => { if (I.on && Math.abs(e.deltaY) > 20) press('weapon'); }, { passive: true });
  // tocco: meta' sinistra leva, meta' destra visuale
  const pad = $('#pad'); pad.addEventListener('pointerdown', e => { if (e.pointerType == 'mouse') return; show(true); onTap?.(); if (!I.on) return; pad.setPointerCapture(e.pointerId); if (px(e) < S.w * .46 && !stick) { stick = { id: e.pointerId, x: px(e), y: py(e) }; const r = R(), x = Math.max(r + 8, px(e)), y = Math.min(S.h - r - 8, py(e)); stick.x = x; stick.y = y; base.style.transform = `translate(${x - r}px, ${y - r}px)`; base.classList.add('on'); move(e); } else if (!look) look = { id: e.pointerId, x: px(e), y: py(e), t: performance.now(), d: 0 }; e.preventDefault(); });
  const move = e => { if (stick?.id == e.pointerId) { const r = R(), dx = (px(e) - stick.x) / r, dy = (py(e) - stick.y) / r, l = ipo(dx, dy), k = l > 1 ? 1 / l : 1; I.tx = dx * k; I.ty = dy * k; I.trun = l > 1.35; base.classList.toggle('run', I.trun); nub.style.transform = `translate(${dx * k * r * .62}px, ${dy * k * r * .62}px)`; } if (look?.id == e.pointerId) { const dx = px(e) - look.x, dy = py(e) - look.y; look.x = px(e); look.y = py(e); look.d += Math.abs(dx) + Math.abs(dy); const s = 5.2 / Math.max(500, S.w) * I.sens; I.lx += dx * s; I.ly += dy * s * .8 * (I.inv ? -1 : 1); I.flick = dx; } };
  pad.addEventListener('pointermove', move);
  const up = e => { if (stick?.id == e.pointerId) { stick = null; I.tx = I.ty = 0; I.trun = false; base.classList.remove('on', 'run'); nub.style.transform = ''; base.style.transform = ''; } if (look?.id == e.pointerId) look = null; }; pad.addEventListener('pointerup', up); pad.addEventListener('pointercancel', up); pad.addEventListener('lostpointercapture', up);
  document.querySelectorAll('[data-act]').forEach(b => { const a = b.dataset.act; b.addEventListener('pointerdown', e => { e.preventDefault(); e.stopPropagation(); if (e.pointerType != 'mouse') show(true); onTap?.(); b.classList.add('dn'); try { b.setPointerCapture(e.pointerId); } catch {} navigator.vibrate?.(7); if (a == 'block') I.tb = true; else { if (a == 'light') I.tl = true; press(a); } }); const off = () => { b.classList.remove('dn'); if (a == 'block') I.tb = false; if (a == 'light') I.tl = false; }; b.addEventListener('pointerup', off); b.addEventListener('pointercancel', off); b.addEventListener('lostpointercapture', off); });
}
// gamepad nei menu: croce o leva sinistra per spostarsi (tenendo premuto ripete), A conferma, B torna indietro
let menuPrev = '', menuT = 0;
export function menuPad(fa) {
  const g = [...(navigator.getGamepads?.() ?? [])].find(g => g?.connected && g.mapping == 'standard'); if (!g) return; const b = i => g.buttons[i]?.pressed, [x, y] = g.axes, c = b(0) ? 'ok' : b(1) ? 'via' : b(12) || y < -.6 ? 'su' : b(13) || y > .6 ? 'giu' : b(14) || x < -.6 ? 'sx' : b(15) || x > .6 ? 'dx' : '', t = performance.now();
  if (c && fa && (c != menuPrev || (c != 'ok' && c != 'via' && t > menuT))) { menuT = t + (c == menuPrev ? 130 : 420); show(false); fa(c); } menuPrev = c;
}
export function release() { stick = look = null; I.tx = I.ty = 0; I.tb = I.mb = I.ml = I.tl = I.trun = false; const b = document.querySelector('#stick'); b.classList.remove('on', 'run'); b.style.transform = ''; }
export function poll(dt) {
  let x = (keys.has('KeyD') || keys.has('ArrowRight')) - (keys.has('KeyA') || keys.has('ArrowLeft')), y = (keys.has('KeyS') || keys.has('ArrowDown')) - (keys.has('KeyW') || keys.has('ArrowUp')); const l = ipo(x, y); if (l > 1) { x /= l; y /= l; } if (keys.has('AltLeft')) { x *= .45; y *= .45; }
  let run = !!I.shift, block = !!I.mb || keys.has('KeyL') || !!I.tb, tieni = !!I.ml || !!I.tl || keys.has('KeyJ'); if (I.tx || I.ty) { x = I.tx; y = I.ty; run = I.trun; }
  const g = [...(navigator.getGamepads?.() ?? [])].find(g => g?.connected && g.mapping == 'standard'); if (g) { const dz = v => Math.abs(v) < .16 ? 0 : (v - Math.sign(v) * .16) / .84, a = g.axes, b = g.buttons.map(b => b.pressed || b.value > .4); if (dz(a[0]) || dz(a[1])) { x = dz(a[0]); y = dz(a[1]); } I.lx += dz(a[2]) * 2.9 * dt * I.sens; I.ly += dz(a[3]) * 2.1 * dt * I.sens * (I.inv ? -1 : 1); [[0, 'use'], [2, 'heal'], [3, 'weapon'], [5, 'light'], [7, 'light'], [9, 'pause'], [11, 'lock'], [10, 'lock']].forEach(([i, n]) => { if (b[i] && !padPrev[i]) press(n); }); if (b[4] || b[6]) block = true; if (b[5] || b[7]) tieni = true; if (b[1]) I.hold = (I.hold ?? 0) + dt; else { if (padPrev[1] && I.hold < .28) press('roll'); I.hold = 0; } if (I.hold > .28) run = true; if (b.some(v => v)) show(false); padPrev = b; }
  I.mx = x; I.my = y; I.run = run; I.block = block; I.tieni = tieni; // tieni: il tasto del colpo e' ancora giu'
}
