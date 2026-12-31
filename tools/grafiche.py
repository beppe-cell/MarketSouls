"""Prepara per il gioco le immagini generate con Gemini.
Uso: python tools/grafiche.py CARTELLA   con dentro prodotti_a, prodotti_b, sorridi, ferie, sottocosto, famiglia, contratto, volantino, muro (.jpg)

assets/sup/prodotti.webp   32 figure ritagliate dal magenta, 8 per riga, nell'ordine di FIGURE in src/etichette.js
assets/sup/manifesti.webp  4 manifesti, 2 per riga
assets/sup/volantino.webp  il volantino senza lo sfondo dello scanner, con titolo e prezzi
assets/sup/intonaco_*.webp il muro: colore e rilievo, normale e ruvidita', come fa tools/superfici.py
assets/ui/t_scrivania, t_contratto  la scrivania senza il foglio, e il foglio da solo"""
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as N

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); DA = sys.argv[1]
apri = lambda n: Image.open(f'{DA}/{n}.jpg').convert('RGB')
im8 = lambda a: Image.fromarray(np.clip(a, 0, 255).astype('uint8'))
def salva(im, f, q=84, **k):
    f = f'{R}/assets/{f}.webp'; im.save(f, quality=q, method=6, **k); print(os.path.basename(f), im.size, os.path.getsize(f) // 1024, 'KB')

def senza_magenta(im):
    """Il fondo e' magenta puro: quanto ce n'e' in ogni punto da' la trasparenza, e toglierlo restituisce il colore vero. Le ombre diventano nero trasparente."""
    p = np.asarray(im, float) / 255; m = np.clip(np.minimum(p[..., 0], p[..., 2]) - p[..., 1], 0, 1)
    m = np.clip((m - .10) / .84, 0, 1); a = 1 - m; f = p.copy()
    for c in (0, 2): f[..., c] = (p[..., c] - m) / np.maximum(a, .02)
    f[..., 1] = p[..., 1] / np.maximum(a, .02)
    # le ombre lunghe si tolgono (ne mette una il gioco) e sul contorno si leva il riflesso rosa del fondo
    a = np.clip((a - .46) / .46, 0, 1); orlo = N.binary_dilation(a < .9, iterations=3); rosa = np.maximum(0, np.minimum(f[..., 0], f[..., 2]) - f[..., 1]) * orlo; f[..., 0] -= rosa; f[..., 2] -= rosa
    return np.dstack([np.clip(f, 0, 1), a]) * 255

def prodotti(L=192):
    o = Image.new('RGBA', (8 * L, 4 * L))
    for f, n in enumerate(('prodotti_a', 'prodotti_b')):
        a = senza_magenta(apri(n)); q = a.shape[0] // 4
        for i in range(16):
            y, x = i // 4 * q, i % 4 * q; c = a[y:y + q, x:x + q]; ys, xs = np.where(c[..., 3] > 60)
            c = c[max(0, ys.min() - 1):ys.max() + 2, max(0, xs.min() - 1):xs.max() + 2]; h, w = c.shape[:2]; k = (L - 6) / max(h, w)
            # il colore si pesa con la trasparenza, altrimenti i bordi si sporcano rimpicciolendo
            pm = im8(np.dstack([c[..., :3] * c[..., 3:] / 255, c[..., 3]])).resize((max(1, round(w * k)), max(1, round(h * k))), Image.LANCZOS); d = np.asarray(pm, float); d[..., :3] = d[..., :3] * 255 / np.maximum(d[..., 3:], 1)
            j = f * 16 + i; o.paste(im8(d), (j % 8 * L + (L - pm.width) // 2, j // 8 * L + (L - pm.height) // 2))
    salva(o, 'sup/prodotti', 86)

def manifesti():
    o = Image.new('RGB', (1024, 1536))
    for i, n in enumerate(('sorridi', 'ferie', 'sottocosto', 'famiglia')): o.paste(apri(n).resize((512, 768), Image.LANCZOS), (i % 2 * 512, i // 2 * 768))
    salva(o, 'sup/manifesti', 82)

def ritaglio(im, soglia=236):
    c = np.asarray(im, float); et, k = N.label(c.min(-1) > soglia); b = np.zeros(et.shape, bool)
    for i in np.unique(np.concatenate([et[0], et[-1], et[:, 0], et[:, -1]])):
        if i: b |= et == i
    carta, _ = N.label(~b); carta = carta == np.bincount(carta[carta > 0]).argmax()
    al = N.gaussian_filter(N.binary_erosion(carta, iterations=3).astype(float), .8) * 255; ys, xs = np.where(al > 128)
    return im8(np.dstack([c, al])).crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))

def volantino():
    v = apri('volantino'); d = ImageDraw.Draw(v); F = lambda z: ImageFont.truetype(f'{DA}/barlow.ttf', z)
    d.text((416, 168), 'SOTTOCOSTO', font=F(118), fill='#f3e3c7', anchor='mm'); d.text((416, 254), 'SOLO PER OGGI, OGNI GIORNO', font=F(42), fill='#f3e3c7', anchor='mm')
    for i in range(9): d.text((239 + i % 3 * 228, 528 + i // 3 * 282), ('-10', 'IERI', '3x2', '0,99', '-50', '0,00', 'ROTTE', '-100', '1,99')[i], font=F(38), fill='#7d1d1c', anchor='mm')
    # l'inchiostro sta sotto le pieghe: si rimette la grana della carta
    o = np.asarray(apri('volantino'), float); g = o.mean(-1); g = 1 + (g - N.gaussian_filter(g, 12)) / 255 * 1.2; n = np.asarray(v, float); s = np.abs(n - o).max(-1, keepdims=True) > 24
    v = ritaglio(im8(np.where(s, n * g[..., None], o))); salva(v.resize((384, round(384 * v.height / v.width)), Image.LANCZOS), 'sup/volantino', 84)

def contratto():
    c = np.asarray(apri('contratto')); f = c[86:680, 237:1062]; salva(im8(f).resize((960, 692), Image.LANCZOS), 'ui/t_contratto', 78)
    # al posto del foglio altro legno: la striscia di sinistra, girata a specchio perche' le venature continuino
    s = c[:, 4:222]; o = c.copy(); x = 222; k = 0
    while x < 1086: k += 1; t = s[:, ::-1] if k % 2 else s; w = min(218, 1086 - x); o[:, x:x + w] = t[:, :w]; x += w
    # stessa luce in tutta la fascia nuova: scende piano fino a quella di destra
    o = o.astype(float); r = N.gaussian_filter1d(s.astype(float).mean((1, 2)), 30); d = N.gaussian_filter1d(c[:, 1072:1100].astype(float).mean((1, 2)), 30); t = np.clip(np.arange(1344) / 1080, 0, 1)[None]
    o = o / r[:, None, None] * (r[:, None] * (1 - t) + d[:, None] * t)[..., None]
    w = np.clip((np.arange(1344) - 1066) / 20, 0, 1)[None, :, None]; o = o * (1 - w) + c * w
    salva(im8(o), 'ui/t_scrivania', 76)

def muro():
    a = np.asarray(apri('muro'), float) / 255; n = a.shape[0]
    # giunte: vicino ai bordi si sfuma con la stessa immagine spostata di mezza misura
    b = 90; t = np.minimum(np.arange(n), n - 1 - np.arange(n)) / b; t = np.clip(t, 0, 1); t = t * t * (3 - 2 * t); w = np.minimum.outer(t, t)[..., None]; a = a * w + np.roll(a, (n // 2, n // 2 + 70), (0, 1)) * (1 - w)
    # senza le macchie larghe di luce la ripetizione non si nota
    G = lambda x, s: N.gaussian_filter(x, (s, s, 0) if x.ndim == 3 else s, mode='wrap'); a = a / G(a, 110) * a.mean((0, 1)); l = a @ [.2126, .7152, .0722]
    h = l - G(l, 24); h = G(h, 1.5); g = 9; dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * g; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * g; k = 1 / np.sqrt(1 + dx * dx + dy * dy)
    nn = np.dstack([.5 - dx * k * .5, .5 + dy * k * .5, np.clip(.65 - (l - l.mean()) * .5 - h * .6, 0, 1)])
    ril = np.clip(.72 + h * 2.2, 0, 1); a = a * .64 / l.mean()
    salva(im8(np.dstack([a, ril]) * 255 + .5), 'sup/intonaco_c', 80); salva(im8(nn * 255 + .5), 'sup/intonaco_n', 84, use_sharp_yuv=True)

prodotti(); manifesti(); volantino(); contratto(); muro()
