"""Gera cartazes e cardápio (PNG com alpha) para as paredes do mapa FAVELA.

Uso: python tools/favela/make_posters.py
Saída: assets/maps/favela/tex/poster_1..4.png e menu_1.png
"""
import os
import random

from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "assets", "maps", "favela", "tex")
W, H = 512, 720


def font(size, bold=True, hand=False):
    names = []
    if hand:
        names += ["segoepr.ttf", "comic.ttf"]
    names += ["segoeuib.ttf", "arialbd.ttf", "arial.ttf"] if bold else \
             ["segoeui.ttf", "arial.ttf"]
    for n in names:
        p = os.path.join(r"C:\Windows\Fonts", n)
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def grunge(img, seed):
    rnd = random.Random(seed)
    d = ImageDraw.Draw(img)
    for _ in range(260):
        x, y = rnd.randint(10, W - 10), rnd.randint(10, H - 10)
        r = rnd.randint(1, 3)
        d.ellipse((x, y, x + r, y + r), fill=(0, 0, 0, rnd.randint(10, 40)))
    return img


def tape(img, x, y, w, h, ang=0):
    t = Image.new("RGBA", (w, h), (226, 214, 178, 150))
    t = t.rotate(ang, expand=True, resample=Image.BICUBIC)
    img.alpha_composite(t, (x, y))


def poster(name, bg, fg, border, lines, sub="", seed=0):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle((10, 10, W - 10, H - 10), fill=bg, outline=border, width=10)
    d.rectangle((28, 28, W - 28, H - 28), outline=border, width=3)
    y = 92
    for line in lines:
        n = len(line)
        f = font(132 if n <= 5 else 104 if n <= 7 else 80)
        bb = d.textbbox((0, 0), line, font=f)
        d.text(((W - (bb[2] - bb[0])) / 2 - bb[0], y), line, font=f, fill=fg)
        y += (bb[3] - bb[1]) + 36
    if sub:
        f = font(52)
        bb = d.textbbox((0, 0), sub, font=f)
        d.text(((W - (bb[2] - bb[0])) / 2, H - 130), sub, font=f, fill=fg)
    grunge(img, seed)
    tape(img, 30, 14, 120, 34, -8)
    tape(img, W - 150, H - 44, 120, 34, 6)
    img.save(os.path.join(OUT, name), quality=94)
    print("ok", name)


def menu():
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle((8, 8, W - 8, H - 8), fill=(28, 36, 30, 255),
                outline=(92, 64, 40, 255), width=14)
    f = font(78, hand=True)
    bb = d.textbbox((0, 0), "CARDÁPIO", font=f)
    d.text(((W - (bb[2] - bb[0])) / 2, 44), "CARDÁPIO", font=f,
           fill=(238, 232, 210, 255))
    d.line((50, 140, W - 50, 140), fill=(220, 214, 190, 160), width=3)
    items = [("PF do dia", "15"), ("Bife acebolado", "18"),
             ("Frango c/ arroz", "14"), ("Refrigerante", "5"),
             ("Cerveja", "6"), ("Café", "3")]
    f2 = font(40, hand=True)
    y = 180
    for it, price in items:
        d.text((54, y), it, font=f2, fill=(232, 226, 205, 235))
        bb = d.textbbox((0, 0), price, font=f2)
        d.text((W - 60 - (bb[2] - bb[0]), y), price, font=f2,
               fill=(232, 226, 205, 235))
        y += 78
    d.line((50, H - 70, W - 50, H - 70), fill=(220, 214, 190, 160), width=3)
    grunge(img, 77)
    img.save(os.path.join(OUT, "menu_1.png"), quality=94)
    print("ok menu_1.png")


def main():
    os.makedirs(OUT, exist_ok=True)
    poster("poster_1.png", (214, 168, 52, 255), (120, 26, 26, 255),
           (120, 26, 26, 255), ["FESTA", "JUNINA"], "SÁBADO 19H", seed=1)
    poster("poster_2.png", (42, 78, 120, 255), (238, 230, 206, 255),
           (238, 230, 206, 255), ["FORRÓ", "DO ZÉ"], "SEXTA 21H", seed=2)
    poster("poster_3.png", (232, 226, 208, 255), (34, 34, 34, 255),
           (34, 34, 34, 255), ["ALUGA", "SE"], "99712-4480", seed=3)
    poster("poster_4.png", (58, 104, 62, 255), (236, 230, 208, 255),
           (236, 230, 208, 255), ["MUTIRÃO", "SÁBADO"], "8H NA PRAÇA", seed=4)
    poster("poster_5.png", (32, 92, 58, 255), (242, 214, 72, 255),
           (242, 214, 72, 255), ["TIME", "DO ZÉ"], "CAMPEÃO 98", seed=5)
    poster("poster_6.png", (36, 82, 138, 255), (240, 224, 190, 255),
           (240, 224, 190, 255), ["PRAIA", "IPANEMA"], "DOMINGO 10H", seed=6)
    poster("poster_7.png", (150, 42, 34, 255), (240, 228, 200, 255),
           (240, 228, 200, 255), ["SAMBA", "NA LAJE"], "SEXTA 22H", seed=7)
    poster("poster_8.png", (218, 194, 148, 255), (52, 42, 30, 255),
           (52, 42, 30, 255), ["SEU ZÉ", "BEBIDAS"], "GELADA", seed=8)
    menu()


if __name__ == "__main__":
    main()
