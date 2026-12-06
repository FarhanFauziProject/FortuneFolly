"""Susun VO akhir: narasi (audio/vo1.mp3 + vo2.mp3) + dialog tokoh (audio/dialog/dNN_*.mp3) disisipkan
tepat di tempatnya menurut naskah.md (baris '>> TOKOH:' sesudah paragraf narasi).

  python videos/03_grape_bricks/tools/vo_build.py

Masukan : naskah.md, audio/vo1.mp3, audio/vo2.mp3, audio/vo_narasi_words.json (kata + waktu dari transkrip),
          audio/dialog/*.mp3 (urut nomor = urutan baris >> di naskah)
Keluaran: audio/vo.mp3 (VO lengkap), audio/vo_timeline.json (waktu tiap paragraf, tiap baris dialog, tiap kata)
Juga mencetak kata naskah yang tidak terdengar di transkrip (cek salah baca).
"""
import difflib, glob, json, os, re, subprocess, sys
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(ROOT, *a)
SR = 44100
GAP12 = 1.0          # silence between narration part 1 and part 2
LEAD, GAPC, TAIL = 0.32, 0.34, 0.45

def load(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ar', str(SR), '-ac', '1', '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()

def trim(x, thr_db=-42, pad=0.03):
    env = np.convolve(np.abs(x), np.ones(441) / 441, 'same'); on = np.where(env > 10 ** (thr_db / 20))[0]
    if not len(on): return x
    a, b = max(0, on[0] - int(pad * SR)), min(len(x), on[-1] + int(pad * SR)); y = x[a:b].copy()
    f = int(0.01 * SR); y[:f] *= np.linspace(0, 1, f); y[-f:] *= np.linspace(1, 0, f); return y

def rms_active(x):
    env = np.convolve(x * x, np.ones(2205) / 2205, 'same'); act = env[env > np.percentile(env, 60)]; return float(np.sqrt(act.mean()))

# ---------- words ----------
try:
    from num2words import num2words
except ImportError:
    num2words = None

def tokens(word):
    """normalise one written/spoken word into comparable tokens (numbers -> words)"""
    w = word.strip().lower().replace('’', "'")
    out = []
    for part in re.findall(r"\$?[0-9][0-9,]*(?:\.[0-9]+)?|[a-z']+", w):
        if part[0] in '$0123456789':
            num = part.lstrip('$').replace(',', '')
            if num2words and num:
                try:
                    v = float(num) if '.' in num else int(num)
                    txt = num2words(v, to='year') if isinstance(v, int) and 1900 <= v <= 2099 else num2words(v)
                    out += re.findall(r'[a-z]+', txt.replace('-', ' '))
                except Exception:
                    out.append(num)
            if part[0] == '$': out.append('dollars')
        else:
            t = part.strip("'")
            if t: out += t.replace("'", ' ').split()
    return [t for t in out if t not in ('and', 'a', 'the')] or []

def parse_script():
    txt = open(P('naskah.md'), encoding='utf8').read().split('---', 1)[1]
    items, part = [], 1
    for line in txt.splitlines():
        s = line.strip()
        if s.startswith('## LEGAL IN YOUR HOME'): part = 2
        if not s or s.startswith('#') or s.startswith('LAYAR:'): continue
        if s.startswith('>>'):
            who, text = s[2:].split(':', 1)
            items.append({'kind': 'd', 'who': who.strip(), 'text': re.sub(r'\[[^\]]*\]\s*', '', text).strip()})
        else:
            items.append({'kind': 'n', 'part': part, 'text': s, 'plain': re.sub(r'\[[^\]]*\]\s*', '', s).strip()})
    return items

def main():
    items = parse_script()
    W = json.load(open(P('audio', 'vo_narasi_words.json')))
    v1, v2 = load(P('audio', 'vo1.mp3')), load(P('audio', 'vo2.mp3'))
    off2 = len(v1) / SR + GAP12
    narr = np.concatenate([v1, np.zeros(int(GAP12 * SR), np.float32), v2])
    words = [[a, b, w] for a, b, w in W['vo1.mp3']] + [[a + off2, b + off2, w] for a, b, w in W['vo2.mp3']]

    # align script tokens to transcript tokens
    st, sp = [], []       # script tokens and their paragraph index
    paras = [it for it in items if it['kind'] == 'n']
    for pi, it in enumerate(paras):
        for w in it['plain'].split():
            for t in tokens(w): st.append(t); sp.append(pi)
    tt, tw = [], []       # transcript tokens and their word index
    for wi, (_, _, w) in enumerate(words):
        for t in tokens(w): tt.append(t); tw.append(wi)
    sm = difflib.SequenceMatcher(None, st, tt, autojunk=False)
    s2w = {}
    for blk in sm.get_matching_blocks():
        for k in range(blk.size): s2w[blk.a + k] = tw[blk.b + k]
    miss = [st[i] for i in range(len(st)) if i not in s2w]
    for pi, it in enumerate(paras):
        idx = [s2w[i] for i in range(len(st)) if sp[i] == pi and i in s2w]
        if not idx: raise SystemExit(f'paragraf tidak ketemu di transkrip: {it["plain"][:60]}')
        it['a'], it['b'] = words[min(idx)][0], words[max(idx)][1]
        it['w0'], it['w1'] = min(idx), max(idx)
    # a paragraph's end never passes the next one's start
    for p, q in zip(paras, paras[1:]):
        if p['b'] > q['a']: p['b'] = q['a'] - 0.05

    # dialogue clips in script order
    clips = sorted(glob.glob(P('audio', 'dialog', 'd[0-9][0-9]_*.mp3')))
    dl = [it for it in items if it['kind'] == 'd']
    if len(clips) != len(dl): raise SystemExit(f'{len(clips)} klip dialog, tapi naskah punya {len(dl)} baris >>')
    target = rms_active(narr) * 0.95
    for it, c in zip(dl, clips):
        y = trim(load(c)); y *= target / max(1e-6, rms_active(y)); it['y'] = y; it['id'] = os.path.basename(c)[:-4]

    # blocks: consecutive dialogue lines after a narration paragraph
    blocks, cur, last_p = [], None, None
    for it in items:
        if it['kind'] == 'n':
            if cur: cur['next'] = it; blocks.append(cur); cur = None
            last_p = it
        else:
            if cur is None: cur = {'after': last_p, 'lines': [], 'next': None}
            cur['lines'].append(it)
    if cur: blocks.append(cur)

    # build the new audio: cut the narration pause after each block's paragraph, insert the lines
    out, pos, shift_pts = [], 0.0, []    # shift_pts: (old_time, extra seconds added from here on)
    for bl in blocks:
        if bl['after'] is None:                      # naskah dibuka dengan dialog: sisipkan sebelum kata narasi pertama
            a = 0.0; b = max(0.0, bl['next']['a'] - 0.06)
        else:
            a = bl['after']['b'] + 0.08
            b = bl['next']['a'] - 0.06 if bl['next'] else len(narr) / SR
        old_pause = max(0.0, b - a)
        tail = max(TAIL, old_pause - 0.55) if bl['after'] is not None else 1.35   # jeda lelucon: kedip + wine dituang
        lead = LEAD if bl['after'] is not None else 0.12
        seg_len = lead + sum(len(l['y']) / SR for l in bl['lines']) + GAPC * (len(bl['lines']) - 1) + tail
        seg = np.zeros(int(round(seg_len * SR)), np.float32)
        out.append(narr[int(pos * SR):int(a * SR)])
        t = lead
        new_a = a + sum(e for _, e in shift_pts)
        for l in bl['lines']:
            k = int(t * SR); seg[k:k + len(l['y'])] += l['y'][:len(seg) - k]
            l['a'], l['b'] = round(new_a + t, 3), round(new_a + t + len(l['y']) / SR, 3); t += len(l['y']) / SR + GAPC
        out.append(seg); pos = b
        shift_pts.append((a, seg_len - (b - a)))
    out.append(narr[int(pos * SR):])
    audio = np.concatenate(out)

    def tmap(t):
        return t + sum(e for x, e in shift_pts if t >= x)
    for it in paras: it['a'], it['b'] = round(tmap(it['a']), 3), round(tmap(it['b']), 3)
    nw = [[round(tmap(a), 3), round(tmap(b), 3), w.strip()] for a, b, w in words]

    pk = np.abs(audio).max(); audio = audio * (0.98 / pk) if pk > 0.98 else audio
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-b:a', '192k', P('audio', 'vo.mp3')],
                   input=audio.astype(np.float32).tobytes(), check=True)
    tl = {'dur': round(len(audio) / SR, 3),
          'paragraphs': [{'i': i, 'part': it['part'], 'a': it['a'], 'b': it['b'], 'text': it['plain']} for i, it in enumerate(paras)],
          'lines': [{'id': l['id'], 'who': l['who'], 'a': l['a'], 'b': l['b'], 'text': l['text']} for l in dl],
          'words': nw}
    json.dump(tl, open(P('audio', 'vo_timeline.json'), 'w', encoding='utf8'), indent=1, ensure_ascii=False)
    print(f'VO {len(narr) / SR:.1f} dtk narasi -> {tl["dur"]:.1f} dtk dengan {len(dl)} baris dialog ({len(blocks)} sisipan)')
    print(f'kata naskah yang tidak cocok dengan transkrip ({len(miss)} dari {len(st)}):', ' '.join(miss[:200]))

if __name__ == '__main__':
    main()
