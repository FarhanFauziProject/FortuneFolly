"""Subtitle video 3 dari naskah + waktu kata VO: SRT terpisah untuk YouTube dan audio/subs.json untuk dibakar ke video.

  python videos/03_grape_bricks/tools/subtitles3.py
Keluar: videos/03_grape_bricks/subtitles/video3_en.srt, videos/03_grape_bricks/audio/subs.json

Ejaan diambil dari naskah (bukan dari transkrip mesin), waktunya dari kata transkrip yang cocok.
Maksimal 2 baris x 32 huruf, maksimal ~2,8 detik per potongan, potong di tanda baca bila bisa.
"""
import difflib, json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from vo_build import parse_script, tokens          # noqa: E402

MAXC, MAXL, MAXDUR = 32, 2, 3.2
T = json.load(open(os.path.join(ROOT, 'audio', 'vo_timeline.json'), encoding='utf8'))
W = T['words']

# ---- narasi: kata naskah -> waktu kata transkrip
items = parse_script()
paras = [it for it in items if it['kind'] == 'n']
sw, sp = [], []                                       # kata naskah (ejaan asli) dan indeks paragrafnya
for pi, it in enumerate(paras):
    for w in it['plain'].split(): sw.append(w); sp.append(pi)
st, s_of = [], []
for i, w in enumerate(sw):
    for t in tokens(w) or ['_']: st.append(t); s_of.append(i)
tt, t_of = [], []
for j, (_, _, w) in enumerate(W):
    for t in tokens(w) or ['_']: tt.append(t); t_of.append(j)
sm = difflib.SequenceMatcher(None, st, tt, autojunk=False)
when = {}
for b in sm.get_matching_blocks():
    for k in range(b.size):
        i, j = s_of[b.a + k], t_of[b.b + k]
        a0, b0 = W[j][0], W[j][1]
        if i in when: when[i] = (min(when[i][0], a0), max(when[i][1], b0))
        else: when[i] = (a0, b0)
# words without a match: interpolate between neighbours inside the same paragraph
for i in range(len(sw)):
    if i in when: continue
    prev = max((k for k in when if k < i and sp[k] == sp[i]), default=None)
    nxt = min((k for k in when if k > i and sp[k] == sp[i]), default=None)
    a = when[prev][1] if prev is not None else paras[sp[i]]['a'] if 'a' in paras[sp[i]] else 0
    b = when[nxt][0] if nxt is not None else a + 0.4
    when[i] = (a, max(a + 0.05, b))

def chunks(words, times):
    """kelompokkan kata jadi potongan subtitle"""
    out, cur = [], []
    def flush():
        if cur: out.append(list(cur)); cur.clear()
    for k, (w, tm) in enumerate(zip(words, times)):
        cur.append((w, tm))
        text = ' '.join(x for x, _ in cur)
        dur = cur[-1][1][1] - cur[0][1][0]
        end_punct = re.search(r'[.!?…]["”]?$', w) or w.endswith('...')
        soft = re.search(r'[,;:]$', w)
        nxt = words[k + 1] if k + 1 < len(words) else None
        too_long = nxt is not None and not fits(text + ' ' + nxt)
        if too_long and not end_punct:
            left = 0                                      # words left in this sentence after the next one
            for w2 in words[k + 1:]:
                left += 1
                if re.search(r'[.!?…]["”]?$', w2): break
            if left <= 2 and len(cur) > 4:                # don't strand 1-2 words: carry the tail of this chunk over
                carry = cur[-3:]; del cur[-3:]; flush(); cur.extend(carry); continue
        if end_punct or too_long or dur > MAXDUR or (soft and len(text) > 20):
            flush()
    flush()
    return out

def fits(text):
    if len(text) <= MAXC: return True
    w = text.split()
    return any(len(' '.join(w[:k])) <= MAXC + 2 and len(' '.join(w[k:])) <= MAXC + 2 for k in range(1, len(w)))

def wrap(text):
    if len(text) <= MAXC: return [text]
    words = text.split(); best = None
    for k in range(1, len(words)):
        a, b = ' '.join(words[:k]), ' '.join(words[k:])
        if len(a) <= MAXC + 2 and len(b) <= MAXC + 2:
            sc = abs(len(a) - len(b))
            if best is None or sc < best[0]: best = (sc, [a, b])
    return best[1] if best else [text[:MAXC], text[MAXC:]]

# angka yang diucapkan ditulis sebagai angka di subtitle (lebih cepat dibaca)
NUM = [('one point three million dollars', '$1.3 million'), ('two dollars each', '$2 each'), ('fourteen seventy-five', '$14.75'),
       ('sixty days', '60 days'), ('fifteen percent', '15 percent'), ('three thousand bricks', '3,000 bricks'),
       ('eighty years later', '80 years later'), ('two years later', 'Two years later')]

def display(idx):
    words = [sw[i] for i in idx]; times = [when[i] for i in idx]; out_w, out_t, k = [], [], 0
    low = [re.sub(r'[^a-z0-9\-]', '', w.lower()) for w in words]
    while k < len(words):
        for src, dst in NUM:
            n = len(src.split())
            if low[k:k + n] == src.split():
                tail = re.sub(r'^.*?([.,;:!?"”]*)$', r'\1', words[k + n - 1])
                lead = dst if not words[k][0].isupper() or dst[0] in '$0123456789' else dst[0].upper() + dst[1:]
                out_w.append(lead + tail); out_t.append((times[k][0], times[k + n - 1][1])); k += n; break
        else:
            out_w.append(words[k]); out_t.append(times[k]); k += 1
    return out_w, out_t

def merge_orphans(chs):
    out = []
    for ch in chs:
        txt = ' '.join(w for w, _ in ch)
        if out and (len(ch) == 1 or len(txt) < 9) and fits(' '.join(w for w, _ in out[-1]) + ' ' + txt):
            out[-1] = out[-1] + ch
        else:
            out.append(ch)
    return out

cues = []
for pi, it in enumerate(paras):
    idx = [i for i in range(len(sw)) if sp[i] == pi]
    dw, dt = display(idx)
    for ch in merge_orphans(chunks(dw, dt)):
        txt = ' '.join(w for w, _ in ch).replace(' ...', '...')
        cues.append({'a': ch[0][1][0], 'b': ch[-1][1][1], 'lines': wrap(txt)})
# ---- dialog: satu potongan per baris (ejaan naskah)
for l in T['lines']:
    txt = re.sub(r'\s+', ' ', l['text']).strip()
    if len(txt) > MAXC * MAXL:
        parts = re.split(r'(?<=[.?!])\s+', txt)
        dur = (l['b'] - l['a']) / max(1, len(parts)); t = l['a']
        for p in parts: cues.append({'a': t, 'b': t + dur, 'lines': wrap(p)}); t += dur
    else:
        cues.append({'a': l['a'], 'b': l['b'], 'lines': wrap(txt)})
cues.sort(key=lambda c: c['a'])
# readable timing: at least 0.9 s on screen, no overlap, small lead-in
for c in cues: c['a'] = max(0.0, c['a'] - 0.05)
for i, c in enumerate(cues):
    c['b'] = max(c['b'] + 0.15, c['a'] + 0.9)
    if i + 1 < len(cues): c['b'] = min(c['b'], cues[i + 1]['a'] - 0.02)

def ts(t):
    ms = int(round(t * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f'{h:02d}:{m:02d}:{s:02d},{ms:03d}'

os.makedirs(os.path.join(ROOT, 'subtitles'), exist_ok=True)
with open(os.path.join(ROOT, 'subtitles', 'video3_en.srt'), 'w', encoding='utf8') as fh:
    for i, c in enumerate(cues, 1):
        fh.write(f"{i}\n{ts(c['a'])} --> {ts(c['b'])}\n" + '\n'.join(c['lines']) + '\n\n')
json.dump([{'a': round(c['a'], 3), 'b': round(c['b'], 3), 'lines': c['lines']} for c in cues],
          open(os.path.join(ROOT, 'audio', 'subs.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=0)
print(f'{len(cues)} potongan subtitle, terpanjang {max(max(len(x) for x in c["lines"]) for c in cues)} huruf/baris')
