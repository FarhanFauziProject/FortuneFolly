"""Mixer for this video: dialogue lines (web/dialog.json) + narration (audio/vo.mp3, optional) + SFX cues
(audio/cues.json, optional) on the renderer's timeline, loudness -14 LUFS, then glued to the rendered picture.
    python videos/02_pepsi_jet/tools/campur.py  ->  out/pepsi/suara.m4a + out/pepsi/video_final.mp4
"""
import json, os, subprocess, sys
PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(PROJ))
OUT = os.path.join(ROOT, 'out', 'pepsi'); os.makedirs(OUT, exist_ok=True)
try:
    import imageio_ffmpeg; FF = imageio_ffmpeg.get_ffmpeg_exe()
except Exception:
    FF = 'ffmpeg'
W = os.path.join(PROJ, 'web')
tl = json.load(open(os.path.join(W, 'timeline.json'), encoding='utf8')); fps = tl.get('fps', 30)
start, f, seen = {}, 0, {}
for s in tl['shots']:
    n = max(2, round(s['dur'] * fps)); seen[s['id']] = seen.get(s['id'], 0) + 1
    key = s['id'] if seen[s['id']] == 1 else f"{s['id']}#{seen[s['id']]}"; start[key] = f / fps; f += n
TOTAL = f / fps
dialog = json.load(open(os.path.join(W, 'dialog.json'), encoding='utf8')) if os.path.exists(os.path.join(W, 'dialog.json')) else []
def line_file(name):
    for d in ('audio/dialog', 'lab_audio'):
        p = os.path.join(PROJ, d, name + '.mp3')
        if os.path.exists(p): return p
    return None
ins, flt, labs = [], [], []
vo = os.path.join(PROJ, 'audio', 'vo.mp3')
for d in ([] if os.path.exists(vo) else dialog):  # vo.mp3 (tools/vo_build.py) already contains the dialogue lines
    p = line_file(d['line'])
    if not p: print('  (tidak ada audio untuk', d['line'] + ')'); continue
    k = len(labs); ins += ['-i', p]
    flt.append(f"[{k}:a]aformat=channel_layouts=stereo,adelay={int((start[d['key']] + d['a']) * 1000)}:all=1[d{k}]"); labs.append(f'[d{k}]')
vo = os.path.join(PROJ, 'audio', 'vo.mp3')
if os.path.exists(vo):
    k = len(labs); ins += ['-i', vo]; flt.append(f"[{k}:a]aformat=channel_layouts=stereo[d{k}]"); labs.append(f'[d{k}]')
cues = os.path.join(PROJ, 'audio', 'cues.json')
if os.path.exists(cues):
    # cue: {t: seconds on the video (or shot + at), sfx: 'openverse/name' | 'real/name', gain, dur (optional: trimmed, faded in/out)}
    for c in json.load(open(cues, encoding='utf8')).get('cues', []):
        name = c['sfx'] if '/' in c['sfx'] else 'real/' + c['sfx']; p = os.path.join(ROOT, 'assets', 'sfx', *name.split('/')) + '.mp3'
        if not os.path.exists(p): print('  (SFX tidak ada:', name + ')'); continue
        t = c['t'] if 't' in c else start[c['shot']] + c.get('at', 0); k = len(labs); ins += (['-stream_loop', '-1'] if c.get('dur') else []) + ['-i', p]
        cut = f"atrim=0:{c['dur']},afade=t=in:d=0.25,afade=t=out:st={max(0, c['dur'] - 0.5):.2f}:d=0.5," if c.get('dur') else ''
        flt.append(f"[{k}:a]aformat=channel_layouts=stereo,{cut}volume={c.get('gain', 0.5)},adelay={int(t * 1000)}:all=1[d{k}]"); labs.append(f'[d{k}]')
mix = os.path.join(OUT, 'suara.m4a')
if labs:
    flt.append(f"{''.join(labs)}amix=inputs={len(labs)}:normalize=0:dropout_transition=0,apad=whole_dur={TOTAL:.3f},atrim=0:{TOTAL:.3f},alimiter=limit=0.95,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[out]")
    subprocess.run([FF, '-y', '-loglevel', 'error', *ins, '-filter_complex', ';'.join(flt), '-map', '[out]', '-c:a', 'aac', '-b:a', '192k', mix], check=True)
else:
    subprocess.run([FF, '-y', '-loglevel', 'error', '-f', 'lavfi', '-i', f'anullsrc=r=48000:cl=stereo', '-t', f'{TOTAL:.3f}', '-c:a', 'aac', mix], check=True)
print(f'Suara: {len(labs)} klip, {TOTAL:.1f} dtk ->', mix)
vids = [os.path.join(OUT, v) for v in ('video_full.mp4', 'preview.mp4') if os.path.exists(os.path.join(OUT, v))]
if not vids: sys.exit('Belum ada video di out\\pepsi - render dulu.')
src = max(vids, key=os.path.getmtime); dst = os.path.join(OUT, 'video_final.mp4')
subprocess.run([FF, '-y', '-loglevel', 'error', '-i', src, '-i', mix, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'copy', '-shortest', '-movflags', '+faststart', dst], check=True)
print('Selesai:', dst)
