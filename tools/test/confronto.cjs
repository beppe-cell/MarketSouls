// Stessa inquadratura con e senza atmosfera, affiancate. uso: node tools/test/confronto.cjs nome "x,y,z>x,y,z:fov" ...; immagini in tools/test/foto/.
const fs = require('fs'), { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), p = await (await b.newContext({ viewport: { width: 844, height: 390 } })).newPage(), E = new Set;
  p.on('pageerror', e => E.add('ERRORE ' + e.message.slice(0, 400))); p.on('console', m => { if (m.type() == 'error' && !/404|Failed to load/.test(m.text())) E.add('console ' + m.text().slice(0, 900)); });
  p.on('response', r => { if (r.status() >= 500) { console.log('NON SI COMPILA', r.url()); process.exit(1); } });
  await p.goto(process.env.URL ?? 'http://127.0.0.1:5199/'); await p.waitForFunction(() => window.G?.player && /Timbra/.test(document.body.innerText), null, { timeout: 120000 }); await p.addStyleTag({ content: '#title,#hud,#menu,#pad,#say{opacity:0!important}' });
  await p.evaluate(() => { for (const k in G.world.doors) G.world.setDoor(k, true, true); window.requestAnimationFrame = () => 0; }); const [, , nome, ...V] = process.argv; fs.mkdirSync(__dirname + '/foto', { recursive: true }); let i = 0;
  for (const v of V) { const [a, r] = v.split('>'), [t, fov] = r.split(':');
    const [u, n] = await p.evaluate(async ([A, B, fov]) => { const D = await import('/src/data.js'), W = await import('/src/world.js'), c = G.camera, q = D.ROOMS[W.roomAt(A[0], A[2])], t = q.like ? D.ROOMS[q.like] : q, el = document.querySelector('#c'), out = document.createElement('canvas'), g = out.getContext('2d'); for (const f of G.foes) f.rig.g.visible = Math.hypot(f.pos.x - A[0], f.pos.z - A[2]) < 14; out.width = el.width; out.height = el.height * 2; c.position.set(...A); c.fov = fov; c.updateProjectionMatrix(); c.lookAt(...B); c.updateMatrixWorld(); G.quadro = null; G.mode = 'title'; G.inquadra(t); const n = []; for (const k of [0, 1]) { document.body.classList.toggle('atm', !!k); for (let j = 0; j < (k ? 2 : 1); j++) G.disegna(!!k); n.push(G.renderer.info.render.calls); g.drawImage(el, 0, el.height * k); } return [out.toDataURL('image/png'), n]; }, [a.split(',').map(Number), t.split(',').map(Number), +(fov ?? 56)]);
    fs.writeFileSync(`${__dirname}/foto/${nome}_${i}.png`, Buffer.from(u.split(',')[1], 'base64')); console.log(nome + '_' + i++, v, n.join(' / ')); }
  if (E.size) console.log([...E].join('\n')); await b.close();
})();
