"""Gera texturas alpha de folhagem (palmeira, bananeira, copa, mato) para o mapa FAVELA."""
import os, math, random
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "assets", "maps", "favela", "tex")
os.makedirs(OUT, exist_ok=True)


def rgba(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def palm_frond(seed=1):
    """Folha de palmeira com folíolos cheios (não só linhas).

    A versão antiga desenhava folíolos finos como riscos; no render o céu
    aparecia entre eles e a copa parecia branca. Agora cada folíolo é um
    polígono cheio, com nervura escura, formando uma fronde verde contínua.
    """
    W = H = 512
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    rnd = random.Random(seed)
    cx = W // 2
    base = H - 12
    tip = 26
    # raquis
    d.line((cx, base, cx, tip), fill=rgba("#4a5a2a"), width=7)
    n = 30
    for i in range(n):
        t = i / (n - 1)
        y = base - t * (base - tip)
        ln = (1 - abs(t - 0.42) * 1.28) * 178 + 22
        ln = max(20, ln)
        for side in (-1, 1):
            ang = math.radians(60 - 22 * t)
            x2 = cx + side * ln * math.cos(ang)
            y2 = y - ln * math.sin(ang) * 0.62
            w0 = 7 * (1 - 0.35 * t) + 2
            w1 = 13 * (1 - 0.45 * t) + 3
            dx, dy = x2 - cx, y2 - y
            ll = max(1.0, math.hypot(dx, dy))
            px, py = -dy / ll, dx / ll
            xm, ym = (cx + x2) / 2, (y + y2) / 2
            # folíolo: base estreita, meio largo, ponta afilada
            pts = [(cx, y - w0), (cx + side * w0 * .7, y - w0 * .35),
                   (xm + px * w1, ym + py * w1), (x2, y2),
                   (xm - px * w1, ym - py * w1),
                   (cx + side * w0 * .7, y + w0 * .35)]
            shade = int(7 * math.sin(i * 1.7 + side))
            if i % 3 == 0:
                col = (64 + shade, 110 + shade, 50 + shade, 255)
            else:
                col = (55 + shade, 96 + shade, 42 + shade, 255)
            d.polygon(pts, fill=col)
            d.line((cx, y, x2, y2), fill=(38, 68, 30, 150), width=2)
    # ponta
    d.polygon([(cx, tip), (cx - 7, tip + 28), (cx, tip + 46),
               (cx + 7, tip + 28)], fill=rgba("#4f7d32"))
    img = img.filter(ImageFilter.GaussianBlur(0.45))
    img.save(os.path.join(OUT, "leaf_palm.png"))


def banana_leaf(seed=2):
    W = H = 512
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    rnd = random.Random(seed)
    cx = W // 2
    top, bot = 18, H - 18
    # folha oval pontuda
    pts_l = []
    pts_r = []
    n = 60
    for i in range(n):
        t = i / (n - 1)
        y = top + t * (bot - top)
        w = math.sin(math.pi * t) ** 0.55 * 190
        pts_l.append((cx - w, y))
        pts_r.append((cx + w, y))
    poly = pts_l + pts_r[::-1]
    d.polygon(poly, fill=rgba("#4f7d32"))
    # nervura central
    d.line((cx, top, cx, bot), fill=rgba("#7a9a45"), width=7)
    # nervuras laterais
    for i in range(4, n - 4, 3):
        t = i / (n - 1)
        y = top + t * (bot - top)
        w = math.sin(math.pi * t) ** 0.55 * 185
        d.line((cx, y, cx - w, y - 26), fill=rgba("#3b5f26", 200), width=2)
        d.line((cx, y, cx + w, y - 26), fill=rgba("#3b5f26", 200), width=2)
    # rasgos
    for _ in range(7):
        y = rnd.randint(top + 60, bot - 60)
        side = rnd.choice([-1, 1])
        w = math.sin(math.pi * (y - top) / (bot - top)) ** 0.55 * 180
        d.line((cx, y, cx + side * w * rnd.uniform(.5, .95), y + rnd.randint(-15, 15)),
               fill=(0, 0, 0, 0), width=rnd.randint(2, 5))
    # manchas
    for _ in range(50):
        x = rnd.randint(cx - 120, cx + 120)
        y = rnd.randint(top + 40, bot - 40)
        d.ellipse((x, y, x + rnd.randint(2, 8), y + rnd.randint(2, 6)),
                  fill=rgba("#6b8a3a", rnd.randint(40, 100)))
    img = img.filter(ImageFilter.GaussianBlur(0.6))
    img.save(os.path.join(OUT, "leaf_banana.png"))


def broad_leaf_cluster(seed=3):
    W = H = 512
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    rnd = random.Random(seed)
    # galhos
    for _ in range(10):
        x0 = rnd.randint(80, W - 80); y0 = rnd.randint(120, H - 40)
        x1 = x0 + rnd.randint(-90, 90); y1 = y0 + rnd.randint(-90, 50)
        d.line((x0, y0, x1, y1), fill=rgba("#4a3a22", 180), width=rnd.randint(1, 3))
    # folhas ovais (densas: a copa não pode deixar o céu aparecer)
    for _ in range(430):
        cx = rnd.gauss(W / 2, W / 4.8)
        cy = rnd.gauss(H / 2, H / 4.8)
        rw = rnd.randint(10, 24); rh = rnd.randint(18, 42)
        ang = rnd.uniform(0, math.pi)
        pts = []
        for k in range(10):
            a = 2 * math.pi * k / 10
            x = math.cos(a) * rw; y = math.sin(a) * rh
            xr = x * math.cos(ang) - y * math.sin(ang)
            yr = x * math.sin(ang) + y * math.cos(ang)
            pts.append((cx + xr, cy + yr))
        col = rnd.choice(["#2f5e2e", "#3d6b2a", "#4f7d32", "#5f8f3a", "#6f9a42"])
        d.polygon(pts, fill=rgba(col, rnd.randint(190, 255)))
        d.line((cx - rw * .5, cy, cx + rw * .5, cy), fill=rgba("#2a4a1e", 120), width=1)
    img = img.filter(ImageFilter.GaussianBlur(0.5))
    img.save(os.path.join(OUT, "leaf_broad.png"))


def ivy(seed=8):
    """Trepadeira pendurada: talos finos com folhas pequenas, topo denso.

    Usada nas paredes do beco e nos muros de contenção. O topo (v=0) é a
    borda de onde ela pende; embaixo fica rala, para não virar uma faixa
    verde contínua. Na J as folhas eram grandes e espaçadas e liam como
    discos; aqui são menores, em 3 camadas e com 60-70% de sobreposição.
    """
    W = H = 1024
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    rnd = random.Random(seed)
    greens = ["#24491f", "#2f5e2e", "#3d6b2a", "#4f7d32", "#5f8f3a", "#6f9a42"]
    # massa densa junto à borda superior, em três camadas (a J tinha só uma
    # faixa fina e o resto virava "discos" espaçados no muro)
    for layer, (count, smax) in enumerate(((260, 22), (300, 16), (220, 11))):
        for _ in range(count):
            cx = rnd.gauss(W / 2, W / 3.0)
            cy = rnd.uniform(-14, 210)
            rw = rnd.randint(5, smax)
            rh = rnd.randint(4, max(5, smax - 2))
            col = greens[(layer * 2 + rnd.randrange(3)) % len(greens)]
            d.ellipse((cx - rw, cy - rh, cx + rw, cy + rh),
                      fill=rgba(col, rnd.randint(210, 255)))
    # talos pendurados, com ramos laterais e cachos de folhas nos nós
    n = 16
    for i in range(n):
        x = W * (i + .5) / n + rnd.uniform(-26, 26)
        y = 8
        ln = rnd.uniform(600, 980)
        seg = 12
        pts = [(x, y)]
        for k in range(1, seg + 1):
            yk = y + ln * k / seg
            xk = x + math.sin(k * .95 + i) * 36 + rnd.uniform(-10, 10)
            pts.append((xk, yk))
        d.line(pts, fill=rgba("#365326", 230), width=3)
        for k in range(1, seg + 1):
            xk, yk = pts[k]
            # mais folhas no alto; a cauda fica rala, mas não some
            cnt = max(3, 14 - k // 2)
            for _ in range(cnt):
                lx = xk + rnd.uniform(-30, 30)
                ly = yk + rnd.uniform(-18, 18)
                rw = rnd.randint(5, 12)
                rh = rnd.randint(4, 11)
                col = greens[rnd.randrange(len(greens))]
                d.ellipse((lx - rw, ly - rh, lx + rw, ly + rh),
                          fill=rgba(col, rnd.randint(220, 255)))
            if k % 2 == 0:   # cacho no nó: 3 folhas em leque
                for a in (-.7, 0.0, .7):
                    lx = xk + math.cos(a) * rnd.uniform(10, 26)
                    ly = yk + math.sin(a) * rnd.uniform(8, 20)
                    rr = rnd.randint(5, 11)
                    d.ellipse((lx - rr, ly - rr * .85, lx + rr, ly + rr * .85),
                              fill=rgba(greens[rnd.randrange(len(greens))], 240))
            if k % 3 == 1:   # ramo curto para quebrar a linha do talo
                bx, by = xk + rnd.uniform(-60, 60), yk + rnd.uniform(-10, 10)
                d.line((xk, yk, bx, by), fill=rgba("#365326", 200), width=2)
                for _ in range(6):
                    lx = bx + rnd.uniform(-20, 20)
                    ly = by + rnd.uniform(-15, 15)
                    rr = rnd.randint(4, 10)
                    d.ellipse((lx - rr, ly - rr * .85, lx + rr, ly + rr * .85),
                              fill=rgba(greens[rnd.randrange(len(greens))], 240))
    img = img.filter(ImageFilter.GaussianBlur(0.3))
    img.save(os.path.join(OUT, "ivy.png"))


def grass_tuft(seed=4):
    W = H = 512
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    rnd = random.Random(seed)
    for _ in range(90):
        x = rnd.randint(20, W - 20)
        h = rnd.randint(120, 420)
        lean = rnd.randint(-90, 90)
        col = rnd.choice(["#3f6b2a", "#4f7d32", "#5f8f3a", "#6f9a42", "#7a8f3a"])
        d.line((x, H - 10, x + lean, H - 10 - h), fill=rgba(col), width=rnd.randint(2, 5))
    img = img.filter(ImageFilter.GaussianBlur(0.4))
    img.save(os.path.join(OUT, "grass_tuft.png"))


if __name__ == "__main__":
    palm_frond(); banana_leaf(); broad_leaf_cluster(); ivy(); grass_tuft()
    print("folhagens ok")
