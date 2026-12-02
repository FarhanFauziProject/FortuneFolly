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
    inner = radial(cx - int(R * 0.15), cy - int(R * 0.1), int(R * 1.2), (255, 255, 255), (255, 228, 140)).convert('RGBA'); inner.putalpha(mask); cv.over(inner)
    ring = ImageChops.subtract(mask.filter(ImageFilter.MaxFilter(17)), mask); ol = layer(); ol.paste((40, 22, 10, 255), (0, 0), ring); cv.over(ol)
    hl = layer(); ImageDraw.Draw(hl).arc((cx - R * 0.78, cy - R * 0.78, cx + R * 0.78, cy + R * 0.78), 200, 250, fill=(255, 255, 255, 235), width=int(R * 0.08)); cv.over(hl, 2)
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

# backgrounds: red side / green side, split by a slanted white bar
left = radial(int(W * 0.25), int(H * 0.5), int(H * 0.85), (130, 14, 20), (18, 2, 5)); right = radial(int(W * 0.75), int(H * 0.5), int(H * 0.85), (18, 115, 44), (2, 18, 8))
m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).polygon([(W * 0.5 + 70, 0), (W, 0), (W, H), (W * 0.5 - 70, H)], fill=255)
cv = Canvas(Image.composite(right, left, m))
bulb(cv, int(W * 0.26), int(H * 0.54), int(H * 0.22)); bulb(cv, int(W * 0.76), int(H * 0.54), int(H * 0.22), heat=True)
bar = layer(); ImageDraw.Draw(bar).line([(W * 0.5 + 70, -10), (W * 0.5 - 70, H + 10)], fill=(255, 255, 255, 255), width=22); cv.over(bar)
badge(cv, int(W * 0.40), int(H * 0.74), int(H * 0.11), False); badge(cv, int(W * 0.905), int(H * 0.74), int(H * 0.11), True)
im = cv.im.resize((1280, 720), Image.LANCZOS)
def text(xy, s, size, fill, anchor='mm', stroke=14, font=ANTON):
    global im
    L = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L); f = ImageFont.truetype(font, size)
    d.text((xy[0] + 7, xy[1] + 9), s, font=f, fill=(0, 0, 0, 170), stroke_width=stroke, stroke_fill=(0, 0, 0, 170), anchor=anchor)
    d.text(xy, s, font=f, fill=fill, stroke_width=stroke, stroke_fill=(12, 10, 8), anchor=anchor); im = Image.alpha_composite(im, L)
text((330, 78), 'LAMP', 120, (255, 255, 255)); text((975, 78), 'HEATER', 120, (255, 214, 40))
text((300, 660), 'BANNED', 72, (255, 90, 90), font=ARCH, stroke=10); text((955, 660), 'LEGAL?', 72, (120, 255, 140), font=ARCH, stroke=10)
text((640, 380), '=', 170, (255, 255, 255), stroke=12)
im.convert('RGB').save('upload/thumbnail_E.jpg', quality=93); print('ok')
