"""Koreksi VO v4 (perintah revisi luar 79/100) tanpa membuat ulang narasi panjang:
  1. vo1: buang "The woman who had led the government's Prohibition cases became the industry's lawyer." (bocoran twist di hook)
  2. vo1: ganti "And nobody came to check how long that juice sat in the basement." (klaim absolut) dengan kalimat baru
          "And unless liquor was being sold there, agents couldn't even get a warrant to search a home." (Volstead Act §25)
  3. vo2: ganti "The company asked Willebrandt..." dengan "Vino Sano asked Willebrandt to defend its salesmen." (perusahaan jelas)
  4. d14: buang "Sorry, but" dari kutipan Willebrandt (TIME hanya mencatat "I never take Prohibition cases")
Potongan selalu di jeda (tanpa suara), sambungan diberi fade 10-20 ms. Versi lama disimpan di audio/v3/.
Sesudah ini: transkrip ulang kata (faster-whisper) -> vo_narasi_words.json, lalu tools/vo_build.py.

  python videos/03_grape_bricks/tools/vo_edit_v4.py
"""
import json, os, shutil, subprocess
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(ROOT, *a)
SR = 44100
try:
    import imageio_ffmpeg; FF = imageio_ffmpeg.get_ffmpeg_exe()
except Exception:
    FF = 'ffmpeg'

def load(p, sr=SR):
    raw = subprocess.run([FF, '-v', 'error', '-i', p, '-ar', str(sr), '-ac', '1', '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()

def save(x, p):
    subprocess.run([FF, '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-b:a', '192k', p], input=x.astype(np.float32).tobytes(), check=True)

def trim(x, thr_db=-42, pad=0.03):
    env = np.convolve(np.abs(x), np.ones(441) / 441, 'same'); on = np.where(env > 10 ** (thr_db / 20))[0]
    a, b = max(0, on[0] - int(pad * SR)), min(len(x), on[-1] + int(pad * SR)); y = x[a:b].copy()
    f = int(0.01 * SR); y[:f] *= np.linspace(0, 1, f); y[-f:] *= np.linspace(1, 0, f); return y

def rms_active(x):
    env = np.convolve(x * x, np.ones(2205) / 2205, 'same'); act = env[env > np.percentile(env, 60)]; return float(np.sqrt(act.mean()))

def quiet(x, t, span=0.12):
    """titik paling sunyi di sekitar t (detik) supaya potongan jatuh di jeda"""
    a, b = int((t - span) * SR), int((t + span) * SR); env = np.convolve(x * x, np.ones(220) / 220, 'same')
    return (a + int(np.argmin(env[a:b]))) / SR

def splice(x, t0, t1, ins=None, pre=0.0, post=0.0):
    a, b = int(quiet(x, t0) * SR), int(quiet(x, t1) * SR)
    f = int(0.01 * SR); head, tail = x[:a].copy(), x[b:].copy()
    head[-f:] *= np.linspace(1, 0, f); tail[:f] *= np.linspace(0, 1, f)
    mid = [np.zeros(int(pre * SR), np.float32)] + ([ins] if ins is not None else []) + [np.zeros(int(post * SR), np.float32)]
    return np.concatenate([head] + mid + [tail])

def main():
    os.makedirs(P('audio', 'v3'), exist_ok=True)
    for f in ('vo1.mp3', 'vo2.mp3', 'vo_narasi_words.json'):
        if not os.path.exists(P('audio', 'v3', f)): shutil.copy(P('audio', f), P('audio', 'v3', f))
    if not os.path.exists(P('audio', 'v3', 'd14_willebrandt.mp3')): shutil.copy(P('audio', 'dialog', 'd14_willebrandt.mp3'), P('audio', 'v3', 'd14_willebrandt.mp3'))
    W = json.load(open(P('audio', 'v3', 'vo_narasi_words.json')))
    v1, v2 = load(P('audio', 'v3', 'vo1.mp3')), load(P('audio', 'v3', 'vo2.mp3'))
    lvl = rms_active(np.concatenate([v1, v2]))
    newA = trim(load(P('audio', 'v4_new', 'n_search_warrant.mp3'))); newA *= lvl / rms_active(newA)
    newB = trim(load(P('audio', 'v4_new', 'n_vinosano_asked.mp3'))); newB *= lvl / rms_active(newB)

    def at(words, first, nxt):
        """mulai kata `first` dan mulai kata `nxt` sesudahnya (dari transkrip v3)"""
        for i, (a, b, w) in enumerate(words):
            if w.strip().lower().startswith(first[0]) and all(words[i + k][2].strip().lower().startswith(first[k]) for k in range(len(first))):
                for j in range(i + 1, len(words)):
                    if all(words[j + k][2].strip().lower().startswith(nxt[k]) for k in range(len(nxt))): return a, words[j][0], words[j - 1][1]
        raise SystemExit(f'tidak ketemu: {first}')
    w1, w2 = W['vo1.mp3'], W['vo2.mp3']
    # edit dari belakang ke depan supaya waktu yang belum diedit tidak bergeser
    s, n, e = at(w1, ['and', 'nobody'], ['so', 'a', 'california']); v1 = splice(v1, s - 0.08, e + 0.25, newA, pre=0.08, post=0.25)
    s, n, e = at(w1, ['the', 'woman'], ['and', 'the', 'united']); v1 = splice(v1, s - 0.06, n - 0.06)
    s, n, e = at(w2, ['the', 'company', 'asked'], ['the', 'lawyer']); v2 = splice(v2, s - 0.08, e + 0.2, newB, pre=0.05, post=0.2)
    save(v1, P('audio', 'vo1.mp3')); save(v2, P('audio', 'vo2.mp3'))
    d = load(P('audio', 'v3', 'd14_willebrandt.mp3')); y = d[int(1.36 * SR):].copy(); f = int(0.02 * SR); y[:f] *= np.linspace(0, 1, f)
    save(y, P('audio', 'dialog', 'd14_willebrandt.mp3'))
    print(f'vo1 {len(v1) / SR:.2f} dtk, vo2 {len(v2) / SR:.2f} dtk, d14 {len(y) / SR:.2f} dtk')

    from faster_whisper import WhisperModel          # kata + waktu baru (tanpa kredit)
    m = WhisperModel('small.en', device='cpu', compute_type='int8'); out = {}
    for f in ('vo1.mp3', 'vo2.mp3'):
        segs, _ = m.transcribe(load(P('audio', f), 16000), word_timestamps=True, language='en')
        out[f] = [[round(w.start, 3), round(w.end, 3), w.word] for sg in segs for w in sg.words]
    json.dump(out, open(P('audio', 'vo_narasi_words.json'), 'w'), indent=0)
    print('kata:', {k: len(v) for k, v in out.items()})

if __name__ == '__main__':
    main()
