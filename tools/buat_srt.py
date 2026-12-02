"""Buat subtitle YouTube (SRT) dari naskah + dialog, dengan waktu dari audio/vo_words.json.

Teks diambil dari naskah (ejaan nama benar), waktu dari transkrip whisper.
Hasil: upload/subtitle_en.srt
"""
import difflib, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(ROOT, *a)

words = json.load(open(P('audio', 'vo_words.json'), encoding='utf8'))  # [a, b, ' kata']
tl = json.load(open(P('web', 'timeline.json'), encoding='utf8'))
fps = tl.get('fps', 30)
dialog = json.load(open(P('web', 'dialog.json'), encoding='utf8'))

# awal tiap shot (dihitung per frame, sama seperti render)
start, f = {}, 0
for s in tl['shots']:
    n = max(2, round(s['dur'] * fps))
    start.setdefault(s['id'], f / fps)
    f += n

# dialog -> interval global
dl = sorted(((start[d['key']] + d['a'], start[d['key']] + d['b'], d['text']) for d in dialog))

def in_dialog(a, b):
    m = (a + b) / 2
    return any(x - 0.15 <= m <= y + 0.15 for x, y, _ in dl)

# naskah narasi -> token
txt = open(P('audio', 'vo_script.txt'), encoding='utf8').read()
txt = txt.replace('/ˈʁɔthɔʏzɐ/', 'Rotthäuser').replace('/ˈhanoː/', 'Hannot')
txt = re.sub(r'/[^/\n]*/', '', txt)
txt = re.sub(r'\[[^\]]*\]', ' ', txt).replace('…', '...')
script = txt.split()

norm = lambda w: re.sub(r'[^a-z0-9]', '', w.lower())
narr = [w for w in words if not in_dialog(w[0], w[1])]
A = [norm(w[2]) for w in narr]
B = [norm(w) for w in script]

timed = []  # (a, b, kata naskah)
sm = difflib.SequenceMatcher(None, A, B, autojunk=False)
for op, i1, i2, j1, j2 in sm.get_opcodes():
    if op == 'equal':
        timed += [(narr[i1 + k][0], narr[i1 + k][1], script[j1 + k]) for k in range(i2 - i1)]
    elif op in ('replace', 'insert'):
        if op == 'replace':
            a0, b0 = narr[i1][0], narr[i2 - 1][1]
        else:  # kata naskah yang tak tertangkap whisper: sisipkan di celah kalau pendek;
            # blok panjang = narasi yang dipotong saat edit dialog, jadi dibuang
            a0 = timed[-1][1] if timed else 0.0
            b0 = narr[i1][0] if i1 < len(narr) else a0 + 0.4 * (j2 - j1)
            if j2 - j1 > 3 or b0 - a0 > 2.0 or b0 <= a0:
                continue
        n = j2 - j1
        for k in range(n):
            timed.append((a0 + (b0 - a0) * k / n, a0 + (b0 - a0) * (k + 1) / n, script[j1 + k]))
    # 'delete': kata whisper tanpa pasangan naskah -> dibuang

# susun cue narasi
cues, cur = [], []
def flush():
    if cur:
        cues.append((cur[0][0], cur[-1][1], ' '.join(w for _, _, w in cur)))
        cur.clear()
for a, b, w in timed:
    L = len(' '.join(x[2] for x in cur))
    gap = a - cur[-1][1] if cur else 0
    if cur and (gap > 1.6 or (gap > 0.6 and L >= 14) or L + len(w) + 1 > 90 or b - cur[0][0] > 6.5):
        flush()
    cur.append((a, b, w))
    if re.search(r'[.!?]$', w) and len(' '.join(x[2] for x in cur)) > 12:
        flush()
flush()

# dialog sebagai cue sendiri
cues += [(a, b, f'- {t}' if False else t) for a, b, t in dl]
cues.sort()

# rapikan: jangan tumpang tindih, minimal 1 dtk tampil
out = []
for i, (a, b, t) in enumerate(cues):
    nxt = cues[i + 1][0] if i + 1 < len(cues) else b + 2
    b = min(max(b + 0.25, a + 1.0), nxt - 0.02)
    # bagi jadi 2 baris kalau panjang
    if len(t) > 42:
        mid = len(t) // 2
        sp = min((p for p in range(len(t)) if t[p] == ' '), key=lambda p: abs(p - mid))
        t = t[:sp] + '\n' + t[sp + 1:]
    out.append((a, b, t))

ts = lambda s: f'{int(s // 3600):02d}:{int(s % 3600 // 60):02d}:{int(s % 60):02d},{int(round(s % 1 * 1000)) % 1000:03d}'
with open(P('upload', 'subtitle_en.srt'), 'w', encoding='utf8') as fh:
    for i, (a, b, t) in enumerate(out, 1):
        fh.write(f'{i}\n{ts(a)} --> {ts(b)}\n{t}\n\n')
print(len(out), 'cue; naskah', len(script), 'kata, cocok', sum(1 for x in sm.get_opcodes() if x[0] == 'equal'), 'blok')
