"""Hitung waktu mulai tiap shot dari vo_timeline.json. Dipakai build_video.py; bisa dijalankan sendiri untuk cek."""
import json, os, sys, re
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
from shots import SHOTS
FPS = 24
CACHE = os.path.join(HERE, 'shot_times.json')

def resolve():
    """pakai shot_times.json bila cocok dengan shots.py (Blender tidak punya num2words)"""
    if os.path.exists(CACHE):
        c = json.load(open(CACHE, encoding='utf8'))
        if [x['at'] for x in c['shots']] == [s['at'] for s in SHOTS]:
            return [dict(s, **{k: x[k] for k in ('i', 't0', 't1', 'f0', 'f1')}) for s, x in zip(SHOTS, c['shots'])], c['dur']
    return _resolve()

def _resolve():
    from vo_build import tokens
    T = json.load(open(os.path.join(HERE, '..', 'audio', 'vo_timeline.json'), encoding='utf8'))
    W = T['words']; toks = []
    for wi, (a, b, w) in enumerate(W):
        for t in tokens(w): toks.append((t, wi))
    lines = {l['id']: l for l in T['lines']}
    pos = 0; out = []
    for i, s in enumerate(SHOTS):
        if s['at'].startswith('D:'):              # 'D:<id dialog>' atau 'D:<id>@<detik sesudah baris mulai>'
            lid, _, off = s['at'][2:].partition('@')
            t0 = lines[lid]['a'] - 0.15 + (float(off) if off else 0.0)
        else:
            want = [t for w in s['at'].split() for t in tokens(w)][:3]
            hit = None
            for k in range(pos, len(toks) - len(want) + 1):
                if [toks[k + j][0] for j in range(len(want))] == want: hit = k; break
            if hit is None:
                for k in range(pos, len(toks)):
                    if toks[k][0] == want[0]: hit = k; break
            if hit is None: raise SystemExit(f'shot {i} anchor tidak ketemu: {s["at"]}')
            pos = hit + 1; t0 = W[toks[hit][1]][0] - 0.12
        out.append(max(0.0, t0))
    out[0] = 0.0
    dur = T['dur'] + 5.8          # v4: kartu akhir ditahan ±8 dtk (elemen layar akhir YouTube butuh 5-20 dtk)
    res = []
    for i, s in enumerate(SHOTS):
        a = out[i]; b = out[i + 1] if i + 1 < len(out) else dur
        res.append(dict(s, i=i, t0=round(a, 3), t1=round(b, 3), f0=int(round(a * FPS)) + 1, f1=int(round(b * FPS))))
    return res, dur

if __name__ == '__main__':
    res, dur = _resolve()
    json.dump({'dur': dur, 'shots': [{k: r[k] for k in ('i', 'at', 't0', 't1', 'f0', 'f1')} for r in res]}, open(CACHE, 'w', encoding='utf8'), indent=0, ensure_ascii=False)
    d = [r['t1'] - r['t0'] for r in res]
    print(f'{len(res)} shot, {dur:.1f} dtk, rata-rata {sum(d)/len(d):.2f} dtk')
    for r, x in zip(res, d):
        if x > 4.5 or x < 0.6: print(f'  shot {r["i"]:3d} {x:5.2f} dtk  {r["set"]:5s} {r["at"]}')
    bad = [r for r in res if r['t1'] <= r['t0']]
    print('urutan salah:', [(r['i'], r['at']) for r in bad])
