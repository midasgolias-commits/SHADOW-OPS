"""Gera o interior do quiosque da praça (atrás do balcão).

O quad do quiosque usava window_day (vista de dentro para fora): de frente
parecia um espelho com morro e casas. Este texture é o interior de verdade:
prateleiras, garrafas, balcão, lâmpada e cardápio.

Uso: python tools/favela/make_kiosk_interior.py
Saída: assets/maps/favela/tex/kiosk_interior.png
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "assets", "maps", "favela", "tex")
os.makedirs(OUT, exist_ok=True)
W, H = 1024, 512
rnd = random.Random(2026)

img = Image.new("RGB", (W, H), (34, 22, 15))
d = ImageDraw.Draw(img)

# parede de fundo: tijolo quente, com gradiente de luz no centro
for y in range(H):
    t = y / (H - 1)
    r = int(52 + 26 * t)
    g = int(31 + 16 * t)
    b = int(20 + 10 * t)
    d.line([(0, y), (W, y)], fill=(r, g, b))
for row in range(0, H, 34):
    off = 0 if (row // 34) % 2 == 0 else 44
    for x in range(-off, W, 88):
        d.rectangle((x + 2, row + 2, x + 84, row + 30), fill=(64, 39, 25))
        d.line((x + 2, row + 2, x + 84, row + 2), fill=(86, 53, 33))

# luz quente central
glow = Image.new("L", (W, H), 0)
gd = ImageDraw.Draw(glow)
gd.ellipse((W * .28, -H * .25, W * .78, H * .9), fill=90)
glow = glow.filter(ImageFilter.GaussianBlur(90))
warm = Image.new("RGB", (W, H), (255, 176, 92))
img = Image.composite(warm, img, glow.point(lambda v: int(v * .55)))
d = ImageDraw.Draw(img)

# lâmpada pendurada
d.line((W // 2, 0, W // 2, 74), fill=(28, 24, 20), width=4)
d.polygon([(W // 2 - 54, 74), (W // 2 + 54, 74), (W // 2 + 30, 112), (W // 2 - 30, 112)], fill=(42, 38, 31))
d.ellipse((W // 2 - 18, 104, W // 2 + 18, 134), fill=(255, 236, 176))
for r in range(70, 6, -8):
    a = int(38 * (1 - r / 70))
    d.ellipse((W // 2 - r, 118 - r * .55, W // 2 + r, 118 + r * .55), outline=(255, 210, 130, a), width=2)

# cardápio na parede
mx0, my0, mx1, my1 = 42, 46, 356, 236
d.rectangle((mx0 - 8, my0 - 8, mx1 + 8, my1 + 8), fill=(24, 17, 12))
d.rectangle((mx0, my0, mx1, my1), fill=(30, 23, 16))
d.rectangle((mx0 + 4, my0 + 4, mx1 - 4, my1 - 4), outline=(200, 160, 84), width=3)


def font(size, bold=True):
    for name in (("ariblk.ttf", "arialbd.ttf", "arial.ttf") if bold else ("arial.ttf",)):
        p = os.path.join(r"C:\Windows\Fonts", name)
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


f1 = font(40)
f2 = font(24, bold=False)
d.text((mx0 + 18, my0 + 12), "LANCHES", font=f1, fill=(242, 193, 78))
for i, line in enumerate(("X-TUDO ........ 12", "MISTO ........... 8", "REFRIGERANTE .. 5", "ÁGUA ................ 3")):
    d.text((mx0 + 18, my0 + 64 + i * 30), line, font=f2, fill=(226, 214, 190))

# prateleiras com garrafas (lado direito)
shelf_x0, shelf_x1 = 392, W - 34
colors = [(78, 120, 58), (128, 74, 38), (52, 92, 120), (168, 44, 38), (196, 156, 62), (96, 60, 104)]
for sy in (132, 236, 340):
    d.rectangle((shelf_x0, sy + 44, shelf_x1, sy + 56), fill=(92, 58, 34))
    d.line((shelf_x0, sy + 44, shelf_x1, sy + 44), fill=(140, 96, 60), width=3)
    x = shelf_x0 + 14
    while x < shelf_x1 - 30:
        bw = rnd.randint(20, 32)
        bh = rnd.randint(48, 78)
        col = rnd.choice(colors)
        d.rounded_rectangle((x, sy + 44 - bh, x + bw, sy + 44), radius=5, fill=col)
        d.rectangle((x + bw * .35, sy + 20 - bh, x + bw * .65, sy + 46 - bh), fill=col)
        d.rectangle((x + bw * .3, sy + 14 - bh, x + bw * .7, sy + 24 - bh), fill=(40, 34, 28))
        d.line((x + 4, sy + 30 - bh, x + 4, sy + 40), fill=(255, 255, 230), width=3)
        x += bw + rnd.randint(8, 18)

# balcão
d.rectangle((0, 394, W, 418), fill=(126, 82, 44))
d.rectangle((0, 418, W, 512), fill=(64, 42, 26))
for x in range(0, W, 64):
    d.line((x, 418, x, 512), fill=(46, 30, 20), width=3)
d.line((0, 394, W, 394), fill=(176, 124, 70), width=3)

# garrafas e copos no balcão
for i in range(16):
    x = 24 + i * 64 + rnd.randint(-6, 6)
    bw = rnd.randint(18, 26)
    bh = rnd.randint(40, 66)
    col = rnd.choice(colors)
    d.rounded_rectangle((x, 394 - bh, x + bw, 394), radius=4, fill=col)
    d.rectangle((x + bw * .36, 394 - bh - 16, x + bw * .64, 394 - bh + 6), fill=col)
    d.rectangle((x + bw * .3, 394 - bh - 22, x + bw * .7, 394 - bh - 12), fill=(38, 32, 26))

# vinheta
vig = Image.new("L", (W, H), 0)
vd = ImageDraw.Draw(vig)
vd.rectangle((0, 0, W, H), fill=0)
vd.ellipse((-W * .2, -H * .3, W * 1.2, H * 1.3), fill=255)
vig = vig.filter(ImageFilter.GaussianBlur(80))
black = Image.new("RGB", (W, H), (8, 6, 4))
img = Image.composite(img, black, vig)

img.save(os.path.join(OUT, "kiosk_interior.png"))
print("ok", os.path.join(OUT, "kiosk_interior.png"))
