"""Prepara le musiche: python tools/musica.py nome=file.mp3 ... (nomi in docs/SUONI.md)
Toglie silenzi e introduzioni fiacche, cerca due punti del brano che si somigliano (armonia e timbro su 3 s) e taglia li': alla fine del file resta una coda che il gioco sovrappone al suo stesso inizio, cosi' la ripetizione non stacca.
Porta tutto a -16 LUFS e toglie le etichette. Scrive assets/musica/<nome>.mp3 e la riga MUSICHE di src/suoni.js: {nome: secondi a cui riparte; 0 = non si ripete}."""
import json, os, re, subprocess, sys
import numpy as np
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SR, N, HOP, CODA = 44100, 4096, 2205, 3.0
DAL = dict(boss1=(6, 12), boss2=(15, 21)) # secondi fra cui puo' cominciare il ciclo: i boss partono gia' pieni
def leggi(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
def tratti(m):
    fr = np.fft.rfftfreq(N, 1 / SR); F = np.abs(np.stack([np.fft.rfft(m[i:i + N] * np.hanning(N)) for i in range(0, len(m) - N, HOP)])).astype(np.float32); ok = (fr > 60) & (fr < 5000); no = np.round(12 * np.log2(fr[ok] / 440)).astype(int)
    C = np.stack([F[:, ok][:, no % 12 == k].sum(1) for k in range(12)], 1); b = np.geomspace(50, 10000, 25); T = np.stack([F[:, (fr >= u) & (fr < v)].sum(1) for u, v in zip(b, b[1:])], 1)
    un = lambda a: a / (np.linalg.norm(a, axis=1, keepdims=True) + 1e-6); T = np.log1p(T); return np.hstack([un(C - C.mean(1, keepdims=True)), un(T - T.mean(0)) * .8])
def ciclo(x, nome):
    m = x.mean(1); e = np.array([np.sqrt(np.mean(m[i:i + SR] ** 2)) for i in range(0, len(m) - SR, SR)]); alto = np.median(e); fine = len(e) - next(i for i, v in enumerate(e[::-1]) if v > alto * .6); lo, hi = DAL.get(nome, (0, 25)); F = tratti(m); p = HOP / SR; w = int(CODA / p); best = (-9,)
    cs = np.cumsum
    for b in range(int(max(fine * .62, 20) / p), int((fine - CODA) / p)):
        for a in range(int(lo / p), int(hi / p), 1):
            s = float((F[a:a + w:4] * F[b:b + w:4]).sum(1).mean()) + .10 * (b - a) * p / fine
            if s > best[0]: best = (s, a, b)
    s, a, b = best; a, b = a * HOP, b * HOP; n = int(CODA * SR); A = np.abs(m[a:a + n]); r = int(.06 * SR); en = lambda q: np.convolve(np.abs(q), np.ones(220) / 220, 'same')[::44]; A = en(m[a:a + n]); L = [(float(np.corrcoef(A, en(m[b + d:b + d + n]))[0, 1]), d) for d in range(-r, r, 88) if b + d + n <= len(m)]; c, d = max(L)
    return a, b + d, s, c
def fai(nome, f):
    x = leggi(f); m = np.abs(x).max(1); su = np.nonzero(m > .004)[0]; x = x[max(0, su[0] - 400):su[-1]]
    if nome == 'fine': y, giro = x, 0
    else: a, b, s, c = ciclo(x, nome); y, giro = x[a:b + int(CODA * SR)].copy(), (b - a) / SR; print(nome, f'da {a / SR:.1f} a {b / SR:.1f} s, ciclo {giro:.1f} s, somiglianza {s:.2f}, attacchi {c:.2f}')
    os.makedirs(REPO + '/assets/musica', exist_ok=True); g = subprocess.run(['ffmpeg', '-v', 'info', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'ebur128', '-f', 'null', '-'], input=y.tobytes(), capture_output=True).stderr.decode(); lu = float(re.findall(r'I:\s+(-[\d.]+) LUFS', g)[-1])
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', f'volume={-16 - lu:.2f}dB,alimiter=limit=.89:level=false', '-map_metadata', '-1', '-c:a', 'libmp3lame', '-b:a', '128k', f'{REPO}/assets/musica/{nome}.mp3'], input=y.tobytes(), check=True)
    return round(giro, 3)
if __name__ == '__main__':
    p = REPO + '/src/suoni.js'; s = open(p).read(); q = re.search(r'export const MUSICHE = (.*);', s); M = json.loads(q[1]); M = M if isinstance(M, dict) else {}
    for a in sys.argv[1:]: n, f = a.split('=', 1); M[n] = fai(n, f)
    s = open(p).read(); open(p, 'w').write(s.replace(q[0], f'export const MUSICHE = {json.dumps(M)};'))
