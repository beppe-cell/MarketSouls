// Vedute degli ambienti nel gioco vero, senza personaggi. uso: node tools/test/vista.cjs nome "x,y,z>x,y,z:fov" ... ; immagini in tools/test/foto/.
// HUD=1 lascia i comandi; GENTE=1 lascia i personaggi; Q=bassa prova la grafica da telefono; APERTE=1 apre tutte le porte.
const fs = require('fs'), { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const x = await b.newContext({ viewport: { width: 844, height: 390 }, hasTouch: true, isMobile: true, deviceScaleFactor: +(process.env.DPR ?? 1) }), p = await x.newPage(), E = new Set;
  p.on('pageerror', e => E.add('ERRORE ' + e.message.slice(0, 300))); p.on('console', m => { if (m.type() == 'error' && !/404|Failed to load/.test(m.text())) E.add('console ' + m.text().slice(0, 300)); });
  if (process.env.Q) await p.addInitScript(q => localStorage.setItem('marketsouls.opt', JSON.stringify({ vol: .8, sens: 1, q })), process.env.Q);
  await p.goto(process.env.URL ?? 'http://127.0.0.1:5199/'); await p.waitForFunction(() => window.G?.player && /Timbra/.test(document.body.innerText), null, { timeout: 120000 });
  await p.addStyleTag({ content: process.env.HUD ? '' : 'body>*:not(#c):not(:has(#c)),#title,#hud,#menu,#pad,#say{opacity:0!important}' });
  if (process.env.APERTE) await p.evaluate(() => { for (const k in G.world.doors) G.world.setDoor(k, true, true); });
  const [, , nome, ...V] = process.argv; fs.mkdirSync(__dirname + '/foto', { recursive: true }); let i = 0;
  for (const v of V) {
    const [a, r] = v.split('>'), [t, fov] = r.split(':'), A = a.split(',').map(Number), B = t.split(',').map(Number);
    await p.evaluate(async ([A, B, fov, gente]) => {
      const W = await import('/src/world.js').catch(() => null), D = await import('/src/data.js').catch(() => null), c = G.camera; G.vista ??= c.lookAt.bind(c);
      c.lookAt = () => { c.position.set(...A); c.fov = fov; c.updateProjectionMatrix(); G.vista(...B); };
      if (!gente) for (const f of [...G.foes, ...G.npcs]) f.rig && (f.rig.g.visible = false), f.update = () => {};
      const k = W?.roomAt(A[0], A[2]), q = k && D.ROOMS[k]; if (q) { const t = q.like ? D.ROOMS[q.like] : q; Object.defineProperty(G, 'tone', { configurable: true, get: () => t, set() {} }); }
    }, [A, B, +(fov ?? 56), !!process.env.GENTE]);
    await p.waitForTimeout(+(process.env.ATTESA ?? 2600)); const n = await p.evaluate(() => { const r = G.renderer?.info.render; return r ? `${r.calls} chiamate, ${r.triangles} triangoli` : ''; });
    await p.screenshot({ path: `${__dirname}/foto/${nome}_${i}.png` }); console.log(nome + '_' + i++, v, n);
  }
  if (E.size) console.log([...E].join('\n')); await b.close();
})();
