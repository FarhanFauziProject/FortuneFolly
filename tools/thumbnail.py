# Thumbnail YouTube 1280x720 dari still engine (qa/cek_glitch.jpg hasil jobs/thumb.json) + teks besar.
import sys
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
ANTON = '/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'
ARCH = '/usr/share/fonts/truetype/google-fonts/ofl/archivoblack/ArchivoBlack-Regular.ttf'
src = Image.open('qa/cek_glitch.jpg'); still = lambda k: src.crop((0, k * 1080, 1920, (k + 1) * 1080)).convert('RGB')
def base(k, box):
    im = still(k).crop(box).resize((1280, 720), Image.LANCZOS)
    im = ImageEnhance.Color(im).enhance(1.2); im = ImageEnhance.Contrast(im).enhance(1.08)
    vig = Image.new('L', (1280, 720), 0); d = ImageDraw.Draw(vig); d.ellipse((-260, -200, 1540, 920), fill=255); vig = vig.filter(ImageFilter.GaussianBlur(120))
    return Image.composite(im, ImageEnhance.Brightness(im).enhance(0.55), vig)
def place(k, dx, dy=0, sc=1.0):
    # the still at scale sc, shifted by dx/dy; the uncovered side is the same still, blurred and darker
    st = still(k); bg = st.resize((1280, 720), Image.LANCZOS).filter(ImageFilter.GaussianBlur(18)); bg = ImageEnhance.Brightness(bg).enhance(0.6)
    fg = st.resize((int(1280 * sc), int(720 * sc)), Image.LANCZOS); m = Image.new('L', fg.size, 255); md = ImageDraw.Draw(m)
    for i in range(120): md.line((i, 0, i, fg.size[1]), fill=int(255 * i / 120)) if dx > 0 else None
    for i in range(120): md.line((fg.size[0] - 1 - i, 0, fg.size[0] - 1 - i, fg.size[1]), fill=int(255 * i / 120)) if dx < 0 else None
    bg.paste(fg, (dx, dy), m); im = ImageEnhance.Color(bg).enhance(1.2); im = ImageEnhance.Contrast(im).enhance(1.08)
    vig = Image.new('L', (1280, 720), 0); ImageDraw.Draw(vig).ellipse((-260, -200, 1540, 920), fill=255); vig = vig.filter(ImageFilter.GaussianBlur(120))
    return Image.composite(im, ImageEnhance.Brightness(im).enhance(0.6), vig)
def glow(im, cx, cy, r, col=(255, 214, 90)):
    g = Image.new('RGB', im.size, col); m = Image.new('L', im.size, 0); ImageDraw.Draw(m).ellipse((cx - r, cy - r, cx + r, cy + r), fill=120); m = m.filter(ImageFilter.GaussianBlur(r * 0.45))
    return Image.composite(Image.blend(im, g, 0.6), im, m)
def text(im, xy, s, size, fill, font=ANTON, stroke=14, anchor='la', rot=0, shadow=True):
    f = ImageFont.truetype(font, size); L = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    if shadow: d.text((xy[0] + 8, xy[1] + 10), s, font=f, fill=(0, 0, 0, 170), stroke_width=stroke, stroke_fill=(0, 0, 0, 170), anchor=anchor)
    d.text(xy, s, font=f, fill=fill, stroke_width=stroke, stroke_fill=(12, 10, 8), anchor=anchor)
    if rot: L = L.rotate(rot, center=xy, resample=Image.BICUBIC)
    im.paste(L, (0, 0), L); return im
def stamp(im, xy, s, size, rot):
    f = ImageFont.truetype(ARCH, size); w = int(f.getlength(s)) + 60; h = int(size * 1.45)
    L = Image.new('RGBA', (w + 20, h + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((10, 10, w + 10, h + 10), 14, fill=(200, 24, 28, 235), outline=(255, 255, 255, 255), width=8)
    d.text(((w + 20) / 2, (h + 20) / 2), s, font=f, fill='white', anchor='mm'); L = L.rotate(rot, expand=True, resample=Image.BICUBIC)
    im.paste(L, (int(xy[0]), int(xy[1])), L); return im

# A: Siegfried grinning with the glowing bulb - "IT'S A HEATER"
a = glow(place(0, 220, 0, 1.0), 1075, 230, 150)
text(a, (40, 90), "IT'S A", 120, (255, 255, 255)); text(a, (34, 220), 'HEATER', 230, (255, 214, 40))
stamp(a, (50, 520), 'BANNED BULB', 58, 6)
a.save('upload/thumbnail_A.jpg', quality=92)
# B: shocked customs officer - "40,000 HEATERS?"
b = glow(place(2, -330, -30, 1.06), 760, 420, 150)
text(b, (1250, 170), '40,000', 180, (255, 214, 40), anchor='ra'); text(b, (1250, 390), '"HEATERS"', 140, (255, 255, 255), anchor='ra')
stamp(b, (930, 580), 'SEIZED', 64, -5)
b.save('upload/thumbnail_B.jpg', quality=92)
# C: smug Siegfried - BANNED stamp, NOW IT HEATS
c = glow(place(1, 220, 0, 1.0), 1075, 230, 150)
stamp(c, (40, 60), 'BANNED', 90, 7); text(c, (36, 270), 'NOW IT', 130, (255, 255, 255)); text(c, (36, 410), 'HEATS', 180, (255, 214, 40))
c.save('upload/thumbnail_C.jpg', quality=92)
print('ok')
