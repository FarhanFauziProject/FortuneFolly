"""Render video 3 (Blender) di laptop. Dipanggil agen atau langsung:
  python videos/03_grape_bricks/blender/render_ff3.py sheet|preview|full
"""
import os, sys, subprocess, shutil, glob, time
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
BL = os.environ.get('BLENDER', r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe')
OUT = os.path.join(ROOT, 'out', 'ff3'); QA = os.path.join(ROOT, 'qa')
sys.path.insert(0, HERE)
try:
    import imageio_ffmpeg; FF = imageio_ffmpeg.get_ffmpeg_exe()
except Exception:
    FF = 'ffmpeg'

import post
CAMPUR = os.path.join(HERE, '..', 'tools', 'campur3.py')

def suara_campur(src, dst, start=0.0):
    """ganti audio VO-saja dengan campuran lengkap (VO + musik + SFX, -14 LUFS) mulai detik start"""
    subprocess.run([sys.executable, CAMPUR, '--suara'], check=True)
    mix = os.path.join(OUT, 'suara3.m4a')
    subprocess.run([FF, '-y', '-v', 'error', '-i', src, '-ss', f'{start:.3f}', '-i', mix, '-map', '0:v', '-map', '1:a',
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', dst], check=True)

def blender(*args, log, env_extra=None, append=False):
    """3 langkah: (1) Blender tulis jobs.json, (2) Chrome gambar kartu karakter 2D, (3) Blender render dengan kartu itu"""
    t = time.time(); mode, out = args[0], args[1]
    spr = os.path.join(out, 'sprites'); shutil.rmtree(spr, ignore_errors=True)
    envx = dict(os.environ, **(env_extra or {}))
    with open(log, 'a' if append else 'w', encoding='utf-8', errors='replace') as fh:
        r = subprocess.run([BL, '-b', '--factory-startup', '-P', os.path.join(HERE, 'build_video.py'), '--', 'prep_' + mode, *args[1:]], stdout=fh, stderr=subprocess.STDOUT, env=envx)
        if r.returncode: return False
        fh.flush()
        r = subprocess.run([sys.executable, os.path.join(HERE, '..', 'sprites', 'make_sprites.py'), os.path.join(out, 'jobs.json'), spr], stdout=fh, stderr=subprocess.STDOUT)
        if r.returncode: return False
        fh.flush()
        env = dict(envx, FF3_SPRITES=spr)
        r = subprocess.run([BL, '-b', '--factory-startup', '-P', os.path.join(HERE, 'build_video.py'), '--', *args], stdout=fh, stderr=subprocess.STDOUT, env=env)
    print(f'blender {mode} selesai {time.time() - t:.0f} dtk, kode {r.returncode}')
    return r.returncode == 0

def finish_full(raw, log, note, thumbs=True):
    """frame 1920 -> master (overlay + subtitle dialirkan ke encoder) -> thumbnail -> campur suara -> salinan kecil"""
    mp4 = os.path.join(OUT, 'video3_full.mp4'); post.encode(raw, mp4, 24, 16, 'medium')   # master upload
    if thumbs:
        th = os.path.join(OUT, 'thumb_raw'); shutil.rmtree(th, ignore_errors=True)
        sys.path.insert(0, os.path.join(HERE, '..', 'tools')); import thumbs3
        if blender('sheet', th, '1920', log=log, env_extra={'FF3_SHOTS': ','.join(map(str, thumbs3.SHOTS)), 'FF3_THUMBD': '1'}, append=True):
            thumbs3.make(th, QA)
    # versi final = gambar + VO + musik + SFX; salinan kecil untuk dicek Claude dibuat dari versi final
    final = os.path.join(OUT, 'video3_final.mp4'); subprocess.run([sys.executable, CAMPUR, mp4, final], check=True)
    subprocess.run([FF, '-y', '-v', 'error', '-i', final, '-vf', 'scale=960:-2', '-c:v', 'libx264', '-crf', '30', '-preset', 'veryfast',
                    '-c:a', 'aac', '-b:a', '96k', os.path.join(QA, 'video_kecil.mp4')], check=True)
    note('FULL selesai: ' + final)

def main(mode):
    os.makedirs(QA, exist_ok=True)
    if mode == 'sheet':
        d = os.path.join(OUT, 'sheet'); shutil.rmtree(d, ignore_errors=True)
        ok = blender('sheet', d, '960', log=os.path.join(QA, 'ff3_log.txt'))
        for old in glob.glob(os.path.join(QA, 'ff3_sheet_*.jpg')): os.remove(old)
        post.sheet(d, os.path.join(QA, 'ff3_sheet.jpg'))
        # thumbnail: beberapa shot dirender penuh 1920 lalu disusun (videos/03_grape_bricks/tools/thumbs3.py)
        th = os.path.join(OUT, 'thumb_raw'); shutil.rmtree(th, ignore_errors=True)
        sys.path.insert(0, os.path.join(HERE, '..', 'tools')); import thumbs3
        if blender('sheet', th, '1920', log=os.path.join(QA, 'ff3_log.txt'), env_extra={'FF3_SHOTS': ','.join(map(str, thumbs3.SHOTS)), 'FF3_THUMBD': '1'}, append=True):
            thumbs3.make(th, QA)
        return ok
    if mode == 'clip':   # klip pendek shot a..b untuk menilai gerak: python render_ff3.py clip 7 10
        import json
        a, b = int(sys.argv[2]), int(sys.argv[3])
        sys.path.insert(0, HERE); import timing
        shots, _ = timing.resolve(); fa, fb = shots[a]['f0'], shots[b]['f1']
        raw = os.path.join(OUT, 'clip_raw'); fin = os.path.join(OUT, 'clip_ov')
        for d in (raw, fin): shutil.rmtree(d, ignore_errors=True)
        ok = blender('anim', raw, '960', '1', str(fa), str(fb), log=os.path.join(QA, 'ff3_log.txt'))
        post.frames(raw, fin); shutil.copy(os.path.join(raw, 'shots.json'), os.path.join(fin, 'shots.json'))
        tmp = os.path.join(OUT, 'clip_vo.mp4'); post.video(fin, tmp, 24)
        suara_campur(tmp, os.path.join(QA, 'ff3_clip.mp4'), (fa - 1) / 24)
        return ok
    if mode == 'gates':   # klip uji kualitas sebelum master: beberapa rentang shot, satu kali render (render_ff3.py gates 0-19,46-63)
        sys.path.insert(0, HERE); import timing
        shots, _ = timing.resolve(); log = os.path.join(QA, 'ff3_log.txt')
        rr = [tuple(int(v) for v in r.split('-')) for r in sys.argv[2].split(',') if r.strip()]
        frames = ','.join(f"{shots[a]['f0']}-{shots[b]['f1']}" for a, b in rr)
        raw = os.path.join(OUT, 'gate_raw'); fin = os.path.join(OUT, 'gate_ov')
        reuse = len(sys.argv) > 3 and sys.argv[3] == 'post'      # frame sudah ada: hanya encode + campur suara ulang
        if not reuse:
            for d in (raw, fin): shutil.rmtree(d, ignore_errors=True)
            ok = blender('anim', raw, '960', '1', log=log, env_extra={'FF3_FRAMES': frames}, append=True)
            if not ok: return False
            post.frames(raw, fin); shutil.copy(os.path.join(raw, 'shots.json'), os.path.join(fin, 'shots.json'))
        for old in glob.glob(os.path.join(QA, 'ff3_gate_*.mp4')): os.remove(old)
        for k, (a, b) in enumerate(rr, 1):
            fa, fb = shots[a]['f0'], shots[b]['f1']
            tmp = os.path.join(OUT, f'gate_vo_{k}.mp4'); post.video(fin, tmp, 24, crf=23, frange=(fa, fb))
            suara_campur(tmp, os.path.join(QA, f'ff3_gate_{k}.mp4'), (fa - 1) / 24)
            print(f'gate {k}: shot {a}-{b}, {(fb - fa + 1) / 24:.1f} dtk', flush=True)
        return True
    if mode in ('shorts_sheet', 'shorts'):
        sys.path.insert(0, os.path.join(HERE, '..', 'tools')); import shorts3, timing
        log = os.path.join(QA, 'ff3_log.txt'); portrait = {'FF3_PORTRAIT': '1'}
        if mode == 'shorts_sheet':   # satu still tegak per shot yang dipakai Shorts
            d = os.path.join(OUT, 'shorts_sheet'); shutil.rmtree(d, ignore_errors=True)
            ok = blender('sheet', d, '1080', log=log, env_extra=dict(portrait, FF3_SHOTS=','.join(map(str, shorts3.shot_ids()))))
            for old in glob.glob(os.path.join(QA, 'ff3_shorts_sheet_*.jpg')): os.remove(old)
            post.sheet(d, os.path.join(QA, 'ff3_shorts_sheet.jpg'))
            return ok
        shots, _ = timing.resolve()
        rng = lambda nm: [(shots[a]['f0'], shots[b]['f1']) for a, b in shorts3.segs(nm)]
        allr = sorted({r for nm in shorts3.SHORTS for r in rng(nm)})
        merged = []   # gabung rentang yang tumpang-tindih supaya tidak dirender dua kali
        for a, b in allr:
            if merged and a <= merged[-1][1] + 1: merged[-1] = (merged[-1][0], max(merged[-1][1], b))
            else: merged.append((a, b))
        allr = merged
        raw = os.path.join(OUT, 'shorts_raw'); fin = os.path.join(OUT, 'shorts_ov')
        for d in (raw, fin): shutil.rmtree(d, ignore_errors=True)
        # semua frame yang dibutuhkan ketiga Short dirender sekali (rentang yang tumpang-tindih tidak dirender dua kali)
        ok = blender('anim', raw, '1080', '1', log=log, env_extra=dict(portrait, FF3_FRAMES=','.join(f'{a}-{b}' for a, b in allr)))
        post.frames(raw, fin)
        import campur_shorts3
        for name, sh in shorts3.SHORTS.items():
            d = os.path.join(OUT, 'short_' + name); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
            n = 0
            for a, b in rng(name):
                for f in range(a, b + 1):
                    src = os.path.join(fin, f'f{f:05d}.png')
                    if not os.path.exists(src): continue
                    n += 1; im = post.Image.open(src).convert('RGB')
                    if n <= 62: im = post.hook(im, sh['hook'], n - 1)          # 2,5 dtk pertama
                    im.save(os.path.join(d, f'g{n:05d}.png'))
            # suara khusus Short: potongan VO + SFX yang digeser + musik latar utuh (tidak lompat di sambungan)
            aud = os.path.join(d, 'suara.m4a'); campur_shorts3.mix(name, aud)
            mp4 = os.path.join(OUT, f'short_{name}.mp4')
            subprocess.run([FF, '-y', '-v', 'error', '-framerate', '24', '-i', os.path.join(d, 'g%05d.png'), '-i', aud,
                            '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-tune', 'animation', '-pix_fmt', 'yuv420p',
                            '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', mp4], check=True)
            subprocess.run([FF, '-y', '-v', 'error', '-i', mp4, '-vf', 'scale=540:-2', '-c:v', 'libx264', '-crf', '28', '-preset', 'veryfast',
                            '-c:a', 'aac', '-b:a', '96k', os.path.join(QA, f'ff3_short_{name}.mp4')], check=True)
            print('short:', mp4, n, 'frame')
        return ok
    if mode == 'full':
        log = os.path.join(QA, 'ff3_log.txt')
        def note(m):
            print(m, flush=True)
            with open(log, 'a', encoding='utf-8') as fh: fh.write(m + '\n')
        raw = os.path.join(OUT, 'full_raw'); shutil.rmtree(raw, ignore_errors=True); os.makedirs(OUT, exist_ok=True)
        # versi final sebelumnya disimpan sekali (bahan klip sebelum/sesudah), tidak ditimpa render berikutnya
        prev = os.path.join(OUT, 'video3_final.mp4'); keep = os.path.join(OUT, 'video3_v3_final.mp4')
        if os.path.exists(prev) and not os.path.exists(keep): shutil.copy2(prev, keep)
        free = shutil.disk_usage(OUT).free / 1e9
        if free < 30:   # 1920 butuh ~17 GB frame mentah; frame sementara versi lama (bisa dibuat ulang) dihapus dulu
            for old in ('preview_raw', 'preview_ov', 'clip_raw', 'clip_ov', 'shorts_ov', 'gate_raw', 'gate_ov'):
                shutil.rmtree(os.path.join(OUT, old), ignore_errors=True)
        ok = blender('anim', raw, '1920', '1', log=log)
        note(f'ruang kosong sebelum render {free:.0f} GB')
        sys.path.insert(0, HERE); import timing
        shots, _ = timing.resolve(); need = shots[-1]['f1']; have = len(glob.glob(os.path.join(raw, 'f*.png')))
        note(f'frame {have}/{need}')
        if not ok or have < need: return False
        finish_full(raw, log, note)
        return True
    if mode == 'patch':   # perbaikan sesudah render full: render ulang shot tertentu di 1920, timpa frame lama, encode ulang
        log = os.path.join(QA, 'ff3_log.txt')
        def note(m):
            print(m, flush=True)
            with open(log, 'a', encoding='utf-8') as fh: fh.write(m + '\n')
        sys.path.insert(0, HERE); import timing
        shots, _ = timing.resolve(); raw = os.path.join(OUT, 'full_raw')
        rr = [tuple(int(v) for v in r.split('-')) for r in sys.argv[2].split(',') if r.strip()]
        frames = ','.join(f"{shots[a]['f0']}-{shots[b]['f1']}" for a, b in rr)
        tmp = os.path.join(OUT, 'patch_raw'); shutil.rmtree(tmp, ignore_errors=True)
        if not blender('anim', tmp, '1920', '1', log=log, env_extra={'FF3_FRAMES': frames}): return False
        n = 0
        for f in glob.glob(os.path.join(tmp, 'f*.png')): shutil.move(f, os.path.join(raw, os.path.basename(f))); n += 1
        note(f'patch {sys.argv[2]}: {n} frame diganti')
        finish_full(raw, log, note, thumbs=False)
        return True
    if mode == 'preview':
        w, step, fps = '960', '1', 24   # versi kerja 960, gerak mulut tetap mulus
        raw = os.path.join(OUT, mode + '_raw'); fin = os.path.join(OUT, mode + '_ov')
        for d in (raw, fin): shutil.rmtree(d, ignore_errors=True)
        ok = blender('anim', raw, w, step, log=os.path.join(QA, 'ff3_log.txt'))
        post.frames(raw, fin)
        shutil.copy(os.path.join(raw, 'shots.json'), os.path.join(fin, 'shots.json'))
        mp4 = os.path.join(OUT, 'video3_preview.mp4'); post.video(fin, mp4, fps)
        subprocess.run([FF, '-y', '-v', 'error', '-i', mp4, '-c:v', 'libx264', '-crf', '28', '-preset', 'veryfast',
                        '-c:a', 'aac', '-b:a', '128k', os.path.join(QA, 'ff3_preview.mp4')], check=True)
        return ok

if __name__ == '__main__':
    try:
        ok = main(sys.argv[1])
    except Exception:   # galat Python ikut tercatat di qa/ff3_log.txt (jendela agen tidak dilihat Claude)
        import traceback
        with open(os.path.join(QA, 'ff3_log.txt'), 'a', encoding='utf-8') as fh: fh.write('\nGALAT render_ff3:\n' + traceback.format_exc())
        raise
    sys.exit(0 if ok else 1)
