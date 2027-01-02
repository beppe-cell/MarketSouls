// Da dove vengono i triangoli di una veduta, personaggi compresi: si toglie una voce alla volta. uso: node tools/test/quote.cjs "x,y,z>x,y,z" ...
const { chromium } = require('playwright'); (async () => {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), p = await (await b.newContext({ viewport: { width: 844, height: 390 }, hasTouch: true, isMobile: true })).newPage();
  await p.goto('http://127.0.0.1:5199/'); await p.waitForFunction(() => window.G?.player && /Timbra/.test(document.body.innerText), null, { timeout: 120000 });
  for (const v of process.argv.slice(2)) console.log(v, await p.evaluate(async v => {
    const [A, B] = v.split('>').map(s => s.split(',').map(Number)), c = G.camera, R = G.renderer, S = G.scene, P0 = c.position.clone(); c.fov = 60; c.updateProjectionMatrix(); c.position.set(...A); c.lookAt(...B); c.updateMatrixWorld(true); G.world.update(0, G.time, G); c.position.set(...A); c.lookAt(...B); c.updateMatrixWorld(true);
    const n = () => { R.info.autoReset = false; R.info.reset(); R.shadowMap.needsUpdate = true; R.render(S, c); return R.info.render.triangles; }, spegni = f => { const L = []; S.traverseVisible(m => { if (f(m)) L.push(m); }); L.forEach(m => m.visible = false); return () => L.forEach(m => m.visible = true); }, o = {};
    n(); o.tutto = n(); const senza = (k, f) => { const r = spegni(f); o[k] = o.tutto - n(); r(); };
    senza('scaffali', m => m.name == 'schiere'); senza('personaggi', m => m.isSkinnedMesh); const s = R.shadowMap.enabled, L = []; S.traverse(m => { if (m.castShadow && m.isMesh) { L.push(m); m.castShadow = false; } }); o.ombre = o.tutto - n(); L.forEach(m => m.castShadow = true);
    for (const k of ['vernice', 'acciaio', 'zinco', 'cartone', 'prodotti', 'legno']) senza(k, m => m.isMesh && !m.isBatchedMesh && !m.isSkinnedMesh && m.name.split('|')[0] == k); o.fitte = (G.world.schiere ?? G.world.arredo?.schiere)?.spese; return JSON.stringify(o);
  }, v)); await b.close(); })();
