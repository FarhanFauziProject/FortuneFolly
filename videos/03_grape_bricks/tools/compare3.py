"""Klip sebelum/sesudah (v3 -> V4) untuk 4 bagian yang diminta audit.

  python compare3.py <v3_final.mp4> <v4.mp4 | folder klip uji> <folder_keluar> [gates]

Tiap klip: kartu "BEFORE · v3" + potongan v3, lalu kartu "AFTER · V4" + potongan V4 (suara asli masing-masing),
960x540, label kecil di pojok supaya penilai tahu versi mana yang sedang diputar.
Rentang v3 diambil dari blender/shot_times_v3.json, rentang V4 dari blender/shot_times.json (kalimat awal yang sama).
"""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); BL = os.path.join(HERE, '..', 'blender')
FF = 'ffmpeg'
FONT = os.path.abspath(os.path.join(HERE, '..', '..', '..', 'assets', 'fonts', 'Anton-Regular.ttf'))
# (nama, kalimat awal shot pertama, kalimat awal shot terakhir) — sama dengan klip uji kualitas
PARTS = [('1_opening', 'D:d01_salesman', 'But the law had a soft spot'),
         ('2_crisis_lawyer', 'And a different, much bigger', 'D:d06_friend'),
         ('3_capone', 'Then the newspapers reported', 'It was coming from Washington'),
         ('4_courtroom', "It doesn't kill the idea", 'Two years later, Prohibition ended')]

def span(times, a, b):
    sh = times['shots']; ia = next(s for s in sh if s['at'] == a); ib = next(s for s in sh if s['at'] == b)
    return ia['t0'], ib['t1']

def card(text, out, dur=1.2):
    font = f":fontfile={FONT}" if os.path.exists(FONT) else ''
    subprocess.run([FF, '-y', '-v', 'error', '-f', 'lavfi', '-i', f'color=c=0x1d1a18:s=960x540:d={dur}:r=24', '-f', 'lavfi', '-i', f'anullsrc=r=48000:cl=stereo',
                    '-vf', f"drawtext=text='{text}':fontcolor=0xf2c94c:fontsize=64:x=(w-tw)/2:y=(h-th)/2{font}", '-t', str(dur),
                    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-ar', '48000', '-ac', '2', '-shortest', out], check=True)

def cut(src, t0, t1, label, out):
    font = f":fontfile={FONT}" if os.path.exists(FONT) else ''
    vf = f"scale=960:540,drawtext=text='{label}':fontcolor=white:fontsize=26:box=1:boxcolor=black@0.6:boxborderw=8:x=14:y=12{font}"
    subprocess.run([FF, '-y', '-v', 'error', '-ss', f'{t0:.3f}', '-i', src, '-t', f'{t1 - t0:.3f}', '-vf', vf, '-r', '24',
                    '-c:v', 'libx264', '-crf', '24', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-ar', '48000', '-ac', '2', out], check=True)

def main(v3, v4, outdir, gates=False):
    os.makedirs(outdir, exist_ok=True)
    t3 = json.load(open(os.path.join(BL, 'shot_times_v3.json'))); t4 = json.load(open(os.path.join(BL, 'shot_times.json')))
    tmp = os.path.join(outdir, '_tmp'); os.makedirs(tmp, exist_ok=True)
    card('BEFORE  ·  v3', os.path.join(tmp, 'c_before.mp4')); card('AFTER  ·  V4', os.path.join(tmp, 'c_after.mp4'))
    for k, (name, a, b) in enumerate(PARTS, 1):
        a3, b3 = span(t3, a, b); a4, b4 = span(t4, a, b)
        cut(v3, a3, b3, f'BEFORE v3 at {int(a3 // 60)}m{a3 % 60:04.1f}s', os.path.join(tmp, f'{k}_v3.mp4'))   # tanpa titik dua (pemisah opsi drawtext)
        if gates:   # klip uji kualitas k sudah dimulai tepat di awal rentang
            src4 = os.path.join(v4, f'ff3_gate_{k}.mp4'); s4 = 0.0
        else:
            src4 = v4; s4 = a4
        cut(src4, s4, s4 + (b4 - a4), f'AFTER V4 at {int(a4 // 60)}m{a4 % 60:04.1f}s', os.path.join(tmp, f'{k}_v4.mp4'))
        lst = os.path.join(tmp, f'{k}.txt')
        with open(lst, 'w') as fh:
            for p in ('c_before.mp4', f'{k}_v3.mp4', 'c_after.mp4', f'{k}_v4.mp4'): fh.write(f"file '{os.path.join(tmp, p)}'\n")
        out = os.path.join(outdir, f'before_after_{name}.mp4')
        subprocess.run([FF, '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-c:v', 'libx264', '-crf', '24', '-preset', 'veryfast',
                        '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', out], check=True)
        print(out, f'v3 {b3 - a3:.1f} dtk, V4 {b4 - a4:.1f} dtk')

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3], len(sys.argv) > 4 and sys.argv[4] == 'gates')
