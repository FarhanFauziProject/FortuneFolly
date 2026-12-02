# Thumbnail "sama/beda": bohlam yang sama persis - kiri LAMP (BANNED), kanan HEATER (LEGAL?).
import math
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
ANTON = '/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'
ARCH = '/usr/share/fonts/truetype/google-fonts/ofl/archivoblack/ArchivoBlack-Regular.ttf'
S = 2; W, H = 1280 * S, 720 * S
def layer(): return Image.new('RGBA', (W, H), (0, 0, 0, 0))
def radial(cx, cy, r, c0, c1, box=None):
    im = Image.new('RGB', (W, H), c1); m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).ellipse((cx - r, cy - r, cx + r, cy + r), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(r * 0.55)); im.paste(Image.new('RGB', (W, H), c0), (0, 0), m); return im
class Canvas:
    def __init__(self, im): self.im = im.convert('RGBA')
    def over(self, L, blur=0): self.im = Image.alpha_composite(self.im, L.filter(ImageFilter.GaussianBlur(blur)) if blur else L)
def bulb(cv, cx, cy, R, heat=False):
    g = layer(); ImageDraw.Draw(g).ellipse((cx - R * 2, cy - R * 2, cx + R * 2, cy + R * 2), fill=(255, 200, 80, 235)); cv.over(g, R * 0.85)
    g = layer(); ImageDraw.Draw(g).ellipse((cx - R * 1.3, cy - R * 1.3, cx + R * 1.3, cy + R * 1.3), fill=(255, 240, 170, 220)); cv.over(g, R * 0.45)
    if heat:
        g = layer(); d = ImageDraw.Draw(g)
        for k, dx in enumerate((-0.5, 0, 0.5)):
            d.line([(cx + dx * R + math.sin(t / 10 * math.pi * 2 + k) * R * 0.12, cy - R * 1.12 - t / 10 * R * 0.32) for t in range(11)], fill=(255, 110, 40, 240), width=int(R * 0.1), joint='curve')
        cv.over(g, 3)
    neck_w, neck_y = R * 0.55, cy + R * 0.78
    gl = layer(); d = ImageDraw.Draw(gl); d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=(255, 255, 255, 255))
    d.polygon([(cx - neck_w, neck_y - R * 0.25), (cx + neck_w, neck_y - R * 0.25), (cx + neck_w * 0.78, neck_y + R * 0.32), (cx - neck_w * 0.78, neck_y + R * 0.32)], fill=(255, 255, 255, 255))
    mask = gl.split()[3]
    inner = radial(cx - int(R * 0.15), cy - int(R * 0.1), int(R * 1.2), (255, 255, 248), (255, 205, 95)).convert('RGBA'); inner.putalpha(mask); cv.over(inner)
    ring = ImageChops.subtract(mask.filter(ImageFilter.MaxFilter(17)), mask); ol = layer(); ol.paste((40, 22, 10, 255), (0, 0), ring); cv.over(ol)
    hl = layer(); d = ImageDraw.Draw(hl); d.arc((cx - R * 0.78, cy - R * 0.78, cx + R * 0.78, cy + R * 0.78), 200, 250, fill=(255, 255, 255, 240), width=int(R * 0.09))
    d.ellipse((cx - R * 0.62, cy - R * 0.5, cx - R * 0.5, cy - R * 0.38), fill=(255, 255, 255, 250)); cv.over(hl, 2)
    rim = layer(); ImageDraw.Draw(rim).arc((cx - R * 0.93, cy - R * 0.93, cx + R * 0.93, cy + R * 0.93), -40, 40, fill=(255, 255, 255, 160), width=int(R * 0.05)); cv.over(rim, 3)
    fy = cy + R * 0.05; zz = [(cx - R * 0.32 + i * R * 0.064, fy - (R * 0.07 if i % 2 else -R * 0.07)) for i in range(11)]
    for blur, col, wdt in ((40, (255, 170, 40, 255), 0.3), (18, (255, 150, 30, 255), 0.12), (5, (255, 220, 120, 255), 0.05), (0, (255, 255, 235, 255), 0.022)):
        L = layer(); dd = ImageDraw.Draw(L); dd.line(zz, fill=col, width=max(2, int(R * wdt)), joint='curve')
        for sx in (-1, 1): dd.line([(cx + sx * R * 0.32, fy), (cx + sx * R * 0.2, neck_y + R * 0.1)], fill=col, width=max(2, int(R * wdt * 0.7)))
        cv.over(L, blur)
    b = layer(); d = ImageDraw.Draw(b); by0 = neck_y + R * 0.3; bw = neck_w * 0.8
    for i in range(5):
        y = by0 + i * R * 0.13; sh = 205 - i * 18
        d.rounded_rectangle((cx - bw, y, cx + bw, y + R * 0.15), radius=int(R * 0.06), fill=(sh, sh, sh - 10, 255), outline=(40, 34, 30, 255), width=6)
    d.rounded_rectangle((cx - bw * 0.5, by0 + R * 0.66, cx + bw * 0.5, by0 + R * 0.82), radius=int(R * 0.06), fill=(50, 44, 40, 255)); cv.over(b)
def badge(cv, cx, cy, r, ok):
    L = layer(); d = ImageDraw.Draw(L)
    d.ellipse((cx - r - 10, cy - r - 10, cx + r + 10, cy + r + 10), fill=(255, 255, 255, 255)); d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(40, 170, 70, 255) if ok else (215, 28, 34, 255))
    w = int(r * 0.32)
    if ok: d.line([(cx - r * 0.5, cy + r * 0.02), (cx - r * 0.12, cy + r * 0.42), (cx + r * 0.55, cy - r * 0.42)], fill='white', width=w, joint='curve')
    else: d.line([(cx - r * 0.45, cy - r * 0.45), (cx + r * 0.45, cy + r * 0.45)], fill='white', width=w); d.line([(cx + r * 0.45, cy - r * 0.45), (cx - r * 0.45, cy + r * 0.45)], fill='white', width=w)
    sh = layer(); ImageDraw.Draw(sh).ellipse((cx - r + 14, cy - r + 20, cx + r + 14, cy + r + 20), fill=(0, 0, 0, 150)); cv.over(sh, 12); cv.over(L)

def rays(cv, cx, cy, r, col, n=18, a=60):
    L = layer(); d = ImageDraw.Draw(L)
    for i in range(n):
        t0 = i / n * 2 * math.pi; t1 = t0 + math.pi / n * 0.8
        d.polygon([(cx, cy), (cx + math.cos(t0) * r, cy + math.sin(t0) * r), (cx + math.cos(t1) * r, cy + math.sin(t1) * r)], fill=col + (a,))
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).ellipse((cx - r, cy - r, cx + r, cy + r), fill=255); m = m.filter(ImageFilter.GaussianBlur(r * 0.35))
    L.putalpha(ImageChops.multiply(L.split()[3], m)); cv.over(L, 3)
def star(d, x, y, r, col):
    pts = [(x + math.cos(-math.pi / 2 + k * math.pi / 5) * (r if k % 2 == 0 else r * 0.42), y + math.sin(-math.pi / 2 + k * math.pi / 5) * (r if k % 2 == 0 else r * 0.42)) for k in range(10)]
    d.polygon(pts, fill=col)
def eu_ring(cv, cx, cy, rr):
    L = layer(); d = ImageDraw.Draw(L)
    for k in range(12): star(d, cx + math.cos(k / 12 * 2 * math.pi) * rr, cy + math.sin(k / 12 * 2 * math.pi) * rr, rr * 0.09, (255, 214, 40, 170))
    cv.over(L)
def price(cv, x, y, R):
    tag = Image.new('RGBA', (int(R * 1.0), int(R * 0.52)), (0, 0, 0, 0)); td = ImageDraw.Draw(tag); h = tag.height
    td.polygon([(tag.width, h / 2), (tag.width - h * 0.4, 0), (0, 0), (0, h), (tag.width - h * 0.4, h)], fill=(255, 214, 40, 255), outline=(20, 16, 10, 255), width=8)
    td.ellipse((tag.width - h * 0.22 - 18, h / 2 - 9, tag.width - h * 0.22, h / 2 + 9), fill=(20, 16, 10, 255))
    td.text((tag.width * 0.42, h / 2), '€1.69', font=ImageFont.truetype(ANTON, int(h * 0.62)), fill=(20, 16, 10), anchor='mm')
    tag = tag.rotate(10, expand=True, resample=Image.BICUBIC); L = layer(); L.paste(tag, (int(x), int(y)), tag)
    d = ImageDraw.Draw(L); return L

def main():
    global im
    # backgrounds: red side / green side, split by a slanted white bar
    left = radial(int(W * 0.25), int(H * 0.5), int(H * 0.85), (130, 14, 20), (18, 2, 5)); right = radial(int(W * 0.75), int(H * 0.5), int(H * 0.85), (18, 115, 44), (2, 18, 8))
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).polygon([(W * 0.5 + 70, 0), (W, 0), (W, H), (W * 0.5 - 70, H)], fill=255)
    cv = Canvas(Image.composite(right, left, m))
    BL, BR, BY, BRAD = int(W * 0.26), int(W * 0.76), int(H * 0.54), int(H * 0.22)
    rays(cv, BL, BY, int(H * 0.62), (255, 120, 110)); rays(cv, BR, BY, int(H * 0.62), (170, 255, 150))
    eu_ring(cv, BL, BY - int(BRAD * 0.1), int(BRAD * 1.55))
    bulb(cv, BL, BY, BRAD); bulb(cv, BR, BY, BRAD, heat=True)
    string = layer(); ImageDraw.Draw(string).line([(BR - BRAD * 0.42, BY + BRAD * 0.85), (BR - BRAD * 0.95, BY + BRAD * 1.0)], fill=(240, 230, 210, 255), width=7); cv.over(string)
    cv.over(price(cv, BR - BRAD * 1.95, BY + BRAD * 0.78, BRAD))
    zz = [(W * 0.5 + 70 - 140 * k / 8 + (28 if k % 2 else -28), -10 + (H + 20) * k / 8) for k in range(9)]
    bar = layer(); ImageDraw.Draw(bar).line(zz, fill=(255, 240, 200, 255), width=40, joint='curve'); cv.over(bar, 18)
    bar = layer(); ImageDraw.Draw(bar).line(zz, fill=(255, 255, 255, 255), width=16, joint='curve'); cv.over(bar)
    badge(cv, int(W * 0.40), int(H * 0.74), int(H * 0.11), False); badge(cv, int(W * 0.905), int(H * 0.74), int(H * 0.11), True)
    vg = Image.new('L', (W, H), 0); ImageDraw.Draw(vg).ellipse((-W * 0.2, -H * 0.3, W * 1.2, H * 1.3), fill=255); vg = vg.filter(ImageFilter.GaussianBlur(H * 0.2))
    dark = Image.new('RGBA', (W, H), (0, 0, 0, 150)); dark.putalpha(ImageChops.invert(vg).point(lambda v: int(v * 0.7))); cv.over(dark)
    im = cv.im.resize((1280, 720), Image.LANCZOS)
    import random; random.seed(3); noise = Image.effect_noise((1280, 720), 18).convert('RGB'); im = Image.blend(im.convert('RGB'), noise, 0.04)
    from PIL import ImageEnhance
    im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.18)).enhance(1.06).convert('RGBA')
    def text(xy, s, size, fill, anchor='mm', stroke=14, font=ANTON, depth=0):
        global im
        L = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L); f = ImageFont.truetype(font, size)
        d.text((xy[0] + 7 + depth, xy[1] + 9 + depth), s, font=f, fill=(0, 0, 0, 170), stroke_width=stroke, stroke_fill=(0, 0, 0, 170), anchor=anchor)
        for k in range(depth, 0, -1): d.text((xy[0] + k, xy[1] + k), s, font=f, fill=(12, 10, 8), stroke_width=stroke, stroke_fill=(12, 10, 8), anchor=anchor)
        d.text(xy, s, font=f, fill=fill, stroke_width=stroke, stroke_fill=(12, 10, 8), anchor=anchor); im = Image.alpha_composite(im, L)
    text((330, 78), 'LAMP', 124, (255, 255, 255), depth=7); text((975, 78), 'HEATER', 124, (255, 214, 40), depth=7)
    text((300, 660), 'BANNED', 72, (255, 90, 90), font=ARCH, stroke=10); text((955, 660), 'LEGAL?', 72, (120, 255, 140), font=ARCH, stroke=10)
    eq = Image.new('RGBA', im.size, (0, 0, 0, 0)); de = ImageDraw.Draw(eq); de.ellipse((640 - 58, 388 - 58, 640 + 58, 388 + 58), fill=(255, 255, 255, 255), outline=(12, 10, 8, 255), width=8)
    for yy in (370, 398): de.rounded_rectangle((640 - 32, yy - 8, 640 + 32, yy + 8), 6, fill=(12, 10, 8, 255))
    im = Image.alpha_composite(im, eq)
    im.convert('RGB').save('upload/thumbnail_E.jpg', quality=93); print('ok')


if __name__ == '__main__':
    main()
