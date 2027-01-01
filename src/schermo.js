// Il gioco e' sempre orizzontale. Se il telefono resta o torna in verticale (blocco rotazione, telefono inclinato) la pagina intera ruota di un quarto, nel verso in cui lo si teneva: l'immagine non si muove rispetto alle mani.
// Misure e tocchi passano da qui; nei fogli di stile --vw e --vh stanno al posto di vw e vh.
const tocco = matchMedia('(pointer: coarse)'), V = window.visualViewport;
export const S = { w: innerWidth, h: innerHeight, gira: 0 }; // gira: 0 dritta, 1 in senso orario, -1 antiorario
const angolo = () => { const a = screen.orientation?.angle ?? window.orientation ?? 0; return a > 180 ? a - 360 : a; };
let verso = 1; // lato verso cui il telefono era coricato l'ultima volta: 90 = cima a sinistra, -90 = cima a destra
const ingrandita = () => V && V.scale > 1.01;
function misura() {
  if (document.activeElement?.tagName == 'INPUT') return; // la tastiera del telefono accorcia la finestra: non e' il telefono che gira
  if (ingrandita()) return dritta(); // a pagina ingrandita Safari da' misure rimpicciolite
  const a = innerWidth, b = innerHeight, r = document.documentElement.style, g = angolo(); if (a > b && Math.abs(g) == 90) verso = Math.sign(g);
  S.gira = tocco.matches && b > a ? verso : 0; S.w = S.gira ? b : a; S.h = S.gira ? a : b;
  r.setProperty('--vw', S.w / 100 + 'px'); r.setProperty('--vh', S.h / 100 + 'px'); const c = document.body.classList; c.toggle('gira', !!S.gira); c.toggle('manca', S.gira < 0); c.toggle('basso', S.h <= 430); if (scrollX || scrollY) scrollTo(0, 0); // la tastiera lascia la pagina spostata
}
// ---- niente zoom della pagina. Safari non ascolta user-scalable=no: si fermano i gesti, e se una volta scappa (o lo zoom arriva da fuori) la pagina torna subito a misura
const meta = document.querySelector('meta[name=viewport]'), testo = meta?.content; let rimetto = 0;
function dritta() { if (rimetto || !meta) return; rimetto = 1; meta.content = testo.replace('initial-scale=1', 'initial-scale=1.0001').replace('maximum-scale=1', 'maximum-scale=1.0001'); setTimeout(() => { meta.content = testo; setTimeout(() => { rimetto = 0; rifai(); }, 120); }, 60); }
const rifai = () => dispatchEvent(new Event('resize')), ferma = e => { if (e.cancelable) e.preventDefault(); }, no = { passive: false, capture: true };
if (tocco.matches) {
  for (const n of ['gesturestart', 'gesturechange', 'gestureend', 'dblclick']) document.addEventListener(n, ferma, no);
  document.addEventListener('touchmove', e => { if (e.touches.length > 1 || e.scale > 1) ferma(e); }, no); let t0 = 0, x0 = 0, y0 = 0, xg = 0, yg = 0;
  document.addEventListener('touchstart', e => { if (e.touches.length > 1) ferma(e); xg = e.changedTouches[0].clientX; yg = e.changedTouches[0].clientY; }, no);
  // due tocchi svelti ingrandiscono: il secondo si ferma, e se era su un tasto il tasto si preme lo stesso
  document.addEventListener('touchend', e => { const q = e.changedTouches[0], t = e.timeStamp, x = q.clientX, y = q.clientY, fermo = Math.abs(x - xg) + Math.abs(y - yg) < 14; if (fermo && t - t0 < 400 && Math.abs(x - x0) + Math.abs(y - y0) < 60 && e.target.tagName != 'INPUT' && e.cancelable) { e.preventDefault(); const b = e.target.closest?.('button'); if (b) { if (b.isConnected && !b.disabled) b.click(); } else if (e.target.isConnected) e.target.dispatchEvent(new MouseEvent('click', { bubbles: true, cancelable: true, view: window, clientX: x, clientY: y })); /* un tasto spento, o gia' tolto dallo schermo, resta fermo */ } t0 = fermo ? t : 0; x0 = x; y0 = y; }, no);
  V?.addEventListener('resize', () => { if (ingrandita()) setTimeout(() => ingrandita() && document.activeElement?.tagName != 'INPUT' && dritta(), 80); });
}
misura(); addEventListener('resize', misura); for (const [o, n] of [[window, 'orientationchange'], [window, 'pageshow'], [document, 'visibilitychange'], [window, 'focusout']]) o.addEventListener(n, () => setTimeout(rifai, 250)); // prima di chi ridisegna: questo modulo si carica per primo. Le misure nuove arrivano un attimo dopo l'avviso
// Dove il browser lo concede (Android, gioco aggiunto alla schermata Home) lo schermo si blocca davvero; altrove resta la pagina che ruota
export async function blocca() { if (!tocco.matches) return; try { if (!document.fullscreenElement) await document.documentElement.requestFullscreen?.({ navigationUI: 'hide' }); } catch {} try { await screen.orientation?.lock?.('landscape'); } catch {} }
if (tocco.matches) screen.orientation?.lock?.('landscape')?.catch?.(() => {});
export const px = e => S.gira > 0 ? e.clientY : S.gira ? S.w - e.clientY : e.clientX, py = e => S.gira > 0 ? S.h - e.clientX : S.gira ? e.clientX : e.clientY;
// rettangolo di un elemento nelle misure della pagina girata
export const quadro = e => { const r = e.getBoundingClientRect(); return S.gira > 0 ? { x0: r.top, x1: r.bottom, y0: S.h - r.right, y1: S.h - r.left } : S.gira ? { x0: S.w - r.bottom, x1: S.w - r.top, y0: r.left, y1: r.right } : { x0: r.left, x1: r.right, y0: r.top, y1: r.bottom }; };
