# Retime web/timeline.json to the VO: find each shot's line in the script, estimate when it is spoken
# (character-proportional inside each VO part), snap to the nearest real pause, write new durations.
import json, re, subprocess, sys
ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
parts = [open(f'{ROOT}/audio/vo_part{i}.txt', encoding='utf8').read() for i in (1, 2)]
durs = [float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'{ROOT}/audio/vo{i}.mp3'], capture_output=True, text=True).stdout) for i in (1, 2)]
GAP = 1.0; starts = [0.0, durs[0] + GAP]
W = {'long pause': 28, 'pause': 14, 'short pause': 7}
def weighted(text):
    """return plain text and per-char weight list (tags/paragraphs add pause weight to the next char)"""
    text = text.replace('/ˈʁɔthɔʏzɐ/', 'Rotthäuser').replace('/ˈhanoː/', 'Hannot').replace('/ˈklaɪnhaɪtsɡəˌʁɛːt/', 'Kleinheizgerät')
    plain, wts, extra = [], [], 0
    i = 0
    while i < len(text):
        if text[i] == '[':
            j = text.index(']', i); extra += W.get(text[i + 1:j], 0); i = j + 1; continue
        if text[i] == '\n': extra += 2
        plain.append(text[i]); wts.append(1 + extra); extra = 0; i += 1
    return ''.join(plain), wts
def norm(plain):
    out, idx = [], []
    for i, ch in enumerate(plain.lower()):
        if ch.isalnum(): out.append(ch); idx.append(i)
        elif out and out[-1] != ' ': out.append(' '); idx.append(i)
    return ''.join(out), idx
P = [weighted(p) for p in parts]; N = [norm(p[0]) for p in P]
out = subprocess.run(['ffmpeg', '-i', f'{ROOT}/audio/vo.mp3', '-af', 'silencedetect=noise=-38dB:d=0.25', '-f', 'null', '-'], capture_output=True, text=True).stderr
speech_starts = [float(x) for x in re.findall(r'silence_end: ([0-9.]+)', out)]
tl = json.load(open(f'{ROOT}/web/timeline.json', encoding='utf8'))
def key_of(vo):
    v = re.sub(r'^(CH\d|END):\s*', '', vo).replace('Kleinheizgerät. / Uh-huh.', 'Kleinheizgerät')
    if v.startswith('(desk lamp gag)'): return 'Uh-huh'
    return re.split(r'\.\.\.|…| / ', v)[0].strip()[:28]
pi, pos, times = 0, 0, []
for s in tl['shots']:
    k = key_of(s.get('vo', ''))
    while True:
        plain, wts = P[pi]; ns, idx = N[pi]; kk = ' '.join(norm(k)[0].split()[:4]); jn = ns.find(kk, pos)
        if jn >= 0: j = idx[jn]; break
        if pi == 0: pi, pos = 1, 0; continue
        sys.exit(f'not found: {s["id"]} {k!r}')
    pos = jn + 1
    frac = sum(wts[:j]) / sum(wts); t = starts[pi] + frac * durs[pi]
    near = min(speech_starts, key=lambda x: abs(x - t)) if speech_starts else t
    if abs(near - t) < 1.6: t = near
    times.append(max(0.0, t - 0.15))
times[0] = 0.0
for i in range(1, len(times)): times[i] = max(times[i], times[i - 1] + 2.0)
END = durs[0] + GAP + durs[1] + 10.0  # room for the YouTube end screen; also pushes the video past 8:00 (mid-roll ads)
for i, s in enumerate(tl['shots']):
    nxt = times[i + 1] if i + 1 < len(times) else END
    s['dur'] = round(nxt - times[i], 2)
    print(f"{times[i]:7.2f} {s['id']:5} {s['dur']:6.2f}  {key_of(s.get('vo',''))}")
json.dump(tl, open(f'{ROOT}/web/timeline.json', 'w', encoding='utf8'), indent=1, ensure_ascii=False)
print('total', round(sum(s['dur'] for s in tl['shots']), 2), 's')
