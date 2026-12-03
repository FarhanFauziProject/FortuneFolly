# Campur suara: suasana + SFX asli (+ VO kalau ada vo.mp3/wav/m4a) mengikuti timeline.json,
# lalu tempel ke video yang sudah dirender TANPA render ulang.
#   python tools/campur_suara.py            -> out/suara.m4a + out/video_final.mp4
#   python tools/campur_suara.py --cek-saja -> hanya cek level per 3 detik
import json, os, subprocess, sys, array
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_pj = os.path.join(ROOT, 'proyek.json')
try:  # agen lama hanya kenal tugas 'suara': id 'shorts-...' berarti bikin Shorts, bukan campur suara
    _job = json.load(open(os.path.join(ROOT, 'jobs', 'antrian.json'), encoding='utf8'))
except Exception:
    _job = {}
if str(_job.get('id', '')).startswith('shorts-'):
    rc = subprocess.call([sys.executable, os.path.join(ROOT, 'tools', 'shorts.py')])
    if rc == 0: subprocess.call(['git', 'add', '--', 'qa/shorts'], cwd=ROOT)
    sys.exit(rc)
if os.path.exists(_pj):  # another video is active: its own mixer does the job (keeps out/video_final.mp4 of Heatball safe)
    _p = json.load(open(_pj, encoding='utf8'))
    sys.exit(subprocess.call([sys.executable, os.path.join(ROOT, _p['campur'])] + sys.argv[1:]))
try:
    import imageio_ffmpeg; FF = imageio_ffmpeg.get_ffmpeg_exe()
except Exception:
    FF = 'ffmpeg'
tl = json.load(open(os.path.join(ROOT, 'web', 'timeline.json'), encoding='utf8')); fps = tl.get('fps', 30)
cfg = json.load(open(os.path.join(ROOT, 'audio', 'cues.json'), encoding='utf8'))
# shot start/end in seconds, same frame rounding as the renderer
pos, f, seen = {}, 0, {}
for s in tl['shots']:
    n = max(2, round(s['dur'] * fps)); seen[s['id']] = seen.get(s['id'], 0) + 1
    key = s['id'] if seen[s['id']] == 1 else f"{s['id']}#{seen[s['id']]}"; pos[key] = (f / fps, (f + n) / fps); f += n
TOTAL = f / fps
SFX = lambda n: os.path.join(ROOT, 'assets', 'sfx', 'real', n + '.mp3')
ins, flt, labs = [], [], []
nin = lambda: sum(1 for x in ins if x == '-i')
for b in cfg['beds']:
    a, z = pos[b['from']][0], pos[b['to']][1]; d = z - a; k = nin()
    ins += ['-stream_loop', '-1', '-i', SFX(b['sfx'])]
    flt.append(f"[{k}:a]atrim=0:{d:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.6,afade=t=out:st={max(0, d - 0.8):.3f}:d=0.8,volume={b['gain']},adelay={int(a * 1000)}:all=1[b{k}]"); labs.append(f'[b{k}]')
for c in cfg['cues']:
    a, z = pos[c['shot']]; t = a + (z - a) * c['at']; k = nin()
    ins += ['-i', SFX(c['sfx'])]
    flt.append(f"[{k}:a]volume={c['gain']},adelay={int(t * 1000)}:all=1[c{k}]"); labs.append(f'[c{k}]')
flt.append(f"{''.join(labs)}amix=inputs={len(labs)}:normalize=0:dropout_transition=0,atrim=0:{TOTAL:.3f},aformat=channel_layouts=stereo[sfx]")
vo = next((os.path.join(ROOT, v) for v in (os.path.join('audio', 'vo.mp3'), 'vo.mp3', 'vo.wav', 'vo.m4a') if os.path.exists(os.path.join(ROOT, v))), None)
if vo:
    k = nin(); ins += ['-i', vo]
    flt.append(f"[{k}:a]aformat=channel_layouts=stereo,apad=whole_dur={TOTAL:.3f},asplit=2[vo][vk]")  # pad so the SFX/ambience keep going after the last word
    flt.append("[sfx][vk]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=350[duck]")
    flt.append(f"[duck][vo]amix=inputs=2:normalize=0,atrim=0:{TOTAL:.3f},alimiter=limit=0.95,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[out]")  # YouTube plays at -14 LUFS
else:
    flt.append("[sfx]alimiter=limit=0.95[out]")
os.makedirs(os.path.join(ROOT, 'out'), exist_ok=True)
mix = os.path.join(ROOT, 'out', 'suara.m4a')
print(f"Mencampur {len(cfg['beds'])} suasana + {len(cfg['cues'])} SFX" + (f" + VO ({os.path.basename(vo)})" if vo else ' (belum ada vo.mp3)') + f", durasi {TOTAL:.1f} dtk ...")
subprocess.run([FF, '-y', '-loglevel', 'error', *ins, '-filter_complex', ';'.join(flt), '-map', '[out]', '-c:a', 'aac', '-b:a', '192k', mix], check=True)
# level per 3 seconds
raw = subprocess.run([FF, '-loglevel', 'error', '-i', mix, '-ac', '1', '-ar', '8000', '-f', 's16le', '-'], capture_output=True, check=True).stdout
pcm = array.array('h', raw); import math
lv = []
for i in range(0, len(pcm), 24000):
    seg = pcm[i:i + 24000]; r = math.sqrt(sum(x * x for x in seg) / max(1, len(seg))) or 1; lv.append(20 * math.log10(r / 32768))
avg = sum(lv) / len(lv); loud = [f"{i * 3}s" for i, v in enumerate(lv) if v > avg + 9]
print('Level rata-rata %.1f dB, puncak %.1f dB.' % (avg, max(lv)), 'PERIKSA (terlalu keras): ' + ', '.join(loud) if loud else 'Level rata, aman.')
if '--cek-saja' in sys.argv: sys.exit()
vids = [os.path.join(ROOT, 'out', v) for v in ('video_full.mp4', 'preview.mp4') if os.path.exists(os.path.join(ROOT, 'out', v))]
if not vids: sys.exit('Belum ada video di out\\ - render dulu (RENDER_FULL.bat / PREVIEW.bat). Suara sudah jadi: out\\suara.m4a')
src = max(vids, key=os.path.getmtime); dst = os.path.join(ROOT, 'out', 'video_final.mp4')
subprocess.run([FF, '-y', '-loglevel', 'error', '-i', src, '-i', mix, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'copy', '-shortest', '-movflags', '+faststart', dst], check=True)
print('Selesai:', dst, '(gambar dari', os.path.basename(src) + ')')
