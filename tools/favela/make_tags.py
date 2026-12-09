"""Gera tags de spray (rabisco) para os muros do mapa FAVELA.

Uso: python tools/favela/make_tags.py
Saída: assets/maps/favela/tex/tag_1.png, tag_2.png
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "assets", "maps", "favela", "tex")
W, H = 1024, 512


def font(size):
    for n in ("segoeuib.ttf", "arialbd.ttf", "arial.ttf"):
        p = os.path.join(r"C:\Windows\Fonts", n)
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def tag(name, text, color, seed, angle=-6):
    rnd = random.Random(seed)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = font(360)
    bb = d.textbbox((0, 0), text, font=f)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    x = (W - tw) / 2 - bb[0]
    y = (H - th) / 2 - bb[1]
    # contorno grosso de spray
    for dx, dy in ((8, 10), (-7, 9), (9, -7), (-9, -8)):
        d.text((x + dx, y + dy), text, font=f, fill=color + (150,),
               stroke_width=18, stroke_fill=color + (160,))
    d.text((x, y), text, font=f, fill=color + (255,), stroke_width=10,
           stroke_fill=color + (235,))
    # respingos e escorridos
    for _ in range(420):
        px = rnd.randint(0, W - 1)
        py = rnd.randint(0, H - 1)
        r = rnd.randint(1, 5)
        d.ellipse((px, py, px + r, py + r), fill=color + (rnd.randint(40, 150),))
    for _ in range(14):
        px = rnd.randint(60, W - 60)
        py = rnd.randint(80, H - 80)
        ln = rnd.randint(20, 80)
        d.line((px, py, px + rnd.randint(-8, 8), py + ln), fill=color + (120,),
               width=rnd.randint(2, 5))
    # riscos de spray
    for _ in range(18):
        x0, y0 = rnd.randint(0, W), rnd.randint(0, H)
        d.line((x0, y0, x0 + rnd.randint(-120, 120), y0 + rnd.randint(-60, 60)),
               fill=color + (60,), width=rnd.randint(1, 4))
    img = img.rotate(angle, expand=False, resample=Image.BICUBIC)
    img = img.filter(ImageFilter.GaussianBlur(0.5))
    img.save(os.path.join(OUT, name), quality=94)
    print("ok", name)


def main():
    os.makedirs(OUT, exist_ok=True)
    tag("tag_1.png", "V.A", (214, 32, 24), 11, angle=-7)
    tag("tag_2.png", "RJ", (244, 238, 222), 12, angle=4)


if __name__ == "__main__":
    main()
