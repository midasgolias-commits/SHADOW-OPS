"""Gera os gradientes de serra usados nos billboards de fundo.

As montanhas do mapa sao placas verticais; com cor lisa elas liam como
parede. Aqui geramos um gradiente vertical (mata escura na base, neblina
no topo) com riscos de arvore, para ler como encosta distante.
"""
import os
import random

from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "assets", "maps", "favela", "tex")
os.makedirs(OUT, exist_ok=True)


def lerp(a, b, t):
    return a + (b - a) * t


def sample(stops, t):
    for i in range(len(stops) - 1):
        t0, c0 = stops[i]
        t1, c1 = stops[i + 1]
        if t0 <= t <= t1:
            k = (t - t0) / max(1e-6, t1 - t0)
            return tuple(int(lerp(c0[j], c1[j], k)) for j in range(3))
    return stops[-1][1]


def build(name, stops, seed, trees, tree_dark, haze):
    W, H = 512, 256
    rnd = random.Random(seed)
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = 1.0 - y / (H - 1)          # 0 na base, 1 no topo
        d.line([(0, y), (W, y)], fill=sample(stops, t))
    # riscos verticais: mata/arbustos na metade de baixo
    for _ in range(trees):
        x = rnd.randrange(W)
        h = rnd.randint(10, 78)
        w = rnd.randint(1, 3)
        y1 = H - rnd.randint(0, int(H * 0.42))
        y0 = max(0, y1 - h)
        t = 1.0 - ((y0 + y1) / 2) / (H - 1)
        bg = sample(stops, t)
        k = rnd.uniform(.35, .75)
        col = tuple(int(lerp(bg[j], tree_dark[j], k)) for j in range(3))
        d.rectangle([x, y0, x + w, y1], fill=col)
    # faixas de neblina horizontais
    for _ in range(4):
        yy = rnd.randint(int(H * .15), int(H * .55))
        a = rnd.uniform(.06, .14)
        col = tuple(int(lerp(c, haze[j], a)) for j, c in enumerate(sample(stops, 1 - yy / (H - 1))))
        d.rectangle([0, yy, W, yy + rnd.randint(2, 8)], fill=col)
    img = img.filter(ImageFilter.GaussianBlur(1.1))
    img.save(os.path.join(OUT, name))
    print("serra ok:", name)


# base escura -> mata -> pedra -> neblina (sem topo branco de neve)
build("mountain_near.png", [
    (0.00, (10, 16, 8)),
    (0.30, (22, 32, 18)),
    (0.58, (36, 47, 30)),
    (0.82, (54, 64, 48)),
    (1.00, (72, 82, 72)),
], seed=31, trees=220, tree_dark=(8, 13, 8), haze=(88, 96, 90))

build("mountain_far.png", [
    (0.00, (46, 60, 56)),
    (0.35, (62, 76, 72)),
    (0.68, (80, 94, 92)),
    (1.00, (98, 110, 110)),
], seed=32, trees=120, tree_dark=(42, 54, 50), haze=(108, 120, 120))

# serra leste: verde de mata, sem o topo branco que parecia neve no mirante
build("mountain_east.png", [
    (0.00, (14, 24, 17)),
    (0.32, (24, 40, 29)),
    (0.62, (40, 60, 47)),
    (0.84, (56, 80, 60)),
    (1.00, (76, 98, 80)),
], seed=33, trees=180, tree_dark=(10, 19, 13), haze=(92, 112, 96))
