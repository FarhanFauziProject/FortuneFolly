# Selipkan dialog karakter ke narasi.
# In : audio/vo_narasi.mp3 + audio/vo_narasi_words.json (kata narasi asli), audio/dialog.json, audio/dialog/*.mp3,
#      web/timeline.json versi narasi saja (audio/timeline_narasi.json)
# Out: audio/vo.mp3 (narasi + dialog), web/timeline.json (shot digeser ikut jeda baru), web/dialog.json (siapa bicara kapan,
#      untuk gerak mulut), audio/vo_words.json (kata narasi di waktu baru)
import json, re, subprocess, sys, os, numpy as np
ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
P = lambda *a: os.path.join(ROOT, *a)
SR = 44100
def load(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ar', str(SR), '-ac', '1', '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()
def trim(x, thr_db=-42, pad=0.03):
    env = np.convolve(np.abs(x), np.ones(441) / 441, 'same'); on = np.where(env > 10 ** (thr_db / 20))[0]
    if not len(on): return x
    a, b = max(0, on[0] - int(pad * SR)), min(len(x), on[-1] + int(pad * SR)); y = x[a:b].copy()
    f = int(0.01 * SR); y[:f] *= np.linspace(0, 1, f); y[-f:] *= np.linspace(1, 0, f); return y
def rms_active(x):
    env = np.convolve(x * x, np.ones(2205) / 2205, 'same'); act = env[env > np.percentile(env, 60)]; return np.sqrt(act.mean())

narr = load(P('audio', 'vo_narasi.mp3')); W = json.load(open(P('audio', 'vo_narasi_words.json')))
cfg = json.load(open(P('audio', 'dialog.json'), encoding='utf8'))
T = json.load(open(P('audio', 'timeline_narasi.json'), encoding='utf8')); shots = T['shots']
target = rms_active(narr) * 0.95
n = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())
toks = [n(w[2]) for w in W]
def find(ph, start=0):
    p = [n(x) for x in ph.split()]
    for i in range(start, len(toks)):
        if toks[i:i + len(p)] == p: return i, i + len(p) - 1
    raise SystemExit(f'frasa tidak ketemu: {ph}')

# 1) edits on the narration timeline: (a, b, clips-with-offsets, new_len, cut_at)
edits = []
for ev in cfg['events']:
    clips = []
    for name, shot, actor, text in ev['lines']:
        y = trim(load(P('audio', 'dialog', name + '.mp3'))); y *= target / max(1e-6, rms_active(y)); clips.append((name, shot, actor, text, y))
    if 'after' in ev:
        i0, i1 = find(ev['after']); a = b = W[i1][1] + 0.12; nxt = W[i1 + 1][0] if i1 + 1 < len(W) else a + 5
        lead, gapc, tail = 0.3, 0.35, 0.45
        body = lead + sum(len(c[4]) / SR for c in clips) + gapc * (len(clips) - 1) + tail
        free = max(0.0, nxt - 0.15 - a)  # an existing pause absorbs part of the insert
        ins = max(0.0, body - free)
    else:
        i0, _ = find(ev['replace'][0]); _, i1 = find(ev['replace'][1], i0)
        a = W[i0][0] - 0.05; b = min(W[i1][1] + 0.1, W[i1 + 1][0] - 0.05)
        lead, gapc, tail = 0.12, 0.3, ev.get('tail', 0.35)
        body = lead + sum(len(c[4]) / SR for c in clips) + gapc * (len(clips) - 1) + tail; ins = None
    edits.append(dict(a=a, b=b, clips=clips, lead=lead, gapc=gapc, tail=tail, body=body, ins=ins, cut_after=ev.get('cut_after')))
edits.sort(key=lambda e: e['a'])

# 2) piecewise time map old -> new, and the new audio
def new_len(e): return e['body'] if e['ins'] is None else e['ins']
def tmap(t):
    shift = 0.0
    for e in edits:
        if e['ins'] is not None:
            if t >= e['a']: shift += e['ins']
        else:
            if t >= e['b']: shift += e['body'] - (e['b'] - e['a'])
            elif t > e['a']: return e['a'] + shift + e['body'] - e['tail']  # a cut inside a replaced span -> right after the last line
    return t + shift
out, pos, lines = [], 0.0, []
for e in edits:
    out.append(narr[int(pos * SR):int(e['a'] * SR)])
    start_new = tmap(e['a'] - 1e-6) if e['a'] > 0 else 0.0
    L = new_len(e) if e['ins'] is not None else e['body']
    if e['ins'] is not None:
        # keep the narration's own pause, extended by the insert; dialogue sits inside it
        free = e['body'] - e['ins']; seg_len = (free if free > 0 else 0) + e['ins']; seg = np.zeros(int(round((max(seg_len, e['body'])) * SR)), np.float32)
        old_pause = narr[int(e['a'] * SR):int((e['a'] + free) * SR)] if free > 0 else np.zeros(0, np.float32)
        seg[:len(old_pause)] += old_pause * 0  # pause is silence anyway
        out_len_total = e['ins']; pos = e['a']; body_len = e['body']
    else:
        seg = np.zeros(int(round(e['body'] * SR)), np.float32); pos = e['b']
    t = e['lead']; e['times'] = []
    for name, shot, actor, text, y in e['clips']:
        k = int(t * SR); seg[k:k + len(y)] += y[:max(0, len(seg) - k)]; e['times'].append((name, shot, actor, text, start_new + t, start_new + t + len(y) / SR)); t += len(y) / SR + e['gapc']
    if e['ins'] is not None:
        # an 'after' insert adds e['ins'] seconds; the dialogue may also spill into the narration's existing pause
        out.append(seg[:int(round(e['ins'] * SR))]); spill = seg[int(round(e['ins'] * SR)):]
        if len(spill):
            nxt = narr[int(pos * SR):int(pos * SR) + len(spill)].copy(); nxt[:len(spill)] += spill[:len(nxt)]; out.append(nxt); pos += len(spill) / SR
    else:
        out.append(seg)
    lines += e['times']
out.append(narr[int(pos * SR):]); audio = np.concatenate(out)

# 3) shots: map every start, then honour cut_after
starts, t = [], 0.0
for s in shots: starts.append(t); t += s['dur']
total_old = t; new_starts = [tmap(x) if i else 0.0 for i, x in enumerate(starts)]
for e in edits:
    if e['cut_after'] is not None:
        cut = e['times'][e['cut_after']][4] - 0.15; j = max(i for i, x in enumerate(new_starts) if x <= e['times'][e['cut_after']][4] + 1e-6)
        # the shot that starts right after the insert point gets pulled back to the cut
        k = next(i for i, x in enumerate(starts) if x > e['a']); new_starts[k] = cut
total_new = tmap(total_old)
fps = 30; fr = [round(x * fps) for x in new_starts] + [round(total_new * fps)]
for i, s in enumerate(shots): s['dur'] = round((fr[i + 1] - fr[i]) / fps, 3)
assert min(s['dur'] for s in shots) > 0.8, [(s['id'], s['dur']) for s in shots if s['dur'] <= 0.8]
json.dump(T, open(P('web', 'timeline.json'), 'w', encoding='utf8'), indent=1, ensure_ascii=False)

# 4) who talks when, in shot-local seconds (keyed like coverage: id or id#n)
cnt, keys = {}, []
for s in shots: cnt[s['id']] = cnt.get(s['id'], 0) + 1; keys.append(s['id'] if cnt[s['id']] == 1 else f"{s['id']}#{cnt[s['id']]}")
ns = [f / fps for f in fr]
D = []
for name, shot, actor, text, a, b in lines:
    i = keys.index(shot)
    if not (ns[i] - 0.05 <= a and b <= ns[i + 1] + 0.05): print(f'PERINGATAN: {name} ({a:.2f}-{b:.2f}) tidak di dalam shot {shot} ({ns[i]:.2f}-{ns[i + 1]:.2f})')
    D.append({'key': shot, 'actor': actor, 'a': round(a - ns[i], 3), 'b': round(b - ns[i], 3), 'line': name, 'text': text})
json.dump(D, open(P('web', 'dialog.json'), 'w', encoding='utf8'), indent=1, ensure_ascii=False)
json.dump([[round(tmap(w[0]), 2), round(tmap(w[1]), 2), w[2]] for w in W if not any(e['ins'] is None and e['a'] <= w[0] < e['b'] for e in edits)], open(P('audio', 'vo_words.json'), 'w'))

# 5) write the combined VO
pk = np.abs(audio).max(); audio = audio * (0.98 / pk) if pk > 0.98 else audio
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-b:a', '192k', P('audio', 'vo.mp3')], input=audio.astype(np.float32).tobytes(), check=True)
print(f'narasi {total_old:.1f} dtk -> {total_new:.1f} dtk (+{total_new - total_old:.1f}), {len(D)} baris dialog, audio {len(audio) / SR:.1f} dtk')
