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
    ctext(d, (W // 2, H // 2 + 110), 'FOR MEDICINAL PURPOSES CONSULT YOUR PHYSICIAN', F(POP, 38), (60, 42, 32))   # teks label asli (FDA NJ 15830)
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


# ====================== tekstur tambahan: dunia & dokumen ======================
def bricks(W=1024, base=(150, 72, 52), mortar=(196, 184, 160), rows=16):
    im = Image.new('RGB', (W, W), mortar); d = ImageDraw.Draw(im); h = W // rows; bw = h * 2.2
    for r in range(rows):
        off = 0 if r % 2 == 0 else bw / 2
        x = -off
        while x < W:
            sh = R.randint(-18, 18); c = tuple(max(0, min(255, v + sh)) for v in base)
            d.rectangle((x + 3, r * h + 3, x + bw - 3, (r + 1) * h - 3), fill=c); x += bw
    return im

def stone(W=1024):
    im = Image.new('RGB', (W, W), (128, 124, 116)); d = ImageDraw.Draw(im)
    for _ in range(140):
        x, y = R.randint(0, W), R.randint(0, W); s = R.randint(60, 140)
        g = R.randint(110, 150); d.rounded_rectangle((x, y, x + s, y + s * 0.8), radius=12, fill=(g, g - 4, g - 10), outline=(90, 86, 80), width=4)
    return im

def panel(W=1024, c=(122, 78, 44)):
    im = Image.new('RGB', (W, W), c); d = ImageDraw.Draw(im)
    for i in range(4):
        x0 = i * W // 4 + 18
        d.rectangle((x0, 30, x0 + W // 4 - 36, W - 30), outline=tuple(int(v * 0.6) for v in c), width=8)
        d.rectangle((x0 + 14, 44, x0 + W // 4 - 50, W - 44), outline=tuple(min(255, int(v * 1.2)) for v in c), width=3)
    return im

def paper(W, H, col=(244, 238, 222)):
    return Image.new('RGB', (W, H), col)

def law_page():
    W, H = 1100, 1400; im = paper(W, H, (240, 232, 212)); d = ImageDraw.Draw(im)
    ctext(d, (W // 2, 90), 'NATIONAL PROHIBITION ACT', F(ANTON, 64), (40, 32, 26))
    ctext(d, (W // 2, 160), 'TITLE II  ·  SECTION 29', F(POP, 34), (70, 56, 44))
    body = ['...The penalties provided in this Act against the',
            'manufacture of liquor without a permit shall not',
            'apply to a person for manufacturing', '', '', '',
            'exclusively for use in his home, but such cider',
            'and fruit juices shall not be sold or delivered',
            'except to persons having permits to manufacture',
            'vinegar.']
    for i, s in enumerate(body): d.text((90, 260 + i * 62), s, font=F(POP, 34), fill=(60, 48, 38))
    d.rectangle((70, 440, W - 70, 600), fill=(255, 226, 110))
    ctext(d, (W // 2, 520), '"NON-INTOXICATING CIDER AND FRUIT JUICES"', F(ANTON, 50), (30, 24, 20))
    return aged(im, 10, 20)

def check(amount='$1,300,000', words='ONE MILLION THREE HUNDRED THOUSAND', payee='FRUIT INDUSTRIES, LTD.'):
    W, H = 1800, 760; im = paper(W, H, (214, 230, 214)); d = ImageDraw.Draw(im)
    for y in range(0, H, 14): d.line((0, y, W, y), fill=(200, 220, 204), width=2)
    d.rectangle((14, 14, W - 14, H - 14), outline=(40, 90, 60), width=8)
    d.text((60, 50), 'FEDERAL FARM BOARD', font=F(ANTON, 78), fill=(30, 70, 46))
    d.text((60, 145), 'WASHINGTON, D.C.', font=F(POP, 32), fill=(40, 80, 56))
    d.text((W - 520, 70), 'No. 1929-07', font=F(POP, 36), fill=(40, 80, 56))
    d.text((60, 270), 'PAY TO THE ORDER OF', font=F(POP, 34), fill=(40, 60, 46))
    d.text((520, 252), payee, font=F(ANTON, 66), fill=(26, 26, 40))
    d.line((520, 340, W - 520, 340), fill=(40, 60, 46), width=3)
    d.rounded_rectangle((W - 480, 250, W - 60, 350), radius=12, outline=(40, 60, 46), width=5, fill=(236, 244, 236))
    ctext(d, (W - 270, 300), amount, F(ANTON, 72), (26, 26, 40))
    d.text((60, 400), words + ' DOLLARS', font=F(POP, 40), fill=(26, 26, 40))
    d.line((60, 455, W - 60, 455), fill=(40, 60, 46), width=3)
    d.text((60, 560), 'LOAN — CALIFORNIA GRAPE RELIEF', font=F(POP, 34), fill=(40, 60, 46))
    d.line((W - 700, 640, W - 80, 640), fill=(40, 60, 46), width=3)
    d.text((W - 690, 650), 'AUTHORIZED SIGNATURE', font=F(POP, 26), fill=(40, 60, 46))
    pts = [(W - 680 + i * 18, 610 + int(18 * math.sin(i * 0.9))) for i in range(30)]
    d.line(pts, fill=(30, 40, 110), width=6)
    return im

def newspaper(headline='REPORTED CAPONE THREAT', sub='GANG CHIEF WARNS DRUGGISTS ON GRAPE CONCENTRATE', name='THE DAILY HERALD', date='NOVEMBER 14, 1930'):
    W, H = 1400, 1800; im = paper(W, H, (236, 230, 214)); d = ImageDraw.Draw(im)
    ctext(d, (W // 2, 110), name, F(ANTON, 120), (24, 22, 20))
    d.line((40, 190, W - 40, 190), fill=(24, 22, 20), width=6); d.line((40, 240, W - 40, 240), fill=(24, 22, 20), width=2)
    ctext(d, (W // 2, 215), date + '  ·  PRICE TWO CENTS', F(POP, 28), (40, 36, 30))
    words = headline.split(); lines = []; cur = ''
    for w in words:
        if F(ANTON, 170).getlength((cur + ' ' + w).strip()) > W - 120: lines.append(cur); cur = w
        else: cur = (cur + ' ' + w).strip()
    lines.append(cur)
    for i, s in enumerate(lines): ctext(d, (W // 2, 370 + i * 180), s, F(ANTON, 170), (20, 18, 16))
    y = 370 + len(lines) * 180
    ctext(d, (W // 2, y), sub, F(POP, 38), (40, 36, 30))
    for c in range(3):
        x0 = 60 + c * (W - 120) // 3
        for k in range(26):
            ln = R.randint(260, (W - 120) // 3 - 30)
            d.line((x0, y + 90 + k * 34, x0 + ln, y + 90 + k * 34), fill=(120, 112, 100), width=10)
    return aged(im, 10, 25)

def telegram(lines):
    W, H = 1400, 900; im = paper(W, H, (236, 222, 176)); d = ImageDraw.Draw(im)
    d.rectangle((20, 20, W - 20, H - 20), outline=(140, 100, 40), width=6)
    ctext(d, (W // 2, 100), 'TELEGRAM', F(ANTON, 110), (120, 80, 30))
    d.text((80, 210), 'TO: HON. WILLIAM D. MITCHELL  ATTORNEY GENERAL  WASHINGTON D.C.', font=F(POP, 30), fill=(60, 44, 24))
    for i, s in enumerate(lines):
        y = 320 + i * 90; d.rectangle((70, y - 8, W - 70, y + 56), fill=(250, 246, 230))
        d.text((90, y), s, font=F(POP, 44), fill=(30, 26, 20))
    return im

def calendar(month, day, year):
    W, H = 900, 1100; im = paper(W, H, (246, 244, 236)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 260), fill=(176, 50, 40))
    if day is None:   # tanggal pasti tidak tercatat di sumber: tampilkan bulan saja
        ctext(d, (W // 2, 130), str(year), F(ANTON, 150), (250, 240, 220))
        ctext(d, (W // 2, 620), month[:3].upper(), F(ANTON, 430), (30, 26, 24))
    elif year is None:   # penghitung hari/minggu (v4): tanpa tahun, karena tahunnya tidak tercatat di sumber
        ctext(d, (W // 2, 130), month.upper(), F(ANTON, 150), (250, 240, 220))
        ctext(d, (W // 2, 660), str(day), F(ANTON, 560), (30, 26, 24))
    else:
        ctext(d, (W // 2, 90), month.upper(), F(ANTON, 110), (250, 240, 220))
        ctext(d, (W // 2, 205), str(year), F(ANTON, 70), (250, 220, 200))
        ctext(d, (W // 2, 640), str(day), F(ANTON, 520), (30, 26, 24))
    for x in (200, 700): d.ellipse((x - 22, -22, x + 22, 22), fill=(60, 60, 60))
    return im

def year_card(y):
    W, H = 900, 1100; im = paper(W, H, (246, 244, 236)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 200), fill=(40, 60, 100))
    ctext(d, (W // 2, 100), 'YEAR', F(ANTON, 90), (240, 236, 220))
    ctext(d, (W // 2, 640), str(y), F(ANTON, 330), (30, 26, 24))
    return im

def graph():
    W, H = 1600, 1000; im = paper(W, H, (240, 236, 222)); d = ImageDraw.Draw(im)
    for x in range(100, W - 60, 70): d.line((x, 80, x, H - 120), fill=(200, 214, 220), width=2)
    for y in range(80, H - 100, 70): d.line((100, y, W - 60, y), fill=(200, 214, 220), width=2)
    d.line((100, H - 120, W - 60, H - 120), fill=(40, 40, 40), width=6); d.line((100, 80, 100, H - 120), fill=(40, 40, 40), width=6)
    d.text((120, 20), 'CALIFORNIA WINE GRAPES  ·  PRICE PER TON', font=F(ANTON, 54), fill=(40, 40, 40))
    for i, y in enumerate(['1919', '1921', '1923', '1925', '1927', '1929']):
        d.text((130 + i * 270, H - 100), y, font=F(POP, 34), fill=(60, 60, 60))
    return im

def graph_line(t=1.0):
    """garis harga: naik tajam ke 1921 lalu jatuh; t = porsi yang sudah tergambar (animasi)"""
    W, H = 1600, 1000; im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    pts = [(160, 760), (430, 230), (700, 330), (970, 520), (1240, 700), (1510, 820)]
    n = max(2, int(len(pts) * t + 0.999)); d.line(pts[:n], fill=(180, 40, 36), width=18, joint='curve')
    for p in pts[:n]: d.ellipse((p[0] - 16, p[1] - 16, p[0] + 16, p[1] + 16), fill=(180, 40, 36))
    return im

def vineglo_ad():
    """iklan Vine-Glo 1930 dibangun ulang (bukan salinan foto): billboard & halaman koran"""
    W, H = 2400, 1100; im = Image.new('RGB', (W, H), (238, 232, 212)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, H), outline=(20, 20, 20), width=24)
    # gelas bercahaya
    cx, cy = 560, 470
    for r in range(420, 60, -30):
        d.polygon([(cx, cy)] + [(cx + r * 1.6 * math.cos(a), cy + r * math.sin(a)) for a in [k * math.pi / 18 for k in range(37)]], fill=None)
    for k in range(24):
        a = k * math.pi * 2 / 24; d.line((cx, cy, cx + 900 * math.cos(a), cy + 900 * math.sin(a)), fill=(30, 28, 26), width=10)
    d.ellipse((cx - 330, cy - 330, cx + 330, cy + 330), fill=(250, 244, 220))
    for gx, col in ((cx - 110, (150, 30, 40)), (cx + 110, (230, 190, 80))):
        d.polygon([(gx - 95, cy - 230), (gx + 95, cy - 230), (gx + 75, cy + 40), (gx - 75, cy + 40)], fill=col, outline=(20, 20, 20))
        d.line((gx, cy + 40, gx, cy + 220), fill=(20, 20, 20), width=14)
        d.ellipse((gx - 90, cy + 205, gx + 90, cy + 245), fill=(250, 244, 220), outline=(20, 20, 20), width=8)
    grapes(d, cx - 330, cy + 170, 150); grapes(d, cx + 330, cy + 170, 150, -1)
    d.rectangle((1080, 120, W - 90, 380), fill=(20, 20, 20))
    ctext(d, ((1080 + W - 90) // 2, 250), 'legal in your home', F(ANTON, 150), (250, 244, 220))
    ctext(d, ((1080 + W - 90) // 2, 470), 'Order here', F(POP, 70), (30, 28, 26))
    ctext(d, ((1080 + W - 90) // 2, 640), 'VINE·GLO', F(ANTON, 260), (150, 30, 40))
    ctext(d, ((1080 + W - 90) // 2, 820), 'THE PURE JUICE OF CALIFORNIA WINE-GRAPES', F(POP, 54), (30, 28, 26))
    ctext(d, ((1080 + W - 90) // 2, 950), '5 GALLON KEG $14.75   ·   10 GALLON KEG $24.50', F(ANTON, 70), (30, 28, 26))
    return im

def keg_label_ukiah():
    W, H = 1024, 400; im = Image.new('RGB', (W, H), (232, 226, 210)); d = ImageDraw.Draw(im)
    d.rectangle((10, 10, W - 10, H - 10), outline=(40, 70, 110), width=14)
    ctext(d, (W // 2, 150), 'UKIAH', F(ANTON, 170), (40, 70, 110))
    ctext(d, (W // 2, 300), 'GRAPE JUICE · UNFERMENTED', F(POP, 44), (40, 34, 30))
    return im

def keg_label():
    W, H = 1024, 400; im = Image.new('RGB', (W, H), (238, 230, 206)); d = ImageDraw.Draw(im)
    d.rectangle((10, 10, W - 10, H - 10), outline=(150, 30, 40), width=14)
    ctext(d, (W // 2, 150), 'VINE·GLO', F(ANTON, 170), (150, 30, 40))
    ctext(d, (W // 2, 300), 'GRAPE CONCENTRATE · 5 GAL.', F(POP, 44), (40, 34, 30))
    return im

def sign(text, W=1600, H=300, bg=(30, 60, 40), fg=(246, 226, 160), font=None, size=170):
    im = Image.new('RGB', (W, H), bg); d = ImageDraw.Draw(im)
    d.rectangle((10, 10, W - 10, H - 10), outline=fg, width=10)
    ctext(d, (W // 2, H // 2), text, F(font or ANTON, size), fg)
    return im

def glass_text(lines, W=1024, H=700, fg=(212, 170, 60)):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, (s, sz) in enumerate(lines):
        ctext(d, (W // 2, 160 + i * 170), s, F(ANTON, sz), fg + (255,))
    return im

def stencil(text, W=1024, H=512, col=(30, 30, 30)):
    im = Image.new('RGB', (W, H), (190, 150, 100)); d = ImageDraw.Draw(im)
    for x in range(0, W, 128): d.line((x, 0, x, H), fill=(150, 110, 70), width=6)
    ctext(d, (W // 2, H // 2), text, F(ANTON, 140), col)
    return im

def map_chicago():
    W = 1400; im = Image.new('RGB', (W, W), (226, 220, 196)); d = ImageDraw.Draw(im)
    d.polygon([(W, 0), (W, W), (1040, W), (980, 700), (1020, 300), (1080, 0)], fill=(140, 180, 210))
    ctext(d, (1220, 520), 'LAKE', F(ANTON, 90), (90, 130, 170)); ctext(d, (1220, 620), 'MICHIGAN', F(ANTON, 70), (90, 130, 170))
    for i in range(0, 1000, 70): d.line((i, 0, i, W), fill=(200, 192, 166), width=4); d.line((0, i, 1000, i), fill=(200, 192, 166), width=4)
    d.line((0, 640, 990, 600), fill=(120, 160, 200), width=26)
    ctext(d, (480, 120), 'CHICAGO', F(ANTON, 140), (60, 50, 40))
    return im

def map_us():
    W, H = 2000, 1200; im = Image.new('RGB', (W, H), (150, 190, 214)); d = ImageDraw.Draw(im)
    us = [(120, 300), (420, 180), (900, 200), (1400, 230), (1700, 160), (1880, 260), (1820, 520), (1700, 700), (1560, 980), (1300, 900),
          (1000, 1000), (760, 900), (420, 820), (180, 640)]
    d.polygon(us, fill=(226, 218, 188), outline=(90, 80, 60))
    return im

def nameplate(lines, W=1024, H=360):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, s in enumerate(lines):
        ctext(d, (W // 2, 110 + i * 130), s, F(ANTON, 110 if i == 0 else 70), (30, 30, 30, 255))
    return im

def tag(text, W=900, H=420, bg=(240, 224, 160)):
    im = Image.new('RGB', (W, H), bg); d = ImageDraw.Draw(im)
    d.rectangle((14, 14, W - 14, H - 14), outline=(40, 30, 20), width=8)
    ctext(d, (W // 2, H // 2), text, F(ANTON, 140), (30, 26, 20))
    return im

def stamp(text, col=(176, 40, 36), W=1400, H=420):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((20, 20, W - 20, H - 20), radius=30, outline=col + (235,), width=26)
    ctext(d, (W // 2, H // 2), text, F(ANTON, 230), col + (235,))
    return im.rotate(-8, expand=True, resample=Image.BICUBIC)

def all_extra():
    jobs = {
        'bricks_red.png': bricks(), 'bricks_cellar.png': bricks(base=(128, 66, 48), mortar=(150, 142, 126)), 'stone.png': stone(),
        'panel_oak.png': panel(), 'panel_dark.png': panel(c=(92, 58, 36)),
        'law_page.png': law_page(), 'check_farmboard.png': check(), 'news_capone.png': newspaper(),
        'news_vineglo.png': newspaper('WINE KITS: "LEGAL IN YOUR HOME"', 'DRYS DEMAND ACTION ON GRAPE CONCENTRATE', 'THE EVENING STAR', 'NOVEMBER 24, 1930'),
        'news_ruling.png': newspaper('JUDGE RULES GRAPE "JUICE" IS WINE', 'KANSAS CITY COURT FINDS INTENT IN RESULT', 'THE DAILY HERALD', 'OCTOBER 17, 1931'),
        'news_repeal.png': newspaper('PROHIBITION ENDS', 'NATION TOASTS REPEAL', 'THE EVENING STAR', 'DECEMBER 5, 1933'),
        'telegram.png': telegram(['I ALONE AM RESPONSIBLE STOP', 'IF ANYONE IS INDICTED STOP', 'INDICT ME STOP', 'NATIONAL MANAGER VINO SANO']),
        'graph.png': graph(), 'vineglo_ad.png': vineglo_ad(), 'keg_label.png': keg_label(),
        'sign_drugs.png': sign('DRUGS · SODA · SUNDRIES', bg=(30, 60, 40)), 'sign_vinosano.png': sign('VINO SANO SALES CO.', bg=(120, 30, 24), size=150),
        'sign_fifth.png': sign('FIFTH AVE', 700, 180, (30, 80, 50), (240, 240, 230), size=110),
        'sign_soldhere.png': sign('VINE·GLO SOLD HERE', 1200, 420, (150, 30, 40), (250, 240, 220), size=150),
        'stencil_vinosano.png': stencil('VINO SANO'), 'map_chicago.png': map_chicago(), 'map_us.png': map_us(),
        'tag_cases.png': tag('1,122 CASES'), 'tag_3000.png': tag('3,000 BRICKS'),
        'price_1475.png': tag('$14.75', 700, 360, (246, 211, 60)), 'price_2450.png': tag('$24.50', 700, 360, (246, 211, 60)), 'price_2.png': tag('$2', 500, 360, (246, 211, 60)),
    }
    for nm, im in jobs.items(): im.save(os.path.join(OUT, nm))
    for nm, im in {'stamp_discontinued.png': stamp('DISCONTINUED'), 'stamp_intent.png': stamp('INTENT', (30, 30, 30)),
                   'stamp_seized.png': stamp('SEIZED'), 'stamp_recipe.png': stamp('RECIPE', (40, 110, 50)), 'stamp_warning.png': stamp('WARNING'),
                   'stamp_no.png': stamp('NO', (176, 40, 36), 900, 420),
                   'door_aag.png': nameplate(['M. W. WILLEBRANDT', 'ASST. ATTORNEY GENERAL']),
                   'door_counsel.png': nameplate(['M. W. WILLEBRANDT', 'COUNSEL — FRUIT INDUSTRIES']),
                   'window_vinosano.png': glass_text([('VINO SANO', 200), ('GRAPE BRICKS', 120)]),
                   'graph_line.png': graph_line()}.items():
        im.save(os.path.join(OUT, nm))
    for m, dd, y in (('November', 14, 1930), ('August', None, 1931), ('October', 16, 1931), ('December', 5, 1933), ('January', 17, 1920), ('November', 10, 1927)):
        calendar(m, dd, y).save(os.path.join(OUT, f'cal_{y}_{m[:3].lower()}.png'))
    for y in range(1921, 1930): year_card(y).save(os.path.join(OUT, f'year_{y}.png'))
    for k in range(1, 4):
        calendar('Day', [1, 30, 60][k - 1], None).save(os.path.join(OUT, f'cal_day{k}.png'))
    print('tekstur tambahan selesai')

def graph_full():
    g = graph().convert('RGBA'); g.alpha_composite(graph_line()); return g.convert('RGB')

def extras2():
    graph_full().save(os.path.join(OUT, 'graph_full.png'))
    sign('FRUIT INDUSTRIES, LTD.', 2000, 300, (40, 60, 40), (246, 226, 160), size=150).save(os.path.join(OUT, 'sign_fruitind.png'))
    sign('DRY!', 700, 400, (240, 236, 220), (30, 30, 30), size=220).save(os.path.join(OUT, 'sign_dry.png'))
    sign('PRESS', 500, 220, (240, 236, 220), (30, 30, 30), size=150).save(os.path.join(OUT, 'sign_press.png'))
    im = Image.new('RGB', (600, 300), (246, 224, 120)); d = ImageDraw.Draw(im)
    d.rectangle((0, 120, 600, 180), fill=(236, 236, 226)); ctext(d, (300, 150), 'BUTTER  1 LB', F(ANTON, 50), (40, 60, 120)); im.save(os.path.join(OUT, 'butter.png'))
    for k, (dd) in enumerate([1, 30, 60]):
        calendar('Day', dd, None).save(os.path.join(OUT, f'cal_day{k + 1}.png'))
    calendar('Week', 3, None).save(os.path.join(OUT, 'cal_week3.png'))

def brick_front_warn():
    """thumbnail D: label bata dengan pita WARNING merah raksasa (terbaca di 160x90)"""
    W, H = 1600, 860
    im = Image.new('RGB', (W, H), (236, 218, 166)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 190), fill=(178, 52, 40)); ctext(d, (W // 2, 98), 'VINO  SANO', F(ANTON, 140), (246, 228, 180))
    grapes(d, 150, 120, 75, 1); grapes(d, W - 150, 120, 75, -1)
    d.rectangle((50, 270, W - 50, 760), fill=(196, 28, 30), outline=(110, 12, 14), width=16)
    ctext(d, (W // 2, 515), 'WARNING', F(ANTON, 400), (255, 244, 220))
    return im

def heatball_label():
    W, H = 1600, 860
    im = Image.new('RGB', (W, H), (236, 120, 34)); d = ImageDraw.Draw(im)
    d.rectangle((30, 30, W - 30, H - 30), outline=(40, 24, 12), width=16)
    cx, cy = 300, 430                                   # bola lampu bergaya, dengan garis panas
    d.ellipse((cx - 150, cy - 230, cx + 150, cy + 70), fill=(255, 224, 120), outline=(40, 24, 12), width=12)
    d.rectangle((cx - 70, cy + 60, cx + 70, cy + 170), fill=(150, 150, 150), outline=(40, 24, 12), width=10)
    for k in (-1, 0, 1):
        d.arc((cx - 60 + k * 80, cy - 330, cx + 20 + k * 80, cy - 250), 200, 340, fill=(120, 30, 10), width=10)
    ctext(d, (1010, 360), 'HEATBALL', F(ANTON, 230), (30, 18, 10))
    ctext(d, (1010, 560), 'HEATING ELEMENT', F(ANTON, 110), (255, 244, 220))
    return im

def memo():
    """kertas kerja polos di meja Farm Board (v4: menggantikan kertas grafik harga yang tidak bersumber)"""
    W, H = 1000, 1300; im = paper(W, H, (240, 236, 224)); d = ImageDraw.Draw(im)
    ctext(d, (W // 2, 110), 'MEMORANDUM', F(ANTON, 90), (50, 44, 38))
    d.line((90, 190, W - 90, 190), fill=(80, 70, 60), width=5)
    for i in range(16):
        y = 260 + i * 60; x1 = W - 110 - (i * 53 % 230)
        d.line((110, y, x1, y), fill=(150, 144, 134), width=10)
    return aged(im, 10, 18)

def pitch_card():
    W, H = 1000, 700
    im = Image.new('RGB', (W, H), (246, 240, 222)); d = ImageDraw.Draw(im)
    d.rectangle((16, 16, W - 16, H - 16), outline=(60, 50, 40), width=8)
    ctext(d, (W // 2, 110), "SALESMAN'S PITCH", F(ANTON, 90), (40, 34, 30))
    d.line((80, 190, W - 80, 190), fill=(150, 40, 36), width=6)
    ctext(d, (W // 2, 330), 'TASTES LIKE', F(ANTON, 110), (150, 36, 32))
    ctext(d, (W // 2, 470), 'PRE-WAR WINE', F(ANTON, 110), (150, 36, 32))
    ctext(d, (W // 2, 610), 'EXHIBIT B', F(POP, 50), (60, 50, 40))
    return aged(im, 14, 20)

def desk_plate(lines):
    W, H = 1400, 300
    im = Image.new('RGB', (W, H), (52, 30, 18)); d = ImageDraw.Draw(im)
    d.rectangle((40, 30, W - 40, H - 30), fill=(196, 160, 82), outline=(110, 80, 34), width=10)
    ctext(d, (W // 2, 112), lines[0], F(ANTON, 96), (40, 26, 12))
    ctext(d, (W // 2, 212), lines[1], F(ANTON, 64), (60, 40, 18))
    return im

def plaque(lines, bg=(32, 44, 74), fg=(222, 196, 120)):
    W, H = 1000, 1200
    im = Image.new('RGB', (W, H), bg); d = ImageDraw.Draw(im)
    d.rectangle((30, 30, W - 30, H - 30), outline=fg, width=14)
    d.ellipse((W // 2 - 260, 120, W // 2 + 260, 640), outline=fg, width=18)
    ctext(d, (W // 2, 380), lines[0], F(ANTON, 130), fg)
    for i, t in enumerate(lines[1:]): ctext(d, (W // 2, 790 + i * 150), t, F(ANTON, 110), fg)
    return im

def law_page25():
    """Volstead Act Title II §25 (teks asli, dikutip di United States v. Berkeness, 275 U.S. 149)"""
    W, H = 1100, 1400; im = paper(W, H, (240, 232, 212)); d = ImageDraw.Draw(im)
    ctext(d, (W // 2, 90), 'NATIONAL PROHIBITION ACT', F(ANTON, 64), (40, 32, 26))
    ctext(d, (W // 2, 160), 'TITLE II  ·  SECTION 25', F(POP, 34), (70, 56, 44))
    d.rectangle((70, 236, W - 70, 400), fill=(255, 226, 110))
    ctext(d, (W // 2, 285), '"NO SEARCH WARRANT SHALL ISSUE', F(ANTON, 52), (30, 24, 20))
    ctext(d, (W // 2, 355), 'TO SEARCH ANY PRIVATE DWELLING', F(ANTON, 52), (30, 24, 20))
    body = ['occupied as such unless it is being used for', 'the unlawful sale of intoxicating liquor, or',
            'unless it is in part used for some business', 'purpose such as a store, shop, saloon,', 'restaurant, hotel, or boarding house..."']
    for i, t in enumerate(body): d.text((90, 440 + i * 62), t, font=F(POP, 34), fill=(60, 48, 38))
    return aged(im, 10, 20)

def extras_v4():
    law_page25().save(os.path.join(OUT, 'law_page25.png'))
    calendar('Week', 1, None).save(os.path.join(OUT, 'cal_week1.png'))
    calendar('Week', 2, None).save(os.path.join(OUT, 'cal_week2.png'))
    stamp('UNPROVEN', (238, 230, 210)).save(os.path.join(OUT, 'stamp_unproven.png'))   # krem: dipakai di adegan malam (abu tua tidak terlihat)
    brick_front_warn().save(os.path.join(OUT, 'brick_front_warn.png'))
    heatball_label().save(os.path.join(OUT, 'heatball_label.png'))
    pitch_card().save(os.path.join(OUT, 'pitch_card.png'))
    desk_plate(['MRS. M. W. WILLEBRANDT', 'ASST. ATTORNEY GENERAL']).save(os.path.join(OUT, 'plate_doj.png'))
    desk_plate(['MRS. M. W. WILLEBRANDT', 'COUNSEL · FRUIT INDUSTRIES']).save(os.path.join(OUT, 'plate_fi.png'))
    plaque(['DOJ', 'DEPARTMENT', 'OF JUSTICE']).save(os.path.join(OUT, 'plaque_doj.png'))
    print('tekstur v4 selesai')

if __name__ == '__main__':
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == 'v4': extras_v4()
    elif len(sys.argv) > 1 and sys.argv[1] == 'v4b':   # koreksi v4 putaran 2: kalender tanpa tahun, kartu tanpa kutip, label WARNING
        for w_ in (1, 2, 3): calendar('Week', w_, None).save(os.path.join(OUT, f'cal_week{w_}.png'))
        for k_, dd in enumerate([1, 30, 60]): calendar('Day', dd, None).save(os.path.join(OUT, f'cal_day{k_ + 1}.png'))
        pitch_card().save(os.path.join(OUT, 'pitch_card.png')); brick_front_warn().save(os.path.join(OUT, 'brick_front_warn.png'))
        memo().save(os.path.join(OUT, 'memo.png'))
        stamp('UNPROVEN', (238, 230, 210)).save(os.path.join(OUT, 'stamp_unproven.png'))
        stamp('INTENT').save(os.path.join(OUT, 'stamp_intent_red.png'))          # merah: di atas meja bukti yang gelap
    else: all_extra(); extras2(); extras_v4()
