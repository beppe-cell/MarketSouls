// Il gioco e' sempre orizzontale. Se il telefono resta in verticale (blocco rotazione, app che non girano) la pagina intera ruota di un quarto: basta girare il telefono in mano.
// Misure e tocchi passano da qui; nei fogli di stile --vw e --vh stanno al posto di vw e vh.
const tocco = matchMedia('(pointer: coarse)');
export const S = { w: innerWidth, h: innerHeight, gira: false };
function misura() {
  if (document.activeElement?.tagName == 'INPUT') return; // la tastiera del telefono accorcia la finestra: non e' il telefono che gira
  const a = innerWidth, b = innerHeight, r = document.documentElement.style; S.gira = tocco.matches && b > a; S.w = S.gira ? b : a; S.h = S.gira ? a : b;
  r.setProperty('--vw', S.w / 100 + 'px'); r.setProperty('--vh', S.h / 100 + 'px'); document.body.classList.toggle('gira', S.gira); document.body.classList.toggle('basso', S.h <= 430);
}
misura(); addEventListener('resize', misura); addEventListener('focusout', () => setTimeout(misura, 250)); // prima di chi ridisegna: questo modulo si carica per primo
export const px = e => S.gira ? e.clientY : e.clientX, py = e => S.gira ? S.h - e.clientX : e.clientY;
