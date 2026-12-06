"""Amplop suara VO per frame (24 fps) untuk gerak mulut: audio/vo.mp3 -> audio/vo_env24.json {fps, env[0..1]}.

  python videos/03_grape_bricks/tools/env24.py
"""
import json, os, subprocess
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPS, SR = 24, 48000
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(ROOT, 'audio', 'vo.mp3'), '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                     capture_output=True, check=True).stdout
x = np.frombuffer(raw, np.float32)
h = SR // FPS; n = len(x) // h
rms = np.sqrt((x[:n * h].reshape(n, h) ** 2).mean(1))
voiced = rms[rms > np.percentile(rms, 35)]
ref = np.percentile(voiced, 90) if len(voiced) else 1.0
env = np.clip(rms / max(ref, 1e-6), 0, 1)
json.dump({'fps': FPS, 'env': [round(float(v), 3) for v in env]}, open(os.path.join(ROOT, 'audio', 'vo_env24.json'), 'w'))
print(f'{n} frame, median {np.median(env):.3f}')
