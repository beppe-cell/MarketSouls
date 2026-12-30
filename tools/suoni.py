"""Monta i suoni del gioco: ogni variante e' fatta a strati (attacco, corpo, coda) da registrazioni CC0 e da rumore modellato.
uso: python tools/suoni.py <cartella dei pacchetti estratti> <cartella delle battute di tools/voci.py>
Scrive assets/suoni/suoni.mp3 (tutto in fila, una sola richiesta) e src/suoni.js (dove comincia e quanto dura ogni variante).
Pacchetti, tutti CC0 da opengameart.org: 37-hitspunches, 8-wet-squish-slurp-impacts, 35-wooden-crackshitsdestructions (Independent.nu),
50-rpg-sound-effects (Kenney), 100-cc0-sfx, 100-cc0-sfx-2, 100-cc0-metal-and-wood-sfx, 80-cc0-rpg-sfx, 80-cc0-creature-sfx (rubberduck), different-steps (TinyWorlds)."""
import sys, os, re, glob, json, subprocess, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, resample
SRC, BAT = sys.argv[1:3]; REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SR = 44100; G = np.random.default_rng(1978); FILE = {}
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
banco('swing_spazzolone', [mix((aria(420, .34), 1, 0), (F(aria(1900, .30, 0), 1500), .35, .02), (C(panno[i % 4], u(-1, 2), .22), .22, 0)) for i in range(5)], -19)
banco('swing_mannaia', [mix((aria(620, .27, .15), 1, 0), (F(C(['knifeSlice', 'knifeSlice2'][i % 2], u(-3, 1), .2, dal=1), 2500), .22, .03), (C(panno[(i + 1) % 4], u(0, 2), .2), .2, 0)) for i in range(5)], -19)
banco('swing_baguette', [mix((aria(760, .23, .2), 1, 0), (C(panno[(i + 2) % 4], u(1, 3), .18), .25, 0)) for i in range(5)], -20)
banco('forte_spazzolone', [mix((aria(270, .46, .5), 1, 0), (aria(1300, .34, 0), .3, .06), (C('cloth1', u(-3, -1), .3), .35, 0)) for i in range(4)], -17)
banco('forte_mannaia', [mix((aria(330, .42, .4), 1, 0), (F(C('knifeSlice2', u(-5, -3), .3, dal=1), 1800), .25, .08), (C('cloth3', u(-2, 0), .3), .3, 0)) for i in range(4)], -17)
banco('forte_baguette', [mix((aria(430, .36, .4), 1, 0), (C('cloth1', u(-1, 1), .3), .3, 0)) for i in range(4)], -17.5)
# ---- armi: colpo a segno. corpo = pugni registrati, attacco = la materia dell'arma
pug = ['hit10', 'hit12', 'hit15', 'hit17', 'hit23', 'hit25', 'hit31', 'hit37', 'hit32', 'hit27']; bassi = ['hit19', 'hit22', 'hit24', 'hit29', 'hit34', 'hit02']; legni = ['m:wood_hit_01', 'm:wood_hit_03', 'm:wood_hit_04', 'v:wood_hit_02', 'v:wood_hit_03', 'm:wood_hit_08']
crosta = ['m:wood_breaking_01', 'm:wood_breaking_02', 'm:wood_cracking_01', 'm:wood_cracking_02', 'm:wood_cracking_03', 'm:wood_cracking_04']; umido = ['impactsplat01', 'impactsplat06', 'impactsplat02', 'impactsplat03']; lama = ['m:metal_hit_01', 'm:metal_hit_03', 'v:metal_hit_02', 'm:metal_hit_04', 'chop', 'm:metal_sheet_05']
setole = lambda: F(rumore(.13, [0, 1, .5, .2, .06, 0], [3200, 2400], 8000, .8), 1200)
def spaz(i, f=0): return mix((C(pug[i % 10], u(-2, 1) - f * 3, .32), 1, 0), (C(legni[i % 6], u(-3, 1) - f * 2, .22), .55, 0), (setole(), .28, .004), (tuono(120, 52, .26, 13), .5 + .25 * f, 0))
def mann(i, f=0): return mix((C(pug[(i + 3) % 10], u(-3, 0) - f * 2, .3), .9, 0), (C(lama[i % 6], u(-4, 0), .16), .38, 0), (C(umido[i % 4], u(-2, 2), .34 + .12 * f), .42, .012), (tuono(105, 46, .28, 12), .5 + .3 * f, 0))
def bagu(i, f=0): return mix((C(pug[(i + 6) % 10], u(-1, 2) - f * 2, .28), .85, 0), (C(crosta[i % 6], u(-2, 3), .28), .6, 0), (C('m:wood_misc_0' + str(1 + i % 6), u(2, 5), .2), .18, .05), (tuono(140, 60, .2, 16), .4 + .25 * f, 0))
for n, f in (('spazzolone', spaz), ('mannaia', mann), ('baguette', bagu)): banco('colpo_' + n, [f(i) for i in range(6)], -14, 1.9); banco('pesante_' + n, [mix((f(i + 6, 1), 1, 0), (C(bassi[i % 6], u(-3, 0), .4), .7, 0)) for i in range(4)], -12, 2.2)
banco('critico', [mix((C(bassi[i], -3, .5), 1, 0), (C(pug[i * 2], -2, .3), .8, 0), (C(['crack10', 'crack08', 'crack07', 'crack09'][i], u(-3, 0), .45), .55, .01), (C(umido[i], -3, .6), .4, .02), (tuono(95, 32, .75, 4.5), .9, 0)) for i in range(4)], -10.5, 2.4)
banco('calcio', [mix((C(['hit33', 'hit35', 'hit21'][i], u(-1, 1), .4), 1, 0), (C('cloth1', u(1, 3), .25), .3, 0), (C('dropLeather', 0, .2), .4, 0), (tuono(90, 42, .3, 11), .6, 0)) for i in range(3)], -12, 2)
# ---- parata col cesto: plastica e filo di ferro, poi il corpo che assorbe
cesto = ['m:metal_sheet_01', 'm:metal_sheet_02', 'm:metal_sheet_05', 'm:metal_sheet_06', 'm:metal_hit_03']
banco('parata', [mix((C(cesto[i], u(-3, 1), .3), .8, 0), (C(legni[i], u(-1, 2), .15), .5, 0), (C(pug[i], -3, .22), .6, 0), (C('a:spring_0' + str(3 + i % 2), u(-2, 2), .3), .16, .01), (tuono(130, 60, .16, 18), .4, 0)) for i in range(5)], -14, 1.7)
banco('perfetta', [mix((C(cesto[i], u(0, 3), .35), .7, 0), (campana([830, 932, 988][i], 1.1), .55, 0), (C('v:metal_hit_01', u(-1, 1), .5), .7, 0), (C(bassi[i], -2, .3), .7, 0), (tuono(110, 38, .5, 7), .7, 0)) for i in range(3)], -11.5, 1.8)
banco('rotta', [mix((C(cesto[i + 1], -5, .4), .8, 0), (C('m:metal_falling_0' + str(1 + i % 2), u(-4, -1), .9, dal=1), .45, .10), (C(crosta[i], -4, .4), .6, .01), (C(bassi[i], -4, .4), .9, 0), (tuono(85, 35, .5, 7), .7, 0)) for i in range(3)], -12, 2)
banco('ferito', [mix((C(['hit19', 'hit28', 'hit30', 'hit26', 'hit20'][i], u(-2, 0), .4), 1, 0), (C(panno[i % 4], u(-1, 2), .3), .35, .01), (C('c:breath', u(-3, 0), .3), .25, .06), (tuono(100, 40, .4, 8), .7, 0)) for i in range(5)], -13, 2)
# ---- corpi
passo = [f'footstep0{i}' for i in (0, 1, 5, 6, 7, 8)] + ['stone01', 'v:footstep_wood_03']
banco('passo', [mix((C(p, u(-2, 0), .2), 1, 0), (F(C(p, 3, .08), 1800), .25, .035), (tuono(95, 60, .09, 34), .3, 0)) for p in passo], -27, 1.3)
banco('bagnato', [mix((C(passo[i], -1, .2), .8, 0), (C('v:footstep_wet_0' + str(1 + i % 3), u(-2, 2), .28, dal=1), .7, .0)) for i in range(6)], -26, 1.3)
banco('rotola', [mix((C(panno[i], -2, .4, dal=1), .8, 0), (C('hit35', u(-1, 2), .25), .55, .10), (C('dropLeather', u(-1, 1), .25), .6, .13), (C(panno[(i + 1) % 4], 1, .35, dal=1), .6, .25), (C(passo[i], -2, .2), .6, .43)) for i in range(4)], -19, 1.5)
banco('tonfo', [mix((C(['hit07', 'hit08', 'hit21', 'hit36'][i], u(-4, -2), .45), 1, 0), (C('cloth1', -3, .4), .5, 0), (C('v:door_03', u(-5, -3), .3), .45, .01), (C(bassi[i], -5, .3), .6, .14 + .05 * i), (tuono(75, 36, .4, 9), .8, 0)) for i in range(4)], -15, 1.9)
banco('scivola', [rumore(.4, [0, 1, .6, .3, .1, 0], [2300 * u(.9, 1.1), 1300, 700], 7000, 2.2) for i in range(2)], -26)
# ---- cose
ruota = lambda: sum((lambda k: np.pad(k, (int(t * SR), int(.75 * SR) - int(t * SR) - len(k)))[:int(.75 * SR)])(C('m:metal_hit_0' + str(1 + i % 5), u(-2, 4), .09) * u(.3, 1)) for i, t in enumerate(np.sort(G.uniform(0, .6, 9))))
banco('carrello', [mix((ruota(), .7, 0), (rumore(.75, [0, .5, 1, .9, .4, 0], [420, 520, 380], 2600, .7, .4), .5, 0), (C('m:metal_sheet_0' + str(3 + i), -2, .4), .8, .02), (C(bassi[i], -2, .3), .5, .02)) for i in range(4)], -17)
banco('catena', [mix((C(f'r:chain_0{i + 1}', u(-3, 0), .6, dal=1), 1, 0), (C('m:metal_hit_03', -5, .3), .3, .03)) for i in range(3)], -21)
banco('carne', [mix((C(bassi[i], -4, .4), 1, 0), (C(umido[i], -3, .4), .55, .005), (C(f'r:chain_0{i + 1}', -2, .6, dal=1), .3, .08), (tuono(80, 40, .3, 10), .6, 0)) for i in range(3)], -14, 1.8)
banco('lancio', [mix((aria(1100, .2, 0), 1, 0), (C('a:paper_0' + str(i + 1), u(0, 3), .22, dal=1), .5, 0)) for i in range(3)], -21)
banco('moneta', [C(['r:item_coins_01', 'r:item_coins_03', 'handleCoins', 'r:item_coins_02'][i], u(-2, 1), .5) for i in range(4)], -22)
banco('timbro', [mix((C('a:slam_02', -6, .5), 1, 0), (C('v:door_03', -7, .5), .7, 0), (C(bassi[i], -6, .5), .9, 0), (tuono(78, 27, .9, 4), 1.1, 0), (C('m:metal_slam_01', -4, .5), .5, .01)) for i in range(3)], -10, 2.3)
banco('orologio', [mix((C('a:switch_01', -4, .2), .6, 0), (C('m:metal_slam_01', 1, .3), .9, .07), (C('a:slam_04', 0, .3), .5, .075), (C('m:metal_spring_01', -2, .4), .3, .12), (campana(1318, 1.6), .42, .30)) for i in range(1)], -15)
banco('prendi', [mix((C(panno[i], 2, .25, dal=1), .5, 0), (C(['handleSmallLeather', 'bookFlip3', 'v:items_01'][i], 0, .3, dal=1), .5, .04), (campana([880, 988, 1047][i], .7), .4, .10), (campana([1320, 1480, 1568][i], .8), .3, .18)) for i in range(3)], -20)
banco('ui', [C(['v:switch_01', 'v:switch_02', 'a:switch_02'][i], 0, .1) for i in range(3)], -27)
banco('no', [mix((C('m:lock_open_01', -4, .16), .8, 0), (tuono(165, 120, .16, 12), .5, 0), (tuono(130, 96, .2, 11), .5, .13)) for i in range(1)], -21)
banco('sorso', [mix((C('m:metal_open_01', 3, .14), .3, 0), (rumore(.4, [0, .5, 1, .7, .2, 0], [1500, 1150, 1900], 5200, 3.5), .8, .10), (tuono(210, 130, .10, 26), .8, .55), (tuono(190, 120, .11, 24), .8, .74), (C('c:breath', -2, .3), .35, .92)) for i in range(2)], -20)
fascia = lambda a, b: mix(*[(C('m:metal_sheet_0' + str(1 + int(G.integers(0, 6))), u(-7, -3), .16), u(.4, 1), t) for t in np.arange(a, b, .075)])
banco('serranda', [mix((fascia(0, 1.75), .8, 0), (rumore(1.9, [0, 1, .9, .9, .7, 0], [150, 240, 300], 900, .8, .6), .8, 0), (C('m:metal_slam_01', -5, .6), 1.2, 1.80), (C('hit21', -5, .5), .9, 1.80))], -14, 1.8)
banco('neon', [mix((F(np.tanh(6 * np.sin(2 * np.pi * 100 * np.arange(int(d * SR)) / SR)) * np.linspace(1, .2, int(d * SR)), 900, 6000), .5, 0), (C('v:hit_03', 5, .03), .6, 0)) for d in (.05, .08, .12, .07)], -29)
banco('dindon', [mix((campana(659, 2.2), 1, 0), (campana(523, 2.6), 1, .62))], -15)
# ---- versi: i mostri non parlano soltanto
banco('ruggito', [mix((C(['r:creature_roar_02', 'r:creature_roar_03', 'c:roar_02', 'r:creature_roar_01'][i], u(-4, -2), 1.3, dal=1), 1, 0), (C(['c:troll_02', 'c:monster_03', 'c:troll_03', 'c:monster_07'][i], -7, 1.2, dal=1), .6, .05), (rumore(1.1, [0, .6, 1, .7, .2, 0], [240, 420, 260], 1800, 1.6, .3), .35, 0), (C('m:metal_sheet_03', -9, .9, dal=1), .25, .1)) for i in range(4)], -13, 2.2)
banco('verso', [mix((C(['c:grunt_01', 'c:grunt_03', 'r:creature_monster_04', 'c:grunt_02', 'r:creature_monster_03'][i], u(-2, 1), .7, dal=1), 1, 0), (C('c:breath', -4, .4, dal=1), .25, .05)) for i in range(5)], -18)
for g in ('clientef', 'clientem', 'collegaf', 'collegam'): L = sorted(glob.glob(f'{BAT}/{g}_*.wav')); assert L, g; banco(g, [sf.read(p)[0] for p in L], -15, 1.1)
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
Y = np.concatenate(R).astype(np.float32); os.makedirs(REPO + '/assets/suoni', exist_ok=True); W = '/tmp/_suoni.wav' if len(sys.argv) < 4 else sys.argv[3]; sf.write(W, Y, SR); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', W, '-c:a', 'libmp3lame', '-b:a', '96k', REPO + '/assets/suoni/suoni.mp3'], check=True)
A = {os.path.basename(p)[2:-4]: round(sf.info(p).duration, 2) for p in sorted(glob.glob(REPO + '/assets/suoni/a_*.mp3'))}; M = json.loads(re.search(r'MUSICHE = (.*);', open(REPO + '/src/suoni.js').read())[1]) # le musiche le scrive tools/musica.py
open(REPO + '/src/suoni.js', 'w').write('// Generato da tools/suoni.py: [inizio, durata] in secondi di ogni variante dentro assets/suoni/suoni.mp3, durata degli annunci, musiche presenti.\nexport const VARIANTI = {\n' + ',\n'.join(f'  {n}: {json.dumps(L)}' for n, L in IND.items()) + ' };\n' + f'export const DURATE = {json.dumps(A)};\nexport const MUSICHE = {json.dumps(M)};\n')
print(f'{len(B)} banchi, {sum(map(len, B.values()))} varianti, {pos:.0f} s, {os.path.getsize(REPO + "/assets/suoni/suoni.mp3") / 1024:.0f} KB'); 
for n, L in B.items(): print(f'{n:18s} {len(L)}  picco {max(np.abs(x).max() for x in L):.2f}  durata {min(map(len, L)) / SR:.2f}-{max(map(len, L)) / SR:.2f}')
