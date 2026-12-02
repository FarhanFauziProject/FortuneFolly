# Kecilkan video hasil render (640x360) supaya bisa di-push ke GitHub dan dicek Claude.
import os, subprocess, sys
ROOT = os.path.dirname(os.path.abspath(__file__))
import json
dirs = [os.path.join(ROOT, 'out')]
if os.path.exists(os.path.join(ROOT, 'proyek.json')): dirs = [os.path.join(ROOT, json.load(open(os.path.join(ROOT, 'proyek.json'), encoding='utf8')).get('out', 'out'))]
cands = [os.path.join(d, f) for d in dirs for f in ('video_final.mp4', 'video_full.mp4', 'preview.mp4') if os.path.exists(os.path.join(d, f))]
src = max(cands, key=os.path.getmtime) if cands else None  # always send the newest render
if not src:
    sys.exit('Belum ada out\\video_full.mp4 atau out\\preview.mp4. Jalankan RENDER_FULL.bat atau PREVIEW.bat dulu.')
try:
    import imageio_ffmpeg; ff = imageio_ffmpeg.get_ffmpeg_exe()
except Exception:
    ff = 'ffmpeg'
os.makedirs(os.path.join(ROOT, 'qa'), exist_ok=True)
dst = os.path.join(ROOT, 'qa', 'video_kecil.mp4')
print('Mengecilkan', os.path.basename(src), '...')
subprocess.run([ff, '-y', '-loglevel', 'error', '-stats', '-i', src, '-vf', 'scale=640:-2', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '30', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '64k', '-movflags', '+faststart', dst], check=True)
mb = os.path.getsize(dst) / 1e6
print(f'Hasil: qa\\video_kecil.mp4 ({mb:.1f} MB)')
if mb > 95: sys.exit('Terlalu besar untuk GitHub (maks 100 MB).')
