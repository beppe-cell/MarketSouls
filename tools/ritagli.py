# Immagini dell'interfaccia: ritagli delle armi e ritratti stampati a punti, come su un'etichetta termica.
# uso: python tools/ritagli.py cartella   (dentro: a_<arma>.png e r_<chi>.png, fondo trasparente, da tools/viewer) -> assets/ui/
import sys, os
from PIL import Image, ImageFilter, ImageOps, ImageEnhance
D, O = sys.argv[1], os.path.join(os.path.dirname(__file__), '..', 'assets', 'ui'); os.makedirs(O, exist_ok=True)
for k, n in dict(spaz='spazzolone', man='mannaia', bag='baguette').items():
    f = f'{D}/a_{k}.png'
    if os.path.exists(f): Image.open(f).convert('RGBA').resize((400, 400), Image.LANCZOS).save(f'{O}/{n}.webp', quality=86, method=6)
for n in ('c_divisa', 'c_gilet', 'c_giubbotto', 'c_maglia', 'c_mani', 'cestino', 'cartello', 'taglierino', 'penna', 'timbro', 'timone', 'ombrello', 'formaggio', 'merluzzo', 'prezzatrice', 'megafono', 'coperchio', 'sponda', 'vassoio', 'c_grembiule', 'c_tuta', 'c_giacca'):  # equipaggiamento, da tools/test/ritratti_corredo.cjs
    f = f'{D}/{n}.png'
    if os.path.exists(f): m = Image.open(f).convert('RGBA'); m = m.crop(m.getbbox()); q = Image.new('RGBA', (max(m.size),) * 2); q.paste(m, ((q.width - m.width) // 2, (q.height - m.height) // 2)); q.resize((300, 300), Image.LANCZOS).save(f'{O}/{n}.webp', quality=84, method=6)
INCHIOSTRO = (23, 19, 15)
for k in ('samira', 'gino', 'tobia'):
    f = f'{D}/r_{k}.png'
    if not os.path.exists(f): continue
    m = Image.open(f).convert('RGBA'); w, h = 150, 165; m = m.resize((w, h), Image.LANCZOS); a = m.getchannel('A')
    g = Image.new('RGBA', m.size, (255, 255, 255, 255)); g.alpha_composite(m); g = g.convert('L')
    # si stende la luce del solo personaggio, poi si stringe il contorno: a due toni il viso deve restare leggibile
    v = sorted(p for p, q in zip(g.getdata(), a.getdata()) if q > 200); lo, hi = v[int(len(v) * .03)], v[int(len(v) * .985)]
    g = g.point(lambda p: max(0, min(255, int(255 * (max(0, p - lo) / (hi - lo)) ** .62)))); g = g.filter(ImageFilter.UnsharpMask(1.4, 160, 0))
    g = Image.composite(g, Image.new('L', g.size, 255), a); b = g.convert('1')  # Floyd-Steinberg
    out = Image.new('RGBA', b.size, (0, 0, 0, 0)); out.paste(Image.new('RGBA', b.size, INCHIOSTRO + (255,)), (0, 0), ImageOps.invert(b.convert('L'))); out.save(f'{O}/{k}.png', optimize=True)
for f in sorted(os.listdir(O)): print(f, os.path.getsize(f'{O}/{f}'))
