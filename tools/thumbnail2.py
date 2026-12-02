# Thumbnail v2: tokoh dipotong dari render latar magenta (upload/thumb_matte.jpg) + latar adegan buram + bohlam besar + teks.
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
ANTON = '/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'
ARCH = '/usr/share/fonts/truetype/google-fonts/ofl/archivoblack/ArchivoBlack-Regular.ttf'
ST = Image.open('upload/thumb_stills.jpg'); MT = Image.open('upload/thumb_matte.jpg'); MT3 = Image.open('upload/thumb_matte3.jpg')
still = lambda k: ST.crop((0, k * 1080, 1920, (k + 1) * 1080)).convert('RGB')
def cutout(k, src=None):
    a = np.asarray((src or MT).crop((0, k * 1080, 1920, (k + 1) * 1080)).convert('RGB')).astype(np.float32) / 255
    key = np.median(np.concatenate([a[:20, :20].reshape(-1, 3), a[:20, -20:].reshape(-1, 3)]), axis=0)
    # alpha from how far a pixel is from the key colour, unmix the magenta out of soft edges / glow
    d = np.linalg.norm(a - key, axis=2); alpha = np.clip((d - 0.12) / 0.35, 0, 1)
    mag = np.minimum(a[..., 0], a[..., 2]) - a[..., 1]; alpha = np.minimum(alpha, np.clip(1 - (mag - 0.05) / 0.2, 0, 1))  # pink glow / fringes = background
    rgb = np.clip((a - (1 - alpha[..., None]) * key) / np.maximum(alpha[..., None], 1e-3), 0, 1)
    im = Image.fromarray((np.dstack([rgb, alpha]) * 255).astype(np.uint8), 'RGBA'); return im.crop(im.getbbox())
def sticker(im, w=10):
    a = im.split()[3].filter(ImageFilter.MaxFilter(w * 2 + 1)); out = Image.new('RGBA', (im.width, im.height), (255, 255, 255, 0)); out.putalpha(a)
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); sh.putalpha(a.filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * 0.7)))
    base = Image.new('RGBA', (im.width + 30, im.height + 30), (0, 0, 0, 0)); base.paste(sh, (22, 26), sh)
    white = Image.new('RGBA', im.size, (255, 255, 255, 255)); base.paste(white, (0, 0), a); base.paste(im, (0, 0), im); return base
def bg(k, tint=(255, 120, 30), blur=14, dark=0.55):
    im = still(k).resize((1280, 720), Image.LANCZOS).filter(ImageFilter.GaussianBlur(blur)); im = ImageEnhance.Brightness(im).enhance(dark)
    im = Image.blend(im, Image.new('RGB', im.size, tint), 0.18)
    v = Image.new('L', im.size, 0); ImageDraw.Draw(v).ellipse((-300, -250, 1580, 970), fill=255); v = v.filter(ImageFilter.GaussianBlur(140))
    return Image.composite(im, ImageEnhance.Brightness(im).enhance(0.45), v).convert('RGBA')
def glow(im, cx, cy, r, col=(255, 210, 90), a=200):
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).ellipse((cx - r, cy - r, cx + r, cy + r), fill=a); m = m.filter(ImageFilter.GaussianBlur(r * 0.5))
    im.paste(Image.new('RGBA', im.size, col + (255,)), (0, 0), m); return im
def bulb(h):
    s = still(4).crop((650, 170, 1270, 1060)); m = Image.new('L', s.size, 0); ImageDraw.Draw(m).ellipse((40, 20, s.width - 40, s.height - 10), fill=255); m = m.filter(ImageFilter.GaussianBlur(30))
    s = ImageEnhance.Brightness(s).enhance(1.12).convert('RGBA'); s.putalpha(m); r = h / s.height; return s.resize((int(s.width * r), h), Image.LANCZOS)
def put(im, piece, xy): im.paste(piece, (int(xy[0]), int(xy[1])), piece); return im
def text(im, xy, s, size, fill, stroke=14, anchor='la', rot=0, font=ANTON):
    f = ImageFont.truetype(font, size); L = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.text((xy[0] + 8, xy[1] + 10), s, font=f, fill=(0, 0, 0, 160), stroke_width=stroke, stroke_fill=(0, 0, 0, 160), anchor=anchor)
    d.text(xy, s, font=f, fill=fill, stroke_width=stroke, stroke_fill=(12, 10, 8), anchor=anchor)
    if rot: L = L.rotate(rot, center=xy, resample=Image.BICUBIC)
    im.paste(L, (0, 0), L); return im
def stamp(im, xy, s, size, rot, col=(205, 22, 26)):
    f = ImageFont.truetype(ARCH, size); w = int(f.getlength(s)) + 60; h = int(size * 1.45)
    L = Image.new('RGBA', (w + 20, h + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((10, 10, w + 10, h + 10), 14, fill=col + (240,), outline=(255, 255, 255, 255), width=8); d.text(((w + 20) / 2, (h + 20) / 2), s, font=f, fill='white', anchor='mm')
    L = L.rotate(rot, expand=True, resample=Image.BICUBIC); im.paste(L, (int(xy[0] - L.width / 2), int(xy[1] - L.height / 2)), L); return im
def fit(piece, h): r = h / piece.height; return piece.resize((int(piece.width * r), h), Image.LANCZOS)

# A: "IT'S A HEATER" - grinning Siegfried holds the banned bulb up
a = bg(6); sg = fit(cutout(0), 640); x0, y0 = 1280 - sg.width - 30, 720 - sg.height + 40
bx, by = x0 + sg.width * 0.86, y0 + sg.height * 0.2   # where his bulb is
a = glow(a, int(bx), int(by), 230, (255, 220, 110), 230); put(a, sticker(sg), (x0, y0))
stamp(a, (bx - 30, by + 115), 'BANNED', 46, 12)
text(a, (40, 90), "IT'S A", 120, (255, 255, 255)); text(a, (34, 230), 'HEATER', 205, (255, 214, 40))
a.convert('RGB').save('upload/thumbnail_A2.jpg', quality=93)
# B: shocked customs officer + "40,000 HEATERS"
b = bg(3, tint=(255, 140, 40)); of = sticker(fit(cutout(2), 760)); put(b, of, (-80, 720 - of.height + 50))
text(b, (1250, 170), '40,000', 190, (255, 214, 40), anchor='ra'); text(b, (1250, 395), '"HEATERS"', 130, (255, 255, 255), anchor='ra')
stamp(b, (1080, 640), 'SEIZED', 58, -6)
b.convert('RGB').save('upload/thumbnail_B2.jpg', quality=93)
# C: euro-eyed Siegfried + "€1.69 HEATER"
c = bg(7, tint=(60, 200, 90), dark=0.5); se = fit(cutout(4), 760); put(c, sticker(se), (1280 - se.width + 30, 720 - se.height + 60))
text(c, (40, 60), '€1.69', 210, (120, 255, 120)); text(c, (40, 300), 'HEATER', 170, (255, 255, 255))
stamp(c, (250, 620), 'BANNED BULB', 50, 5)
c.convert('RGB').save('upload/thumbnail_C2.jpg', quality=93)
# C3: laughing, euro-eyed Siegfried, both arms up, bulb glowing
c3 = bg(7, tint=(60, 200, 90), dark=0.5); se = fit(cutout(0, MT3), 690); x0, y0 = 1280 - se.width - 45, 720 - se.height + 50
c3 = glow(c3, int(x0 + se.width * 0.86), int(y0 + se.height * 0.17), 170, (255, 225, 120), 220); put(c3, sticker(se), (x0, y0))
text(c3, (40, 50), '€1.69', 230, (120, 255, 120)); text(c3, (40, 315), 'HEATER', 175, (255, 255, 255))
stamp(c3, (250, 630), 'BANNED BULB', 52, 5)
c3.convert('RGB').save('upload/thumbnail_C3.jpg', quality=93)
print('ok')
