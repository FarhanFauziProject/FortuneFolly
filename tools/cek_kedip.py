# Cari kedip 1 frame di video jadi: frame yang beda jauh dari frame sebelum DAN sesudahnya,
# sementara frame sebelum dan sesudahnya mirip (pergantian shot biasa tidak ditandai).
# Pakai: python tools/cek_kedip.py qa/video_kecil.mp4
import subprocess, sys, json, numpy as np
src = sys.argv[1] if len(sys.argv) > 1 else 'qa/video_kecil.mp4'
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-vf', 'scale=160:90,format=gray', '-f', 'rawvideo', '-'], capture_output=True).stdout
a = np.frombuffer(raw, np.uint8).reshape(-1, 90, 160).astype(np.int16)
hits = []
for i in range(1, len(a) - 1):
    pre, post, skip = (np.abs(a[i] - a[i - 1]).mean(), np.abs(a[i + 1] - a[i]).mean(), np.abs(a[i + 1] - a[i - 1]).mean())
    if pre > 6 and post > 6 and skip < min(pre, post) * 0.45: hits.append(round(i / 30, 2))
tl = json.load(open('web/timeline.json', encoding='utf8'))['shots']
def shot(x):
    t = 0
    for e in tl:
        if t <= x < t + e['dur']: return e['id']
        t += e['dur']
print('BERSIH' if not hits else f'{len(hits)} kedip: ' + ', '.join(f'{h}s ({shot(h)})' for h in hits))
