"""Monta i suoni del gioco: ogni variante e' fatta a strati (attacco, corpo, coda) da registrazioni CC0 e da rumore modellato.
uso: python tools/suoni.py <cartella dei pacchetti estratti> <cartella delle battute scelte da tools/battute.py> <cartella FSD50K>
Scrive assets/suoni/suoni.mp3 (tutto in fila, una sola richiesta) e src/suoni.js (dove comincia e quanto dura ogni variante).
Pacchetti, tutti CC0 da opengameart.org: 37-hitspunches, 8-wet-squish-slurp-impacts, 35-wooden-crackshitsdestructions (Independent.nu),
50-rpg-sound-effects (Kenney), 100-cc0-sfx, 100-cc0-sfx-2, 100-cc0-metal-and-wood-sfx, 80-cc0-rpg-sfx, 80-cc0-creature-sfx (rubberduck), different-steps (TinyWorlds).
Da Freesound, tutte CC0, raccolte in FSD50K: i numeri sono quelli delle registrazioni, elenco con gli autori in docs/SUONI.md."""
import sys, os, re, glob, json, subprocess, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, resample
SRC, BAT, FSD = sys.argv[1:4]; REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SR = 44100; G = np.random.default_rng(1978); FILE = {}
for p in glob.glob(SRC + '/**/*', recursive=True):
    n = os.path.basename(p)
    if n.startswith('.') or not n.endswith(('.ogg', '.wav', '.flac')): continue
    d = os.path.relpath(p, SRC).split('/')[0]; pre = {'100-CC0-SFX_0': 'a:', '100-CC0-wood-metal-SFX': 'm:', '80-CC0-RPG-SFX_0': 'r:', '80-CC0-creature-SFX_0': 'c:'}.get(d, ''); FILE[pre + n.split('.')[0].replace('sfx100v2_', 'v:')] = p
MEM = {}
def C(n, semi=0, dur=None, pre=.006, dal=0): # campione tagliato appena prima dell'attacco, intonato, sfumato
    if n not in MEM: MEM[n] = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', FILE[n], '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).astype(np.float64)
    x = MEM[n]; e = np.sqrt(np.convolve(x * x, np.ones(220) / 220, 'same')); i = np.where(e > e.max() * .30)[0][0] if dal == 0 else np.where(e > e.max() * .04)[0][0]; x = x[max(0, i - int(pre * SR)):]
    if semi: x = resample(x, int(len(x) / 2 ** (semi / 12)))
    if dur: x = x[:int(dur * SR)]
    j = np.where(np.abs(x) > np.abs(x).max() * .012)[0][-1] + 1; x = x[:j].copy(); k = min(len(x) // 3, int(.05 * SR)); x[-k:] *= np.linspace(1, 0, k) ** 1.5; a = min(len(x), 60); x[:a] *= np.linspace(0, 1, a); return x / np.abs(x).max()
for p in glob.glob(FSD + '/*.wav'): FILE[os.path.basename(p)[:-4]] = p
def Z(n, t=0, dur=None, semi=0, pre=.004): # un colpo solo da una registrazione che ne contiene molti: t = secondi dove comincia, poi si cerca l'attacco vero
    n = str(n)
    if n not in MEM: C(n)
    x = MEM[n]; a, b = max(0, int((t - .05) * SR)), int((t + .16) * SR); e = np.sqrt(np.convolve(x[a:b + 400] ** 2, np.ones(90) / 90, 'same')); i = a + np.where(e > e.max() * .25)[0][0]; x = F(x[max(0, i - int(pre * SR)):][:int((dur or 1) * SR * 2 ** (semi / 12))], 45)
    if semi: x = resample(x, int(len(x) / 2 ** (semi / 12)))
    k = min(len(x) // 2, int(.09 * SR)); x = x.copy(); x[-k:] *= np.linspace(1, 0, k) ** 1.6; x[:40] *= np.linspace(0, 1, 40); return x / np.abs(x).max()
def soffio(n, semi, d, giu=0, cima=.42): # fruscio vero: il massimo cade sempre nello stesso punto del fendente
    n = str(n); semi += giu
    if n not in MEM: C(n)
    x = MEM[n]; x = resample(x, int(len(x) / 2 ** (semi / 12))) if semi else x; e = np.convolve(np.abs(x), np.ones(900) / 900, 'same'); m = int(np.argmax(e)); L = int(d * SR); a = m - int(cima * L); y = np.pad(x[max(0, a):a + L], (max(0, -a), 0)); y = np.pad(y, (0, L - len(y))) if len(y) < L else y; y = F(y * np.interp(np.linspace(0, 1, L), [0, .12, .75, 1], [0, 1, .7, 0]), 70); return y / np.abs(y).max()
def F(x, lo=None, hi=None, n=2):
    if lo: x = sosfilt(butter(n, lo, 'high', fs=SR, output='sos'), x)
    if hi: x = sosfilt(butter(n, hi, 'low', fs=SR, output='sos'), x)
    return x
def mix(*L): # (suono, volume, ritardo)
    n = max(len(x) + int(t * SR) for x, _, t in L); y = np.zeros(n)
    for x, g, t in L: i = int(t * SR); y[i:i + len(x)] += x * g
    return y
def rumore(d, inv, lo, hi, q=1.1, corpo=0): # fruscio: rumore rosa in una banda che si sposta (lo, hi: Hz nel tempo); inv = inviluppo
    n = int(d * SR); w = G.normal(0, 1, n); F_ = np.fft.rfft(w); f = np.maximum(20, np.fft.rfftfreq(n, 1 / SR)); w = np.fft.irfft(F_ / np.sqrt(f / 1000), n); t = np.linspace(0, 1, n); fc = np.interp(t, np.linspace(0, 1, len(lo)), lo); low = band = 0.; y = np.empty(n); s = 2 * np.sin(np.pi * np.minimum(fc, 7000) / SR); dq = 1 / q
    for i in range(n): low += s[i] * band; h = w[i] - low - dq * band; band += s[i] * h; y[i] = band + corpo * low
    y *= np.interp(t, np.linspace(0, 1, len(inv)), inv); y = F(y, 60, hi); return y / np.abs(y).max()
def tuono(f0, f1, d, a=6): t = np.arange(int(d * SR)) / SR; f = f1 + (f0 - f1) * np.exp(-t * 18); y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * a); y[-400:] *= np.linspace(1, 0, 400); return y
def campana(f, d, L=((1, 1), (2.0, .5), (2.99, .28), (4.1, .13), (5.4, .07))): t = np.arange(int(d * SR)) / SR; y = sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * (2.2 + k * 1.1)) for k, a in L); y[:90] *= np.linspace(0, 1, 90); y[-900:] *= np.linspace(1, 0, 900); return y / np.abs(y).max()
def pieno(x, db, sat=1.5): # stessa forza sentita per tutte le varianti; la saturazione riempie i medi, cosi' il colpo si sente anche dal telefono
    x = F(x, 38); x = x / np.abs(x).max(); x = np.tanh(x * sat) / np.tanh(sat); w = F(x, 180, 7000); n = int(.05 * SR); e = np.sqrt(np.convolve(w * w, np.ones(n) / n, 'same').max()); x = x * 10 ** (db / 20) / e; m = np.abs(x).max(); return x if m < .97 else np.tanh(x / m * 1.25) / np.tanh(1.25) * .97
B = {}
def banco(n, L, db, sat=1.5): B[n] = [pieno(x, db, sat) for x in L]
u = lambda a, b: G.uniform(a, b)
# ---- armi: fendente nell'aria
def aria(f, d, corpo=.25, coda=0): p = u(.92, 1.09); return rumore(d * u(.94, 1.07), [0, .10, .45, 1, .55, .16, .05, 0], [f * .55 * p, f * .8 * p, f * 1.5 * p, f * 2.1 * p, f * 1.2 * p, f * .7 * p], 9000, 1.5, corpo)
panno = ['cloth1', 'cloth2', 'cloth3', 'cloth4']
leggeri = [(402195, 0), (395264, -3), (389690, -7), (395265, 0), (395266, 1), (402209, -2)]; medi = [(402196, 0), (402197, 1), (395341, 0), (395339, 1), (395342, 0), (395353, -1), (402262, 3)]; pesanti = [(402194, -1), (395336, 0), (402238, -2), (402203, -5)]
banco('swing_spazzolone', [mix((soffio(*medi[i], .36), 1, 0), (soffio(*leggeri[i % 6], .26), .22, .04), (C(panno[i % 4], u(-1, 2), .22), .22, 0)) for i in range(6)], -19)
banco('swing_mannaia', [mix((soffio(*leggeri[i], .27), 1, 0), (soffio(*medi[i], .27, 2), .5, 0), (C(panno[(i + 1) % 4], u(0, 2), .2), .2, 0)) for i in range(6)], -19.5)
banco('swing_baguette', [mix((soffio(*medi[(i + 2) % 7], .25, 3), 1, 0), (C(panno[(i + 2) % 4], u(1, 3), .18), .25, 0)) for i in range(6)], -20.5)
banco('forte_spazzolone', [mix((soffio(*pesanti[i], .55), 1, 0), (soffio(*medi[i], .5, -5), .5, 0), (C('cloth1', u(-3, -1), .3), .3, 0)) for i in range(4)], -17)
banco('forte_mannaia', [mix((soffio(*pesanti[i], .46, 3), 1, 0), (soffio(*leggeri[i], .42, -5), .45, .02), (C('cloth3', u(-2, 0), .3), .3, 0)) for i in range(4)], -17)
banco('forte_baguette', [mix((soffio(*pesanti[(i + 1) % 4], .40, 4), 1, 0), (C('cloth1', u(-1, 1), .3), .3, 0)) for i in range(4)], -17.5)
# ---- armi: colpo a segno. corpo = pugni registrati, attacco = la materia dell'arma
pug = ['hit10', 'hit12', 'hit15', 'hit17', 'hit23', 'hit25', 'hit31', 'hit37', 'hit32', 'hit27']; bassi = ['hit19', 'hit22', 'hit24', 'hit29', 'hit34', 'hit02']; legni = ['m:wood_hit_01', 'm:wood_hit_03', 'm:wood_hit_04', 'v:wood_hit_02', 'v:wood_hit_03', 'm:wood_hit_08']
crosta = ['m:wood_breaking_01', 'm:wood_breaking_02', 'm:wood_cracking_01', 'm:wood_cracking_02', 'm:wood_cracking_03', 'm:wood_cracking_04']; umido = ['impactsplat01', 'impactsplat06', 'impactsplat02', 'impactsplat03']; lama = ['m:metal_hit_01', 'm:metal_hit_03', 'v:metal_hit_02', 'm:metal_hit_04', 'chop', 'm:metal_sheet_05']
setole = lambda: F(rumore(.13, [0, 1, .5, .2, .06, 0], [3200, 2400], 8000, .8), 1200)
def spaz(i, f=0): return mix((C(pug[i % 10], u(-2, 1) - f * 3, .32), 1, 0), (C(legni[i % 6], u(-3, 1) - f * 2, .22), .55, 0), (setole(), .28, .004), (tuono(120, 52, .26, 13), .5 + .25 * f, 0))
def mann(i, f=0): return mix((C(pug[(i + 3) % 10], u(-3, 0) - f * 2, .3), .9, 0), (C(lama[i % 6], u(-4, 0), .16), .38, 0), (C(umido[i % 4], u(-2, 2), .34 + .12 * f), .42, .012), (tuono(105, 46, .28, 12), .5 + .3 * f, 0))
def bagu(i, f=0): return mix((C(pug[(i + 6) % 10], u(-1, 2) - f * 2, .28), .85, 0), (C(crosta[i % 6], u(-2, 3), .28), .6, 0), (C('m:wood_misc_0' + str(1 + i % 6), u(2, 5), .2), .18, .05), (tuono(140, 60, .2, 16), .4 + .25 * f, 0))
for n, f in (('spazzolone', spaz), ('mannaia', mann), ('baguette', bagu)): banco('colpo_' + n, [f(i) for i in range(6)], -14, 1.9); banco('pesante_' + n, [mix((f(i + 6, 1), 1, 0), (C(bassi[i % 6], u(-3, 0), .4), .7, 0)) for i in range(4)], -12, 2.2)
banco('critico', [mix((C(bassi[i], -3, .5), 1, 0), (C(pug[i * 2], -2, .3), .8, 0), (C(['crack10', 'crack08', 'crack07', 'crack09'][i], u(-3, 0), .45), .45, .01), (Z(395423, [.08, .2, .35, .2][i], .3, u(-5, -2)), .35, .015), (C(umido[i], -3, .6), .4, .02), (tuono(95, 32, .75, 4.5), .9, 0)) for i in range(4)], -10.5, 2.4)
banco('calcio', [mix((C(['hit33', 'hit35', 'hit21'][i], u(-1, 1), .4), 1, 0), (C('cloth1', u(1, 3), .25), .3, 0), (C('dropLeather', 0, .2), .4, 0), (tuono(90, 42, .3, 11), .6, 0)) for i in range(3)], -12, 2)
# ---- parata col cesto: plastica e filo di ferro, poi il corpo che assorbe
cesto = ['m:metal_sheet_01', 'm:metal_sheet_02', 'm:metal_sheet_05', 'm:metal_sheet_06', 'm:metal_hit_03']
banco('parata', [mix((C(cesto[i], u(-3, 1), .3), .8, 0), (C(legni[i], u(-1, 2), .15), .5, 0), (C(pug[i], -3, .22), .6, 0), (C('a:spring_0' + str(3 + i % 2), u(-2, 2), .3), .16, .01), (tuono(130, 60, .16, 18), .4, 0)) for i in range(5)], -14, 1.7)
banco('perfetta', [mix((C(cesto[i], u(0, 3), .35), .7, 0), (campana([830, 932, 988][i], 1.1), .55, 0), (C('v:metal_hit_01', u(-1, 1), .5), .7, 0), (C(bassi[i], -2, .3), .7, 0), (tuono(110, 38, .5, 7), .7, 0)) for i in range(3)], -11.5, 1.8)
banco('rotta', [mix((C(cesto[i + 1], -5, .4), .8, 0), (C('m:metal_falling_0' + str(1 + i % 2), u(-4, -1), .9, dal=1), .45, .10), (C(crosta[i], -4, .4), .6, .01), (C(bassi[i], -4, .4), .9, 0), (tuono(85, 35, .5, 7), .7, 0)) for i in range(3)], -12, 2)
banco('ferito', [mix((C(['hit19', 'hit28', 'hit30', 'hit26', 'hit20'][i], u(-2, 0), .4), 1, 0), (C(panno[i % 4], u(-1, 2), .3), .35, .01), (C('c:breath', u(-3, 0), .3), .25, .06), (tuono(100, 40, .4, 8), .7, 0)) for i in range(5)], -13, 2)
# ---- corpi
passi = [(138093, 1.71), (138093, 2.22), (138093, 3.37), (138093, 4.56), (138095, 1.42), (138095, 2.05), (138095, 3.25), (138095, 5.25), (138058, 1.99), (138058, 3.49)]; passo = [f'footstep0{i}' for i in (0, 1, 5, 6, 7, 8)] # suola di gomma su piastrella; sotto, un tacco pieno
banco('passo', [mix((F(Z(n, t, .17, u(-2, 0)), 140), 1, 0), (C(passo[i % 6], u(-2, 0), .16), .6, 0), (tuono(95, 60, .09, 34), .16, 0)) for i, (n, t) in enumerate(passi)], -27, 1.3)
banco('bagnato', [mix((Z(*passi[i], .16, -1), .7, 0), (Z([391949, 391948][i % 2], [.04, .05][i % 2], .22, u(-4, 2)), .45, .0), (C('v:footstep_wet_0' + str(1 + i % 3), u(-2, 2), .28, dal=1), .5, .0)) for i in range(6)], -26, 1.3)
banco('rotola', [mix((C(panno[i], -2, .4, dal=1), .8, 0), (C('hit35', u(-1, 2), .25), .55, .10), (C('dropLeather', u(-1, 1), .25), .6, .13), (C(panno[(i + 1) % 4], 1, .35, dal=1), .6, .25), (C(passo[i], -2, .2), .6, .43)) for i in range(4)], -19, 1.5)
banco('tonfo', [mix((C(['hit07', 'hit08', 'hit21', 'hit36'][i], u(-4, -2), .45), 1, 0), (C('cloth1', -3, .4), .5, 0), (C('v:door_03', u(-5, -3), .3), .45, .01), (C(bassi[i], -5, .3), .6, .14 + .05 * i), (tuono(75, 36, .4, 9), .8, 0)) for i in range(4)], -15, 1.9)
banco('scivola', [rumore(.4, [0, 1, .6, .3, .1, 0], [2300 * u(.9, 1.1), 1300, 700], 7000, 2.2) for i in range(2)], -26)
# ---- cose
ruota = lambda: sum((lambda k: np.pad(k, (int(t * SR), int(.75 * SR) - int(t * SR) - len(k)))[:int(.75 * SR)])(C('m:metal_hit_0' + str(1 + i % 5), u(-2, 4), .09) * u(.3, 1)) for i, t in enumerate(np.sort(G.uniform(0, .6, 9))))
banco('carrello', [mix((ruota(), .7, 0), (rumore(.75, [0, .5, 1, .9, .4, 0], [420, 520, 380], 2600, .7, .4), .5, 0), (Z(340494, [.12, .5, .83, 1.18][i], .35), .7, .02), (Z(141680, [2.17, 3.2, 3.92, 5.3][i], .4), .3, .05), (C(bassi[i], -2, .3), .5, .02)) for i in range(4)], -17)
banco('catena', [mix((C(f'r:chain_0{i + 1}', u(-3, 0), .6, dal=1), 1, 0), (C('m:metal_hit_03', -5, .3), .3, .03)) for i in range(3)], -21)
banco('carne', [mix((C(bassi[i], -4, .4), 1, 0), (C(umido[i], -3, .4), .55, .005), (C(f'r:chain_0{i + 1}', -2, .6, dal=1), .3, .08), (tuono(80, 40, .3, 10), .6, 0)) for i in range(3)], -14, 1.8)
banco('lancio', [mix((aria(1100, .2, 0), 1, 0), (C('a:paper_0' + str(i + 1), u(0, 3), .22, dal=1), .5, 0)) for i in range(3)], -21)
banco('moneta', [C(['r:item_coins_01', 'r:item_coins_03', 'handleCoins', 'r:item_coins_02'][i], u(-2, 1), .5) for i in range(4)], -22)
banco('timbro', [mix((C('a:slam_02', -6, .5), 1, 0), (C('v:door_03', -7, .5), .7, 0), (C(bassi[i], -6, .5), .9, 0), (tuono(78, 27, .9, 4), 1.1, 0), (C('m:metal_slam_01', -4, .5), .5, .01)) for i in range(3)], -10, 2.3)
banco('orologio', [mix((C('a:switch_01', -4, .2), .6, 0), (C('m:metal_slam_01', 1, .3), .9, .07), (C('a:slam_04', 0, .3), .5, .075), (C('m:metal_spring_01', -2, .4), .3, .12), (campana(1318, 1.6), .42, .30)) for i in range(1)], -15)
banco('prendi', [mix((C(panno[i], 2, .25, dal=1), .5, 0), (C(['handleSmallLeather', 'bookFlip3', 'v:items_01'][i], 0, .3, dal=1), .5, .04), (campana([880, 988, 1047][i], .7), .4, .10), (campana([1320, 1480, 1568][i], .8), .3, .18)) for i in range(3)], -20)
banco('ui', [C(['v:switch_01', 'v:switch_02', 'a:switch_02'][i], 0, .1) for i in range(3)], -27)
banco('no', [mix((C('m:lock_open_01', -4, .16), .8, 0), (tuono(165, 120, .16, 12), .5, 0), (tuono(130, 96, .2, 11), .5, .13)) for i in range(1)], -21)
banco('sorso', [mix((C('m:metal_open_01', 3, .14), .25, 0), (Z(n, t, d, u(-1, 0)), 1, .10), (C('c:breath', -2, .3), .3, .16 + d)) for n, t, d in ((271456, 9.54, .62), (320139, 1.66, .55), (336541, 4.95, .5))], -20)
fascia = lambda a, b: mix(*[(C('m:metal_sheet_0' + str(1 + int(G.integers(0, 6))), u(-7, -3), .16), u(.4, 1), t) for t in np.arange(a, b, .075)])
banco('serranda', [mix((fascia(0, 1.75), .8, 0), (rumore(1.9, [0, 1, .9, .9, .7, 0], [150, 240, 300], 900, .8, .6), .8, 0), (Z(406197, .33, .9, -2), 1.2, 1.80), (C('hit21', -5, .5), .9, 1.80))], -14, 1.8)
banco('neon', [mix((F(np.tanh(6 * np.sin(2 * np.pi * 100 * np.arange(int(d * SR)) / SR)) * np.linspace(1, .2, int(d * SR)), 900, 6000), .5, 0), (C('v:hit_03', 5, .03), .6, 0)) for d in (.05, .08, .12, .07)], -29)
banco('dindon', [mix((campana(659, 2.2), 1, 0), (campana(523, 2.6), 1, .62))], -15)
# ---- versi: i mostri non parlano soltanto
banco('ruggito', [mix((C(['r:creature_roar_02', 'r:creature_roar_03', 'c:roar_02', 'r:creature_roar_01'][i], u(-4, -2), 1.3, dal=1), 1, 0), (C(['c:troll_02', 'c:monster_03', 'c:troll_03', 'c:monster_07'][i], -7, 1.2, dal=1), .6, .05), (rumore(1.1, [0, .6, 1, .7, .2, 0], [240, 420, 260], 1800, 1.6, .3), .35, 0), (C('m:metal_sheet_03', -9, .9, dal=1), .25, .1)) for i in range(4)], -13, 2.2)
banco('verso', [mix((C(['c:grunt_01', 'c:grunt_03', 'r:creature_monster_04', 'c:grunt_02', 'r:creature_monster_03'][i], u(-2, 1), .7, dal=1), 1, 0), (C('c:breath', -4, .4, dal=1), .25, .05)) for i in range(5)], -18)
# ---- l'arma contro il mondo: attacco e risonanza della materia vera, sotto il peso del colpo. Il metallo suona a lungo, la plastica e il cartone si spengono subito
peso = lambda i, g=.5: (C(bassi[i % 6], u(-4, -1), .22), g, 0)
gong = lambda i, g=.22: (Z([391492, 391493, 391494][i % 3], 0, .75, [7, 4, 9][i % 3] + u(-1, 1)), g, .002)
banco('urto_metallo', [mix((Z(n, t, .55, u(-2, 2)), 1, 0), gong(i), peso(i, .35)) for i, (n, t) in enumerate(((340493, .24), (340583, .26), (340493, 1.4), (340583, 1.95), (340493, 2.59), (340583, 3.96)))], -16, 1.7)
banco('urto_lamiera', [mix((Z(n, t, d, u(-3, 0)), 1, 0), (Z(340494, [.12, .5, .83, 1.18][i % 4], .3, u(-2, 2)), .45, .003), peso(i, .5)) for i, (n, t, d) in enumerate(((218821, .02, .6), (414848, .03, .55), (209656, .04, .5), (340494, .5, .4), (235615, 1.29, .5), (340494, 1.18, .4)))], -15, 1.8)
briciole = lambda n, t, lo, g: (F(Z(n, t, .5, u(-3, 3)), lo), g, .035)
banco('urto_muro', [mix((Z(n, t, .32, u(-2, 1)), 1, 0), (Z(386226, 0, .1, -6), .3, 0), briciole(263905, [1.02, 1.99, .75][i % 3], 1500, .13), peso(i, .7)) for i, (n, t) in enumerate(((369075, .04), (369109, .03), (369073, .02), (369123, .09), (369085, .06), (369074, .01)))], -15, 2)
banco('urto_piastrella', [mix((Z(n, t, .3, st), .8, 0), (Z(369109, .03, .2, u(1, 4)), .6, 0), briciole(156578, [.01, .4][i % 2], 2500, .16), peso(i, .4)) for i, (n, t, st) in enumerate(((378867, 0, 2), (322407, 2.0, -5), (418523, 2.18, 0), (378867, .16, -1), (51161, .19, -3), (322407, 2.29, -3)))], -15.5, 1.8)
banco('urto_legno', [mix((Z(n, t, .28, u(-4, -1)), .8, 0), (C(legni[i % 6], u(-4, -1), .25), .7, 0), (Z(386222, [0, 3.0, 5.99, 8.93, 12.04, 15.0][i], .22, u(-2, 1)), .3, .004), peso(i, .6)) for i, (n, t) in enumerate(((406277, 0), (406278, 0), (386222, 0), (406274, 0), (386222, 5.99), (406275, 0)))], -15, 1.9)
banco('urto_pannello', [mix((Z(412857, t, .3, u(-3, 0)), 1, 0), (Z(340494, [.12, .5, .83, 1.18][i % 4], .22, -5), .22, 0), peso(i, .5)) for i, t in enumerate((1.01, 1.3, 1.6, 1.9, 2.21, 2.51))], -15.5, 1.8)
banco('urto_plastica', [mix((F(Z(n, t, .2, u(-3, 1)), 170), 1, 0), (Z(398983 if i % 2 else 398988, 0, .09, u(-7, -3)), .3, .002), peso(i, .2)) for i, (n, t) in enumerate(((369106, .03), (426266, 2.07), (426266, 4.66), (369106, .03), (426266, 5.17), (426266, 4.82)))], -16, 1.7)
banco('urto_cartone', [mix((Z(n, t, .24, u(-2, 2)), 1, 0), (Z(137708, [18.64, 19.66, 24.42][i % 3], .18, u(-1, 3)), .35, .01), peso(i, .35)) for i, (n, t) in enumerate(((215472, 2.44), (215473, .98), (215476, 2.71), (215473, .06), (215476, 3.19), (215472, .87)))], -16.5, 1.7)
banco('urto_tessuto', [mix((Z(400188, t, .22, u(-1, 2)), 1, 0), (C(panno[i], u(-3, 0), .3), .6, .005)) for i, t in enumerate((.25, 1.77, 4.62, 9.15))], -18, 1.6)
banco('urto_ghiaccio', [mix((Z(n, 0, .28, u(-3, 0)), 1, 0), (Z(329744, [1.1, 4.09, 5.01, 6.29, 6.55][i], .16, u(-2, 2)), .5, .003), briciole(263905, [.02, 2.45, .25][i % 3], 1800, .25), peso(i, .45)) for i, n in enumerate((406071, 406073, 406074, 406076, 406073))], -15.5, 1.8)
banco('urto_vetro', [mix((Z(n, t, .22, st), .9, 0), (Z(378868, 0, .12, u(-6, -3)), .7, 0), (F(Z(*k, .3), 2500), .16, .03), peso(i, .35)) for i, (n, t, st, k) in enumerate(((378867, 0, -4, (352066, .1)), (378868, 0, 0, (272065, 1.02)), (378867, .16, -6, (245410, .28)), (378867, 0, -7, (272065, .03))))], -16, 1.7)
banco('urto_lama', [mix((Z(n, t, .28, st), 1, 0), (F(Z(191489, 0, .2, -5 + i), 2500), .4, .001)) for i, (n, t, st) in enumerate(((340583, 1.06, 5), (340493, .81, 7), (340583, 2.93, 4), (340493, 3.15, 6)))], -19, 1.4)
# ---- merce: barattoli e scatole che cadono, vetro che si rompe, liquido che esce
banco('lattina', [mix((Z(n, t, .26, u(0, 3)), 1, 0), (Z(340493, t2, .16, 5), .25, 0), (C(passo[i], 0, .1), .3, 0)) for i, (n, t, t2) in enumerate(((141680, .8, .24), (141680, 2.17, 1.4), (141680, 3.2, 2.02), (141680, 3.92, 3.7)))], -21, 1.4)
banco('vetro', [mix((Z(n, t, d, st), 1, 0), (C(passo[i], -2, .1), .4, 0)) for i, (n, t, d, st) in enumerate(((321139, .15, .9, 0), (401619, .07, .8, 0), (245410, 0, .9, -1), (430702, .48, .9, 0), (203370, .04, .6, -2), (272065, .03, .7, 1)))], -17, 1.4)
banco('sciabordio', [Z(n, t, d, st) for n, t, d, st in ((417752, .24, .75, 0), (391948, .05, .4, -2), (269004, .22, .7, -2), (415668, .58, .75, 1), (425824, 2.23, .55, -1))], -20, 1.3)
# ---- armi a distanza
banco('scatto', [mix((Z(418229, .55, .4, st), 1, 0), (Z(412542, 0, .18, -5), .6, .02)) for st in (-2, 0, 1.5)], -18, 1.5)
def tromba(x): x = F(F(np.tanh(x * 5), 480, 3400, 3), 480); return np.tanh(x / np.abs(x).max() * 2.4) # megafono: banda stretta e distorsione
banco('urlo', [tromba(Z(n, t, .7, st)) for n, t, st in ((343955, .07, 0), (391362, 0, -1), (343955, .07, 2), (169628, 0, 0))], -13, 1.6)
banco('fiato', [F(resample(Z(394732, .37, .8, st), int(.30 * SR)) * np.linspace(.15, 1, int(.30 * SR)), 300, 7000) for st in (0, 2, -2)], -24, 1.2)
banco('ombrello', [mix((Z(389170, .15, .35, st), 1, 0), (Z(280205, [1.17, 2.46, 3.06][i], .3, 2), .35, 0), (C('m:metal_open_01', 2, .12), .3, .06)) for i, st in enumerate((-2, 0, 2))], -17, 1.6)
for g in ('clientef', 'clientem', 'collegaf', 'collegam', 'lamentof', 'lamentom'): L = sorted(glob.glob(f'{BAT}/{g}_*.wav')); assert L, g; banco(g, [sf.read(p)[0] for p in L], -15, 1.1)
# ---- fondi che girano in tondo: la coda e' gia' fusa con l'inizio
def giro(x, d, k=.6): n, m = int(d * SR), int(k * SR); x = np.tile(x, 1 + (n + m) // len(x))[:n + m]; r = np.linspace(0, 1, m); y = x[:n].copy(); y[:m] = x[:m] * np.sqrt(r) + x[n:n + m] * np.sqrt(1 - r); return y
def grezzo(n): C(n); x = MEM[n]; return x / np.abs(x).max()
t = np.arange(int(5.6 * SR)) / SR; ronzio = sum(a * np.sin(2 * np.pi * f * t + p) for f, a, p in ((50, 1, 0), (100, .9, 1), (150, .35, 2), (200, .4, .5), (300, .14, 1.4), (400, .1, 0))) * (1 + .08 * np.sin(2 * np.pi * .6 * t))
for n, x, db in (('g_frigo', mix((giro(grezzo('v:loop_machine_01'), 5), .7, 0), (giro(ronzio, 5), .22, 0), (giro(F(G.normal(0, .3, int(5.6 * SR)), 200, 1400), 5), .35, 0)), -26), ('g_aria', mix((giro(F(grezzo('v:loop_ambient_04'), 60, 2500), 9), .6, 0), (giro(F(G.normal(0, .3, int(9.6 * SR)), 90, 700, 1), 9), .8, 0)), -29), ('g_neon', giro(F(np.tanh(3 * ronzio), 90, 3800), 3), -34)): e = np.sqrt((F(x, 120) ** 2).mean()); B[n] = [x * 10 ** (db / 20) / e]
# ---- tutto in fila: uno scatto iniziale fa da riferimento, i decodificatori aggiungono silenzi diversi
R = [np.zeros(int(.1 * SR)), np.ones(60) * .9, np.zeros(int(.3 * SR) - 60)]; pos = .4; IND = {}
for n, L in B.items():
    IND[n] = []
    for x in L:
        if not n.startswith('g_'): x = x.copy()
        else: x = np.concatenate([x[-int(.05 * SR):], x, x[:int(.05 * SR)]]) # margine: i cicli si tagliano dentro, lontano dai bordi compressi
        d = len(x) / SR; IND[n].append([round(pos + (.05 if n.startswith('g_') else 0), 4), round(d - (.1 if n.startswith('g_') else 0), 4)]); R += [x, np.zeros(int(.06 * SR))]; pos += d + int(.06 * SR) / SR
Y = np.concatenate(R).astype(np.float32); os.makedirs(REPO + '/assets/suoni', exist_ok=True); W = '/tmp/_suoni.wav' if len(sys.argv) < 5 else sys.argv[4]; sf.write(W, Y, SR); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', W, '-c:a', 'libmp3lame', '-b:a', '96k', REPO + '/assets/suoni/suoni.mp3'], check=True)
A = {os.path.basename(p)[2:-4]: round(sf.info(p).duration, 2) for p in sorted(glob.glob(REPO + '/assets/suoni/a_*.mp3'))}; M = json.loads(re.search(r'MUSICHE = (.*);', open(REPO + '/src/suoni.js').read())[1]) # le musiche le scrive tools/musica.py
open(REPO + '/src/suoni.js', 'w').write('// Generato da tools/suoni.py: [inizio, durata] in secondi di ogni variante dentro assets/suoni/suoni.mp3, durata degli annunci, musiche presenti.\nexport const VARIANTI = {\n' + ',\n'.join(f'  {n}: {json.dumps(L)}' for n, L in IND.items()) + ' };\n' + f'export const DURATE = {json.dumps(A)};\nexport const MUSICHE = {json.dumps(M)};\n')
print(f'{len(B)} banchi, {sum(map(len, B.values()))} varianti, {pos:.0f} s, {os.path.getsize(REPO + "/assets/suoni/suoni.mp3") / 1024:.0f} KB'); 
for n, L in B.items(): print(f'{n:18s} {len(L)}  picco {max(np.abs(x).max() for x in L):.2f}  durata {min(map(len, L)) / SR:.2f}-{max(map(len, L)) / SR:.2f}')
