"""Label kuning Fortune Folly ditempel di atas frame (PIL). Dipakai juga oleh pipeline render."""
import os
from PIL import Image, ImageDraw, ImageFont
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..', 'assets', 'fonts', 'Anton-Regular.ttf')

def caption(img, text, cx=0.62, cy=0.86, size=0.055, rot=-1.5, bg=(246, 211, 60), fg=(20, 20, 20)):
    W, H = img.size; px = int(H * size)
    f = ImageFont.truetype(FONT, px)
    tw = f.getlength(text); pad = px * 0.45
    w, h = int(tw + pad * 2), int(px * 1.45)
    tag = Image.new('RGBA', (w + 12, h + 12), (0, 0, 0, 0)); d = ImageDraw.Draw(tag)
    d.rounded_rectangle((0, 0, w + 11, h + 11), radius=px // 5, fill=(20, 20, 20))
    d.rounded_rectangle((5, 5, w + 6, h + 6), radius=px // 6, fill=bg)
    d.text(((w + 12) / 2, (h + 12) / 2), text, font=f, fill=fg, anchor='mm')
    tag = tag.rotate(rot, expand=True, resample=Image.BICUBIC)
    sh = Image.new('RGBA', tag.size, (0, 0, 0, 0)); sh.putalpha(tag.getchannel('A').point(lambda a: a * 0.35))
    out = img.convert('RGBA')
    x, y = int(W * cx - tag.width / 2), int(H * cy - tag.height / 2)
    out.alpha_composite(Image.new('RGBA', tag.size, (0, 0, 0, 0)), (0, 0))
    out.paste(Image.new('RGBA', tag.size, (0, 0, 0, 90)), (x + px // 8, y + px // 8), sh)
    out.alpha_composite(tag, (x, y))
    return out.convert('RGB')
