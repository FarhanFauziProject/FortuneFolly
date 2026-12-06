"""Campuran suara khusus tiap Short: potongan VO + dialog, SFX yang jatuh di potongan itu (waktunya digeser),
dan musik latar yang tidak lompat di sambungan (diredam di bawah VO). Loudness -14 LUFS, sama dengan video panjang.

  python videos/03_grape_bricks/tools/campur_shorts3.py <nama_short> <keluar.m4a>
"""
import json, os, subprocess, sys
PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(PROJ))
sys.path.insert(0, os.path.join(PROJ, 'blender')); sys.path.insert(0, os.path.join(PROJ, 'tools'))
import timing, shorts3                             # noqa: E402

def campur3_graph(ff, ins, graph, tail, script_path):
    """sama dengan run_graph di campur3.py: graph ditulis ke file (batas panjang baris perintah Windows)"""
    with open(script_path, 'w', encoding='utf8') as fh: fh.write(graph)
    for opt in ('-/filter_complex', '-filter_complex_script'):
        r = subprocess.run([ff, '-y', '-loglevel', 'error', *ins, opt, script_path, *tail], capture_output=True, text=True)
        if r.returncode == 0:
            os.remove(script_path); return
        last = r.stderr.strip()[-400:]
    raise RuntimeError('ffmpeg campur suara Short gagal: ' + last)

try:
    import imageio_ffmpeg; FF = imageio_ffmpeg.get_ffmpeg_exe()
except Exception:
    FF = 'ffmpeg'
K_MUSIK, K_SUASANA, K_SFX = 0.45, 0.5, 0.6         # sama dengan tools/campur3.py
VO = os.path.join(PROJ, 'audio', 'vo.mp3')


def mix(name, out):
    sh = shorts3.SHORTS[name]; shots, _ = timing.resolve(); cfg = json.load(open(os.path.join(PROJ, 'audio', 'cues.json'), encoding='utf8'))
    segs = [((shots[a]['f0'] - 1) / 24, shots[b]['f1'] / 24, a, b) for a, b in shorts3.segs(name)]
    pos, off = {}, 0.0                               # waktu mulai tiap shot di garis waktu Short
    for a, b, i0, i1 in segs:
        for i in range(i0, i1 + 1): pos[i] = off + (shots[i]['f0'] - 1) / 24 - a
        off += b - a
    total = off
    ins, flt = [], []
    for j, (a, b, _, _) in enumerate(segs):
        ins += ['-ss', f'{a:.3f}', '-t', f'{b - a:.3f}', '-i', VO]
        flt.append(f'[{j}:a]aformat=sample_rates=44100:channel_layouts=stereo,afade=t=in:d=0.02,afade=t=out:st={max(0, b - a - 0.04):.3f}:d=0.04[v{j}]')
    flt.append(''.join(f'[v{j}]' for j in range(len(segs))) + f'concat=n={len(segs)}:v=0:a=1,asplit=2[vo][key]')
    labs = ['[vo]']
    ix = shorts3.index(); mus = [(pos[ix[at]], f, g, ss) for at, f, g, ss in sh.get('music', [])]
    ml = []
    for j, (t, f, g, ss) in enumerate(mus):
        if not f: continue
        e = mus[j + 1][0] + (1.2 if mus[j + 1][1] else 0.3) if j + 1 < len(mus) else total; d = e - t
        ins += ['-stream_loop', '-1', '-ss', str(ss), '-i', os.path.join(ROOT, 'assets', 'music', f + '.mp3')]; k = ins.count('-i') - 1
        flt.append(f"[{k}:a]aformat=sample_rates=44100:channel_layouts=stereo,atrim=0:{d:.3f},afade=t=in:d={0.3 if t < 0.1 else 1.2},"
                   f"afade=t=out:st={max(0, d - 1.5):.3f}:d=1.5,volume={g * K_MUSIK:.3f},adelay={int(t * 1000)}:all=1[m{j}]"); ml.append(f'[m{j}]')
    if ml:
        flt.append(f"{''.join(ml)}amix=inputs={len(ml)}:normalize=0:dropout_transition=0[mus]")
        flt.append('[mus][key]sidechaincompress=threshold=0.02:ratio=8:attack=30:release=600[musd]'); labs.append('[musd]')
    else:
        flt.append('[key]anullsink')
    off = 0.0
    for a, b, _, _ in segs:
        for c in cfg['cues']:
            p = os.path.join(ROOT, 'assets', 'sfx', *c['sfx'].split('/')) + '.mp3'
            if not os.path.exists(p): continue
            t, d = c['t'], c.get('dur', 0)
            if d:                                   # suasana panjang: ambil bagian yang tumpang-tindih dengan potongan
                s0, s1 = max(a, t), min(b, t + d)
                if s1 - s0 < 0.6: continue
                ins += ['-stream_loop', '-1', '-i', p]; k = ins.count('-i') - 1; dd = s1 - s0
                flt.append(f"[{k}:a]aformat=sample_rates=44100:channel_layouts=stereo,atrim=start={s0 - t:.3f}:duration={dd:.3f},asetpts=PTS-STARTPTS,"
                           f"afade=t=in:d=0.25,afade=t=out:st={max(0, dd - 0.4):.3f}:d=0.4,volume={c['gain'] * K_SUASANA:.3f},adelay={int((off + s0 - a) * 1000)}:all=1[s{k}]")
            else:
                if not (a <= t < b - 0.05): continue
                ins += ['-i', p]; k = ins.count('-i') - 1
                flt.append(f"[{k}:a]aformat=sample_rates=44100:channel_layouts=stereo,volume={c['gain'] * K_SFX:.3f},adelay={int((off + t - a) * 1000)}:all=1[s{k}]")
            labs.append(f'[s{k}]')
        off += b - a
    flt.append(f"{''.join(labs)}amix=inputs={len(labs)}:normalize=0:dropout_transition=0,apad=whole_dur={total:.3f},atrim=0:{total:.3f},"
               "alimiter=limit=0.95,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[out]")
    campur3_graph(FF, ins, ';'.join(flt), ['-map', '[out]', '-c:a', 'aac', '-b:a', '192k', out], out + '.graph.txt')
    print(f'suara short {name}: {total:.1f} dtk, {len(labs) - 2} SFX ->', out)
    return total


if __name__ == '__main__':
    mix(sys.argv[1], sys.argv[2])
