"""Gera um atlas 2x2 de portas de casa de fundo (4 variantes).

As casas de fundo usavam 4 caixas por porta (folha, 2 batentes, verga),
~48 tris x 291 casas. Com o atlas, a porta vira 1 quad (2 tris) e o atlas
inteiro e 1 draw call.
"""
import json
import os
import random

from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
TEX = os.path.join(ROOT, "assets", "maps", "favela", "tex")

S = 512
ATLAS = Image.new("RGBA", (S * 2, S * 2), (0, 0, 0, 0))


def shade(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c[:3]) + (255,)


def draw_door(d, x, y, kind, rnd):
    # moldura externa (batente + verga) com 18 cm de espessura aparente
    if kind == 0:
        frame, door, panel = (92, 70, 48), (116, 82, 52), (138, 101, 64)
    elif kind == 1:
        frame, door, panel = (52, 78, 62), (60, 96, 76), (78, 116, 92)
    elif kind == 2:
        frame, door, panel = (48, 66, 92), (58, 82, 112), (76, 104, 136)
    else:
        frame, door, panel = (86, 88, 84), (104, 106, 100), (122, 124, 116)

    w, h = 300, 440
    x0, y0 = x + (S - w) // 2, y + S - h - 8
    x1, y1 = x0 + w, y0 + h
    # fundo transparente; a parede aparece em volta
    d.rectangle([x0 - 16, y0 - 20, x1 + 16, y1 + 8], fill=frame + (255,))
    # sombra da moldura
    d.rectangle([x0 - 6, y0 - 8, x1 + 6, y1 + 4], fill=shade(frame, .72))
    # folha
    d.rectangle([x0, y0, x1, y1], fill=door + (255,))
    # almofadas / paineis
    if kind == 3:
        # chapa ondulada: listras verticais
        for i in range(12):
            xx = x0 + 8 + i * (w - 16) / 12
            d.rectangle([xx, y0 + 8, xx + (w - 16) / 24, y1 - 8],
                        fill=shade(door, .82 if i % 2 else 1.05))
    else:
        for py in (y0 + 18, y0 + 160, y0 + 300):
            d.rectangle([x0 + 26, py, x1 - 26, py + 112],
                        outline=shade(panel, .78), width=5,
                        fill=shade(panel, .92))
            d.rectangle([x0 + 36, py + 10, x1 - 36, py + 102],
                        outline=shade(panel, 1.06), width=2)
    # maçaneta e fechadura
    hx, hy = x1 - 38, y0 + h * .52
    d.ellipse([hx - 9, hy - 9, hx + 9, hy + 9], fill=(196, 168, 96, 255))
    d.rectangle([hx - 3, hy + 8, hx + 3, hy + 22], fill=(120, 104, 66, 255))
    # dobradiças
    for hy2 in (y0 + 40, y1 - 50):
        d.rectangle([x0 - 2, hy2, x0 + 16, hy2 + 14], fill=(70, 62, 52, 255))
    # sujeira no pé e nas bordas
    for _ in range(26):
        sx = rnd.uniform(x0, x1)
        sy = rnd.uniform(y1 - 90, y1)
        rr = rnd.uniform(2, 14)
        d.ellipse([sx - rr, sy - rr * .5, sx + rr, sy + rr * .5],
                  fill=(40, 34, 26, rnd.randint(20, 70)))
    # faixa de umidade
    d.rectangle([x0, y1 - 26, x1, y1], fill=(32, 30, 22, 90))
    # arranhões
    for _ in range(8):
        ax = rnd.uniform(x0 + 10, x1 - 10)
        ay = rnd.uniform(y0 + 20, y1 - 40)
        d.line([ax, ay, ax + rnd.uniform(-8, 8), ay + rnd.uniform(6, 26)],
               fill=(30, 26, 20, 60), width=1)


rnd = random.Random(9090)
for i in range(4):
    col, row = i % 2, i // 2
    draw_door(ImageDraw.Draw(ATLAS), col * S, row * S, i, rnd)

# leve desfoque só para tirar o aspecto vetorial
ATLAS = ATLAS.filter(ImageFilter.GaussianBlur(.4))
out_png = os.path.join(TEX, "door_atlas.png")
out_json = os.path.join(TEX, "door_atlas.json")
ATLAS.save(out_png, optimize=True)

rects = {}
for i in range(4):
    col, row = i % 2, i // 2
    rects[f"door_bg_{i + 1}"] = [
        round(col * .5 + .002, 6),
        round(1 - (row + 1) * .5 + .002, 6),
        round((col + 1) * .5 - .002, 6),
        round(1 - row * .5 - .002, 6),
    ]
with open(out_json, "w", encoding="utf-8") as f:
    json.dump(rects, f, indent=1)
print("door atlas", out_png, ATLAS.size, "tiles", len(rects))
