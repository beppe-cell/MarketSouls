// Tutto sintetizzato: niente file audio.
let C, out, mus, sfx, noiseBuf, cur, timer;
export const vol = { master: .8 };
export function unlock() {
  if (C) { if (C.state != 'running') C.resume().catch(() => {}); return; }
  const AC = window.AudioContext || window.webkitAudioContext; if (!AC) return;
  try { C = new AC(); } catch { return; }
  const cp = C.createDynamicsCompressor(); out = C.createGain(); out.gain.value = vol.master; out.connect(cp); cp.connect(C.destination);
  sfx = C.createGain(); mus = C.createGain(); mus.gain.value = .5; sfx.connect(out);
  // riverbero da capannone
  const len = C.sampleRate * 1.9, ir = C.createBuffer(2, len, C.sampleRate); for (let c = 0; c < 2; c++) { const d = ir.getChannelData(c); for (let i = 0; i < len; i++) d[i] = (Math.random() * 2 - 1) * (1 - i / len) ** 3.2; }
  const rv = C.createConvolver(); rv.buffer = ir; const wet = C.createGain(); wet.gain.value = .3; sfx.connect(rv); mus.connect(rv); rv.connect(wet); wet.connect(out); mus.connect(out);
  noiseBuf = C.createBuffer(1, C.sampleRate, C.sampleRate); const d = noiseBuf.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
  if (cur) { const m = cur; cur = null; music(m); }
}
export function setVol(v) { vol.master = v; if (out) out.gain.value = v; }
export function pause(p) { if (C) (p ? C.suspend() : C.resume()).catch(() => {}); }
function tone(f, t0, d, g = .2, type = 'sine', f2, dst = sfx) { const o = C.createOscillator(), a = C.createGain(); o.type = type; o.frequency.setValueAtTime(f, t0); if (f2) o.frequency.exponentialRampToValueAtTime(f2, t0 + d); a.gain.setValueAtTime(0, t0); a.gain.linearRampToValueAtTime(g, t0 + .006); a.gain.exponentialRampToValueAtTime(.0008, t0 + d); o.connect(a); a.connect(dst); o.start(t0); o.stop(t0 + d + .05); }
function hiss(t0, d, g, f = 1200, q = .8, type = 'bandpass', f2, dst = sfx) { const s = C.createBufferSource(), b = C.createBiquadFilter(), a = C.createGain(); s.buffer = noiseBuf; s.loop = true; b.type = type; b.Q.value = q; b.frequency.setValueAtTime(f, t0); if (f2) b.frequency.exponentialRampToValueAtTime(f2, t0 + d); a.gain.setValueAtTime(0, t0); a.gain.linearRampToValueAtTime(g, t0 + Math.min(.02, d * .3)); a.gain.exponentialRampToValueAtTime(.0008, t0 + d); s.connect(b); b.connect(a); a.connect(dst); s.start(t0, Math.random()); s.stop(t0 + d + .05); }
const R = (a, b) => a + Math.random() * (b - a);
const FX = {
  catena: t => { for (let i = 0; i < 4; i++) tone(R(1500, 2900), t + i * R(.03, .07), .08, .035, 'square'); tone(R(240, 330), t, .22, .06, 'triangle', 180); }, carne: t => { hiss(t, .10, .5, 420, .7); tone(R(80, 100), t, .16, .45, 'triangle', 48); FX.catena(t + .05); }, scivola: t => hiss(t, .32, .10, 3200, 2.5, 'bandpass', 900),
  swing: t => hiss(t, .22, .22, R(500, 700), 1.2, 'bandpass', 2300), heavy: t => { hiss(t, .34, .32, 280, 1.1, 'bandpass', 1500); },
  hit: t => { hiss(t, .10, .55, R(900, 1300), .6); tone(R(120, 150), t, .16, .5, 'triangle', 45); }, crit: t => { FX.hit(t); tone(70, t, .5, .6, 'sine', 32); hiss(t, .35, .3, 3000, 2, 'bandpass', 500); },
  hurt: t => { hiss(t, .14, .5, 600, .7); tone(95, t, .28, .55, 'sawtooth', 40); }, block: t => { for (const f of [820, 1370, 2210]) tone(f * R(.97, 1.03), t, .16, .11, 'square'); hiss(t, .08, .4, 2400, .5); }, break: t => { FX.block(t); hiss(t, .5, .4, 1500, .5, 'bandpass', 250); },
  step: t => hiss(t, .055, .055, R(260, 420), 1.3), roll: t => hiss(t, .36, .15, 420, .7, 'bandpass', 190), sip: t => { hiss(t, .4, .10, 2600, 3, 'bandpass', 1300); tone(420, t + .45, .35, .12, 'sine', 760); },
  stamp: t => { tone(88, t, .7, .9, 'sine', 26); hiss(t, .4, .7, 420, .5, 'lowpass', 90); tone(240, t, .08, .4, 'square', 90); }, throw: t => hiss(t, .18, .16, 1400, 1.5, 'bandpass', 2600), coin: t => { tone(2400, t, .18, .08, 'square'); tone(3150, t + .03, .22, .06, 'square'); },
  clock: t => { tone(190, t, .09, .4, 'square', 120); hiss(t, .06, .4, 1800); tone(1320, t + .16, 1.3, .22, 'sine'); tone(1980, t + .16, .9, .09, 'sine'); }, pick: t => [660, 880, 1320].forEach((f, i) => tone(f, t + i * .07, .4, .12, 'triangle')), ui: t => tone(740, t, .06, .06, 'triangle'), neon: t => { tone(100, t, .10, .05, 'sawtooth', 98); hiss(t, .05, .07, 5200, 3); }, no: t => { tone(170, t, .14, .15, 'square'); tone(140, t + .12, .2, .15, 'square'); },
  level: t => [392, 523, 659, 784].forEach((f, i) => tone(f, t + i * .09, .9, .12, 'triangle')), chime: t => [784, 659, 523].forEach((f, i) => tone(f, t + i * .34, 1.3, .10, 'sine')), door: t => { hiss(t, 1.5, .28, 240, 1.2, 'bandpass', 520); for (let i = 0; i < 11; i++) tone(R(90, 150), t + i * .13, .06, .12, 'square'); },
  die: t => { [196, 185, 147, 98].forEach((f, i) => tone(f, t + i * .42, 2.2, .20, 'sawtooth')); tone(49, t, 3.4, .4, 'sine'); }, win: t => [[196, 294, 392], [220, 330, 440], [262, 392, 523, 659]].forEach((c, i) => c.forEach(f => tone(f, t + i * .55, 2.6, .10, 'triangle'))), roar: t => { tone(82, t, 1.1, .5, 'sawtooth', 48); tone(87, t, 1.1, .4, 'sawtooth', 44); hiss(t, 1, .3, 480, 1.4, 'bandpass', 210); }, cart: t => { hiss(t, .5, .2, 3200, 2.5); for (let i = 0; i < 6; i++) tone(R(1800, 3000), t + i * .07, .04, .05, 'square'); }, moan: t => { const f = R(95, 135); tone(f, t, .9, .10, 'sawtooth', f * .7); tone(f * 1.51, t, .8, .04, 'triangle', f); },
};
export function play(n, dist = 0) { if (!C || C.state != 'running') return; const k = Math.max(0, 1 - dist / 24); if (k < .05) return; if (dist < 1) return FX[n]?.(C.currentTime + .001); const g = C.createGain(); g.gain.value = k * k; g.connect(sfx); const o = sfx; sfx = g; FX[n]?.(C.currentTime + .001); sfx = o; setTimeout(() => g.disconnect(), 5000); }
// Musica: muzak scordata, silenzio inquieto, due temi da boss.
const S = { bpm: { muzak: 92, vuoto: 50, boss1: 126, boss2: 104, fine: 66 } };
const mt = n => 440 * 2 ** ((n - 69) / 12);
let step = 0, next = 0;
function sched() {
  if (!C || !cur || C.state != 'running') return; if (next < C.currentTime) next = C.currentTime + .05; const d = 60 / S.bpm[cur] / 2;
  while (next < C.currentTime + .35) {
    const t = next, b = step % 16, bar = Math.floor(step / 16) % 4, det = 1 + .012 * Math.sin(step * .21), n = (m, l, g, w = 'triangle') => tone(mt(m) * det, t, l, g, w, 0, mus);
    if (cur == 'muzak') { const ch = [[48, 64, 67, 71], [45, 60, 64, 67], [50, 60, 65, 69], [43, 59, 65, 69]][bar]; if (b % 8 == 0) n(ch[0], .9, .16); if (b % 8 == 4) n(ch[0] + 7, .6, .11); if (b % 4 == 2) ch.slice(1).forEach(m => n(m, .34, .032, 'sine')); const ml = [76, , 79, , 83, 81, 79, , 76, , 74, , 72, , , ,][b]; if (ml && (bar % 2 == 0 || b < 6)) n(ml + (bar == 2 ? 2 : 0), .55, .045, 'sine'); }
    if (cur == 'vuoto') { if (b == 0) { n([33, 31, 34, 32][bar], 5, .20, 'sine'); n([45, 46, 45, 44][bar], 5, .04, 'sawtooth'); } if (b == 9 && Math.random() < .6) n([72, 71, 75, 68][bar], 2.4, .022, 'sine'); }
    if (cur == 'boss1') { const r = [38, 38, 41, 37][bar]; if (b % 2 == 0) n(r + (b % 8 == 6 ? 12 : 0), .20, .22, 'sawtooth'); if (b % 8 == 0) hiss(t, .09, .30, 160, .7, 'lowpass', 60, mus); if (b % 8 == 4) hiss(t, .10, .13, 1900, .7, 'bandpass', 900, mus); const a = [62, 65, 69, 68, 74, 69, 65, 61][Math.floor(b / 2)]; if (b % 2 == 0) n(a + (bar == 2 ? 3 : 0), .3, .055, 'square'); if (b == 0) [r + 24, r + 27, r + 31].forEach(m => n(m, 1.8, .035, 'sawtooth')); }
    if (cur == 'boss2') { const r = [36, 32, 34, 31][bar]; if ([0, 3, 6, 8, 11, 14].includes(b)) n(r, .28, .26, 'sawtooth'); if (b % 8 == 0) { tone(110, t, .3, .5, 'sine', 34, mus); } if (b % 8 == 4) hiss(t, .18, .2, 900, .6, 'bandpass', 300, mus); if (b % 8 == 0) [r + 24, r + 27, r + 31, r + 36].forEach(m => n(m, 1.4, .045, 'sawtooth')); const a = [75, , 74, , 72, , 71, 72, 67, , 68, , 71, , 74, ,][b]; if (a) n(a - (bar % 2 ? 4 : 0), .42, .06, 'square'); }
    if (cur == 'fine') { const ch = [[41, 60, 65, 69], [48, 60, 64, 67], [43, 59, 62, 67], [45, 60, 64, 69]][bar]; if (b == 0) n(ch[0], 3.4, .18, 'sine'); if (b % 2 == 0) n(ch[1 + (b / 2) % 3] + (b > 8 ? 12 : 0), 1.5, .05, 'triangle'); }
    step++; next += d;
  }
}
export function music(m) { if (cur == m) return; cur = m; step = 0; next = 0; if (!timer) timer = setInterval(sched, 90); if (mus && C) { mus.gain.cancelScheduledValues(C.currentTime); mus.gain.setValueAtTime(.0, C.currentTime); mus.gain.linearRampToValueAtTime(m == 'muzak' ? .42 : .6, C.currentTime + 1.6); } }
