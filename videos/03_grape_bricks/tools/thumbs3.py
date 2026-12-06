"""Tiga kandidat thumbnail video 3 dari still Blender 1920 (tanpa overlay), plus lembar cek ukuran HP.

Dipanggil render_ff3.py (mode sheet) sesudah shot di SHOTS dirender ke out/ff3/thumb_raw/sNNN.png.
  A  bata besar di kiri, gelas wine di kanan, transformasinya jelas    -> "100% LEGAL?"
  B  penjual mengedip + bata                                           -> "DON'T DO IT."
  C  cek pinjaman pemerintah $1,300,000 + bata                         -> "THEY FUNDED IT?"  (angka sudah dicek: TIME 24 Nov 1930)
"""
import os
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
FONT = os.path.join(ROOT, 'assets', 'fonts', 'Anton-Regular.ttf')
# shot v4: 0 bata ECU, 3 penjual mengedip, 13 dua gelas wine, 16 cek Farm Board, 8 bata + label, 999 = shot khusus thumbnail D
BRICK, WINK, GLASS, CHECK, LABEL, HERO = 0, 3, 13, 16, 8, 999
SHOTS = [BRICK, WINK, GLASS, CHECK, LABEL, HERO]
W, H = 1280, 720
YEL, INK = (246, 211, 60), (16, 16, 18)


def load(d, i):
    return Image.open(os.path.join(d, f's{i:03d}.png')).convert('RGB')


def cover(im, w, h, cx=0.5, cy=0.5, zoom=1.0):
    """isi kotak w x h dari im (potong, bukan regang); cx, cy = titik fokus 0..1"""
    s = max(w / im.width, h / im.height) * zoom
    im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
    x = int(min(max(0, im.width * cx - w / 2), im.width - w)); y = int(min(max(0, im.height * cy - h / 2), im.height - h))
    return im.crop((x, y, x + w, y + h))


def text(img, s, xy, size, fill=YEL, rot=-3, anchor='mm', stroke=12):
    f = ImageFont.truetype(FONT, size)
    tw = int(f.getlength(s)) + stroke * 4 + 40; th = int(size * 1.5) + stroke * 4
    t = Image.new('RGBA', (tw, th), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
    d.text((tw / 2 + 6, th / 2 + 8), s, font=f, fill=(0, 0, 0, 150), anchor='mm', stroke_width=stroke, stroke_fill=(0, 0, 0, 150))   # drop shadow
    d.text((tw / 2, th / 2), s, font=f, fill=fill, anchor='mm', stroke_width=stroke, stroke_fill=INK)
    t = t.rotate(rot, expand=True, resample=Image.BICUBIC)
    x, y = xy
    if anchor == 'mm': x, y = x - t.width // 2, y - t.height // 2
    elif anchor == 'lm': y = y - t.height // 2
    img.alpha_composite(t, (int(x), int(y)))


def framed(im, w, h, border=10, rot=0.0):
    """potongan foto dengan bingkai putih-hitam (inset)"""
    im = cover(im, w, h).convert('RGBA')
    im = ImageOps.expand(im, border=border, fill=(250, 248, 240, 255)); im = ImageOps.expand(im, border=4, fill=INK + (255,))
    return im.rotate(rot, expand=True, resample=Image.BICUBIC)


def vignette(img, k=0.55):
    m = Image.new('L', img.size, 0); d = ImageDraw.Draw(m)
    d.ellipse((-img.width * 0.25, -img.height * 0.3, img.width * 1.25, img.height * 1.3), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(120))
    dark = Image.new('RGBA', img.size, (0, 0, 0, int(255 * k)))
    out = img.copy(); out.alpha_composite(Image.composite(Image.new('RGBA', img.size, (0, 0, 0, 0)), dark, m)); return out


def thumb_a(d):
    c = Image.new('RGBA', (W, H)); left = cover(load(d, LABEL), W // 2 + 60, H, cx=0.5, cy=0.55, zoom=1.15); right = cover(load(d, GLASS), W // 2 + 60, H, cx=0.5, cy=0.55, zoom=1.1)
    c.paste(right, (W // 2 - 60, 0)); m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).polygon([(0, 0), (W // 2 + 70, 0), (W // 2 - 50, H), (0, H)], fill=255)
    c.paste(left, (0, 0), m.crop((0, 0, left.width, H)))
    ImageDraw.Draw(c).line([(W // 2 + 70, -10), (W // 2 - 50, H + 10)], fill=(250, 248, 240), width=14)
    c = vignette(c, 0.35)
    text(c, '→', (W // 2 + 10, H * 0.55), 190, rot=0)
    text(c, '100% LEGAL?', (W / 2, H * 0.17), 150, rot=-3)
    return c


def thumb_b(d):
    c = cover(load(d, WINK), W, H, cx=0.38, cy=0.45, zoom=1.2).convert('RGBA'); c = vignette(c, 0.4)   # wajah di kanan, teks di kiri
    ins = framed(load(d, BRICK), 360, 240, rot=-5); c.alpha_composite(ins, (34, H - ins.height - 26))
    text(c, "DON'T", (40, H * 0.20), 170, anchor='lm', rot=-4)
    text(c, 'DO IT.', (60, H * 0.45), 170, anchor='lm', rot=-4, fill=(255, 255, 255))
    return c


def thumb_c(d):
    c = cover(load(d, CHECK), W, H, cx=0.5, cy=0.5, zoom=1.1).convert('RGBA'); c = vignette(c, 0.45)
    ins = framed(load(d, BRICK), 420, 280, rot=-6); c.alpha_composite(ins, (W - ins.width - 30, H - ins.height - 24))
    text(c, 'THEY FUNDED IT?', (W / 2, H * 0.15), 140, rot=-2)
    return c


def thumb_d(d):
    """D (perintah revisi): bata besar berlabel WARNING merah (kiri bawah) + gelas wine besar (kanan),
    teks LEGAL WINE?! dua baris di kiri atas di atas latar gelap -> kontras kuat, terbaca di 160x90"""
    c = cover(load(d, HERO), W, H, cx=0.5, cy=0.5, zoom=1.0).convert('RGBA')
    c = vignette(c, 0.66)
    dk = Image.new('RGBA', (W, H), (0, 0, 0, 0)); px = dk.load()
    for y in range(int(H * 0.6)):                      # gelap di kiri atas, memudar ke kanan & ke bawah
        for x in range(0, int(W * 0.66), 2):
            a_ = int(185 * (1 - y / (H * 0.6)) ** 0.8 * (1 - x / (W * 0.66)) ** 0.6)
            px[x, y] = (0, 0, 0, a_)
            if x + 1 < W: px[x + 1, y] = (0, 0, 0, a_)
    c.alpha_composite(dk)
    size = 190                                        # dua baris harus muat di atas bata (bata mulai ~0,58 H)
    while size > 120 and max(ImageFont.truetype(FONT, size).getlength(w) for w in ('LEGAL', 'WINE?!')) > W * 0.47: size -= 5
    text(c, 'LEGAL', (W * 0.27, H * 0.185), size, rot=-4, stroke=14)
    text(c, 'WINE?!', (W * 0.28, H * 0.405), size, rot=-4, stroke=14)
    return c


def make(raw_dir, qa_dir):
    outs = []
    for name, fn in (('A', thumb_a), ('B', thumb_b), ('C', thumb_c), ('D', thumb_d)):
        try:
            im = fn(raw_dir).convert('RGB')
        except FileNotFoundError as e:
            print('thumbnail', name, 'gagal:', e); continue
        p = os.path.join(qa_dir, f'ff3_thumb_{name}.jpg'); im.save(p, quality=92); outs.append((name, im)); print('thumbnail', p)
    # cek ukuran HP: tiap thumbnail sebesar di beranda YouTube (320 x 180) dan sekecil daftar saran (160 x 90)
    if outs:
        sheet = Image.new('RGB', (len(outs) * 340 + 20, 330), (240, 240, 240)); dr = ImageDraw.Draw(sheet)
        for k, (name, im) in enumerate(outs):
            sheet.paste(im.resize((320, 180), Image.LANCZOS), (20 + k * 340, 20)); dr.text((20 + k * 340, 204), name + '  320x180 / 160x90', fill=(0, 0, 0))
            sheet.paste(im.resize((160, 90), Image.LANCZOS), (20 + k * 340, 224))
        sheet.save(os.path.join(qa_dir, 'ff3_thumbs_hp.jpg'), quality=90)
    return outs


if __name__ == '__main__':
    import sys
    make(sys.argv[1], sys.argv[2])
