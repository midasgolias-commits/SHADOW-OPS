"""Gera superfícies que faltavam: bloquetes de rua, azulejo e lona.

Tudo é CC0 (gerado por nós). As texturas são pensadas para repetir em
tamanhos reais conhecidos:
  paver_*  -> 2,00 m por repetição (bloquete 0,25 x 0,125 m)
  tile_*   -> 1,00 m por repetição (azulejo 0,20 x 0,20 m)
  tarp_*   -> 2,00 m por repetição
"""
import os, math, random
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "assets", "maps", "favela", "tex")
os.makedirs(OUT, exist_ok=True)


def clamp(v):
    return 0 if v < 0 else (255 if v > 255 else int(v))


def normal_from_height(h, strength=2.4):
    """h: PIL 'L' 512x512 -> normal map RGB."""
    W, H = h.size
    px = h.load()
    out = Image.new("RGB", (W, H))
    o = out.load()
    for y in range(H):
        ym = (y - 1) % H
        yp = (y + 1) % H
        for x in range(W):
            xm = (x - 1) % W
            xp = (x + 1) % W
            dx = (px[xp, y] - px[xm, y]) / 255.0
            dy = (px[x, yp] - px[x, ym]) / 255.0
            nx = -dx * strength
            ny = -dy * strength
            nz = 1.0
            ln = math.sqrt(nx * nx + ny * ny + nz * nz)
            o[x, y] = (clamp((nx / ln * .5 + .5) * 255),
                       clamp((ny / ln * .5 + .5) * 255),
                       clamp((nz / ln * .5 + .5) * 255))
    return out


def make_pavers(name, base, joint, dirt_amount=0.0, broken=0.03, seed=1):
    rnd = random.Random(seed)
    S = 1024
    img = Image.new("RGB", (S, S), tuple(int(c * 255) for c in joint))
    d = ImageDraw.Draw(img)
    cols, rows = 8, 16
    pw, ph = S // cols, S // rows
    j = 5
    for r in range(rows):
        off = (pw // 2) if r % 2 else 0
        for c in range(-1, cols + 1):
            x = c * pw + off
            y = r * ph
            # cor do bloquete
            v = rnd.uniform(-0.055, 0.055)
            tint = rnd.uniform(-0.02, 0.02)
            col = (clamp((base[0] + v + tint) * 255),
                   clamp((base[1] + v) * 255),
                   clamp((base[2] + v - tint) * 255))
            if rnd.random() < broken:
                col = (clamp(col[0] * .55), clamp(col[1] * .5), clamp(col[2] * .45))
            d.rectangle((x + j, y + j, x + pw - j, y + ph - j), fill=col)
            # bisel claro no topo e escuro embaixo
            d.line((x + j, y + j, x + pw - j, y + j), fill=tuple(clamp(c * 1.12) for c in col), width=2)
            d.line((x + j, y + ph - j, x + pw - j, y + ph - j), fill=tuple(clamp(c * .72) for c in col), width=2)
            # manchas
            for _ in range(rnd.randint(0, 3)):
                sx = rnd.randint(x + j, x + pw - j - 4)
                sy = rnd.randint(y + j, y + ph - j - 4)
                sw = rnd.randint(2, 14)
                sh = rnd.randint(1, 6)
                a = rnd.randint(20, 60)
                ov = Image.new("RGBA", (sw, sh), (rnd.randint(30, 80), rnd.randint(30, 70), rnd.randint(25, 60), a))
                img.paste(ov, (sx, sy), ov)
    # sujeira geral (manchas pequenas e transparentes)
    if dirt_amount > 0:
        for _ in range(int(120 * dirt_amount)):
            x = rnd.randint(0, S - 1); y = rnd.randint(0, S - 1)
            r = rnd.randint(4, 26)
            a = rnd.randint(8, 22)
            ov = Image.new("RGB", (r * 2, r * 2), (60, 44, 28))
            mask = Image.new("L", (r * 2, r * 2), 0)
            ImageDraw.Draw(mask).ellipse((0, 0, r * 2, r * 2), fill=a)
            img.paste(ov, (x - r, y - r), mask)
        # poeira fina
        for _ in range(2200):
            x = rnd.randint(0, S - 1); y = rnd.randint(0, S - 1)
            a = rnd.randint(4, 16)
            d.point((x, y), fill=(clamp(90 + a), clamp(78 + a), clamp(60 + a)))
    # rachaduras
    for _ in range(10):
        x = rnd.randint(0, S); y = rnd.randint(0, S)
        pts = [(x, y)]
        for k in range(rnd.randint(3, 8)):
            x += rnd.randint(-30, 30); y += rnd.randint(-20, 20)
            pts.append((x, y))
        d.line(pts, fill=(45, 43, 40), width=rnd.randint(1, 2))
    img = img.filter(ImageFilter.GaussianBlur(0.35))
    img.save(os.path.join(OUT, name + "_diffuse.jpg"), quality=92)

    # height / normal em 512
    small = img.convert("L").resize((512, 512), Image.LANCZOS)
    # realça juntas e biséis
    small = small.filter(ImageFilter.UnsharpMask(radius=2, percent=120, threshold=2))
    normal_from_height(small).save(os.path.join(OUT, name + "_normal.jpg"), quality=92)


def make_tile(name, base, grout, size_px=512, n=5, seed=2):
    rnd = random.Random(seed)
    S = size_px
    img = Image.new("RGB", (S, S), tuple(int(c * 255) for c in grout))
    d = ImageDraw.Draw(img)
    step = S // n
    g = 3
    for r in range(n):
        for c in range(n):
            x, y = c * step, r * step
            v = rnd.uniform(-0.035, 0.035)
            col = (clamp((base[0] + v) * 255), clamp((base[1] + v) * 255), clamp((base[2] + v) * 255))
            d.rectangle((x + g, y + g, x + step - g, y + step - g), fill=col)
            # brilho do esmalte
            d.line((x + g + 2, y + g + 2, x + step - g - 2, y + g + 2),
                   fill=tuple(clamp(c * 1.1) for c in col), width=1)
            d.line((x + g + 2, y + step - g - 2, x + step - g - 2, y + step - g - 2),
                   fill=tuple(clamp(c * .85) for c in col), width=1)
            # manchas/rachaduras
            if rnd.random() < .18:
                sx = rnd.randint(x + g, x + step - g - 8)
                sy = rnd.randint(y + g, y + step - g - 8)
                d.line((sx, sy, sx + rnd.randint(4, 18), sy + rnd.randint(-8, 8)),
                       fill=tuple(clamp(c * .65) for c in col), width=1)
    # rejunte sujo
    for _ in range(120):
        x = rnd.randint(0, S); y = rnd.randint(0, S)
        d.point((x, y), fill=(70, 68, 62))
    img = img.filter(ImageFilter.GaussianBlur(0.25))
    img.save(os.path.join(OUT, name + "_diffuse.jpg"), quality=92)
    normal_from_height(img.convert("L").resize((512, 512)), strength=1.2).save(
        os.path.join(OUT, name + "_normal.jpg"), quality=92)


def make_tarp(name, base, seed=3):
    rnd = random.Random(seed)
    S = 512
    img = Image.new("RGB", (S, S), tuple(int(c * 255) for c in base))
    d = ImageDraw.Draw(img)
    # dobras diagonais
    for i in range(24):
        x = rnd.randint(-S, S)
        w = rnd.randint(6, 40)
        a = rnd.randint(8, 26)
        col = (clamp(base[0] + a), clamp(base[1] + a), clamp(base[2] + a))
        d.line((x, 0, x + rnd.randint(-120, 120), S), fill=col, width=w)
    # vincos escuros
    for i in range(18):
        x = rnd.randint(0, S)
        y = rnd.randint(0, S)
        pts = [(x, y)]
        for k in range(5):
            x += rnd.randint(-50, 50); y += rnd.randint(30, 80)
            pts.append((x, y))
        d.line(pts, fill=(clamp(base[0] * .72), clamp(base[1] * .72), clamp(base[2] * .72)),
               width=rnd.randint(1, 4))
    # brilho plástico
    for _ in range(300):
        x = rnd.randint(0, S); y = rnd.randint(0, S)
        a = rnd.randint(10, 30)
        d.point((x, y), fill=(clamp(base[0] + a), clamp(base[1] + a), clamp(base[2] + a)))
    img = img.filter(ImageFilter.GaussianBlur(0.4))
    img.save(os.path.join(OUT, name + "_diffuse.jpg"), quality=92)
    normal_from_height(img.convert("L").resize((512, 512)), strength=0.8).save(
        os.path.join(OUT, name + "_normal.jpg"), quality=92)


if __name__ == "__main__":
    make_pavers("paver_gray", (0.56, 0.56, 0.54), (0.24, 0.23, 0.21), dirt_amount=0.5, seed=11)
    make_pavers("paver_dark", (0.38, 0.38, 0.36), (0.17, 0.16, 0.15), dirt_amount=1.1, broken=0.06, seed=12)
    make_tile("tile_white", (0.80, 0.80, 0.76), (0.55, 0.54, 0.50), seed=13)
    make_tile("tile_blue", (0.44, 0.60, 0.66), (0.48, 0.50, 0.48), seed=14)
    make_tarp("tarp_blue", (0.12, 0.30, 0.52), seed=15)
    make_tarp("tarp_gray", (0.34, 0.36, 0.36), seed=16)
    print("superfícies ok")
