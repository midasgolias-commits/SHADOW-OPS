"""Gera a vista diurna vista de dentro das janelas das casas entráveis.

O atlas de janelas pinta o vidro escuro (bom de fora, ruim de dentro). Este
texture é aplicado num quad interno, atrás do caixilho do atlas, para a sala
não parecer um porão com janela preta.

Uso: python tools/favela/make_window_day.py
Saída: assets/maps/favela/tex/window_day.png
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(ROOT, "assets", "maps", "favela", "tex")
S = 512


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def main():
    os.makedirs(OUT, exist_ok=True)
    rnd = random.Random(77)
    img = Image.new("RGB", (S, S), (0, 0, 0))
    d = ImageDraw.Draw(img)
    # céu quente de fim de tarde, claro o suficiente para ler como exterior
    top, bottom = (154, 190, 218), (232, 210, 184)
    for y in range(S):
        t = y / (S - 1)
        d.line([(0, y), (S, y)], fill=lerp(top, bottom, t ** 1.25))
    # nuvens baixas e difusas
    for _ in range(14):
        cx, cy = rnd.uniform(0, S), rnd.uniform(40, 300)
        rx, ry = rnd.uniform(26, 90), rnd.uniform(8, 24)
        for k in range(3):
            d.ellipse([cx - rx + k * 6, cy - ry + k * 3,
                       cx + rx - k * 4, cy + ry - k * 2],
                      fill=lerp((244, 236, 226), (210, 210, 214), rnd.random() * .5))
    # serra distante
    ridge = [(0, 360)]
    for x in range(0, S + 32, 32):
        ridge.append((x, 360 - 26 * math.sin(x * .017) - rnd.uniform(0, 14)))
    ridge += [(S, 430), (0, 430)]
    d.polygon(ridge, fill=(108, 126, 112))
    # casario próximo: massa baixa e dessaturada, sem desenho nítido
    base_y = 432
    x = -20
    while x < S + 40:
        w = rnd.randint(46, 94)
        h = rnd.randint(24, 58)
        top_y = base_y - h
        col = rnd.choice([(150, 142, 128), (138, 130, 118), (160, 150, 136),
                          (128, 120, 110), (145, 132, 116)])
        d.rectangle([x, top_y, x + w, base_y + 46], fill=col)
        d.rectangle([x, top_y, x + w, top_y + 6], fill=(118, 112, 102))
        if rnd.random() < .5:
            tx = x + rnd.randint(8, max(9, w - 22))
            d.rectangle([tx, top_y - 13, tx + 16, top_y], fill=(74, 88, 102))
        for _ in range(rnd.randint(1, 3)):
            wx = x + rnd.randint(8, max(9, w - 20))
            wy = top_y + rnd.randint(10, max(11, h - 10))
            d.rectangle([wx, wy, wx + 9, wy + 12], fill=(62, 64, 62))
        x += w + rnd.randint(4, 16)
    # muro próximo no pé do vidro: dá profundidade e tira o ar de quadro
    d.rectangle([0, 466, S, S], fill=(118, 104, 88))
    d.rectangle([0, 466, S, 474], fill=(142, 128, 110))
    for _ in range(7):
        bx = rnd.uniform(0, S)
        d.rectangle([bx, 480, bx + rnd.uniform(18, 40), 492],
                    fill=(92, 82, 70))
    # palmeira no canto direito, silhueta
    px, py = S - 48, 400
    d.line([(px, py), (px - 2, py - 150)], fill=(66, 78, 54), width=7)
    for a in range(-150, 30, 24):
        ex = px + math.cos(math.radians(a)) * rnd.uniform(54, 84)
        ey = py - 150 + math.sin(math.radians(a)) * rnd.uniform(24, 44)
        d.line([(px, py - 150), (ex, ey)], fill=(58, 82, 52), width=5)
        for k in range(4):
            t = (k + 1) / 5
            fx = px + (ex - px) * t
            fy = py - 150 + (ey - (py - 150)) * t
            d.line([(fx, fy), (fx + rnd.uniform(-9, 9), fy + 16)],
                   fill=(54, 76, 48), width=3)
    # reflexo diagonal do vidro
    overlay = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    for i in range(6):
        y0 = 40 + i * 36
        od.polygon([(0, y0), (S, y0 - 90), (S, y0 - 70), (0, y0 + 20)],
                   fill=(255, 250, 240, 12 + i * 3))
    img = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")
    # sujeira/umidade nas bordas (o quad interno cobre só o vidro)
    edge = Image.new("L", (S, S), 0)
    ed = ImageDraw.Draw(edge)
    for k in range(26):
        ed.rectangle([k, k, S - 1 - k, S - 1 - k], outline=255, width=1)
    edge = edge.filter(ImageFilter.GaussianBlur(18))
    grime = Image.new("RGB", (S, S), (96, 88, 74))
    img = Image.composite(grime, img, edge.point(lambda v: int(v * .28)))
    img = img.filter(ImageFilter.GaussianBlur(3.0))
    img = ImageEnhance.Brightness(img).enhance(.94)
    img = ImageEnhance.Color(img).enhance(.82)
    img.save(os.path.join(OUT, "window_day.png"), quality=95)
    print("ok window_day.png", img.size)


if __name__ == "__main__":
    main()
