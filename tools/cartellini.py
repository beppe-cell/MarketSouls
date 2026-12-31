"""Grafiche della pagina "Chi timbra?" (assets/ui/t_*.webp) dalle immagini generate con Gemini.
Uso: python tools/cartellini.py rastrelliera.jpg cartoncino.jpg fototessera.jpg

t_muro: il solo intonaco, preso a sinistra della rastrelliera e coricato perche' riempia uno schermo largo.
t_rastrelliera: quattro colonne che si ripetono in orizzontale; bordi e luce pareggiati perche' la giunta non si veda.
t_cartellino: il cartoncino senza lo sfondo dello scanner, con i fori passanti; tolta una fascia vuota al centro per la forma del cartellino.
t_foto: la fototessera con il suo bordo."""
import sys, os
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as N

FUORI = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'ui')
def salva(a, nome, q):
    im = a if isinstance(a, Image.Image) else Image.fromarray(np.clip(a, 0, 255).astype('uint8'))
    f = f'{FUORI}/{nome}.webp'; im.save(f, quality=q, method=6); print(nome, im.size, os.path.getsize(f) // 1024, 'KB')

ra, ca, fo = [Image.open(f).convert('RGB') for f in sys.argv[1:4]]

m = ra.crop((0, 0, 338, 864)).transpose(Image.ROTATE_270).transpose(Image.FLIP_LEFT_RIGHT)
salva(m.resize((1296, 507), Image.LANCZOS), 't_muro', 78)

# separatori fra le colonne a x = 431, 503, 576, 648, 720
r = np.asarray(ra.crop((431, 159, 720, 711)), float)
# porta la luce larga di ogni riga al valore medio, cosi' destra e sinistra combaciano
larga = np.stack([N.uniform_filter1d(r[..., c], 73, axis=1, mode='nearest') for c in range(3)], -1)
larga = N.uniform_filter1d(larga, 25, axis=0, mode='nearest')
r = r * larga.mean(1, keepdims=True) / np.maximum(larga, 1)
salva(Image.fromarray(np.clip(r, 0, 255).astype('uint8')).resize((578, 1104), Image.LANCZOS), 't_rastrelliera', 80)

c = np.asarray(ca, float)
chiaro = (c.min(-1) > 205) & (c.max(-1) - c.min(-1) < 24)
et, _ = N.label(~chiaro); carta = et == np.bincount(et[et > 0]).argmax()
pieno = N.binary_fill_holes(carta); buchi, k = N.label(pieno & ~carta)
for i in range(1, k + 1):
    z = buchi == i
    if z.sum() < 400 or np.where(z)[0].max() > 110: carta |= z  # solo i due fori in alto restano aperti
al = N.gaussian_filter(N.binary_erosion(N.binary_opening(carta, iterations=3), iterations=3).astype(float), .8) * 255
c = np.dstack([c, al])
A, B, L = 340, 610, 120  # si toglie da A a B, sfumando su L righe
w = np.linspace(0, 1, L)[:, None, None]
c = np.concatenate([c[:A], c[A:A + L] * (1 - w) + c[B:B + L] * w, c[B + L:]])
ys, xs = np.where(c[..., 3] > 128); c = c[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
im = Image.fromarray(np.clip(c, 0, 255).astype('uint8')); salva(im.resize((640, round(640 * im.height / im.width)), Image.LANCZOS), 't_cartellino', 82)

salva(fo.resize((270, 360), Image.LANCZOS), 't_foto', 84)
