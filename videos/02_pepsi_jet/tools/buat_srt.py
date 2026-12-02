"""English subtitles (SRT) for the Pepsi video: text from the script (audio/vo_timeline.json paragraphs and
dialogue lines, correct spelling), timing from the transcribed words.   -> upload/subtitle_en.srt"""
import json, os
P = lambda *a: os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), *a)
vt = json.load(open(P('audio', 'vo_timeline.json'), encoding='utf8')); W = vt['words']; subs = []
for p in vt['paragraphs']:
    ws = [w for w in W if p['a'] - 0.05 <= w[0] < p['b'] + 0.05] or [[p['a'], p['b'], '']]
    toks = p['text'].split(); chunks, cur = [], []
    for t in toks:
        cur.append(t)
        if len(' '.join(cur)) > 30 and (t[-1] in '.,?!:;' or len(' '.join(cur)) > 40) or t[-1] in '.?!' and len(cur) > 2: chunks.append(cur); cur = []
    if cur: chunks.append(cur) if not chunks or len(cur) > 1 else chunks[-1].extend(cur)
    i = 0
    for c in chunks:
        a = ws[min(len(ws) - 1, round(i / len(toks) * len(ws)))][0]; i += len(c); b = ws[min(len(ws) - 1, max(0, round(i / len(toks) * len(ws)) - 1))][1]
        subs.append([a, max(b, a + 0.8), ' '.join(c)])
for l in vt['lines']: subs.append([l['a'], l['b'], '- ' + l['text']])
subs.sort()
for k in range(len(subs) - 1): subs[k][1] = min(max(subs[k][1], subs[k][0] + 1.0), subs[k + 1][0] - 0.03)
ts = lambda t: '%02d:%02d:%02d,%03d' % (t // 3600, t % 3600 // 60, t % 60, round(t % 1 * 1000) % 1000)
open(P('upload', 'subtitle_en.srt'), 'w', encoding='utf8').write('\n'.join(f'{k + 1}\n{ts(a)} --> {ts(b)}\n{t}\n' for k, (a, b, t) in enumerate(subs)))
print(len(subs), 'subtitles'); print('\n'.join(f'{ts(a)} {t}' for a, b, t in subs[:6] + subs[60:64]))
