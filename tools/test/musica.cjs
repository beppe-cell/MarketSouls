// Musica: i brani partono con un tocco vero, il ciclo si chiude sovrapponendo coda e inizio, pausa e cambio di tema funzionano, senza file torna il tema sintetizzato: node tools/test/musica.cjs [inizio|muzak|vuoto|boss1|boss2|resto|rotti]
const { chromium } = require('playwright'); (async () => {
  let ko = 0; const ok = (v, t, x = '') => { if (!v) ko++; console.log(v ? 'ok ' : 'KO ', t, x); };
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--autoplay-policy=user-gesture-required'] });
  const apri = async rotti => { const p = await (await b.newContext({ viewport: { width: 200, height: 92 }, hasTouch: true, isMobile: true })).newPage(); p.on('pageerror', e => ok(false, 'errore', e.message.slice(0, 200))); await p.addInitScript(() => localStorage.setItem('marketsouls.opt', JSON.stringify({ vol: .8, sens: 1, q: 'bassa' }))); if (rotti) await p.route('**/musica/*.mp3', r => r.abort()); await p.goto(process.env.URL ?? 'http://127.0.0.1:5199/'); await p.waitForFunction(() => window.G?.ready && (G.prova.salta = 1), null, { timeout: 80000 }); await p.evaluate(async () => { window.A = await import('/src/audio.js'); }); await p.touchscreen.tap(150, 70); return p; };
  const cosa = process.argv[2], fa = k => !cosa || cosa == k;
  const st = p => p.evaluate(() => A.statoMusica()), att = (p, ms) => p.waitForTimeout(ms);
  const p = cosa != 'rotti' && await apri(false); let s; if (p) { await att(p, 2500); s = await st(p); ok(s.brano == 'titolo' && !s.fermo && s.t > .2, 'il titolo parte al primo tocco', JSON.stringify(s));
  for (const m of ['muzak', 'vuoto', 'boss1', 'boss2'].filter(fa)) {
    await p.evaluate(m => A.music(m), m); await att(p, 2200); s = await st(p); ok(s.brano == m && !s.fermo && s.t > .2, m + ' parte', s.t.toFixed(1)); ok(s.lettori.filter(l => !l[1]).length <= 2, m + ' al massimo due lettori insieme');
    await p.evaluate(g => A.statoMusica().salta(g - 2.5), s.giro); const T = []; for (let i = 0; i < 28; i++) { await att(p, 200); const q = await st(p); T.push(q); }
    const f = T.at(-1), buco = T.filter(q => q.lettori.every(l => l[1])).length; ok(f.brano == m && !f.fermo && f.t > .3 && f.t < 6, m + ' ricomincia dal principio', f.t.toFixed(1) + ' s'); ok(!buco, m + ' nessun silenzio al giro'); const somma = T.map(q => q.lettori.reduce((a, l) => a + (l[1] ? 0 : l[2]), 0)); ok(Math.min(...somma.slice(5)) > .6, m + ' volume pieno al giro', Math.min(...somma.slice(5)).toFixed(2));
  }
  if (fa('resto')) { await p.evaluate(() => A.music('boss2')); await att(p, 2200); await p.evaluate(() => A.pause(true)); await att(p, 400); const a = await st(p); await att(p, 900); s = await st(p); ok(s.fermo && Math.abs(s.t - a.t) < .05, 'in pausa si ferma'); await p.evaluate(() => A.pause(false)); await att(p, 900); s = await st(p); ok(!s.fermo && s.t > a.t + .2, 'riprende dal punto', (s.t - a.t).toFixed(1));
  await p.evaluate(() => { for (const m of ['vuoto', 'boss1', 'boss2', 'muzak', 'vuoto']) A.music(m); }); await att(p, 4000); s = await st(p); ok(s.brano == 'vuoto' && !s.fermo && s.lettori.filter(l => !l[1]).length == 1, 'cambi a raffica: resta un solo brano', JSON.stringify(s.lettori));
  await p.evaluate(() => A.music('fine')); await att(p, 1500); s = await st(p); ok(s.brano == 'fine' && !s.fermo, 'finale parte'); } }
  if (fa('rotti')) {
  const q = await apri(true); await att(q, 2500); s = await st(q); ok(s.brano == null && s.tema == 'titolo', 'senza file torna il tema sintetizzato', JSON.stringify(s.lettori)); }
  await b.close(); console.log(ko ? ko + ' KO' : 'tutto a posto'); process.exit(ko ? 1 : 0);
})().catch(e => { console.log('KO', e.message); process.exit(1); });
