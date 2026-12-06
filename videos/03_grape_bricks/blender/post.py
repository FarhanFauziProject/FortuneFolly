"""Tempel overlay 2D (label kuning, angka besar, stempel, hitung naik, kartu akhir) ke frame hasil Blender,
susun lembar storyboard, dan gabungkan frame + VO jadi video.

  python post.py sheet  <folder_still>  <keluar.jpg>
  python post.py frames <folder_frame>  <folder_keluar>
  python post.py video  <folder_frame_overlay> <keluar.mp4> [fps]
"""
import json, os, sys, glob, math, subprocess
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'tools'))
from label import caption
FONT = os.path.join(HERE, '..', '..', '..', 'assets', 'fonts', 'Anton-Regular.ttf')
TEX = os.path.join(HERE, 'tex')

try:
    import imageio_ffmpeg; FF = imageio_ffmpeg.get_ffmpeg_exe()
except Exception:
    FF = 'ffmpeg'
VO = os.path.join(HERE, '..', 'audio', 'vo.mp3')
SUBFONT = os.path.join(HERE, '..', '..', '..', 'assets', 'fonts', 'Poppins-Bold.ttf')
_SUBS = None

def subs_at(t):
    global _SUBS
    if _SUBS is None:
        p = os.path.join(HERE, '..', 'audio', 'subs.json')
        _SUBS = json.load(open(p, encoding='utf8')) if os.path.exists(p) else []
    for c in _SUBS:
        if c['a'] <= t < c['b']: return c['lines']
    return None

def rewrap(lines, n=20):
    """bungkus ulang ke baris pendek (Shorts); lebar diperkecil selama jumlah baris tetap -> baris seimbang, tanpa yatim"""
    words = ' '.join(lines).split()
    def greedy(width):
        out, cur = [], ''
        for w in words:
            if cur and len(cur) + 1 + len(w) > width: out.append(cur); cur = w
            else: cur = (cur + ' ' + w).strip()
        if cur: out.append(cur)
        return out
    best = greedy(n)
    for width in range(n - 1, 7, -1):
        c = greedy(width)
        if len(c) > len(best): break
        best = c
    return best

def subtitle(img, lines):
    """subtitle dibakar: putih bergaris hitam tebal, maks 2 baris, di zona aman bawah (label kuning pindah ke atas).
    Versi tegak (Shorts): baris pendek, lebih tinggi, karena seperempat bawah layar tertutup judul/tombol Shorts."""
    W, H = img.size
    if H > W:
        lines = rewrap(lines, 20); f = ImageFont.truetype(SUBFONT, int(W * 0.062))
        out = img.convert('RGBA'); d = ImageDraw.Draw(out); sw = max(2, int(W * 0.0085)); lh = W * 0.08
        y0 = H * 0.655
    else:
        f = ImageFont.truetype(SUBFONT, max(10, int(H * 0.047)))
        out = img.convert('RGBA'); d = ImageDraw.Draw(out); sw = max(2, int(H * 0.0058)); lh = H * 0.06
        y0 = H * 0.905 - (len(lines) - 1) * lh
    for i, l in enumerate(lines):
        d.text((W / 2, y0 + i * lh), l, font=f, fill=(255, 255, 255, 255), anchor='mm', stroke_width=sw, stroke_fill=(12, 12, 14, 255))
    return out.convert('RGB')

def pop(k):
    """skala animasi muncul: 0 -> 1.12 -> 1.0 dalam ~6 frame"""
    if k >= 8: return 1.0
    x = k / 8.0
    return max(0.05, 1.0 + 0.12 * math.sin(x * math.pi) - (1 - x) ** 3)

def big(img, text, k, cy=0.42):
    W, H = img.size; px = int(min(W, H) * 0.16 * pop(k)); f = ImageFont.truetype(FONT, max(8, px))
    out = img.convert('RGBA'); d = ImageDraw.Draw(out)
    x, y = W / 2, H * cy
    for dx, dy in [(i, j) for i in range(-6, 7, 3) for j in range(-6, 7, 3)]:
        d.text((x + dx * H / 1080, y + dy * H / 1080), text, font=f, fill=(20, 20, 20, 255), anchor='mm')
    d.text((x, y), text, font=f, fill=(246, 211, 60, 255), anchor='mm')
    return out.convert('RGB')

def stamp(img, name, k):
    W, H = img.size; st = Image.open(os.path.join(TEX, name)).convert('RGBA')
    sc = min(W, H) * 0.32 / st.height * (1.6 - 0.6 * min(1, k / 5))
    st = st.resize((max(1, int(st.width * sc)), max(1, int(st.height * sc))))
    if k < 5: st.putalpha(st.getchannel('A').point(lambda a: int(a * (0.4 + 0.12 * k))))
    out = img.convert('RGBA'); out.alpha_composite(st, (int(W / 2 - st.width / 2), int(H * 0.45 - st.height / 2)))
    return out.convert('RGB')

def count(img, target, label, k, n):
    v = int(int(target) * min(1.0, (k + 1) / max(1, n * 0.7)))
    img = big(img, f'{v:,}', 99); W, H = img.size
    return caption(img, label, cx=0.5, cy=0.52 if H > W else 0.62, size=0.055 * min(W, H) / H)

def endcard(img, text):
    W, H = img.size; out = img.convert('RGBA')
    sh = Image.new('RGBA', img.size, (10, 10, 14, 170)); out.alpha_composite(sh)
    d = ImageDraw.Draw(out); f = ImageFont.truetype(FONT, int(H * 0.06))
    words = text.split(); lines, cur = [], ''
    for w in words:
        if f.getlength(cur + ' ' + w) > W * 0.8: lines.append(cur); cur = w
        else: cur = (cur + ' ' + w).strip()
    lines.append(cur)
    for i, l in enumerate(lines): d.text((W / 2, H * 0.2 + i * H * 0.08), l, font=f, fill=(246, 211, 60, 255), anchor='mm')
    d.rounded_rectangle((W * 0.3, H * 0.45, W * 0.7, H * 0.85), radius=int(H * 0.02), outline=(246, 211, 60, 255), width=int(H * 0.006))
    return out.convert('RGB')

def apply(img, shot, k, n):
    """k = nomor frame di dalam shot (0..n-1). Label muncul sesudah 4 frame."""
    for ov in shot['ov']:
        kind = ov[0]
        if kind == 'cap' and k >= 3:
            W, H = img.size   # tegak: di bawah bilah atas Shorts
            img = caption(img, ov[1], cx=0.5, cy=0.19 if H > W else 0.115, size=0.05 * min(W, H) / H * (1.12 if H > W else 1.0) * pop(k - 3))
        elif kind == 'big' and k >= 2: img = big(img, ov[1], k - 2, *ov[2:3])
        elif kind == 'stamp' and k >= 4: img = stamp(img, ov[1], k - 4)
        elif kind == 'count': img = count(img, ov[1], ov[2], k, n)
        elif kind == 'end': img = endcard(img, ov[1])
    return img

def load_meta(folder):
    return json.load(open(os.path.join(folder, 'shots.json'), encoding='utf8'))

def hook(img, lines, k):
    """teks hook Shorts: besar, kuning-putih bergaris hitam, di zona aman atas-tengah, muncul dengan pop"""
    W, H = img.size; px = int(W * 0.095 * pop(k)); f = ImageFont.truetype(FONT, max(8, px))
    out = img.convert('RGBA'); d = ImageDraw.Draw(out); sw = max(3, int(W * 0.012))
    for i, l in enumerate(lines):
        d.text((W / 2, H * 0.215 + i * W * 0.115), l, font=f, fill=(246, 211, 60, 255) if i == 0 else (255, 255, 255, 255),
               anchor='mm', stroke_width=sw, stroke_fill=(14, 14, 16, 255))
    return out.convert('RGB')

def sheet(folder, out, cols=6, w=480):
    meta = load_meta(folder); shots = meta['shots']
    files = sorted(glob.glob(os.path.join(folder, 's*.png')))
    if files:
        iw, ih = Image.open(files[0]).size
        if ih > iw: cols, w = 10, 288      # lembar tegak (Shorts)
        h = w * ih // iw
    else:
        h = w * 9 // 16
    per = 60; pages = []
    for p in range(0, len(files), per):
        chunk = files[p:p + per]; rows = (len(chunk) + cols - 1) // cols
        S = Image.new('RGB', (cols * w, rows * (h + 26)), (24, 24, 28)); d = ImageDraw.Draw(S)
        fnt = ImageFont.truetype(FONT, 18)
        for j, fp in enumerate(chunk):
            i = int(os.path.basename(fp)[1:4]); s = shots[i]
            im = Image.open(fp).convert('RGB'); im = apply(im, s, 20, 40)
            sl = subs_at(((s['f0'] + s['f1']) // 2 - 1) / 24.0)
            if sl: im = subtitle(im, sl)
            im = im.resize((w, h))
            x, y = (j % cols) * w, (j // cols) * (h + 26)
            S.paste(im, (x, y + 26)); d.text((x + 6, y + 3), f"{i}  {s['t0']:.1f}s  {s['set']}  {s['at'][:34]}", font=fnt, fill=(240, 220, 120))
        pth = out.replace('.jpg', f'_{p // per + 1}.jpg'); S.save(pth, quality=82); pages.append(pth)
    print('lembar:', pages)
    return pages

def frames(src, dst):
    meta = load_meta(src); shots = meta['shots']; os.makedirs(dst, exist_ok=True)
    idx = {}
    for s in shots:
        for f in range(s['f0'], s['f1'] + 1): idx[f] = s
    for fp in sorted(glob.glob(os.path.join(src, 'f*.png'))):
        f = int(os.path.basename(fp)[1:6]); s = idx.get(f)
        im = Image.open(fp).convert('RGB')
        if s: im = apply(im, s, f - s['f0'], s['f1'] - s['f0'] + 1)
        sl = subs_at((f - 1) / 24.0)
        if sl: im = subtitle(im, sl)
        im.save(os.path.join(dst, os.path.basename(fp)))

def encode(src, out, fps=24, crf=16, preset='medium'):
    """overlay + subtitle per frame langsung dialirkan ke ffmpeg (tanpa folder frame kedua: hemat ~16 GB di 1920).
    Audio VO dipanjangkan dengan hening supaya video tidak terpotong di kartu akhir."""
    meta = load_meta(src); shots = meta['shots']; idx = {}
    for s in shots:
        for f in range(s['f0'], s['f1'] + 1): idx[f] = s
    files = sorted(glob.glob(os.path.join(src, 'f*.png')))
    first = int(os.path.basename(files[0])[1:6]); W, H = Image.open(files[0]).size
    p = subprocess.Popen([FF, '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-',
                          '-ss', f'{(first - 1) / 24:.3f}', '-i', VO, '-map', '0:v', '-map', '1:a', '-af', 'apad',
                          '-c:v', 'libx264', '-preset', preset, '-crf', str(crf), '-tune', 'animation', '-pix_fmt', 'yuv420p',
                          '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    for n, fp in enumerate(files):
        f = int(os.path.basename(fp)[1:6]); s = idx.get(f)
        im = Image.open(fp).convert('RGB')
        if s: im = apply(im, s, f - s['f0'], s['f1'] - s['f0'] + 1)
        sl = subs_at((f - 1) / 24.0)
        if sl: im = subtitle(im, sl)
        p.stdin.write(im.tobytes())
        if n % 500 == 0: print(f'encode {n}/{len(files)}', flush=True)
    p.stdin.close(); p.wait()
    if p.returncode: raise RuntimeError('ffmpeg gagal saat encode')
    print('video:', out, len(files), 'frame')

def video(src, out, fps=24, crf=18, preset='veryfast'):
    files = sorted(glob.glob(os.path.join(src, 'f*.png')))
    first = int(os.path.basename(files[0])[1:6])
    lst = os.path.join(src, 'list.txt')
    with open(lst, 'w') as fh:
        for fp in files: fh.write(f"file '{os.path.abspath(fp)}'\nduration {1 / fps:.6f}\n")
    subprocess.run([FF, '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-ss', f'{(first - 1) / 24:.3f}', '-i', VO,
                    '-c:v', 'libx264', '-preset', preset, '-crf', str(crf), '-tune', 'animation', '-pix_fmt', 'yuv420p', '-r', str(fps),
                    '-c:a', 'aac', '-b:a', '192k', '-shortest', out], check=True)
    print('video:', out)

if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'sheet': sheet(sys.argv[2], sys.argv[3])
    elif m == 'frames': frames(sys.argv[2], sys.argv[3])
    elif m == 'video': video(sys.argv[2], sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 24)
