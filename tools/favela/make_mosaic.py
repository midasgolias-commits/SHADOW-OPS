"""Gera mosaico português (pedra branca/preta) para as escadarias do beco.

Padrão de ondas finas, como o calçamento do vídeo de referência: base clara,
faixas pretas estreitas e frequentes, com pedras pequenas e sujeira.

Uso: python tools/favela/make_mosaic.py
Saída: assets/maps/favela/tex/mosaic_wave.png
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "assets", "maps", "favela", "tex")
S = 1024
STONE = 18


def stone(d, x, y, rnd, base, jitter=12):
    jx, jy = rnd.randint(-2, 2), rnd.randint(-2, 2)
    w = STONE - rnd.randint(2, 4)
    h = STONE - rnd.randint(2, 4)
    t = rnd.randint(-jitter, jitter)
    col = tuple(max(0, min(255, c + t)) for c in base)
    d.rounded_rectangle((x + jx, y + jy, x + jx + w, y + jy + h),
                        radius=4, fill=col)


def stair_strip():
    """Faixa de mosaico que sobe a escada inteira (1,2 x 4,8 m).

    Duas ondas grossas correm no sentido do comprimento (V) e uma borda
    escura fecha a faixa. Cada degrau recebe uma fatia vertical; o desenho
    continua de um degrau para o outro sem virar código de barras.
    """
    w, h = 256, 1360
    rnd = random.Random(77)
    img = Image.new("RGB", (w, h), (150, 147, 138))
    d = ImageDraw.Draw(img)
    # pedrinhas claras, grid irregular e juntas pouco contrastadas
    step = 12
    for gy in range(-step, h + step, step):
        for gx in range(-step, w + step, step):
            jx, jy = rnd.randint(-3, 3), rnd.randint(-3, 3)
            rw = step - rnd.randint(1, 3)
            rh = step - rnd.randint(1, 3)
            t = rnd.randint(-10, 10)
            col = (max(0, min(255, 190 + t)),
                   max(0, min(255, 186 + t)),
                   max(0, min(255, 177 + t)))
            d.rounded_rectangle((gx + jx, gy + jy, gx + jx + rw, gy + jy + rh),
                                radius=4, fill=col)
    # duas ondas grossas, quase paralelas
    for k, center in enumerate((74, 182)):
        band = 11
        top, bot = [], []
        for y in range(-4, h + 5, 3):
            phase = y / h * 2 * math.pi * 1.5
            x = center + 30 * math.sin(phase + .4 + k * .5) \
                + 4.0 * math.sin(y / h * 2 * math.pi * 6.0 + k)
            top.append((x, y))
            bot.append((x + band, y))
        d.polygon(top + bot[::-1], fill=(70, 72, 74))
    # poucas pedras escuras soltas, quebradas pelo desgaste
    for _ in range(40):
        gx = rnd.randrange(14, w - 18)
        gy = rnd.randrange(0, h - 10)
        g = rnd.randint(78, 116)
        d.rounded_rectangle((gx, gy, gx + rnd.randint(4, 9),
                             gy + rnd.randint(4, 9)),
                            radius=3, fill=(g, g, g - 3))
    img = img.filter(ImageFilter.GaussianBlur(0.30))
    img.save(os.path.join(OUT, "mosaic_strip.png"), quality=94)


def main():
    os.makedirs(OUT, exist_ok=True)
    rnd = random.Random(43)
    img = Image.new("RGB", (S, S), (120, 116, 108))
    d = ImageDraw.Draw(img)

    # fundo de pedras claras com junta escura
    for gy in range(-STONE, S + STONE, STONE):
        for gx in range(-STONE, S + STONE, STONE):
            stone(d, gx, gy, rnd, (208, 203, 193), 10)

    # quatro faixas onduladas finas, em pedra escura (não preto de cabo)
    bands = (128, 384, 640, 896)
    for k, center in enumerate(bands):
        amp = 90 if k % 2 == 0 else -90
        top, bot = [], []
        for x in range(0, S + 1, 4):
            y = center + amp * math.sin(x / S * 2 * math.pi)
            top.append((x, y - 5))
            bot.append((x, y + 5))
        d.polygon(top + bot[::-1], fill=(58, 62, 66))

    # pedras pretas soltas, quebradas pelo desgaste
    for _ in range(24):
        gx = rnd.randrange(-STONE, S, STONE)
        gy = rnd.randrange(-STONE, S, STONE)
        stone(d, gx, gy, rnd, (32, 32, 34), 8)

    # pedras cinzas gastas
    for _ in range(60):
        gx = rnd.randrange(-STONE, S, STONE)
        gy = rnd.randrange(-STONE, S, STONE)
        g = rnd.randint(150, 188)
        stone(d, gx, gy, rnd, (g, g, g - 5), 8)

    # sujeira, limo e umidade
    dirt = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    dd = ImageDraw.Draw(dirt)
    for _ in range(1600):
        x, y = rnd.randrange(S), rnd.randrange(S)
        r = rnd.randint(2, 20)
        col = (34, 40, 28) if rnd.random() < .45 else (26, 24, 22)
        dd.ellipse((x, y, x + r, y + r), fill=col + (rnd.randint(4, 22),))
    img = Image.alpha_composite(img.convert("RGBA"), dirt)
    img = img.filter(ImageFilter.GaussianBlur(0.45)).convert("RGB")
    img.save(os.path.join(OUT, "mosaic_wave.png"), quality=94)
    stair_strip()
    print("ok mosaic_wave.png", img.size, "+ mosaic_strip.png")


if __name__ == "__main__":
    main()
