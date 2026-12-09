"""Gera manchas de umidade/ferrugem (RGBA) para muros de concreto."""
import os
import random
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(ROOT, "assets", "maps", "favela", "tex")
os.makedirs(OUT, exist_ok=True)
S = 512


def streak(name, base, alpha_max, n=26, seed=0):
    rnd = random.Random(seed)
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for i in range(n):
        x = rnd.uniform(-30, S + 30)
        w = rnd.uniform(4, 34)
        top = rnd.uniform(-20, S * .55)
        ln = rnd.uniform(S * .35, S * 1.25)
        a = int(alpha_max * rnd.uniform(.25, 1.0))
        col = (base[0] + rnd.randint(-12, 12),
               base[1] + rnd.randint(-12, 12),
               base[2] + rnd.randint(-12, 12), a)
        # mancha principal irregular
        pts = []
        steps = 9
        for k in range(steps + 1):
            t = k / steps
            xx = x + math.sin(t * 6 + i) * w * .35 + rnd.uniform(-w * .18, w * .18)
            yy = top + ln * t
            pts.append((xx, yy))
        for k in range(steps, -1, -1):
            t = k / steps
            xx = x + w + math.sin(t * 5 + i + 2) * w * .35 + rnd.uniform(-w * .18, w * .18)
            yy = top + ln * t
            pts.append((xx, yy))
        d.polygon(pts, fill=col)
        # escorrido fino
        if rnd.random() < .7:
            xx = x + rnd.uniform(0, w)
            d.line([(xx, top), (xx + rnd.uniform(-8, 8), top + ln * rnd.uniform(.6, 1.3))],
                   fill=(col[0], col[1], col[2], int(a * .8)), width=rnd.randint(1, 4))
    img = img.filter(ImageFilter.GaussianBlur(2.2))
    # bordas suaves
    img.save(os.path.join(OUT, name), quality=92)


import math  # noqa: E402

streak("stain_dark.png", (38, 38, 36), 125, n=28, seed=3)
streak("stain_green.png", (34, 44, 30), 62, n=16, seed=7)
streak("stain_rust.png", (92, 54, 30), 105, n=16, seed=11)
print("manchas geradas em", OUT)
