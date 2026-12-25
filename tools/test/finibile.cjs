// Il gioco si avvia e si finisce? Usa i file veri, senza sostituzioni: apre ogni porta con il tasto Usa, abbatte i boss in ordine e arriva ai due finali.
// uso: npx vite --port 5199  poi  node tools/test/finibile.cjs [http://127.0.0.1:5199/]
const { chromium } = require('playwright');
(async () => {
  const t0 = Date.now(), url = process.argv[2] ?? 'http://127.0.0.1:5199/', bad = [], ok = (n, v) => { console.log(v ? 'ok ' : 'NO ', n, Math.round((Date.now() - t0) / 1000) + 's'); if (!v) bad.push(n); };
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await (await b.newContext({ viewport: { width: 640, height: 300 }, hasTouch: true, isMobile: true })).newPage(), err = new Set;
  p.on('pageerror', e => err.add(e.message.slice(0, 200)));
  await p.goto(url); await p.waitForFunction(() => window.G?.ready || /Qualcosa non/.test(document.body.innerText), null, { timeout: 45000 }); ok('avvio', await p.evaluate(() => !!G.ready)); if (bad.length) { console.log(await p.evaluate(() => document.body.innerText.slice(-300))); process.exit(1); }
  await p.getByText('Timbra l').first().tap(); await p.locator('#firma button').tap(); for (let i = 0; i < 25 && await p.evaluate(() => G.mode) != 'play'; i++) { await p.touchscreen.tap(320, 150); await p.waitForTimeout(400); }
  // mentre i nemici si caricano non serve disegnare: col disegno a processore ogni fotogramma costa un secondo. Si riprende subito dopo.
  await p.evaluate(() => { window.disegna = G.renderer.render; G.renderer.render = () => {}; });
  await p.waitForFunction(() => G.foes.some(f => f.key == 'direttore'), null, { timeout: 60000 });
  await p.evaluate(() => { G.renderer.render = disegna; });
  await p.evaluate(async () => { const m = await import('/src/input.js').catch(() => null); window.press = m?.press; window.passo = G.step; G.step = () => {}; window.vai = s => { for (let i = 0; i < s * 30; i++) { G.player.hp = 1e5; passo(1 / 30); } }; });
  const mancano = await p.evaluate(async () => { const D = await import('/src/data.js'), v = new Set(G.foes.map(f => f.key)); return Object.keys(D.FOES).filter(k => !v.has(k)); }); ok('tutti i nemici presenti ' + mancano, !mancano.length);
  const kill = async (k, foto) => { const r = await p.evaluate(k => { const f = G.foes.find(f => f.key == k && !f.dead); if (!f) return 'assente'; G.player.pos.set(f.pos.x + 2.2, 0, f.pos.z); vai(12); const s = f.state; f.hurt(1e6, 999, G.player, true); vai(2); return (f.dead ? 'morto' : 'vivo') + ' ' + s; }, k); ok(k + ' ' + r, /morto/.test(r)); await p.waitForTimeout(4600); await p.evaluate(() => vai(1)); };
  const porta = async (id, x, z) => { const r = await p.evaluate(([id, x, z]) => { G.player.pos.set(x, 0, z); vai(.4); press('use'); vai(1.5); return !!G.world.doors[id].open; }, [id, x, z]); ok('porta ' + id, r); };
  // cella frigorifera: da fuori la porta non si apre, da dentro si'; sul ghiaccio ci si ferma dopo
  const gelo = await p.evaluate(() => { const r = {}; const usa = (x, z) => { G.player.pos.set(x, 0, z); vai(.4); press('use'); vai(1.5); return !!G.world.doors.gelata.open; }; r.fuori = !usa(13.3, 37.5); G.player.pos.set(31, 0, 28); vai(.2); G.player.pos.set(31, 0, 31.5); vai(.4); r.stanza = G.room == 'cella'; r.ghiaccio = G.world.arredo.ghiaccio(24.6, 38.7) && !G.world.arredo.ghiaccio(24.6, 32); r.dentro = usa(16, 37.5); r.cartellino = !G.S.keys.badge; return r; }); for (const k in gelo) ok('cella ' + k, gelo[k]);
  await kill('nando'); ok('chiave', await p.evaluate(() => !!G.S.keys.chiave)); await porta('casse', 0, -13.4);
  await kill('ornella'); ok('badge', await p.evaluate(() => !!G.S.keys.badge)); await porta('badge', -25.5, -23);
  await kill('wanda'); await kill('ivo'); await porta('personale', -32.5, 19);
  await kill('righetti'); ok('nulla osta', await p.evaluate(() => !!G.S.keys.nullaosta)); await porta('direzione', -32.5, -17);
  await kill('direttore'); await p.waitForTimeout(1500);
  for (const [n, i] of [['contratto', 'a'], ['serranda', 'b']]) { const t = await p.evaluate(i => { if (!G.fin?.on) return ''; const [x, z] = G.fin[i]; G.player.pos.set(x + (i == 'a' ? 1.6 : 0), 0, z + (i == 'b' ? 1 : 0)); vai(.5); return document.body.innerText.match(/Firma il contratto|Abbassa la serranda/i)?.[0] ?? ''; }, i); ok('finale ' + n + ': ' + t, t); }
  ok('nessun errore ' + [...err].join(' | '), !err.size); await b.close(); process.exit(bad.length ? 1 : 0);
})();
