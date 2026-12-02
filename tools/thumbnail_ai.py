# Thumbnail final: ilustrasi AI (ElevenLabs gpt-image-2.5-sunburst, upload/ai_bg*.png) + judul gaya hype.
import sys
from PIL import Image, ImageDraw, ImageFont, ImageChops
ANTON = '/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'
ARCH = '/usr/share/fonts/truetype/google-fonts/ofl/archivoblack/ArchivoBlack-Regular.ttf'
def hype(im, xy, s, size, top, bot, skew=-0.18, rot=-5, outline=(10, 8, 20), outer=(255, 255, 255), font=ANTON, depth=0, deep=(120, 40, 0), glow=None):
    f = ImageFont.truetype(font, size); pad = 60
    w = int(ImageDraw.Draw(Image.new('L', (1, 1))).textlength(s, font=f)) + pad * 2; h = int(size * 1.4) + pad
    def mask(stroke):
        mk = Image.new('L', (w, h), 0); ImageDraw.Draw(mk).text((pad, pad // 2), s, font=f, fill=255, stroke_width=stroke, stroke_fill=255); return mk
    core, ol, outr = mask(0), mask(int(size * 0.075)), mask(int(size * 0.11))
    grad = Image.new('RGBA', (w, h)); gd = ImageDraw.Draw(grad)
    for y in range(h): t = min(1, max(0, (y - pad // 2 - size * 0.25) / (size * 0.95))); gd.line([(0, y), (w, y)], fill=tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3)) + (255,))
    L = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    if glow: from PIL import ImageFilter; gl = Image.new('RGBA', (w, h), glow + (0,)); gl.putalpha(outr.filter(ImageFilter.GaussianBlur(size * 0.18))); L.alpha_composite(gl); L.alpha_composite(gl)
    L.paste(Image.new('RGBA', (w, h), (0, 0, 0, 200)), (10 + depth, 14 + depth), outr)
    for k in range(depth, 0, -1): L.paste(Image.new('RGBA', (w, h), outline + (255,)), (k, k), outr); L.paste(Image.new('RGBA', (w, h), deep + (255,)), (k, k), ol)
    L.paste(Image.new('RGBA', (w, h), outer + (255,)), (0, 0), outr); L.paste(Image.new('RGBA', (w, h), outline + (255,)), (0, 0), ol); L.paste(grad, (0, 0), core)
    hm = Image.new('L', (w, h), 0); ImageDraw.Draw(hm).rectangle((0, 0, w, pad // 2 + size * 0.45), fill=70); L.paste(Image.new('RGBA', (w, h), (255, 255, 255, 255)), (0, 0), ImageChops.multiply(core, hm))
    L = L.transform((w + int(abs(skew) * h), h), Image.AFFINE, (1, skew, -abs(skew) * h if skew < 0 else 0, 0, 1, 0), resample=Image.BICUBIC).rotate(rot, expand=True, resample=Image.BICUBIC)
    im.alpha_composite(L, (int(xy[0] - L.width / 2), int(xy[1] - L.height / 2))); return (int(xy[0] - L.width / 2), int(xy[1] - L.height / 2), L.width, L.height)
def tag(im, xy, txt, size, rot):
    f = ImageFont.truetype(ANTON, size); tw = int(ImageDraw.Draw(Image.new('L', (1, 1))).textlength(txt, font=f)); h = int(size * 1.35); w = tw + int(h * 0.9) + 30
    T = Image.new('RGBA', (w + 40, h + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(T); o = 20
    poly = [(o, o + h / 2), (o + h * 0.42, o), (o + w, o), (o + w, o + h), (o + h * 0.42, o + h)]
    d.polygon([(x + 8, y + 10) for x, y in poly], fill=(0, 0, 0, 170)); d.polygon(poly, fill=(255, 214, 40, 255), outline=(10, 8, 20, 255), width=9)
    d.ellipse((o + h * 0.22, o + h / 2 - 11, o + h * 0.22 + 22, o + h / 2 + 11), fill=(10, 8, 20, 255))
    d.text((o + h * 0.45 + (w - h * 0.45) / 2, o + h / 2), txt, font=f, fill=(10, 8, 20), anchor='mm')
    T = T.rotate(rot, expand=True, resample=Image.BICUBIC); im.alpha_composite(T, (int(xy[0]), int(xy[1])))
def build(src, out):
    im = Image.open(src).convert('RGBA').resize((1280, 720), Image.LANCZOS)
    bx = hype(im, (235, 125), 'LAMP', 125, (255, 255, 255), (215, 215, 225), depth=6, deep=(90, 90, 100))
    st = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(st); a, b = (bx[0] + 60, bx[1] + bx[3] * 0.7), (bx[0] + bx[2] - 50, bx[1] + bx[3] * 0.32)
    d.line([a, b], fill=(10, 8, 20, 255), width=36); d.line([a, b], fill=(235, 20, 30, 255), width=22); im.alpha_composite(st)
    hype(im, (285, 340), 'HEATER', 188, (255, 252, 140), (255, 120, 0), depth=10, deep=(150, 50, 0), glow=(255, 140, 0))
    tag(im, (40, 520), '€1.69', 92, 8)
    im.convert('RGB').save(out, quality=94)
build('upload/ai_bg1.png', 'upload/thumbnail_G1.jpg'); print('ok')
