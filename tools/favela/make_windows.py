"""Gera o atlas de janelas do mapa FAVELA.

4 variantes em uma imagem 1024x1024 (células 512x512):
  0 = caixilho branco, 2 vidros
  1 = caixilho branco, 4 vidros, grade de ferro
  2 = caixilho verde, veneziana entreaberta
  3 = caixilho de madeira, vidro aberto/escuro

Uso: python tools/favela/make_windows.py
Saída: assets/maps/favela/tex/window_atlas.png
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(ROOT, "assets", "maps", "favela", "tex")
S = 512


def shade(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c[:3])


def cell_frame(d, frame_col, inner, deep=34, bevel=8):
    """Moldura em relevo com sombra interna."""
    x0, y0, x1, y1 = inner
    d.rectangle([x0 - deep, y0 - deep, x1 + deep, y1 + deep], fill=shade(frame_col, .55))
    d.rectangle([x0 - deep + bevel, y0 - deep + bevel, x1 + deep - bevel,
                 y1 + deep - bevel], fill=frame_col)
    d.rectangle([x0 - 3, y0 - 3, x1 + 3, y1 + 3], fill=shade(frame_col, .45))
    d.rectangle(inner, fill=shade(frame_col, .80))


def glass(d, box, base=(24, 34, 40), seed=0):
    rnd = random.Random(seed)
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=base)
    # vidro escuro com gradiente suave; sem pontos/riscos que liam como
    # "starfield" nas janelas de fundo
    top = (44, 58, 68)
    for yy in range(y0, y1):
        t = (yy - y0) / max(1, y1 - y0)
        c = tuple(int(top[i] + (base[i] - top[i]) * t) for i in range(3))
        d.line([(x0, yy), (x1, yy)], fill=c)
    # um único reflexo largo e discreto, com borda suave
    bw = (x1 - x0) * .34
    d.polygon([(x0 + (x1 - x0) * .18, y0 + 6),
               (x0 + (x1 - x0) * .18 + bw, y0 + 6),
               (x0 + (x1 - x0) * .18 + bw - 14, y1 - 8),
               (x0 + (x1 - x0) * .18 - 14, y1 - 8)],
              fill=(34, 47, 56))
    # poeira acumulada só no canto inferior, sem bolinhas pelo vidro
    d.rectangle([x0, y1 - int((y1 - y0) * .10), x1, y1],
                fill=shade(base, 1.18))


def make_cell(kind):
    img = Image.new("RGB", (S, S), (0, 0, 0))
    d = ImageDraw.Draw(img)
    # parede de fundo (aparece só na borda; o quad cobre o vão)
    wall = (150, 128, 108) if kind == 3 else (188, 178, 160)
    d.rectangle([0, 0, S, S], fill=wall)
    # sujeira/umidade na parede
    rnd = random.Random(100 + kind)
    for _ in range(24):
        cx = rnd.uniform(0, S)
        cy = rnd.uniform(0, S)
        r = rnd.uniform(4, 34)
        d.ellipse([cx - r, cy - r, cx + r, cy + r],
                  fill=shade(wall, rnd.uniform(.78, .92)))
    frame = (232, 226, 210) if kind in (0, 1) else (
        (86, 128, 96) if kind == 2 else (128, 92, 58))
    inner = (84, 62, 46) if kind == 3 else (120, 112, 100)
    box = (74, 60, S - 74, S - 64)
    cell_frame(d, frame, box, deep=40, bevel=10)
    gx0, gy0, gx1, gy1 = box[0] + 10, box[1] + 10, box[2] - 10, box[3] - 10
    glass(d, (gx0, gy0, gx1, gy1), seed=kind)
    # divisões
    if kind in (0, 2):
        mid = (gx0 + gx1) // 2
        d.rectangle([mid - 7, gy0, mid + 7, gy1], fill=frame)
        d.rectangle([gx0, (gy0 + gy1) // 2 - 5, gx1, (gy0 + gy1) // 2 + 5],
                    fill=frame)
    elif kind == 1:
        midx = (gx0 + gx1) // 2
        midy = (gy0 + gy1) // 2
        d.rectangle([midx - 6, gy0, midx + 6, gy1], fill=frame)
        d.rectangle([gx0, midy - 5, gx1, midy + 5], fill=frame)
        # grade de ferro
        for i in range(1, 5):
            x = gx0 + (gx1 - gx0) * i / 5
            d.rectangle([x - 4, gy0, x + 4, gy1], fill=(28, 30, 30))
        for j in range(1, 3):
            y = gy0 + (gy1 - gy0) * j / 3
            d.rectangle([gx0, y - 4, gx1, y + 4], fill=(28, 30, 30))
        d.rectangle([gx0, gy0, gx1, gy0 + 5], fill=(24, 26, 26))
    else:
        # madeira: duas folhas, uma entreaberta
        mid = (gx0 + gx1) // 2
        d.rectangle([gx0, gy0, mid - 4, gy1], fill=(116, 80, 48))
        d.rectangle([mid + 4, gy0, gx1, gy1], fill=(96, 64, 38))
        for k in range(6):
            x = gx0 + (mid - gx0) * (k + .5) / 6
            d.line([(x, gy0), (x, gy1)], fill=(84, 56, 32), width=3)
    # veneziana da variante 2: metade de cima fechada
    if kind == 2:
        for y in range(gy0, gy0 + (gy1 - gy0) // 2, 18):
            d.rectangle([gx0, y, gx1, y + 9], fill=(70, 108, 82))
            d.rectangle([gx0, y + 9, gx1, y + 12], fill=(48, 78, 58))
    # sombra de contato no peitoril
    d.rectangle([box[0] - 40, box[3] + 8, box[2] + 40, box[3] + 26],
                fill=(72, 64, 54))
    return img


def main():
    os.makedirs(OUT, exist_ok=True)
    atlas = Image.new("RGB", (S * 2, S * 2), (0, 0, 0))
    for kind in range(4):
        cell = make_cell(kind)
        x, y = (kind % 2) * S, (kind // 2) * S
        atlas.paste(cell, (x, y))
    atlas = atlas.filter(ImageFilter.SMOOTH)
    atlas.save(os.path.join(OUT, "window_atlas.png"), quality=95)
    print("ok window_atlas.png", atlas.size)


if __name__ == "__main__":
    main()
