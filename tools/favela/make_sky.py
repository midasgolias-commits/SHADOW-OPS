"""Gera o céu equiretangular da Favela (encoberto frio, com volume).

A J tinha cúmulos desenhados como bolhas de elipse; mesmo com blur o olho lia
os círculos e a base chapada (J-04). A K monta cada nuvem como UMA máscara
(união de puffs), dissolve a borda e aplica cor por altura; a base se dissolve
na bruma em vez de cortar uma linha reta. Três camadas: véu alto, deck médio
e banco do horizonte. Sem blur global no céu.

Uso: python tools/favela/make_sky.py
Saída:
  assets/maps/favela/tex/sky_pano4.jpg            (2:1, Blender/jogo)
  assets/maps/favela/tex/sky_pano4_seamless.jpg   (cópia 2:1 sem emenda)
  assets/maps/favela/tex/sky_pano_game.jpg        (2048x1024, Three.js)
"""
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "assets", "maps", "favela", "tex")
W, H = 4096, 2048


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def gradient(img):
    d = ImageDraw.Draw(img)
    # céu encoberto: azul-acinzentado no zênite e bruma clara no horizonte
    stops = [
        (0.00, (86, 112, 142)),
        (0.14, (96, 122, 152)),
        (0.28, (112, 138, 168)),
        (0.38, (130, 154, 182)),
        (0.44, (156, 176, 198)),
        (0.475, (182, 198, 214)),
        (0.500, (204, 214, 224)),
        (0.520, (216, 222, 226)),
        (0.560, (188, 196, 202)),
        (0.640, (142, 148, 152)),
        (1.000, (88, 88, 88)),
    ]
    for y in range(H):
        t = y / (H - 1)
        c = stops[-1][1]
        for i in range(len(stops) - 1):
            t0, c0 = stops[i]
            t1, c1 = stops[i + 1]
            if t0 <= t <= t1:
                k = (t - t0) / max(1e-6, t1 - t0)
                c = lerp(c0, c1, k)
                break
        d.line((0, y, W, y), fill=c)


def cloud_cluster(rnd, scale, flat, top_col, base_col, opacity):
    """Um cúmulo em camada própria: máscara única + sombreamento vertical."""
    w = int(scale * 6.4)
    h = int(scale * 3.2)
    base = int(h * .70)
    mask = Image.new("L", (w, h), 0)
    md = ImageDraw.Draw(mask)
    cx = w / 2

    # base: elipses com o fundo apoiado na mesma linha -> base plana
    for _ in range(rnd.randint(6, 10)):
        ox = rnd.uniform(-.95, .95) * scale
        r = rnd.uniform(.26, .42) * scale
        md.ellipse((cx + ox - r * 1.55, base - r * 1.30,
                    cx + ox + r * 1.55, base + r * .10), fill=255)
    # corpo: puffs sobem e se espalham, sem formar arco de bolas
    peak = rnd.uniform(-.35, .35) * scale
    for _ in range(rnd.randint(16, 22)):
        ox = rnd.gauss(0, .64) * scale + peak * .35
        oy = -abs(rnd.gauss(.48, .28)) * scale * flat
        r = rnd.uniform(.28, .55) * scale
        md.ellipse((cx + ox - r * 1.35, base + oy - r,
                    cx + ox + r * 1.35, base + oy + r), fill=255)
    # topo: puffs menores, encostados no corpo e puxados para um lado
    for _ in range(rnd.randint(8, 12)):
        ox = peak + rnd.gauss(0, .38) * scale
        oy = -rnd.uniform(.60, 1.22) * scale * flat
        r = rnd.uniform(.18, .34) * scale
        md.ellipse((cx + ox - r * 1.25, base + oy - r * .95,
                    cx + ox + r * 1.25, base + oy + r * .95), fill=255)

    # borda dissolvida (só na máscara; nada de blur global no céu inteiro)
    mask = mask.filter(ImageFilter.GaussianBlur(max(2.0, scale * .045)))
    # base: em vez de corte reto, a nuvem se dissolve na bruma em 15-25 px
    px = mask.load()
    fade = max(5, int(scale * .16))
    for y in range(base, min(h, base + fade)):
        k = (1.0 - (y - base) / fade) ** 1.6
        for x in range(w):
            px[x, y] = int(px[x, y] * k)
    for y in range(base + fade, h):
        for x in range(w):
            px[x, y] = 0

    # cor por altura: topo iluminado, base azulada
    grad = Image.new("RGBA", (w, h))
    gd = ImageDraw.Draw(grad)
    for y in range(h):
        t = min(1.0, max(0.0, y / max(1, base)))
        c = tuple(int(top_col[i] + (base_col[i] - top_col[i]) * (t ** .8))
                  for i in range(3))
        gd.line((0, y, w, y), fill=c + (255,))
    a = int(255 * opacity)
    grad.putalpha(mask.point(lambda v: v * a // 255))
    return grad


def clouds(img, rnd):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    def paste_wrap(cl, cx, cy):
        x = int(cx - cl.width / 2)
        y = int(cy - cl.height * .70)
        layer.alpha_composite(cl, (x, y))
        if x < 0:                       # emenda horizontal: cópia do outro lado
            layer.alpha_composite(cl, (x + W, y))
        elif x + cl.width > W:
            layer.alpha_composite(cl, (x - W, y))

    # véu alto: manchas enormes e quase transparentes que unem o deck
    for _ in range(10):
        sc = rnd.uniform(240, 430)
        cl = cloud_cluster(rnd, sc, flat=rnd.uniform(.5, .75),
                           top_col=(244, 247, 250), base_col=(206, 214, 224),
                           opacity=rnd.uniform(.08, .13))
        paste_wrap(cl, rnd.uniform(0, W), rnd.uniform(H * .26, H * .33))

    # cirros: riscos finos, quase transparentes
    cir = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cd = ImageDraw.Draw(cir)
    for _ in range(26):
        cx = rnd.uniform(0, W); cy = rnd.uniform(H * .08, H * .28)
        rw = rnd.uniform(150, 460); rh = rnd.uniform(3, 10)
        a = rnd.randint(4, 9)
        for ox in (-W, 0, W):
            cd.ellipse((cx + ox - rw, cy - rh, cx + ox + rw, cy + rh),
                       fill=(246, 249, 252, a))
    layer = Image.alpha_composite(layer, cir)

    # deck médio: nuvens altas, para as vistas do mirante e aéreas
    for _ in range(14):
        sc = rnd.uniform(80, 150)
        cl = cloud_cluster(rnd, sc, flat=rnd.uniform(.55, .80),
                           top_col=(250, 252, 253), base_col=(196, 208, 223),
                           opacity=rnd.uniform(.56, .70))
        paste_wrap(cl, rnd.uniform(0, W), rnd.uniform(H * .370, H * .405))

    # deck principal: base entre 12° e 15° de elevação (y .420-.445),
    # corpo da nuvem descendo até ~8°: é o que aparece acima dos telhados.
    for _ in range(26):
        sc = rnd.uniform(62, 105)
        cl = cloud_cluster(rnd, sc, flat=rnd.uniform(.55, .78),
                           top_col=(253, 254, 254), base_col=(176, 191, 208),
                           opacity=rnd.uniform(.88, .97))
        paste_wrap(cl, rnd.uniform(0, W), rnd.uniform(H * .420, H * .445))

    # banco do horizonte: toca os telhados e some atrás das casas (3°-7°)
    for _ in range(38):
        sc = rnd.uniform(52, 92)
        cl = cloud_cluster(rnd, sc, flat=rnd.uniform(.45, .62),
                           top_col=(250, 252, 253), base_col=(168, 184, 203),
                           opacity=rnd.uniform(.90, .98))
        paste_wrap(cl, rnd.uniform(0, W), rnd.uniform(H * .466, H * .482))

    return Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB")


def sun_glow(img):
    # halo curto e muito discreto: sem disco (o ponto bege aparecia no pano)
    mask = Image.new("L", (W, H), 0)
    gd = ImageDraw.Draw(mask)
    cx, cy = int(W * .62), int(H * .402)
    for r in range(560, 0, -12):
        k = 1.0 - r / 560.0
        a = int(16 * (k ** 2.6))
        gd.ellipse((cx - r, cy - int(r * .55), cx + r, cy + int(r * .55)),
                   fill=a)
    glow = Image.new("RGB", (W, H), (255, 238, 214))
    return Image.composite(glow, img, mask.point(lambda v: int(v * .55)))


def haze(img):
    # véu frio perto do horizonte: é a bruma que faz o morro recuar
    veil = Image.new("RGB", (W, H), (206, 216, 224))
    mask = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(mask)
    for y in range(H):
        t = y / (H - 1)
        if t < .40:
            a = 0
        elif t < .50:
            a = int(10 * (t - .40) / .10)
        elif t < .63:
            a = int(10 * (1.0 - (t - .50) / .13))
        else:
            a = 0
        md.line((0, y, W, y), fill=a)
    return Image.composite(veil, img, mask)


def main():
    os.makedirs(OUT, exist_ok=True)
    rnd = random.Random(19)
    img = Image.new("RGB", (W, H))
    gradient(img)
    img = clouds(img, rnd)
    img = sun_glow(img)
    img = haze(img)

    # ruído fino para evitar banding
    px = img.load()
    for _ in range(220000):
        x, y = rnd.randrange(W), rnd.randrange(H)
        r, g, b = px[x, y]
        n = rnd.randint(-4, 4)
        px[x, y] = (max(0, min(255, r + n)), max(0, min(255, g + n)),
                    max(0, min(255, b + n)))

    img.save(os.path.join(OUT, "sky_pano4.jpg"), quality=92)
    # o Blender usa a versão "seamless": agora é o próprio 2:1 sem emenda
    # (o espelhamento 4:1 esticava as nuvens e não batia com o jogo).
    img.save(os.path.join(OUT, "sky_pano4_seamless.jpg"), quality=92,
             subsampling=1)
    img.resize((2048, 1024), Image.LANCZOS).save(
        os.path.join(OUT, "sky_pano_game.jpg"), quality=90)
    print("ok sky_pano4.jpg + seamless + game", img.size)


if __name__ == "__main__":
    main()
