"""Registra annunci e battute di src/voci.js con Kokoro (voci italiane, licenza Apache 2.0) e li riascolta con Whisper.
uso: python tools/voci.py <cartella con kokoro.onnx e voices.bin> <cartella di lavoro> [riascolta]   (riascolta: non registra, controlla soltanto)
Gli annunci passano da un altoparlante a tromba (banda stretta, un filo di saturazione) e finiscono in assets/suoni/a_*.mp3;
le battute restano in WAV nella cartella di lavoro: le monta tools/suoni.py insieme agli altri suoni."""
import sys, os, json, subprocess, re, difflib, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
MOD, LAV = sys.argv[1:3]; REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = REPO + '/assets/suoni'; os.makedirs(OUT, exist_ok=True); os.makedirs(LAV, exist_ok=True)
V = json.loads(subprocess.run(['node', '--input-type=module', '-e', f"import * as V from '{REPO}/src/voci.js'; console.log(JSON.stringify(V))"], capture_output=True, text=True, check=True).stdout)
from kokoro_onnx import Kokoro
K = Kokoro(MOD + '/kokoro.onnx', MOD + '/voices.bin'); VOCE = {'s': 'if_sara', 'n': 'im_nicola'}; SR = 44100
def di(t, v, vel):
    a, sr = K.create(t.replace('’', "'"), voice=VOCE[v], speed=vel, lang='it'); a = resample_poly(a, 147, 80).astype(np.float64); assert sr == 24000
    e = np.abs(a) > .012; i = np.where(e)[0]; a = a[max(0, i[0] - 900):i[-1] + 3500]; a[-2000:] *= np.linspace(1, 0, 2000); return a / np.abs(a).max()
def banda(x, a, b, n=2): return sosfilt(butter(n, [a, b], 'band', fs=SR, output='sos'), x)
def comprime(x, soglia=.12, rapporto=4):
    env = np.sqrt(np.maximum(1e-9, sosfilt(butter(1, 12, 'low', fs=SR, output='sos'), x * x))); g = np.where(env > soglia, (env / soglia) ** (1 / rapporto - 1), 1); return x * g
def tromba(x): # le consonanti stanno fra 1 e 5 kHz: si alzano, senno' nel rimbombo del capannone le parole si perdono
    y = banda(x, 260, 6200); y += .55 * banda(x, 1500, 4800); y = comprime(y / np.abs(y).max()); y /= np.abs(y).max(); y = np.tanh(y * 1.9); y += np.random.default_rng(4).normal(0, .0016, len(y)); return y / np.abs(y).max() * .92
def mp3(x, p, k='64k'): sf.write(LAV + '/t.wav', x, SR); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', LAV + '/t.wav', '-ac', '1', '-c:a', 'libmp3lame', '-b:a', k, p], check=True)
def filtro(x, f): sf.write(LAV + '/i.wav', x, SR); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', LAV + '/i.wav', '-af', f, '-ar', str(SR), LAV + '/o.wav'], check=True); return sf.read(LAV + '/o.wav')[0]
fatti = []; SOLO = len(sys.argv) > 3
for n, (v, t) in [(f'a_{i}', a) for i, a in enumerate(V['ANNUNCI'])] + [(f'a_{k}', a) for k, a in V['ENTRATE'].items()]:
    p = f'{OUT}/{n}.mp3'; SOLO or mp3(tromba(di(t, v, .90)), p); fatti.append((n, t, p))
ST = 2 ** (1 / 12)
for g, L in V['BATTUTE'].items():
    for i, t in enumerate(L):
        if SOLO: fatti.append((f'{g}_{i}', t, f'{LAV}/{g}_{i}.wav')); continue
        v = 's' if g.endswith('f') else 'n'; x = di(t, v, .86 if g.startswith('cliente') else .95)
        if g.startswith('cliente'): r = ST ** (-1.5 if v == 's' else -1); x = filtro(x, f'asetrate={int(SR * r)},aresample={SR},atempo={min(1.12, 1 / r):.3f},tremolo=f=6.2:d=0.22,vibrato=f=5.6:d=0.10') # voce d'eta': piu' bassa, tremante
        else: r = ST ** -4; b = filtro(x, f'asetrate={int(SR * r)},aresample={SR},atempo={1 / r:.4f}'); m = min(len(x), len(b)); x = .75 * x[:m] + .6 * b[:m] # dipendenti: sotto la voce ce n'e' un'altra
        x = comprime(banda(x / np.abs(x).max(), 110, 9000)); x = x / np.abs(x).max() * .9; p = f'{LAV}/{g}_{i}.wav'; sf.write(p, x, SR); fatti.append((f'{g}_{i}', t, p))
from faster_whisper import WhisperModel
W = WhisperModel('small', device='cpu', compute_type='int8', cpu_threads=4); puro = lambda s: re.sub(r'[^a-zà-ù0-9 ]', '', s.lower().replace('’', '')).replace("'", ''); peggio = 1
for n, t, p in fatti:
    s = ' '.join(x.text for x in W.transcribe(np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32), language='it', beam_size=3)[0]); q = difflib.SequenceMatcher(None, puro(t), puro(s)).ratio(); d = len(sf.read(p)[0]) / SR if p.endswith('wav') else sf.info(p).duration; print(f'{q:.2f} {d:4.1f}s {n}: {s.strip()}', flush=True)
