"""Gera concreto de muro de contenção com marcas de forma e agulhas.

Uso: python tools/favela/make_concrete_form.py
Saída: assets/maps/favela/tex/concrete_form.png
"""
import os
import random

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageOps

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TEX = os.path.join(ROOT, "assets", "maps", "favela", "textures")
OUT = os.path.join(ROOT, "assets", "maps", "favela", "tex")
SRC = os.path.join(TEX, "concrete_wall_006", "diffuse.jpg")
S = 1024


def main():
    os.makedirs(OUT, exist_ok=True)
    rnd = random.Random(31)
    im = Image.open(SRC).convert("RGB").resize((S, S))
    # concreto cinza, não ferrugem
    g = ImageOps.grayscale(im)
    im = Image.blend(im, Image.merge("RGB", (g, g, g)), 0.66)
    im = Image.blend(im, Image.new("RGB", (S, S), (140, 137, 130)), 0.22)
    im = ImageEnhance.Contrast(im).enhance(1.22)
    d = ImageDraw.Draw(im, "RGBA")

    # formas: juntas horizontais e verticais do painel
    for y in (S // 3, 2 * S // 3):
        d.line((0, y, S, y), fill=(32, 30, 28, 175), width=4)
        d.line((0, y + 4, S, y + 4), fill=(214, 210, 202, 55), width=2)
    for x in (S // 2,):
        d.line((x, 0, x, S), fill=(32, 30, 28, 150), width=3)

    # agulhas (furos de forma) com escorrimento de ferrugem
    for gy in (S // 6, S // 2, 5 * S // 6):
        for gx in range(S // 8, S, S // 4):
            r = rnd.randint(5, 8)
            d.ellipse((gx - r, gy - r, gx + r, gy + r), fill=(26, 25, 23, 220))
            d.ellipse((gx - r - 3, gy - r - 3, gx + r + 3, gy + r + 3),
                      outline=(120, 88, 60, 70), width=2)
            for _ in range(5):
                ln = rnd.randint(10, 55)
                d.line((gx + rnd.randint(-2, 2), gy + r, gx + rnd.randint(-5, 5),
                        gy + r + ln), fill=(92, 62, 44, rnd.randint(20, 55)),
                       width=rnd.randint(1, 3))

    # manchas de umidade e musgo na base
    for _ in range(240):
        x = rnd.randrange(S)
        y = rnd.randrange(S // 2, S)
        w = rnd.randint(20, 150)
        h = rnd.randint(10, 70)
        col = (34, 48, 30, rnd.randint(8, 34))
        d.ellipse((x, y, x + w, y + h), fill=col)
    for _ in range(40):
        x = rnd.randrange(S)
        y = rnd.randrange(int(S * .55), S)
        w = rnd.randint(60, 260)
        h = rnd.randint(20, 90)
        d.ellipse((x, y, x + w, y + h), fill=(22, 26, 22, rnd.randint(8, 26)))
    for _ in range(110):
        x = rnd.randrange(S)
        y = rnd.randrange(S)
        r = rnd.randint(2, 12)
        d.ellipse((x, y, x + r, y + r), fill=(26, 25, 23, rnd.randint(8, 28)))

    # escorrimentos verticais longos
    for _ in range(26):
        x = rnd.randrange(S)
        y0 = rnd.randrange(0, S // 2)
        ln = rnd.randint(80, 340)
        d.line((x, y0, x + rnd.randint(-3, 3), y0 + ln),
               fill=(44, 42, 38, rnd.randint(18, 45)), width=rnd.randint(2, 7))

    im = im.filter(ImageFilter.GaussianBlur(0.4))
    im.save(os.path.join(OUT, "concrete_form.png"), quality=94)
    print("ok concrete_form.png", im.size)


if __name__ == "__main__":
    main()
