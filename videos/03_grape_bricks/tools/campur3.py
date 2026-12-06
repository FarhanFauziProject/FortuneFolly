"""Campur suara video 3: VO+dialog (audio/vo.mp3) + musik per bagian (diredam di bawah suara) + suasana + SFX
(audio/cues.json dari tools/cues3.py), loudness -14 LUFS, lalu tempel ke video yang sudah dirender.

  python videos/03_grape_bricks/tools/campur3.py [video_masuk.mp4] [video_keluar.mp4]
Tanpa argumen: video terbaru di out/ff3 (video3_full.mp4 atau preview.mp4) -> out/ff3/video3_final.mp4
"""
import json, os, subprocess, sys
PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(PROJ))
OUT = os.path.join(ROOT, 'out', 'ff3'); os.makedirs(OUT, exist_ok=True)
try:
    import imageio_ffmpeg; FF = imageio_ffmpeg.get_ffmpeg_exe()
except Exception:
    FF = 'ffmpeg'

def run_graph(ff, ins, graph, tail, script_path):
    """filter graph ditulis ke file: di Windows baris perintah dibatasi ~32 ribu huruf (159 SFX v4 melewatinya).
    ffmpeg >= 7.1 memakai '-/filter_complex file', versi lama '-filter_complex_script file'."""
    with open(script_path, 'w', encoding='utf8') as fh: fh.write(graph)
    for opt in ('-/filter_complex', '-filter_complex_script'):
        r = subprocess.run([ff, '-y', '-loglevel', 'error', *ins, opt, script_path, *tail], capture_output=True, text=True)
        if r.returncode == 0: return
        last = r.stderr.strip()[-400:]
    raise RuntimeError('ffmpeg campur suara gagal: ' + last)

cfg = json.load(open(os.path.join(PROJ, 'audio', 'cues.json'), encoding='utf8')); TOTAL = cfg['total']
# pengali keseluruhan (Farhan: musik & SFX jangan menutupi suara)
K_MUSIK, K_SUASANA, K_SFX = 0.45, 0.5, 0.6
ins, flt, sfx = [], [], []
ins += ['-i', os.path.join(PROJ, 'audio', 'vo.mp3')]                       # 0 = VO + dialog
flt.append('[0:a]aformat=channel_layouts=stereo,asplit=2[vo][key]')

# musik: tiap bagian dipotong sampai bagian berikut, masuk-keluar pelan, lalu semua diredam di bawah VO
mus = cfg.get('music', []); mlabs = []
for j, m in enumerate(mus):
    if not m.get('file'): continue                                   # None = hening yang disengaja
    a = m['t']; b = mus[j + 1]['t'] + (1.2 if mus[j + 1].get('file') else 0.3) if j + 1 < len(mus) else TOTAL; d = b - a
    ins += ['-stream_loop', '-1', '-ss', str(m.get('ss', 0.0)), '-i', os.path.join(ROOT, 'assets', 'music', m['file'] + '.mp3')]; k = ins.count('-i') - 1
    flt.append(f"[{k}:a]aformat=channel_layouts=stereo,atrim=0:{d:.3f},afade=t=in:d=1.2,afade=t=out:st={max(0, d - 1.8):.3f}:d=1.8,"
               f"volume={m['gain'] * K_MUSIK:.3f},adelay={int(a * 1000)}:all=1[m{j}]"); mlabs.append(f'[m{j}]')
if mlabs:
    flt.append(f"{''.join(mlabs)}amix=inputs={len(mlabs)}:normalize=0:dropout_transition=0[mus]")
    flt.append("[mus][key]sidechaincompress=threshold=0.02:ratio=8:attack=30:release=600[musd]")

for c in cfg.get('cues', []):
    p = os.path.join(ROOT, 'assets', 'sfx', *c['sfx'].split('/')) + '.mp3'
    if not os.path.exists(p): print('  (SFX tidak ada:', c['sfx'] + ')'); continue
    ins += (['-stream_loop', '-1'] if c.get('dur') else []) + ['-i', p]; k = ins.count('-i') - 1
    cut = f"atrim=0:{c['dur']},afade=t=in:d=0.25,afade=t=out:st={max(0, c['dur'] - 0.5):.2f}:d=0.5," if c.get('dur') else ''
    flt.append(f"[{k}:a]aformat=channel_layouts=stereo,{cut}volume={c['gain'] * (K_SUASANA if c.get('dur', 0) > 3 else K_SFX):.3f},adelay={int(c['t'] * 1000)}:all=1[s{k}]"); sfx.append(f'[s{k}]')

labs = ['[vo]'] + (['[musd]'] if mlabs else []) + sfx
flt.append(f"{''.join(labs)}amix=inputs={len(labs)}:normalize=0:dropout_transition=0,apad=whole_dur={TOTAL:.3f},atrim=0:{TOTAL:.3f},"
           "alimiter=limit=0.95,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[out]")
mix = os.path.join(OUT, 'suara3.m4a')
run_graph(FF, ins, ';'.join(flt), ['-map', '[out]', '-c:a', 'aac', '-b:a', '192k', mix], os.path.join(OUT, 'suara3_graph.txt'))
print(f'Suara: VO + {len(mlabs)} musik + {len(sfx)} SFX, {TOTAL:.1f} dtk ->', mix)
if len(sys.argv) > 1 and sys.argv[1] == '--suara': sys.exit(0)          # hanya bikin suara3.m4a (dipakai klip uji)

if len(sys.argv) > 1: src = sys.argv[1]
else:
    vids = [os.path.join(OUT, v) for v in ('video3_full.mp4', 'preview.mp4') if os.path.exists(os.path.join(OUT, v))]
    if not vids: sys.exit('Belum ada video di out\\ff3 - render dulu.')
    src = max(vids, key=os.path.getmtime)
dst = sys.argv[2] if len(sys.argv) > 2 else os.path.join(OUT, 'video3_final.mp4')
subprocess.run([FF, '-y', '-loglevel', 'error', '-i', src, '-i', mix, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'copy',
                '-shortest', '-movflags', '+faststart', dst], check=True)
print('Selesai:', dst)
