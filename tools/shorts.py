# Bikin Shorts vertikal (1080x1920) dari video yang sudah jadi, tanpa render ulang.
#   python tools\shorts.py [shorts\heatball.json] [sumber.mp4]
# Hasil: out\shorts\<nama>.mp4 (untuk diupload) dan qa\shorts\<nama>.mp4 (versi kecil untuk dicek Claude).
import os, sys, json, shutil, subprocess
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'shorts', 'heatball.json')
SRC = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, 'out', 'video_final.mp4')
ONLY = sys.argv[3:]  # optional: names to build
FONT_T = os.path.join(ROOT, 'assets', 'fonts', 'Anton-Regular.ttf')
FONT_S = os.path.join(ROOT, 'assets', 'fonts', 'Poppins-Bold.ttf')
W, H, FPS = 1080, 1920, 30
GOLD, WHITE, BLACK = (240, 194, 71), (255, 255, 255), (0, 0, 0)
VY, VH = 626, 668  # video strip


def ffmpeg():
    exe = shutil.which('ffmpeg')
    if exe: return exe
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


FF = ffmpeg()


def font(path, size): return ImageFont.truetype(path, size)


def text_layer(lines, path, size, maxw=1000, stroke=8):
    """lines: list of list of (text, color). Returns RGBA image, centred lines."""
    while True:
        f = font(path, size); d = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
        widths = [sum(d.textlength(t, font=f) for t, _ in ln) + d.textlength(' ', font=f) * (len(ln) - 1) for ln in lines]
        if max(widths) <= maxw or size < 40: break
        size -= 4
    asc, desc = f.getmetrics(); lh = int((asc + desc) * 1.08)
    im = Image.new('RGBA', (W, lh * len(lines) + 2 * stroke), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    sp = d.textlength(' ', font=f)
    for i, ln in enumerate(lines):
        x = (W - widths[i]) / 2; y = stroke + i * lh
        for t, col in ln:
            d.text((x, y), t, font=f, fill=col, stroke_width=stroke, stroke_fill=BLACK); x += d.textlength(t, font=f) + sp
    return im


def compose(frame, title, sub):
    small = frame.crop((656, 0, 1264, 1080)).resize((68, 120), Image.BILINEAR).filter(ImageFilter.GaussianBlur(3))
    bg = ImageEnhance.Brightness(small).enhance(0.6).resize((W, H), Image.BILINEAR)
    fg = frame.resize((1188, VH), Image.BILINEAR).crop((54, 0, 54 + W, VH))
    bg.paste(fg, (0, VY))
    if title is not None: bg.paste(title, (0, VY - 40 - title.height), title)
    if sub is not None: bg.paste(sub, (0, 1420 - sub.height // 2), sub)
    return bg


def build(s):
    name, start, dur = s['name'], s['start'], s['dur']
    t1, t2 = s['title']
    title = text_layer([[(t1, WHITE)], [(t2, GOLD)]], FONT_T, 116, stroke=7)
    endcard = text_layer([[('FULL STORY', WHITE)], [('ON THE CHANNEL', GOLD)]], FONT_T, 112, stroke=7)
    card = dur - 2.6; cache = {}
    def sub_at(t):
        for c in s['subs']:
            if c['a'] <= t < c['b']:
                k = max([i for i, a in enumerate(c['at']) if a <= t] or [0])
                key = (id(c), k)
                if key not in cache:
                    cache[key] = text_layer([[(w, GOLD if i == k else WHITE) for i, w in enumerate(c['words'])]], FONT_S, 88)
                return cache[key]
        return None
    os.makedirs(os.path.join(ROOT, 'out', 'shorts'), exist_ok=True); os.makedirs(os.path.join(ROOT, 'qa', 'shorts'), exist_ok=True)
    dst = os.path.join(ROOT, 'out', 'shorts', name + '.mp4')
    dec = subprocess.Popen([FF, '-v', 'error', '-ss', f'{start:.3f}', '-t', f'{dur:.3f}', '-i', SRC, '-vf', f'fps={FPS},scale=1920:1080',
                            '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    enc = subprocess.Popen([FF, '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            '-ss', f'{start:.3f}', '-t', f'{dur:.3f}', '-i', SRC, '-map', '0:v', '-map', '1:a',
                            '-af', f'afade=t=out:st={dur - 0.5:.2f}:d=0.5', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
                            '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', dst], stdin=subprocess.PIPE)
    n, size = 0, 1920 * 1080 * 3
    while True:
        raw = dec.stdout.read(size)
        if len(raw) < size: break
        t = n / FPS
        im = compose(Image.frombytes('RGB', (1920, 1080), raw), title if t < card else endcard, sub_at(t))
        enc.stdin.write(im.tobytes()); n += 1
        if n % 150 == 0: print(f'  {name}: {t:.0f}/{dur:.0f} dtk', flush=True)
    enc.stdin.close(); enc.wait(); dec.wait()
    small = os.path.join(ROOT, 'qa', 'shorts', name + '.mp4')
    subprocess.run([FF, '-v', 'error', '-y', '-i', dst, '-vf', 'scale=540:960', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '27',
                    '-c:a', 'aac', '-b:a', '96k', '-movflags', '+faststart', small], check=True)
    print(f'Selesai: out\\shorts\\{name}.mp4 ({n} frame)')


if __name__ == '__main__':
    if not os.path.exists(SRC): sys.exit(f'Video sumber tidak ada: {SRC}')
    import re
    info = subprocess.run([FF, '-i', SRC], capture_output=True, text=True).stderr
    m = re.search(r'Duration: (\d+):(\d+):([\d.]+)', info); dur = int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3])
    want = json.load(open(CFG, encoding='utf8'))[0].get('src_dur')
    if want and abs(dur - want) > 1.5: sys.exit(f'Video sumber {dur:.1f} dtk, harusnya {want} dtk (bukan video yang benar?)')
    for s in json.load(open(CFG, encoding='utf8')):
        if not ONLY or s['name'] in ONLY: build(s)
