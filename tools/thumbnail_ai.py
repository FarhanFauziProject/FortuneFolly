# Thumbnail final: ilustrasi AI (ElevenLabs gpt-image-2.5-sunburst, upload/ai_bg*.png) + judul gaya hype.
import sys
from PIL import Image, ImageDraw, ImageFont, ImageChops
ANTON = '/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'
ARCH = '/usr/share/fonts/truetype/google-fonts/ofl/archivoblack/ArchivoBlack-Regular.ttf'
def hype(im, xy, s, size, top, bot, skew=-0.18, rot=-5, outline=(10, 8, 20), outer=(255, 255, 255), font=ANTON):
    f = ImageFont.truetype(font, size); pad = 60
    w = int(ImageDraw.Draw(Image.new('L', (1, 1))).textlength(s, font=f)) + pad * 2; h = int(size * 1.4) + pad
    def mask(stroke):
        mk = Image.new('L', (w, h), 0); ImageDraw.Draw(mk).text((pad, pad // 2), s, font=f, fill=255, stroke_width=stroke, stroke_fill=255); return mk
    core, ol, outr = mask(0), mask(int(size * 0.09)), mask(int(size * 0.15))
    grad = Image.new('RGBA', (w, h)); gd = ImageDraw.Draw(grad)
    for y in range(h): t = min(1, max(0, (y - pad // 2 - size * 0.25) / (size * 0.95))); gd.line([(0, y), (w, y)], fill=tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3)) + (255,))
    L = Image.new('RGBA', (w, h), (0, 0, 0, 0)); L.paste(Image.new('RGBA', (w, h), (0, 0, 0, 200)), (10, 14), outr)
    L.paste(Image.new('RGBA', (w, h), outer + (255,)), (0, 0), outr); L.paste(Image.new('RGBA', (w, h), outline + (255,)), (0, 0), ol); L.paste(grad, (0, 0), core)
    hm = Image.new('L', (w, h), 0); ImageDraw.Draw(hm).rectangle((0, 0, w, pad // 2 + size * 0.45), fill=70); L.paste(Image.new('RGBA', (w, h), (255, 255, 255, 255)), (0, 0), ImageChops.multiply(core, hm))
    L = L.transform((w + int(abs(skew) * h), h), Image.AFFINE, (1, skew, -abs(skew) * h if skew < 0 else 0, 0, 1, 0), resample=Image.BICUBIC).rotate(rot, expand=True, resample=Image.BICUBIC)
    im.alpha_composite(L, (int(xy[0] - L.width / 2), int(xy[1] - L.height / 2))); return (int(xy[0] - L.width / 2), int(xy[1] - L.height / 2), L.width, L.height)
def build(src, out):
    im = Image.open(src).convert('RGBA').resize((1280, 720), Image.LANCZOS)
    bx = hype(im, (255, 150), 'LAMP', 130, (255, 255, 255), (220, 220, 230))
    st = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(st)   # red strike through LAMP
    d.line([(bx[0] + 55, bx[1] + bx[3] * 0.72), (bx[0] + bx[2] - 45, bx[1] + bx[3] * 0.3)], fill=(10, 8, 20, 255), width=40); d.line([(bx[0] + 55, bx[1] + bx[3] * 0.72), (bx[0] + bx[2] - 45, bx[1] + bx[3] * 0.3)], fill=(235, 20, 30, 255), width=26); im.alpha_composite(st)
    hype(im, (300, 360), 'HEATER', 175, (255, 250, 120), (255, 140, 0))
    hype(im, (230, 580), '€1.69', 120, (190, 255, 160), (40, 200, 60), rot=-3)
    im.convert('RGB').save(out, quality=94)
build('upload/ai_bg1.png', 'upload/thumbnail_G1.jpg'); build('upload/ai_bg2.png', 'upload/thumbnail_G2.jpg'); print('ok')
