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
        if blender('sheet', th, '1920', log=os.path.join(QA, 'ff3_log.txt'), env_extra={'FF3_SHOTS': ','.join(map(str, thumbs3.SHOTS))}, append=True):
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
    if mode in ('preview', 'full'):
        w, step, fps = ('960', '1', 24) if mode == 'preview' else ('1920', '1', 24)   # preview = versi kerja 960, gerak mulut tetap mulus
        raw = os.path.join(OUT, mode + '_raw'); fin = os.path.join(OUT, mode + '_ov')
        for d in (raw, fin): shutil.rmtree(d, ignore_errors=True)
        ok = blender('anim', raw, w, step, log=os.path.join(QA, 'ff3_log.txt'))
        post.frames(raw, fin)
        shutil.copy(os.path.join(raw, 'shots.json'), os.path.join(fin, 'shots.json'))
        mp4 = os.path.join(OUT, f'video3_{mode}.mp4')
        post.video(fin, mp4, fps, *((16, 'medium') if mode == 'full' else (18, 'veryfast')))   # master upload: kualitas lebih tinggi
        if mode == 'full':
            th = os.path.join(OUT, 'thumb_raw'); shutil.rmtree(th, ignore_errors=True)
            sys.path.insert(0, os.path.join(HERE, '..', 'tools')); import thumbs3
            if blender('sheet', th, '1920', log=os.path.join(QA, 'ff3_log.txt'), env_extra={'FF3_SHOTS': ','.join(map(str, thumbs3.SHOTS))}, append=True):
                thumbs3.make(th, QA)
        if mode == 'preview':
            subprocess.run([FF, '-y', '-v', 'error', '-i', mp4, '-c:v', 'libx264', '-crf', '28', '-preset', 'veryfast',
                            '-c:a', 'aac', '-b:a', '128k', os.path.join(QA, 'ff3_preview.mp4')], check=True)
        else:
            # versi final = gambar + VO + musik + SFX; salinan kecil untuk dicek Claude dibuat dari versi final
            final = os.path.join(OUT, 'video3_final.mp4'); subprocess.run([sys.executable, CAMPUR, mp4, final], check=True); mp4 = final
            subprocess.run([FF, '-y', '-v', 'error', '-i', mp4, '-vf', 'scale=960:-2', '-c:v', 'libx264', '-crf', '30', '-preset', 'veryfast',
                            '-c:a', 'aac', '-b:a', '96k', os.path.join(QA, 'video_kecil.mp4')], check=True)
        return ok

if __name__ == '__main__':
    sys.exit(0 if main(sys.argv[1]) else 1)
