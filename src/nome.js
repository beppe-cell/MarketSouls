// Il protagonista non ha un nome suo: lo scrive chi gioca, firmando il contratto prima del primo turno.
export const ANONIMO = 'Zero Quattro Uno Sette'; // chi firma in bianco resta la sua matricola
export const pulisci = t => String(t ?? '').normalize('NFC').replace(/[^\p{L}\p{M}\p{N} .'’-]/gu, '').replace(/\s+/g, ' ').trim().slice(0, 16).trim(); // finisce anche dentro innerHTML: passano solo lettere, cifre, spazi e . ' ’ -
export const conNome = (t, nome) => t.replaceAll('{nome}', nome || ANONIMO);
// Il tocco sul pulsante del titolo e' il gesto che lascia aprire la tastiera del telefono: il fuoco va dato subito, prima di qualunque attesa.
export function firma(prima = '') {
  const d = document.querySelector('#firma'), i = d.querySelector('input'), b = d.querySelector('button'); d.classList.add('on'); i.value = prima; i.focus({ preventScroll: true });
  return new Promise(ok => {
    const fine = () => { b.removeEventListener('click', fine); i.removeEventListener('keydown', tasto); i.blur(); scrollTo(0, 0); d.classList.remove('on'); ok(pulisci(i.value)); }, tasto = e => { if (e.key == 'Enter' && !e.isComposing) { e.preventDefault(); fine(); } };
    b.addEventListener('click', fine); i.addEventListener('keydown', tasto);
  });
}
