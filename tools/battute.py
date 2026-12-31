"""Registra le battute di clienti e colleghi (src/voci.js) con Qwen3-TTS VoiceDesign (Apache 2.0): ogni battuta ha una persona diversa, descritta a parole.
1. python tools/battute.py registra <cartella del modello> <cartella delle prove> [quante prove per battuta]
2. python tools/battute.py scegli <cartella delle prove> <cartella delle battute>   (riascolta tutto con Whisper e tiene la prova piu' comprensibile e piu' viva)
Nessun filtro sulla voce: l'eta', il fiato e l'umore li recita il modello. Le battute scelte le monta tools/suoni.py."""
import sys, os, json, subprocess, re, difflib, glob, numpy as np, soundfile as sf
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V = json.loads(subprocess.run(['node', '--input-type=module', '-e', f"import * as V from '{REPO}/src/voci.js'; console.log(JSON.stringify(V.BATTUTE))"], capture_output=True, text=True, check=True).stdout)
VERO = ' Parlata italiana spontanea di tutti i giorni, come una registrazione rubata al supermercato: esitazioni, ritmo irregolare, fiato, fine frase che cade. Non legge, non recita, non è un annunciatore.'
CHI = {
 'clientef': ['Donna italiana di ottantadue anni, voce sottile, un poco tremante e roca, indispettita ma educata.', 'Donna italiana di settantacinque anni, voce bassa da fumatrice, ruvida, sbrigativa.', 'Donna italiana di ottantotto anni, voce fragile e ariosa, smarrita, lenta.', 'Donna italiana di settant’anni, voce piena e nasale, lamentosa, cadenza popolare.', 'Donna italiana di settantotto anni, voce acuta e graffiata, polemica, scandalizzata.'],
 'clientem': ['Uomo italiano di ottant’anni, voce roca e catarrosa, seccato e stanco.', 'Uomo italiano di settantacinque anni, voce profonda e impastata, burbero, cadenza popolare.', 'Uomo italiano di ottantasei anni, voce debole e tremante, confuso, fiato corto.', 'Uomo italiano di settantadue anni, voce nasale e secca, puntiglioso, impaziente.', 'Uomo italiano di settantanove anni, voce grave e graffiata, rassegnato, borbotta.'],
 'collegaf': ['Donna italiana di quarant’anni, commessa sfinita, voce bassa e svuotata, gentilezza forzata.', 'Donna italiana di trentacinque anni, voce tesa e sussurrata, spaventata dai capi.'],
 'collegam': ['Uomo italiano di quarantacinque anni, magazziniere sfinito, voce grave e spenta, minaccioso senza alzare il tono.', 'Uomo italiano di trent’anni, voce tesa e nervosa, obbediente, fiato corto.'],
 'lamentof': ['Donna italiana di ottant’anni, voce sottile e tremante. È appena stata colpita e cade: geme di dolore, senza fiato, la voce si spegne.'],
 'lamentom': ['Uomo italiano di ottant’anni, voce roca. È appena stato colpito e cade: geme di dolore, senza fiato, la voce si spegne.'],
}
def registra(mod, out, n=3):
    import torch; torch.set_num_threads(4); from qwen_tts import Qwen3TTSModel; os.makedirs(out, exist_ok=True); M = Qwen3TTSModel.from_pretrained(mod, device_map='cpu', dtype=torch.float32)
    for c in range(n):
        for g, L in V.items():
            for i, t in enumerate(L):
                p = f'{out}/{g}_{i}_{c}.wav'
                if os.path.exists(p): continue
                torch.manual_seed(1978 + c * 100 + i); w, sr = M.generate_voice_design(text=t, language='Italian', instruct=CHI[g][i % len(CHI[g])] + VERO, max_new_tokens=160); sf.write(p, w[0], sr); print(p, round(len(w[0]) / sr, 1), flush=True)
def scegli(da, out):
    os.makedirs(out, exist_ok=True)
    from scipy.signal import butter, sosfilt, resample_poly; from faster_whisper import WhisperModel; W = WhisperModel('small', device='cpu', compute_type='int8', cpu_threads=4); puro = lambda s: re.sub(r'[^a-zà-ù0-9 ]', '', s.lower().replace('’', ' ').replace("'", ' ')).split()
    for g, L in V.items():
        for i, t in enumerate(L):
            R = []
            for p in sorted(glob.glob(f'{da}/{g}_{i}_*.wav')):
                x, sr = sf.read(p); y = resample_poly(x, 2, 3) if sr == 24000 else x; s = ' '.join(q.text for q in W.transcribe(y.astype(np.float32), language='it', beam_size=3)[0]); q = difflib.SequenceMatcher(None, ' '.join(puro(t)), ' '.join(puro(s))).ratio()
                n = 960; T = []  # altezza della voce, per scartare le letture piatte
                for a in range(0, len(x) - 2 * n, n):
                    b = x[a:a + 2 * n] - x[a:a + 2 * n].mean()
                    if np.sqrt((b * b).mean()) < .02: continue
                    c = np.correlate(b, b, 'full')[2 * n - 1:]; k = 60 + int(np.argmax(c[60:400])); T += [sr / k] if c[k] > .45 * c[0] else []
                viva = float(np.std(12 * np.log2(np.array(T) / np.median(T)))) if len(T) > 6 else 0; d = len(x) / sr; R.append((q - (.25 if d > 6 or d < .7 else 0) + min(viva, 4) * .02, q, viva, d, p, s.strip()))
            R.sort(reverse=True); v = R[0]; x, sr = sf.read(v[4]); x = resample_poly(x, 147, 80); x = sosfilt(butter(2, 90, 'high', fs=44100, output='sos'), x); k = np.where(np.abs(x) > .015 * np.abs(x).max() * 2)[0]; x = x[max(0, k[0] - 1300):k[-1] + 5000]; f = min(3000, len(x)); x[-f:] *= np.linspace(1, 0, f); sf.write(f'{out}/{g}_{i}.wav', x / np.abs(x).max() * .9, 44100); print(f'{v[1]:.2f} viva {v[2]:.1f} {v[3]:.1f}s {g}_{i} {os.path.basename(v[4])}: {v[5]}', flush=True)
registra(sys.argv[2], sys.argv[3], int((sys.argv + [3])[4]) if len(sys.argv) > 4 else 3) if sys.argv[1] == 'registra' else scegli(*sys.argv[2:4])
