"""v2 edit of the Pepsi video, applied on top of the v1 files (never edits them):
  - trims three slow passages of narration (cuts sit in the silences between sentences)
  - replaces the paragraph at 2:41 with a re-recorded one ("With no disclaimer anywhere on the screen")
Reads  audio/vo_v1.mp3, audio/vo_timeline_v1.json, audio/cues_v1.json, web/timeline_v1.json, audio/v2/p41_disclaimer.mp3
Writes audio/vo.mp3, audio/vo_timeline.json, audio/cues.json, web/timeline.json, web/dialog.json
  python videos/02_pepsi_jet/tools/sunting.py
"""
import json, os, subprocess, numpy as np
P = lambda *a: os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), *a); SR, FPS = 44100, 30
CUTS = [(41.95, 48.02),    # "To understand how a check ends up asking for a warplane, you need to understand the mid-nineties."
        (65.75, 71.65),    # "Pepsi tests it first in the Pacific Northwest, from October 1995. Including Seattle."
        (286.55, 289.78)]  # "Florida sends it to New York. One case gets dismissed."
REP = dict(a=161.75, b=173.85, clip=P('audio', 'v2', 'p41_disclaimer.mp3'), clip_dur=10.93, gain_db=-1.6,
           anchors=[(164.2, 2.30), (167.2, 5.05), (169.3, 7.25), (170.9, 8.50)],  # old time of a picture cut -> time of the same words in the new clip
           text='So, the way John reads it, Pepsi is offering a twenty-three-million-dollar aircraft... for seven hundred thousand. On television. With no disclaimer anywhere on the screen.',
           words=[[0.03, 0.36, 'So,'], [0.78, 0.84, 'the'], [0.84, 1.0, 'way'], [1.0, 1.3, 'John'], [1.3, 1.68, 'reads'], [1.68, 1.92, 'it,'], [2.38, 2.4, 'Pepsi'], [2.4, 2.66, 'is'], [2.66, 3.04, 'offering'], [3.04, 3.2, 'a'],
                  [3.2, 3.84, 'twenty-three'], [3.84, 4.3, 'million'], [4.3, 5.08, 'aircraft'], [5.08, 5.72, 'for'], [5.72, 6.16, 'seven hundred'], [6.16, 6.9, 'thousand.'], [6.9, 7.54, 'On'], [7.54, 8.0, 'television.'],
                  [8.6, 8.66, 'With'], [8.66, 8.92, 'no'], [8.92, 9.32, 'disclaimer'], [9.32, 9.8, 'anywhere'], [9.8, 10.2, 'on'], [10.2, 10.3, 'the'], [10.3, 10.56, 'screen.']])
TEXT = {'For the next three years': "For the next three years, the case bounces between courts. At one point, a judge orders John to pay Pepsi's legal fees. Eighty-eight thousand dollars. Pepsi later agrees not to collect."}

def in_cut(t): return any(a <= t < b for a, b in CUTS)
def mp(t):  # v1 seconds -> v2 seconds
    off = 0.0
    for a, b in sorted(CUTS + [(REP['a'], REP['b'])]):
        if t < a: break
        if (a, b) == (REP['a'], REP['b']):
            if t < b:
                xs = [a] + [x for x, _ in REP['anchors']] + [b]; ys = [0] + [y for _, y in REP['anchors']] + [REP['clip_dur']]
                return a - off + float(np.interp(t, xs, ys))
            off += (b - a) - REP['clip_dur']
        else:
            if t < b: return a - off
            off += b - a
    return t - off

# ---- audio
dec = lambda p: np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).copy()
vo = dec(P('audio', 'vo_v1.mp3')); clip = dec(REP['clip'])[:int(REP['clip_dur'] * SR)] * 10 ** (REP['gain_db'] / 20); F = int(0.008 * SR)
def fade(x): x = x.copy(); n = min(F, len(x) // 2); x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n); return x
parts, t = [], 0.0
for a, b in sorted(CUTS + [(REP['a'], REP['b'])]):
    parts.append(fade(vo[int(t * SR):int(a * SR)]))
    if a == REP['a']: parts.append(fade(clip))
    t = b
parts.append(fade(vo[int(t * SR):])); out = np.concatenate(parts); DUR = len(out) / SR
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '192k', P('audio', 'vo.mp3')], input=out.tobytes(), check=True)

# ---- words / paragraphs / dialogue lines
vt = json.load(open(P('audio', 'vo_timeline_v1.json'), encoding='utf8')); inrep = lambda t: REP['a'] <= t < REP['b']; r0 = mp(REP['a'])
words = [[round(mp(w[0]), 3), round(mp(w[1]), 3), w[2]] for w in vt['words'] if not in_cut(w[0]) and not inrep(w[0])] + [[round(r0 + a, 3), round(r0 + b, 3), ' ' + w] for a, b, w in REP['words']]
paras = []
for p in vt['paragraphs']:
    if in_cut(p['a'] + 0.2): continue
    q = dict(p, a=round(mp(p['a']), 3), b=round(mp(p['b']), 3))
    if inrep(p['a'] + 0.2): q.update(text=REP['text'], a=round(r0, 3), b=round(r0 + REP['words'][-1][1], 3))
    for k, v in TEXT.items():
        if p['text'].startswith(k): q['text'] = v
    q['i'] = len(paras); paras.append(q)
lines = [dict(l, a=round(mp(l['a']), 3), b=round(mp(l['b']), 3)) for l in vt['lines']]
json.dump({'dur': round(DUR, 3), 'paragraphs': paras, 'lines': lines, 'words': sorted(words)}, open(P('audio', 'vo_timeline.json'), 'w', encoding='utf8'), ensure_ascii=False)

# ---- picture cuts: every shot start goes through the same map; shots left with no time are dropped
tl = json.load(open(P('web', 'timeline_v1.json'), encoding='utf8')); f = 0; st = []
for s in tl['shots']: st.append((s['id'], f / FPS)); f += max(2, int(s['dur'] * FPS + 0.5))
fr = [(sid, int(mp(t) * FPS + 0.5)) for sid, t in st]; END = int(DUR * FPS + 0.5); shots, start, gone = [], {}, []
for i, (sid, a) in enumerate(fr):
    b = fr[i + 1][1] if i + 1 < len(fr) else END
    if b - a < 12: gone.append(sid); continue
    a0 = sum(int(x['dur'] * FPS + 0.5) for x in shots); shots.append({'id': sid, 'dur': round((b - a0) / FPS, 4)}); start[sid] = a0 / FPS
assert abs(sum(int(x['dur'] * FPS + 0.5) for x in shots) - END) <= 1
json.dump({'fps': FPS, 'shots': shots}, open(P('web', 'timeline.json'), 'w'), indent=0)
L = {l['id']: l for l in lines}; dl = json.load(open(P('web', 'dialog.json'), encoding='utf8'))
for d in dl: d['a'] = round(L[d['line']]['a'] - start[d['key']], 3); d['b'] = round(L[d['line']]['b'] - start[d['key']], 3)
json.dump(dl, open(P('web', 'dialog.json'), 'w'), indent=1)

# ---- sound-effect cues
cues = [dict(c, t=round(mp(c['t']), 2)) for c in json.load(open(P('audio', 'cues_v1.json')))['cues'] if not in_cut(c['t'])]
json.dump({'cues': cues}, open(P('audio', 'cues.json'), 'w'), indent=0)
d = [x['dur'] for x in shots]; m = lambda t: '%d:%02d' % (mp(t) // 60, mp(t) % 60)
print(f'{len(shots)} shots, {DUR:.2f} s ({int(DUR // 60)}:{int(DUR % 60):02d}), longest {max(d)}, dropped {gone}, {len(cues)} cues')
print('chapters:', ' | '.join(f'{n} {m(t)}' for n, t in [('cola war', 42.0), ('math', 106.25), ('check', 206.6), ('who sues who', 263.3), ('Pepsi Generation', 331.4), ('just kidding', 401.5), ('they teach', 435.8)]))
for x in dl:
    if x['b'] > next(s['dur'] for s in shots if s['id'] == x['key']) + 2.5 or x['a'] < -0.5: print('  check dialog', x)
