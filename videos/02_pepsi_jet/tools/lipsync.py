"""Lip-sync data from dialogue audio: per video frame, how open the mouth is, how round, and speech emphasis.

    python tools/lipsync.py <folder with .mp3 lines> <out mouth.json> [fps]

open     loudness envelope (fast attack, softer release), gated so pauses close the mouth
round    share of low-mid energy (O/U vowels) vs. upper-mid (E/I) -> rounder lips
emph     stressed syllables (loudness onsets), smoothed: drives head nods, brow raises and hand beats
"""
import json, os, subprocess, sys
import numpy as np

SR = 16000


def load(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0


def features(x, fps):
    hop = SR // fps; win = hop * 2; n = max(1, len(x) // hop)
    rms, low, high = np.zeros(n), np.zeros(n), np.zeros(n)
    f = np.fft.rfftfreq(win, 1 / SR); wl = (f >= 250) & (f < 900); wh = (f >= 1600) & (f < 3800)
    w = np.hanning(win)
    for i in range(n):
        seg = x[i * hop: i * hop + win]
        if len(seg) < win: seg = np.pad(seg, (0, win - len(seg)))
        rms[i] = np.sqrt(np.mean(seg ** 2))
        sp = np.abs(np.fft.rfft(seg * w)) ** 2
        low[i], high[i] = sp[wl].sum(), sp[wh].sum()
    ref = np.percentile(rms[rms > 0], 95) if np.any(rms > 0) else 1
    lv = np.clip(rms / (ref + 1e-9), 0, 1.2)
    # envelope: attack 1 frame, release ~3 frames; gate small values so word gaps close the mouth
    env = np.zeros(n); prev = 0
    for i in range(n):
        prev = lv[i] if lv[i] > prev else prev * 0.55 + lv[i] * 0.45
        env[i] = prev
    op = np.clip((env - 0.1) / 0.75, 0, 1)
    op = np.where(op < 0.06, 0, op)
    ratio = low / (low + high + 1e-12)
    rnd = np.clip((ratio - 0.55) / 0.35, 0, 1) * (op > 0)
    # emphasis: positive loudness change (onsets), kept where loud, smoothed over ~0.3 s
    db = 20 * np.log10(rms + 1e-5); on = np.clip(np.diff(db, prepend=db[0]), 0, None) * (lv > 0.45)
    k = np.hanning(max(3, fps // 3)); k /= k.sum(); em = np.convolve(on, k, mode='same')
    em = np.clip(em / (np.percentile(em[em > 0], 90) + 1e-9) if np.any(em > 0) else em, 0, 1)
    r2 = lambda a: [round(float(v), 2) for v in a]
    return {'fps': fps, 'o': r2(op), 'r': r2(rnd), 'e': r2(em)}


if __name__ == '__main__':
    src, out = sys.argv[1], sys.argv[2]; fps = int(sys.argv[3]) if len(sys.argv) > 3 else 30
    data = {}
    for name in sorted(os.listdir(src)):
        if name.endswith(('.mp3', '.wav')):
            data[os.path.splitext(name)[0]] = features(load(os.path.join(src, name)), fps)
            d = data[os.path.splitext(name)[0]]; print(f"{name}: {len(d['o'])} frames, open {np.mean(d['o']):.2f}, round {np.mean(d['r']):.2f}")
    json.dump(data, open(out, 'w'), separators=(',', ':'))
    print('wrote', out)
