"""Recortes de prova do feedback J (hitmarker e decal), sem tocar nos PNGs originais.

Uso: python tools/favela/feedback_crops.py
Saída: renders/favela/feedback_J/crops/*.png
"""
import os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
SRC = os.path.join(ROOT, "renders", "favela", "feedback_J")
OUT = os.path.join(SRC, "crops")
os.makedirs(OUT, exist_ok=True)


def crop(name, box, scale=3):
    im = Image.open(os.path.join(SRC, name)).convert("RGB")
    w, h = im.size
    x0, y0, x1, y1 = box
    # centro da tela em 1600x900
    cx, cy = w // 2, h // 2
    x0, x1 = cx + x0, cx + x1
    y0, y1 = cy + y0, cy + y1
    c = im.crop((x0, y0, x1, y1))
    c = c.resize((c.width * scale, c.height * scale), Image.NEAREST)
    dst = os.path.join(OUT, os.path.splitext(name)[0] + "_crop.png")
    c.save(dst)
    print("ok", dst, c.size)


# 260x260 em volta do centro (X do hitmarker no peito do bot)
crop("fb_4_hitmarker.png", (-130, -130, 130, 130), 3)
# 220x220 em volta do centro (3 decals na parede)
crop("fb_5_decal.png", (-110, -110, 110, 110), 3)
