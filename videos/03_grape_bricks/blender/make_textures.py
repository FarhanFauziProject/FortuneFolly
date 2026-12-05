"""Gambar semua tekstur video 3 dengan kode (bukan foto). Hasil di blender/tex/.

  python videos/03_grape_bricks/blender/make_textures.py
"""
import os, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'tex'); os.makedirs(OUT, exist_ok=True)
FONTS = os.path.join(HERE, '..', '..', '..', 'assets', 'fonts')
ANTON = os.path.join(FONTS, 'Anton-Regular.ttf'); POP = os.path.join(FONTS, 'Poppins-Bold.ttf')
F = lambda p, s: ImageFont.truetype(p, s)
R = random.Random(3)

def aged(img, strength=18, spots=40):
    """noda, menguning, tepi lebih gelap"""
    w, h = img.size; px = img.load()
    d = ImageDraw.Draw(img, 'RGBA')
    stain = Image.new('RGBA', (w, h), (0, 0, 0, 0)); sd = ImageDraw.Draw(stain)
    for _ in range(spots):
        x, y, r = R.randint(0, w), R.randint(0, h), R.randint(w // 40, w // 9)
        sd.ellipse((x - r, y - int(r * R.uniform(0.5, 1)), x + r, y + r), fill=(120, 80, 30, R.randint(4, 10)))
    stain = stain.filter(ImageFilter.GaussianBlur(w // 40))
    img = Image.alpha_composite(img.convert('RGBA'), stain).convert('RGB')
    vig = Image.new('L', (w, h), 0); vd = ImageDraw.Draw(vig)
    for i in range(40):
        a = int(90 * (1 - i / 40)); vd.rectangle((i * w // 160, i * h // 160, w - i * w // 160, h - i * h // 160), outline=a)
    vig = vig.filter(ImageFilter.GaussianBlur(w // 50))
    dark = Image.new('RGB', (w, h), (90, 60, 25))
    return Image.composite(dark, img, vig.point(lambda v: v * strength // 100))

def grapes(d, cx, cy, s, flip=1):
    """tandan anggur ungu + daun hijau, gaya ilustrasi label"""
    leaf = [(cx - 1.3 * s * flip, cy - 1.1 * s), (cx - 0.2 * s * flip, cy - 1.6 * s), (cx + 0.9 * s * flip, cy - 1.3 * s),
            (cx + 0.5 * s * flip, cy - 0.5 * s), (cx - 0.8 * s * flip, cy - 0.4 * s)]
    d.polygon(leaf, fill=(74, 120, 52), outline=(30, 50, 22))
    d.line([(cx - 0.6 * s * flip, cy - 0.8 * s), (cx + 0.5 * s * flip, cy - 1.2 * s)], fill=(30, 50, 22), width=max(2, int(s / 12)))
    rows = [5, 4, 4, 3, 2, 1]
    r = s * 0.2
    for ri, n in enumerate(rows):
        for k in range(n):
            x = cx + (k - (n - 1) / 2) * r * 1.9 + (r * 0.4 if ri % 2 else 0)
            y = cy + ri * r * 1.6
            d.ellipse((x - r, y - r, x + r, y + r), fill=(92, 38, 92), outline=(40, 14, 40), width=max(2, int(r / 5)))
            d.ellipse((x - r * 0.5, y - r * 0.6, x - r * 0.1, y - r * 0.2), fill=(170, 110, 170))
    d.line([(cx, cy - r * 1.4), (cx + 0.2 * s * flip, cy - 0.9 * s)], fill=(70, 45, 20), width=max(3, int(s / 8)))

def rosette(d, cx, cy, r, col=(176, 44, 38)):
    pts = []
    for i in range(48):
        a = i * math.pi * 2 / 48; rr = r if i % 2 == 0 else r * 0.84
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=col, outline=(90, 20, 18))
    d.ellipse((cx - r * 0.62, cy - r * 0.62, cx + r * 0.62, cy + r * 0.62), outline=(240, 210, 160), width=max(2, int(r / 14)))

def ctext(d, xy, s, font, fill, anchor='mm'):
    d.text(xy, s, font=font, fill=fill, anchor=anchor)

def brick_front(flavor='PORT'):
    W, H = 1600, 860
    im = Image.new('RGB', (W, H), (233, 214, 160)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 210), fill=(178, 52, 40))
    d.rectangle((0, 205, W, 222), fill=(120, 30, 24))
    ctext(d, (W // 2, 108), 'VINO  SANO', F(ANTON, 150), (246, 228, 180))
    grapes(d, 150, 140, 85, 1); grapes(d, W - 150, 140, 85, -1)
    ctext(d, (W * 0.27, 285), 'CALIFORNIA', F(ANTON, 70), (160, 40, 32))
    ctext(d, (W * 0.73, 285), 'GRAPE BRICKS', F(ANTON, 70), (160, 40, 32))
    # kotak TYPE + stempel rasa
    d.rectangle((W // 2 - 230, 345, W // 2 + 230, 470), outline=(60, 40, 30), width=5)
    ctext(d, (W // 2, 362), 'TYPE', F(POP, 26), (60, 40, 30))
    st = Image.new('RGBA', (440, 120), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
    ctext(sd, (220, 62), flavor, F(ANTON, 80), (88, 40, 120, 225))
    im.paste(st.rotate(-4, expand=False), (W // 2 - 220, 368), st.rotate(-4, expand=False))
    ctext(d, (W // 2, 540), 'VINO SANO GRAPE BRICKS', F(POP, 48), (50, 34, 26))
    small = F(POP, 26)
    lines = ['EACH BRICK DISSOLVED IN ONE GALLON OF WATER PRODUCES ONE GALLON',
             'OF UNFERMENTED NON-ALCOHOLIC GRAPE JUICE',
             'TO PREVENT FERMENTATION ADD 1/10 OF 1% BENZOATE OF SODA']
    for i, s in enumerate(lines): ctext(d, (W // 2, 610 + i * 40), s, small, (60, 42, 32))
    d.line((260, 745, W - 260, 745), fill=(150, 46, 36), width=4)
    ctext(d, (W // 2, 790), 'VINO SANO CO.  ·  SAN FRANCISCO, CALIF.', F(POP, 30), (60, 42, 32))
    rosette(d, W - 170, 520, 105)
    ctext(d, (W - 170, 505), 'PURE', F(ANTON, 40), (246, 228, 180)); ctext(d, (W - 170, 548), 'GRAPE', F(ANTON, 30), (246, 228, 180))
    d.rectangle((6, 6, W - 6, H - 6), outline=(110, 70, 40), width=10)
    return aged(im)

def brick_side():
    W, H = 600, 860
    im = Image.new('RGB', (W, H), (233, 214, 160)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 210), fill=(178, 52, 40)); d.rectangle((0, 205, W, 222), fill=(120, 30, 24))
    grapes(d, W // 2, 120, 80)
    for i, s in enumerate(['PORT', 'SHERRY', 'BURGUNDY', 'MUSCATEL', 'MALAGA', 'RHINE']):
        ctext(d, (W // 2, 330 + i * 82), s, F(ANTON, 58), (160, 40, 32) if i % 2 == 0 else (88, 40, 120))
    d.rectangle((6, 6, W - 6, H - 6), outline=(110, 70, 40), width=10)
    return aged(im)

def brick_top():
    W, H = 1600, 600
    im = Image.new('RGB', (W, H), (233, 214, 160)); d = ImageDraw.Draw(im)
    d.rectangle((40, 40, W - 40, H - 40), outline=(178, 52, 40), width=14)
    ctext(d, (W // 2, H // 2 - 50), 'VINO SANO', F(ANTON, 170), (178, 52, 40))
    ctext(d, (W // 2, H // 2 + 110), 'FOR MEDICINAL PURPOSES CONSULT YOUR PHYSICIAN', F(POP, 38), (60, 42, 32))
    grapes(d, 190, 170, 95); grapes(d, W - 190, 170, 95, -1)
    return aged(im)

def brick_inside():
    """isi bata: anggur kering dipadatkan, ungu tua berpori"""
    W = 512; im = Image.new('RGB', (W, W), (70, 24, 52)); d = ImageDraw.Draw(im)
    for _ in range(2600):
        x, y, r = R.randint(0, W), R.randint(0, W), R.randint(2, 9)
        c = R.choice([(52, 16, 40), (96, 36, 72), (120, 50, 86), (40, 12, 30)])
        d.ellipse((x - r, y - r, x + r, y + r), fill=c)
    return im.filter(ImageFilter.GaussianBlur(1.2))

def checker(c1, c2, n=8, W=1024, line=None):
    im = Image.new('RGB', (W, W), c1); d = ImageDraw.Draw(im); s = W // n
    for i in range(n):
        for j in range(n):
            if (i + j) % 2: d.rectangle((i * s, j * s, (i + 1) * s, (j + 1) * s), fill=c2)
    if line:
        for i in range(n + 1):
            d.line((i * s, 0, i * s, W), fill=line, width=3); d.line((0, i * s, W, i * s), fill=line, width=3)
    return im

def oilcloth():
    """taplak kotak-kotak merah-putih (gingham)"""
    W = 1024; n = 12; s = W // n
    im = Image.new('RGB', (W, W), (246, 240, 228)); d = ImageDraw.Draw(im, 'RGBA')
    for i in range(n):
        if i % 2 == 0:
            d.rectangle((i * s, 0, (i + 1) * s, W), fill=(196, 52, 46, 140))
            d.rectangle((0, i * s, W, (i + 1) * s), fill=(196, 52, 46, 140))
    return im

def planks(c, n=10, W=1024, vertical=True):
    im = Image.new('RGB', (W, W), c); d = ImageDraw.Draw(im); s = W // n
    for i in range(n):
        shade = R.randint(-10, 10); cc = tuple(max(0, min(255, v + shade)) for v in c)
        box = (i * s, 0, (i + 1) * s, W) if vertical else (0, i * s, W, (i + 1) * s)
        d.rectangle(box, fill=cc)
        line = (i * s, 0, i * s, W) if vertical else (0, i * s, W, i * s)
        d.line(line, fill=tuple(int(v * 0.6) for v in c), width=5)
    return im

if __name__ == '__main__':
    for fl in ('PORT', 'SHERRY', 'BURGUNDY', 'MUSCATEL'):
        brick_front(fl).save(os.path.join(OUT, f'brick_front_{fl.lower()}.png'))
    brick_side().save(os.path.join(OUT, 'brick_side.png'))
    brick_top().save(os.path.join(OUT, 'brick_top.png'))
    brick_inside().save(os.path.join(OUT, 'brick_inside.png'))
    checker((236, 232, 214), (64, 102, 160), 10, line=(40, 60, 90)).save(os.path.join(OUT, 'linoleum.png'))
    oilcloth().save(os.path.join(OUT, 'oilcloth.png'))
    planks((108, 132, 96), 12).save(os.path.join(OUT, 'wainscot.png'))
    planks((150, 104, 66), 8, vertical=False).save(os.path.join(OUT, 'floorboards.png'))
    print('tekstur selesai:', sorted(os.listdir(OUT)))
