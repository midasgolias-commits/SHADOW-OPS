"""Gera texturas de tecido e tapete para os interiores (PIL).

Uso:
  python tools/favela/make_fabric.py

Saída em assets/maps/favela/tex:
  fabric_weave.png  (cinza, multiplicada por tint no material)
  rug_pattern.png   (tapete gasto vermelho/creme)
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(ROOT, "assets", "maps", "favela", "tex")
S = 512


def weave():
    rnd = random.Random(7)
    img = Image.new("RGB", (S, S), (150, 150, 150))
    px = img.load()
    for y in range(S):
        for x in range(S):
            # trama fina + ruído de fibra
            warp = math.sin(x * math.pi / 2.0) * 10
            weft = math.sin(y * math.pi / 2.0) * 10
            n = rnd.uniform(-14, 14)
            v = 150 + warp * .5 + weft * .5 + n
            px[x, y] = (int(v), int(v * .99), int(v * .97))
    img = img.filter(ImageFilter.GaussianBlur(.35))
    # manchas de uso
    d = ImageDraw.Draw(img, "RGBA")
    for _ in range(26):
        cx, cy = rnd.randrange(S), rnd.randrange(S)
        r = rnd.randrange(10, 60)
        d.ellipse([cx - r, cy - r, cx + r, cy + r],
                  fill=(70, 66, 60, rnd.randrange(4, 12)))
    img.save(os.path.join(OUT, "fabric_weave.png"))


def rug():
    rnd = random.Random(11)
    img = Image.new("RGB", (S, S), (94, 34, 28))
    d = ImageDraw.Draw(img)
    # faixas e losangos simples, estilo tapete de feira
    for i in range(7):
        y = 18 + i * 72
        d.rectangle([0, y, S, y + 9], fill=(176, 148, 104))
        d.rectangle([0, y + 9, S, y + 13], fill=(52, 22, 20))
    for i in range(4):
        cx = 64 + i * 128
        for j in range(4):
            cy = 46 + j * 140
            r = 34
            d.polygon([(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)],
                      outline=(190, 166, 120), width=5)
            d.polygon([(cx, cy - r + 10), (cx + r - 10, cy),
                       (cx, cy + r - 10), (cx - r + 10, cy)],
                      outline=(40, 16, 14), width=3)
    # desgaste
    for _ in range(1800):
        x, y = rnd.randrange(S), rnd.randrange(S)
        r = rnd.randrange(0, 3)
        c = rnd.choice([(60, 24, 20), (120, 60, 48), (150, 120, 90)])
        d.ellipse([x - r, y - r, x + r, y + r], fill=c)
    img = img.filter(ImageFilter.GaussianBlur(.4))
    img.save(os.path.join(OUT, "rug_pattern.png"))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    weave()
    rug()
    print("ok fabric_weave.png rug_pattern.png")
