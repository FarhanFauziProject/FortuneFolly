# Thumbnail tanpa karakter: bohlam pijar raksasa menyala + "LAMP" dicoret -> "HEATER" + label harga €1.69.
import math
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
ANTON = '/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'
ARCH = '/usr/share/fonts/truetype/google-fonts/ofl/archivoblack/ArchivoBlack-Regular.ttf'
S = 2; W, H = 1280 * S, 720 * S
def radial(w, h, cx, cy, r, c0, c1):
    im = Image.new('RGB', (w, h), c1); m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).ellipse((cx - r, cy - r, cx + r, cy + r), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(r * 0.6)); im.paste(Image.new('RGB', (w, h), c0), (0, 0), m); return im
img = radial(W, H, int(W * 0.3), int(H * 0.45), int(H * 0.9), (120, 40, 10), (14, 8, 10)).convert('RGBA')
def layer(): return Image.new('RGBA', (W, H), (0, 0, 0, 0))
def over(L, blur=0):
    global img
    if blur: L = L.filter(ImageFilter.GaussianBlur(blur))
    img = Image.alpha_composite(img, L)
cx, cy, R = int(W * 0.28), int(H * 0.47), int(H * 0.26)     # bulb glass centre and radius
# big warm glow
g = layer(); ImageDraw.Draw(g).ellipse((cx - R * 2.1, cy - R * 2.1, cx + R * 2.1, cy + R * 2.1), fill=(255, 180, 60, 210)); over(g, R * 0.9)
g = layer(); ImageDraw.Draw(g).ellipse((cx - R * 1.3, cy - R * 1.3, cx + R * 1.3, cy + R * 1.3), fill=(255, 240, 170, 230)); over(g, R * 0.45)
# heat waves rising (it's a heater)
g = layer(); d = ImageDraw.Draw(g)
for k, dx in enumerate((-0.55, 0, 0.55)):
    pts = [(cx + dx * R + math.sin(t / 10 * math.pi * 2 + k) * R * 0.12, cy - R * 1.12 - t / 10 * R * 0.55) for t in range(0, 11)]
    d.line(pts, fill=(255, 120, 40, 230), width=int(R * 0.09), joint='curve')
over(g, 4)
# glass: bulb + neck
neck_w, neck_y = R * 0.55, cy + R * 0.78
glass = layer(); d = ImageDraw.Draw(glass)
d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=(255, 246, 205, 255))
d.polygon([(cx - neck_w, neck_y - R * 0.25), (cx + neck_w, neck_y - R * 0.25), (cx + neck_w * 0.78, neck_y + R * 0.32), (cx - neck_w * 0.78, neck_y + R * 0.32)], fill=(255, 246, 205, 255))
mask = glass.split()[3]
inner = radial(W, H, cx - int(R * 0.15), cy - int(R * 0.1), int(R * 1.2), (255, 255, 250), (255, 214, 120)).convert('RGBA'); inner.putalpha(mask); over(inner)
ol = layer(); ImageDraw.Draw(ol).bitmap((0, 0), Image.new('L', (W, H), 0)); edge = mask.filter(ImageFilter.MaxFilter(17)); ring = ImageChops.subtract(edge, mask)
ol.paste((40, 22, 10, 255), (0, 0), ring); over(ol)
hl = layer(); ImageDraw.Draw(hl).arc((cx - R * 0.78, cy - R * 0.78, cx + R * 0.78, cy + R * 0.78), 200, 250, fill=(255, 255, 255, 230), width=int(R * 0.08)); over(hl, 2)
# filament: glowing zig-zag on two wires
f = layer(); d = ImageDraw.Draw(f); fy = cy + R * 0.05
zz = [(cx - R * 0.32 + i * R * 0.064, fy - (R * 0.07 if i % 2 else -R * 0.07)) for i in range(11)]
for blur, col, wdt in ((40, (255, 170, 40, 255), 0.3), (18, (255, 150, 30, 255), 0.12), (5, (255, 220, 120, 255), 0.05), (0, (255, 255, 235, 255), 0.022)):
    L = layer(); dd = ImageDraw.Draw(L); dd.line(zz, fill=col, width=max(2, int(R * wdt)), joint='curve'); dd.line([(cx - R * 0.32, fy), (cx - R * 0.2, neck_y + R * 0.1)], fill=col, width=max(2, int(R * wdt * 0.7))); dd.line([(cx + R * 0.32, fy), (cx + R * 0.2, neck_y + R * 0.1)], fill=col, width=max(2, int(R * wdt * 0.7))); over(L, blur)
# screw base
b = layer(); d = ImageDraw.Draw(b); by0 = neck_y + R * 0.3; bw = neck_w * 0.8
for i in range(5):
    y = by0 + i * R * 0.13; shade = 200 - i * 18
    d.rounded_rectangle((cx - bw, y, cx + bw, y + R * 0.15), radius=int(R * 0.06), fill=(shade, shade, shade - 10, 255), outline=(40, 34, 30, 255), width=6)
d.rounded_rectangle((cx - bw * 0.5, by0 + R * 0.66, cx + bw * 0.5, by0 + R * 0.82), radius=int(R * 0.06), fill=(50, 44, 40, 255))
over(b)
# price tag on a string from the neck
t = layer(); d = ImageDraw.Draw(t); tx, ty = cx - R * 1.72, cy + R * 0.98
d.line([(cx - neck_w * 0.8, neck_y), (tx + R * 1.0, ty + R * 0.12)], fill=(240, 230, 210, 255), width=7)
tag = Image.new('RGBA', (int(R * 1.05), int(R * 0.6)), (0, 0, 0, 0)); td = ImageDraw.Draw(tag)
td.polygon([(tag.width, tag.height / 2), (tag.width - tag.height * 0.4, 0), (0, 0), (0, tag.height), (tag.width - tag.height * 0.4, tag.height)], fill=(255, 214, 40, 255), outline=(20, 16, 10, 255), width=8)
td.ellipse((tag.width - tag.height * 0.25 - 20, tag.height / 2 - 10, tag.width - tag.height * 0.25, tag.height / 2 + 10), fill=(20, 16, 10, 255))
td.text((tag.width * 0.42, tag.height / 2), '€1.69', font=ImageFont.truetype(ANTON, int(tag.height * 0.62)), fill=(20, 16, 10), anchor='mm')
tag = tag.rotate(10, expand=True, resample=Image.BICUBIC); t.paste(tag, (int(tx), int(ty - R * 0.2)), tag); over(t)
img = img.resize((1280, 720), Image.LANCZOS)
# text: LAMP (struck out) -> HEATER
def text(xy, s, size, fill, stroke=14, anchor='la', font=ANTON):
    L = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L); f = ImageFont.truetype(font, size)
    d.text((xy[0] + 8, xy[1] + 10), s, font=f, fill=(0, 0, 0, 170), stroke_width=stroke, stroke_fill=(0, 0, 0, 170), anchor=anchor)
    d.text(xy, s, font=f, fill=fill, stroke_width=stroke, stroke_fill=(12, 10, 8), anchor=anchor); img.alpha_composite(L); return d.textbbox(xy, s, font=f, anchor=anchor)
bb = text((1240, 70), 'LAMP', 150, (235, 235, 235), anchor='ra')
L = Image.new('RGBA', img.size, (0, 0, 0, 0)); ImageDraw.Draw(L).line([(bb[0] - 15, bb[3] - 25), (bb[2] + 15, bb[1] + 35)], fill=(220, 20, 30, 255), width=26); img.alpha_composite(L)
text((1245, 270), 'HEATER', 230, (255, 214, 40), anchor='ra')
f = ImageFont.truetype(ARCH, 40); L = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L)
s = 'BANNED IN THE EU'; w = d.textlength(s, font=f); x1 = 1245 - w - 40
d.rounded_rectangle((x1, 540, 1245, 610), 12, fill=(205, 22, 26, 245), outline=(255, 255, 255, 255), width=6); d.text(((x1 + 1245) / 2, 575), s, font=f, fill='white', anchor='mm'); img.alpha_composite(L)
img.convert('RGB').save('upload/thumbnail_D.jpg', quality=93); print('ok')
