# Thumbnail gaya "hype" (referensi Farhan: burst warna, petir, teks miring bergradasi, glow, partikel).
# Konsep tetap: bohlam yang sama -> kiri LAMP (BANNED), kanan HEATER (LEGAL?).
import math, random, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops, ImageEnhance
import thumbnail_split as T   # bulb(), badge(), layer(), Canvas
ANTON = T.ANTON; W, H = T.W, T.H; random.seed(7)
def burst(cx, cy, c_in, c_out, c_ray, n=26):
    im = T.radial(cx, cy, int(H * 1.1), c_in, c_out); L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for i in range(n):
        a0 = i / n * 2 * math.pi; a1 = a0 + math.pi / n
        d.polygon([(cx, cy), (cx + math.cos(a0) * W * 1.5, cy + math.sin(a0) * W * 1.5), (cx + math.cos(a1) * W * 1.5, cy + math.sin(a1) * W * 1.5)], fill=c_ray + (55,))
    return Image.alpha_composite(im.convert('RGBA'), L)
def bolt(cv, p0, p1, col, width=10, jag=0.18, glow=40, seg=9):
    pts = [p0]
    for k in range(1, seg):
        t = k / seg; x = p0[0] + (p1[0] - p0[0]) * t; y = p0[1] + (p1[1] - p0[1]) * t; L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        nx, ny = -(p1[1] - p0[1]) / L, (p1[0] - p0[0]) / L; o = random.uniform(-1, 1) * L * jag / 2; pts.append((x + nx * o, y + ny * o))
    pts.append(p1)
    for w, c, b in ((width * 5, col + (200,), glow), (width * 2, col + (255,), 8), (width, (255, 255, 255, 255), 0)):
        L = T.layer(); ImageDraw.Draw(L).line(pts, fill=c, width=int(w), joint='curve'); cv.over(L, b)
def sparks(cv, cx, cy, r, col, n=40):
    L = T.layer(); d = ImageDraw.Draw(L)
    for _ in range(n):
        a = random.uniform(0, 2 * math.pi); rr = random.uniform(r * 0.9, r * 2.1); s = random.uniform(4, 13)
        x, y = cx + math.cos(a) * rr, cy + math.sin(a) * rr; d.ellipse((x - s, y - s, x + s, y + s), fill=col + (random.randint(150, 255),))
    cv.over(L, 2); cv.over(L, 0)
def halftone(cv, corner, col):
    L = T.layer(); d = ImageDraw.Draw(L); cx, cy = corner
    for gx in range(0, 700, 34):
        for gy in range(0, 520, 34):
            x = cx + (gx if cx == 0 else -gx); y = cy + (gy if cy == 0 else -gy); r = max(0, 12 - (gx + gy) / 70)
            if r > 0.5: d.ellipse((x - r, y - r, x + r, y + r), fill=col + (110,))
    cv.over(L)

left = burst(int(W * 0.25), int(H * 0.52), (190, 20, 40), (40, 0, 20), (255, 60, 90))
right = burst(int(W * 0.76), int(H * 0.52), (20, 190, 90), (0, 34, 30), (90, 255, 170))
m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).polygon([(W * 0.5 + 90, 0), (W, 0), (W, H), (W * 0.5 - 90, H)], fill=255)
cv = T.Canvas(Image.composite(right, left, m))
halftone(cv, (0, 0), (255, 120, 140)); halftone(cv, (W, H), (120, 255, 190))
BY, BRAD = int(H * 0.53), int(H * 0.25); BL, BR = int(W * 0.25), int(W * 0.76)
# coloured aura behind each bulb
for x, c in ((BL, (255, 40, 80)), (BR, (40, 255, 140))):
    g = T.layer(); ImageDraw.Draw(g).ellipse((x - BRAD * 1.7, BY - BRAD * 1.7, x + BRAD * 1.7, BY + BRAD * 1.7), fill=c + (170,)); cv.over(g, BRAD * 0.5)
T.bulb(cv, BL, BY, BRAD); T.bulb(cv, BR, BY, BRAD, heat=True)
# electricity: it's a light bulb story
for k in range(3):
    a = -2.3 + k * 0.5; bolt(cv, (BL + math.cos(a) * BRAD * 1.05, BY + math.sin(a) * BRAD * 1.05), (BL + math.cos(a) * BRAD * 2.0, BY + math.sin(a) * BRAD * 2.0), (255, 70, 110), 11)
    a = -0.85 - k * 0.5; bolt(cv, (BR + math.cos(a) * BRAD * 1.05, BY + math.sin(a) * BRAD * 1.05), (BR + math.cos(a) * BRAD * 2.0, BY + math.sin(a) * BRAD * 2.0), (90, 255, 160), 11)
bolt(cv, (W * 0.5 + 95, -20), (W * 0.5 - 95, H + 20), (255, 230, 120), 14, jag=0.12, glow=60, seg=12)
sparks(cv, BL, BY, BRAD, (255, 200, 120)); sparks(cv, BR, BY, BRAD, (200, 255, 160))
T.badge(cv, int(W * 0.395), int(H * 0.75), int(H * 0.11), False); T.badge(cv, int(W * 0.905), int(H * 0.75), int(H * 0.11), True)
im = cv.im.resize((1280, 720), Image.LANCZOS)
im = ImageEnhance.Contrast(ImageEnhance.Color(im.convert('RGB')).enhance(1.25)).enhance(1.08).convert('RGBA')

def hype(xy, s, size, top, bot, skew=-0.18, rot=-4, outline=(10, 8, 20), outer=(255, 255, 255)):
    # italic (sheared) title with a vertical gradient, black stroke, white outer stroke and a drop shadow
    f = ImageFont.truetype(ANTON, size); pad = 60
    w = int(ImageDraw.Draw(Image.new('L', (1, 1))).textlength(s, font=f)) + pad * 2; h = int(size * 1.4) + pad
    def mask(stroke):
        mk = Image.new('L', (w, h), 0); ImageDraw.Draw(mk).text((pad, pad // 2), s, font=f, fill=255, stroke_width=stroke, stroke_fill=255); return mk
    core, ol, outr = mask(0), mask(13), mask(22)
    grad = Image.new('RGBA', (w, h)); gd = ImageDraw.Draw(grad)
    for y in range(h): t = min(1, max(0, (y - pad // 2 - size * 0.25) / (size * 0.95))); gd.line([(0, y), (w, y)], fill=tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3)) + (255,))
    L = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    sh = Image.new('RGBA', (w, h), (0, 0, 0, 200)); L.paste(sh, (10, 14), outr)
    L.paste(Image.new('RGBA', (w, h), outer + (255,)), (0, 0), outr); L.paste(Image.new('RGBA', (w, h), outline + (255,)), (0, 0), ol); L.paste(grad, (0, 0), core)
    hm = Image.new('L', (w, h), 0); ImageDraw.Draw(hm).rectangle((0, 0, w, pad // 2 + size * 0.45), fill=70); L.paste(Image.new('RGBA', (w, h), (255, 255, 255, 255)), (0, 0), ImageChops.multiply(core, hm))
    L = L.transform((w + int(abs(skew) * h), h), Image.AFFINE, (1, skew, -abs(skew) * h if skew < 0 else 0, 0, 1, 0), resample=Image.BICUBIC).rotate(rot, expand=True, resample=Image.BICUBIC)
    global im; im.alpha_composite(L, (int(xy[0] - L.width / 2), int(xy[1] - L.height / 2)))
hype((330, 92), 'LAMP', 140, (255, 255, 255), (255, 170, 170))
hype((965, 92), 'HEATER', 140, (255, 250, 120), (255, 150, 0))
hype((300, 655), 'BANNED', 84, (255, 120, 120), (220, 0, 20), rot=-3)
hype((960, 655), 'LEGAL?', 84, (170, 255, 170), (0, 200, 70), rot=-3)
eq = Image.new('RGBA', im.size, (0, 0, 0, 0)); de = ImageDraw.Draw(eq); de.ellipse((640 - 60, 390 - 60, 640 + 60, 390 + 60), fill=(255, 255, 255, 255), outline=(10, 8, 20, 255), width=9)
for yy in (372, 402): de.rounded_rectangle((640 - 33, yy - 9, 640 + 33, yy + 9), 6, fill=(10, 8, 20, 255))
im = Image.alpha_composite(im, eq)
im.convert('RGB').save('upload/thumbnail_F.jpg', quality=94); print('ok')
