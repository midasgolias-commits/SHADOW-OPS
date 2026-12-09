"""Casas reais do mapa FAVELA.

Convenções (locais, antes do xf):
  x = largura (frente), y = profundidade (frente em -d/2), z = altura.
  A casa é apoiada em z = base da plataforma; o piso interno fica em z+BASE.

Construção:
  - paredes externas de 0,18 m, internas de 0,12 m;
  - colunas de 0,20 x 0,20 m nos cantos e a cada ~3,2 m;
  - cintas de 0,22 m em todos os níveis e no topo;
  - vergas de concreto sobre portas/janelas e peitoris;
  - laje de 0,12 m com vão de escada, platibanda e capeamento;
  - escada maciça (espelho 0,18 m, piso 0,26 m) com corrimão;
  - planta real: sala, cozinha, banheiro, quarto no térreo; 2 quartos,
    banheiro e circulação no pavimento superior.
"""
import math
import random
from core import (B, MATS, MAT_TILE, Xf, add_coll, STATS,
                  brick_patch_x, brick_patch_y)

# ---------------------------------------------------------------- constantes
TE = 0.18          # parede externa
TI = 0.12          # parede interna
FH = 2.85          # pé-direito estrutural (laje a laje)
SLAB = 0.12
BASE = 0.15        # piso interno acima da plataforma
COL = 0.20
BEAM = 0.22
DOOR_H = 2.10
WIN_Z0 = 1.00
WIN_Z1 = 2.20

HOUSES = []
DOORS = []          # todas as portas (mundo), para o QA de vão/folha/giro

PAINTS = ["plaster_teal", "plaster_green", "plaster_yellow", "plaster_pink",
          "plaster_blue", "plaster_white", "plaster_peach", "plaster_gray"]
BRICKS = ["brick_red", "brick_dark"]
# laterais expostas: maioria em tijolo, algumas rebocadas
SIDES = BRICKS + ["plaster_gray", "plaster_white", "plaster_white",
                  "cinder_gray", "brick_dark"]


def box(mat, x0, y0, z0, x1, y1, z1, xf, coll=True, tag="concrete", tile=None):
    if x1 < x0: x0, x1 = x1, x0
    if y1 < y0: y0, y1 = y1, y0
    if z1 < z0: z0, z1 = z1, z0
    B.add_box(MATS[mat], x0, y0, z0, x1, y1, z1, xf=xf, coll=coll, tag=tag,
              tile=tile if tile is not None else MAT_TILE.get(mat, 2.0))


def decal_x(xf, y, x0, x1, z0, z1, mat="stain_dark", out=-1, t=TE):
    """Mancha/umidade numa face que corre em X (out=-1 frente, +1 fundo).

    `y` é o eixo da parede, não a face: o offset usa metade da espessura.
    Antes o decal ficava 8 mm do eixo e sumia dentro da parede de 18 cm.
    """
    if mat not in MATS:
        return
    yy = y + out * (t / 2 + .008)
    if out < 0:
        pts = [(x1, yy, z0), (x0, yy, z0), (x0, yy, z1), (x1, yy, z1)]
    else:
        pts = [(x0, yy, z0), (x1, yy, z0), (x1, yy, z1), (x0, yy, z1)]
    uvs = [(1, 0), (0, 0), (0, 1), (1, 1)] if out < 0 else \
        [(0, 0), (1, 0), (1, 1), (0, 1)]
    B.add_quad(MATS[mat], [xf.p(*p) for p in pts], uvs)


def decal_y(xf, x, y0, y1, z0, z1, mat="stain_dark", out=-1, t=TE):
    """Mancha/umidade numa face que corre em Y (out=-1 oeste, +1 leste).

    `x` é o eixo da parede; o offset usa metade da espessura.
    """
    if mat not in MATS:
        return
    xx = x + out * (t / 2 + .008)
    if out < 0:
        pts = [(xx, y1, z0), (xx, y0, z0), (xx, y0, z1), (xx, y1, z1)]
    else:
        pts = [(xx, y0, z0), (xx, y1, z0), (xx, y1, z1), (xx, y0, z1)]
    uvs = [(0, 0), (1, 0), (1, 1), (0, 1)]
    B.add_quad(MATS[mat], [xf.p(*p) for p in pts], uvs)


# ---------------------------------------------------------------- paredes
def wall_x(xf, y, x0, x1, z0, z1, t, openings, mat, tag="brick"):
    """Parede em X. openings = [(cx, largura, z_abre, z_fecha)] absolutos."""
    segs = []
    cur = x0
    for (cx, w, oz0, oz1) in sorted(openings, key=lambda o: o[0]):
        a, b = max(x0, cx - w / 2), min(x1, cx + w / 2)
        if a > cur + 0.01:
            segs.append((cur, a, z0, z1))
        if oz0 > z0 + 0.01:
            segs.append((a, b, z0, oz0))
        if oz1 < z1 - 0.01:
            segs.append((a, b, oz1, z1))
        # verga de concreto sobre o vão
        if oz1 < z1 - 0.05:
            box("concrete", a - 0.18, y - t / 2 - 0.02, oz1,
                b + 0.18, y + t / 2 + 0.02, oz1 + 0.18, xf, coll=False)
        cur = max(cur, b)
    if cur < x1 - 0.01:
        segs.append((cur, x1, z0, z1))
    for (a, b, za, zb) in segs:
        if b - a < 0.01 or zb - za < 0.01:
            continue
        box(mat, a, y - t / 2, za, b, y + t / 2, zb, xf, coll=True, tag=tag)


def wall_y(xf, x, y0, y1, z0, z1, t, openings, mat, tag="brick"):
    segs = []
    cur = y0
    for (cy, w, oz0, oz1) in sorted(openings, key=lambda o: o[0]):
        a, b = max(y0, cy - w / 2), min(y1, cy + w / 2)
        if a > cur + 0.01:
            segs.append((cur, a, z0, z1))
        if oz0 > z0 + 0.01:
            segs.append((a, b, z0, oz0))
        if oz1 < z1 - 0.01:
            segs.append((a, b, oz1, z1))
        if oz1 < z1 - 0.05:
            box("concrete", x - t / 2 - 0.02, a - 0.18, oz1,
                x + t / 2 + 0.02, b + 0.18, oz1 + 0.18, xf, coll=False)
        cur = max(cur, b)
    if cur < y1 - 0.01:
        segs.append((cur, y1, z0, z1))
    for (a, b, za, zb) in segs:
        if b - a < 0.01 or zb - za < 0.01:
            continue
        box(mat, x - t / 2, a, za, x + t / 2, b, zb, xf, coll=True, tag=tag)


def column(xf, x, y, z0, z1, size=COL, mat="concrete", coll=True):
    # coll=True: a coluna é sólida de verdade. Antes a câmera de 3ª pessoa
    # atravessava a coluna central do bar e o quadro ficava dentro da parede.
    box(mat, x - size / 2, y - size / 2, z0, x + size / 2, y + size / 2, z1,
        xf, coll=coll, tag="concrete")


def columns_perimeter(xf, w, d, z0, z1, shop=False):
    xs = [-w / 2, w / 2]
    if w >= 4.6:
        xs.append(0.0)
    ys = [-d / 2, d / 2]
    if d >= 7.0:
        ys.append(0.0)
    for x in xs:
        for y in ys:
            # na frente de loja a coluna central ficaria DENTRO do vão de
            # entrada (o QA mede 0,5 m de cada lado do eixo). Não desenha essa
            # coluna; as laterais e as do fundo continuam sólidas.
            if shop and x == 0.0 and y == -d / 2:
                continue
            column(xf, x, y, z0, z1)
    # colunas intermediárias nas laterais, se a casa for comprida
    if d > 8.2:
        for y in (-d / 6, d / 6):
            column(xf, -w / 2, y, z0, z1)
            column(xf, w / 2, y, z0, z1)


def ring_beams(xf, w, d, z):
    # frente/fundo
    for y in (-d / 2, d / 2):
        box("concrete", -w / 2 - 0.03, y - TE / 2 - 0.025, z,
            w / 2 + 0.03, y + TE / 2 + 0.025, z + BEAM, xf, coll=False)
    # laterais
    for x in (-w / 2, w / 2):
        box("concrete", x - TE / 2 - 0.025, -d / 2, z,
            x + TE / 2 + 0.025, d / 2, z + BEAM, xf, coll=False)


# ---------------------------------------------------------------- esquadrias
def window(xf, axis, wall_coord, center, width, z0, z1, out=1,
           bars=True, glass="glass_dark", frame="paint_white", shutter=False,
           inside=False):
    """Janela de jogo: atlas (moldura+vidro+grade) em 1 quad + peitoril 3D.

    Antes cada janela gastava ~150 triângulos em caixas de caixilho e grade;
    agora gasta ~26 e lê melhor de longe, com moldura, grade e sujeira
    pintadas no atlas (make_windows.py).

    inside=True acrescenta um segundo quad, do lado de dentro, com a vista
    diurna (window_day). O vidro do atlas continua escuro de fora, mas a
    sala não fica com janela preta.
    """
    if "window_atlas" not in MATS:
        return
    # 0 = branca 2 vidros, 1 = branca com grade, 2 = verde/veneziana,
    # 3 = madeira. O atlas é 2x2.
    kind = 2 if shutter else (1 if bars else
                              (3 if frame in ("wood", "wood_dark") else 0))
    u0 = 0.0 if kind in (0, 2) else 0.5
    v0 = 0.5 if kind in (0, 1) else 0.0
    inset = .003
    u0, v0 = u0 + inset, v0 + inset
    u1, v1 = u0 + .5 - inset * 2, v0 + .5 - inset * 2
    uvs = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    if axis == "x":
        y = wall_coord + out * .012
        x0, x1 = center - width / 2, center + width / 2
        pts = [xf.p(x0, y, z0), xf.p(x1, y, z0),
               xf.p(x1, y, z1), xf.p(x0, y, z1)]
        B.add_quad(MATS["window_atlas"], pts, uvs)
        # peitoril e lintel salientes dão profundidade sem caixilho em caixa
        sy0, sy1 = sorted((wall_coord, wall_coord + out * .13))
        box("concrete_light", x0 - .10, sy0, z0 - .075,
            x1 + .10, sy1, z0, xf, coll=False)
    else:
        x = wall_coord + out * .012
        y0, y1 = center - width / 2, center + width / 2
        pts = [xf.p(x, y0, z0), xf.p(x, y1, z0),
               xf.p(x, y1, z1), xf.p(x, y0, z1)]
        B.add_quad(MATS["window_atlas"], pts, uvs)
        sx0, sx1 = sorted((wall_coord, wall_coord + out * .13))
        box("concrete_light", sx0, y0 - .10, z0 - .075,
            sx1, y1 + .10, z0, xf, coll=False)
    # vista diurna do lado de dentro (só nas casas entráveis)
    if inside and "window_day" in MATS:
        iw = width * .76
        iz0 = z0 + (z1 - z0) * .12
        iz1 = z1 - (z1 - z0) * .12
        off = -out * .020          # 2 cm para dentro do vão
        if axis == "x":
            y = wall_coord + off
            x0, x1 = center - iw / 2, center + iw / 2
            pts = [xf.p(x0, y, iz0), xf.p(x1, y, iz0),
                   xf.p(x1, y, iz1), xf.p(x0, y, iz1)]
            if out < 0:             # normal para dentro (+Y)
                pts = [pts[1], pts[0], pts[3], pts[2]]
        else:
            x = wall_coord + off
            y0, y1 = center - iw / 2, center + iw / 2
            pts = [xf.p(x, y0, iz0), xf.p(x, y1, iz0),
                   xf.p(x, y1, iz1), xf.p(x, y0, iz1)]
            if out > 0:             # normal para dentro (-X)
                pts = [pts[1], pts[0], pts[3], pts[2]]
        B.add_quad(MATS["window_day"], pts,
                   [(0, 0), (1, 0), (1, 1), (0, 1)])


def door(xf, axis, wall_coord, center, width, z0, height=DOOR_H, out=1,
         mat="metal_door_blue", angle=0.0, coll=False, ext=False):
    fw = 0.055
    lw = width - 0.05
    # registra a porta no mundo para o QA conferir vão, folha e giro
    if axis == "x":
        wx, wy, wz = xf.p(center, wall_coord, z0)
        nx, ny = -xf.s, xf.c
    else:
        wx, wy, wz = xf.p(wall_coord, center, z0)
        nx, ny = xf.c, xf.s
    DOORS.append({"axis": axis, "world": [round(wx, 3), round(wy, 3),
                                          round(wz, 3)],
                  "normal": [round(nx, 4), round(ny, 4)],
                  "width": round(width, 3), "height": round(height, 3),
                  "ext": bool(ext), "open": abs(angle) > .5,
                  "leaf_angle": round(angle, 3), "coll": bool(coll)})
    if axis == "x":
        y = wall_coord
        # batentes
        box("wood_dark", center - width / 2 - fw, y - .065, z0,
            center - width / 2, y + .065, z0 + height + fw, xf, coll=False)
        box("wood_dark", center + width / 2, y - .065, z0,
            center + width / 2 + fw, y + .065, z0 + height + fw, xf, coll=False)
        box("wood_dark", center - width / 2 - fw, y - .065, z0 + height,
            center + width / 2 + fw, y + .065, z0 + height + fw, xf, coll=False)
        # soleira
        box("concrete_light", center - width / 2 - .12, y - out * .10, z0 - .06,
            center + width / 2 + .12, y + out * .10, z0, xf, coll=False)
        leaf = xf.compose(Xf(center - lw / 2, y, z0, angle))
        box(mat, 0, -.022, 0, lw, .022, height - .03, leaf, coll=coll, tag="wood")
        hx = lw - .10
        box("chrome", hx - .03, -.030, 1.00, hx + .03, -.022, 1.14,
            leaf, coll=False)
        box("chrome", hx - .18, -.060, 1.07, hx - .02, -.030, 1.11,
            leaf, coll=False)
        for hz in (.12, .92, 1.72):
            box("chrome", .012, -.028, hz, .052, -.022, hz + .06,
                leaf, coll=False)
    else:
        x = wall_coord
        box("wood_dark", x - .065, center - width / 2 - fw, z0,
            x + .065, center - width / 2, z0 + height + fw, xf, coll=False)
        box("wood_dark", x - .065, center + width / 2, z0,
            x + .065, center + width / 2 + fw, z0 + height + fw, xf, coll=False)
        box("wood_dark", x - .065, center - width / 2 - fw, z0 + height,
            x + .065, center + width / 2 + fw, z0 + height + fw, xf, coll=False)
        box("concrete_light", x - out * .10, center - width / 2 - .12, z0 - .06,
            x + out * .10, center + width / 2 + .12, z0, xf, coll=False)
        leaf = xf.compose(Xf(x, center - lw / 2, z0, angle + math.pi / 2))
        box(mat, 0, -.022, 0, lw, .022, height - .03, leaf, coll=coll, tag="wood")
        hx = lw - .10
        box("chrome", hx - .03, -.030, 1.00, hx + .03, -.022, 1.14,
            leaf, coll=False)
        box("chrome", hx - .18, -.060, 1.07, hx - .02, -.030, 1.11,
            leaf, coll=False)
        for hz in (.12, .92, 1.72):
            box("chrome", .012, -.028, hz, .052, -.022, hz + .06,
                leaf, coll=False)


# ---------------------------------------------------------------- lajes/pisos
def floor_finish(xf, x0, y0, x1, y1, z, mat="interior_floor"):
    box(mat, x0, y0, z, x1, y1, z + 0.02, xf, coll=False, tag="floor")


def slab(xf, x0, y0, x1, y1, z, hole=None, mat="concrete", finish="interior_floor"):
    """Laje de 0,12 m com topo em z; vão de escada opcional."""
    if hole:
        hx0, hy0, hx1, hy1 = hole
        # faixas em volta do vão
        parts = [
            (x0, y0, hx0, y1), (hx1, y0, x1, y1),
            (hx0, y0, hx1, hy0), (hx0, hy1, hx1, y1),
        ]
        for (a, c, b, e) in parts:
            if b - a > 0.01 and e - c > 0.01:
                box(mat, a, c, z - SLAB, b, e, z, xf, coll=True)
                floor_finish(xf, a + .02, c + .02, b - .02, e - .02, z, finish)
    else:
        box(mat, x0, y0, z - SLAB, x1, y1, z, xf, coll=True)
        floor_finish(xf, x0 + .02, y0 + .02, x1 - .02, y1 - .02, z, finish)


# ---------------------------------------------------------------- escada
def forro(xf, w, d, base_z, hole=None, mat="paint_cream"):
    """Forro fino sob a laje, cobrindo o pavimento inteiro menos o vão da escada."""
    x0, x1 = -w / 2 + TE, w / 2 - TE
    y0, y1 = -d / 2 + TE, d / 2 - TE
    z0, z1 = base_z + FH - SLAB - .018, base_z + FH - SLAB - .002
    if hole:
        hx0, hy0, hx1, hy1 = hole
        parts = [(x0, y0, hx0, y1), (hx1, y0, x1, y1),
                 (hx0, y0, hx1, hy0), (hx0, hy1, hx1, y1)]
    else:
        parts = [(x0, y0, x1, y1)]
    for (a, c, b, e) in parts:
        if b - a > .01 and e - c > .01:
            box(mat, a, c, z0, b, e, z1, xf, coll=False)


def stair(xf, x, y, z, width, steps, rise, run, rail=True,
          step_mat="concrete", nose=True, rail_side=1):
    """Escada maciça que sobe para +Y. z = piso de baixo.

    rail_side=+1 põe o corrimão no lado direito (escada contra a parede oeste);
    rail_side=-1 espelha para o lado esquerdo (escada contra a parede leste).
    """
    for i in range(steps):
        box(step_mat, x - width / 2, y + i * run, z,
            x + width / 2, y + (i + 1) * run, z + (i + 1) * rise,
            xf, coll=True, tag="concrete")
        if nose:
            # nariz de degrau gasto (faixa escura)
            box("concrete_dark", x - width / 2, y + (i + 1) * run - 0.035,
                z + (i + 1) * rise - 0.014, x + width / 2, y + (i + 1) * run,
                z + (i + 1) * rise, xf, coll=False)
    if rail:
        rx = x + rail_side * (width / 2 - .06)
        pts = []
        for i in range(steps + 1):
            pts.append((rx, y + i * run, z + i * rise + .95))
        B.add_tube(MATS["metal_gray"], pts, radius=.022, sides=5, xf=xf)
        for i in range(0, steps + 1, max(1, steps // 4)):
            box("metal_gray", rx - .015 * rail_side, y + i * run - .015,
                z + i * rise, rx + .015 * rail_side, y + i * run + .015,
                z + i * rise + .95, xf, coll=False)


def mosaic_skin(xf, x, y, z, width, steps, rise, run, tile=2.4):
    """Faixa central de mosaico subindo a escada (onda contínua).

    Cada degrau usa uma fatia vertical da textura comprida; assim a onda
    atravessa a escada de baixo para cima, como na referência. O resto do
    piso fica em concreto.
    """
    m = MATS.get("mosaic_strip", MATS["mosaic"])
    x0, x1 = x - width / 2, x + width / 2
    for i in range(steps):
        zt = z + (i + 1) * rise + .004
        ya, yb = y + i * run + .010, y + (i + 1) * run - .045
        v0, v1 = i / steps, (i + 1) / steps
        # o V avança também no espelho: a onda sobe o degrau sem corte seco
        vr = v0 + (v1 - v0) * rise / (rise + run)
        pts = [xf.p(x0, ya, zt), xf.p(x1, ya, zt),
               xf.p(x1, yb, zt), xf.p(x0, yb, zt)]
        uvs = [(0, vr), (1, vr), (1, v1), (0, v1)]
        B.add_quad(m, pts, uvs)
        # espelho do degrau: mesma fatia de textura, comprimida na altura
        yr = y + i * run - .008
        za, zb = z + i * rise + .002, z + (i + 1) * rise - .001
        pts = [xf.p(x0, yr, za), xf.p(x1, yr, za),
               xf.p(x1, yr, zb), xf.p(x0, yr, zb)]
        B.add_quad(m, pts, [(0, v0), (1, v0), (1, vr), (0, vr)])


def railing(xf, x0, y, x1, z, h=0.95, mat="metal_black"):
    if x1 < x0: x0, x1 = x1, x0
    n = max(2, int((x1 - x0) / 1.2) + 1)
    for i in range(n):
        x = x0 + (x1 - x0) * i / (n - 1)
        box(mat, x - .02, y - .02, z, x + .02, y + .02, z + h, xf, coll=False)
    B.add_tube(MATS[mat], [xf.p(x0, y, z + h), xf.p((x0 + x1) / 2, y, z + h + .03),
                            xf.p(x1, y, z + h)], radius=.02, sides=5)
    B.add_tube(MATS[mat], [xf.p(x0, y, z + h * .55), xf.p((x0 + x1) / 2, y, z + h * .58),
                            xf.p(x1, y, z + h * .55)], radius=.014, sides=4)


def railing_y(xf, x, y0, y1, z, h=0.95, mat="metal_black"):
    if y1 < y0: y0, y1 = y1, y0
    n = max(2, int((y1 - y0) / 1.2) + 1)
    for i in range(n):
        y = y0 + (y1 - y0) * i / (n - 1)
        box(mat, x - .02, y - .02, z, x + .02, y + .02, z + h, xf, coll=False)
    B.add_tube(MATS[mat], [xf.p(x, y0, z + h), xf.p(x, (y0 + y1) / 2, z + h + .03),
                            xf.p(x, y1, z + h)], radius=.02, sides=5)


def balcony(xf, x, y, z, w=2.2, depth=.78, mat="concrete_light",
            rail_mat="metal_black"):
    """Varanda saliente na fachada (y = face da parede, para fora em -Y)."""
    box(mat, x - w / 2, y - depth, z - .12, x + w / 2, y, z, xf, coll=False,
        tag="concrete")
    # piso de cerâmica
    box("tile_white", x - w / 2, y - depth, z - .02, x + w / 2, y, z, xf,
        coll=False)
    # guarda-corpo
    n = max(3, int(w / .38))
    for i in range(n + 1):
        xx = x - w / 2 + w * i / n
        box(rail_mat, xx - .015, y - depth + .02, z, xx + .015,
            y - depth + .05, z + .95, xf, coll=False)
    B.add_tube(MATS[rail_mat],
               [xf.p(x - w / 2, y - depth + .03, z + .95),
                xf.p(x, y - depth + .03, z + .98),
                xf.p(x + w / 2, y - depth + .03, z + .95)], radius=.02, sides=5)
    for sx in (-1, 1):
        xs = x + sx * (w / 2 - .02)
        for yy in (y - depth + .03, (y - depth + y) / 2, y - .03):
            box(rail_mat, xs - .015, yy - .015, z, xs + .015, yy + .015,
                z + .95, xf, coll=False)
        B.add_tube(MATS[rail_mat],
                   [xf.p(xs, y - depth + .03, z + .95),
                    xf.p(xs, (y - depth + y) / 2, z + .97),
                    xf.p(xs, y - .03, z + .95)], radius=.018, sides=5)
    # vaso
    potted(xf, x + w * .30, y - depth * .55, z, size=.42, seed=int(abs(x * 13 + z)))


def ladder(xf, x, y, z0, z1, mat="metal_gray"):
    for dx in (-.20, .20):
        box(mat, x + dx - .018, y - .018, z0, x + dx + .018, y + .018, z1, xf, coll=False)
    n = max(2, int((z1 - z0) / 0.30))
    for i in range(1, n):
        z = z0 + (z1 - z0) * i / n
        box(mat, x - .20, y - .014, z - .014, x + .20, y + .014, z + .014, xf, coll=False)


# ---------------------------------------------------------------- telhado
def roof_flat(xf, w, d, z, parapet=0.72, parapet_mat="plaster_white"):
    box("concrete", -w / 2 - .06, -d / 2 - .06, z, w / 2 + .06, d / 2 + .06,
        z + SLAB, xf, coll=True)
    # platibanda
    for (a, b, c, e) in [(-w / 2 - .06, -d / 2 - .06, w / 2 + .06, -d / 2 + .06),
                         (-w / 2 - .06, d / 2 - .06, w / 2 + .06, d / 2 + .06),
                         (-w / 2 - .06, -d / 2 - .06, -w / 2 + .06, d / 2 + .06),
                         (w / 2 - .06, -d / 2 - .06, w / 2 + .06, d / 2 + .06)]:
        box(parapet_mat, a, b, z + SLAB, c, e, z + SLAB + parapet, xf,
            coll=True, tag="concrete")
        # capeamento
        box("concrete_light", a - .02, b - .02, z + SLAB + parapet,
            c + .02, e + .02, z + SLAB + parapet + .07, xf, coll=False)
    # ralo
    box("metal_gray", -w / 2 + .35, -d / 2 + .35, z + SLAB, -w / 2 + .50, -d / 2 + .50,
        z + SLAB + .01, xf, coll=False)


def roof_shed(xf, x0, x1, y0, y1, z_hi, z_lo, mat="roof_rust", posts=True):
    """Telhado de uma água (chapa ondulada) sobre uma área."""
    B.add_quad(MATS[mat], [xf.p(x0, y0, z_hi), xf.p(x1, y0, z_hi),
                            xf.p(x1, y1, z_lo), xf.p(x0, y1, z_lo)],
               [(0, 0), ((x1 - x0) / 1.6, 0), ((x1 - x0) / 1.6, (y1 - y0) / 1.6),
                (0, (y1 - y0) / 1.6)])
    # borda
    for (a, b, c, e) in [(x0, y0, x0, y1), (x1, y0, x1, y1)]:
        B.add_quad(MATS["metal_gray"], [xf.p(a, b, z_hi if b == y0 else z_lo),
                                         xf.p(a, e, z_lo), xf.p(a, e, z_lo - .06),
                                         xf.p(a, b, (z_hi if b == y0 else z_lo) - .06)],
                   [(0, 0), (1, 0), (1, 1), (0, 1)])
    if posts:
        for (px, py, pz) in [(x0 + .1, y1 - .1, z_lo), (x1 - .1, y1 - .1, z_lo)]:
            box("metal_gray", px - .03, py - .03, pz - 1.8, px + .03, py + .03, pz,
                xf, coll=False)


# ---------------------------------------------------------------- detalhes
def water_tank(xf, x, y, z, mat="water_tank"):
    box("concrete_light", x - .52, y - .52, z, x + .52, y + .52, z + .10, xf,
        coll=True, tag="concrete")
    B.add_cylinder(MATS[mat], x, y, z + .10, z + 1.28, .48, seg=14, xf=xf,
                   coll=True, tag="metal")
    B.add_cylinder(MATS["metal_gray"], x, y, z + 1.28, z + 1.36, .50, seg=14, xf=xf)
    B.add_cylinder(MATS["metal_gray"], x, y, z + 1.36, z + 1.50, .05, seg=6, xf=xf)
    B.add_cylinder(MATS["metal_gray"], x + .34, y + .30, z, z + .85, .024, seg=6, xf=xf)


def sat_dish(xf, x, y, z):
    B.add_cylinder(MATS["metal_gray"], x, y, z, z + .85, .035, seg=6, xf=xf)
    B.add_cylinder(MATS["metal_white"], x, y, z + .82, z + .96, .06, seg=10, xf=xf,
                   r_top=.40)
    box("metal_gray", x - .02, y - .02, z + .96, x + .02, y + .02, z + 1.04, xf)


def antenna(xf, x, y, z):
    B.add_cylinder(MATS["metal_gray"], x, y, z, z + 2.4, .016, seg=4, xf=xf)
    for i in range(4):
        box("metal_gray", x - .30, y - .008, z + .7 + i * .42,
            x + .30, y + .008, z + .715 + i * .42, xf, coll=False)


def clothesline(xf, x0, y0, x1, y1, z, pole_h=1.75):
    # poste de 4,4 cm de diâmetro (antes 2,2 cm, invisível a 20 m: os fios
    # pareciam terminar no céu). O cap preto marca a ponta do fio.
    r = .044
    B.add_cylinder(MATS["metal_gray"], x0, y0, z, z + pole_h, r, seg=6, xf=xf)
    B.add_cylinder(MATS["metal_gray"], x1, y1, z, z + pole_h, r, seg=6, xf=xf)
    B.add_cylinder(MATS["metal_black"], x0, y0, z + pole_h, z + pole_h + .07,
                   r * 1.15, seg=6, xf=xf)
    B.add_cylinder(MATS["metal_black"], x1, y1, z + pole_h, z + pole_h + .07,
                   r * 1.15, seg=6, xf=xf)
    B.add_tube(MATS["metal_black"], [xf.p(x0, y0, z + pole_h - .05),
                                      xf.p((x0 + x1) / 2, (y0 + y1) / 2, z + pole_h - .17),
                                      xf.p(x1, y1, z + pole_h - .05)], radius=.009, sides=3)
    for i, (mat, w, h) in enumerate([("cloth_white", .42, .55), ("cloth_blue", .34, .48),
                                      ("cloth_yellow", .38, .62)]):
        t = (i + 1) / 4
        cx, cy = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        cz = z + pole_h - .11 - .10 * math.sin(math.pi * t)
        box(mat, cx - w / 2, cy - .01, cz - h, cx + w / 2, cy + .01, cz, xf, coll=False)


def ac_unit(xf, x, y, z, out=-1):
    box("metal_white", x - .38, y + (0 if out < 0 else -.32), z,
        x + .38, y + (.32 if out < 0 else 0), z + .52, xf, coll=False)
    box("metal_gray", x - .34, y + (-.02 if out < 0 else -.30), z + .06,
        x + .34, y + (.30 if out < 0 else -.02), z + .46, xf, coll=False)
    # suporte
    for dx in (-.30, .30):
        box("metal_gray", x + dx - .02, y + (-.34 if out < 0 else 0), z - .06,
            x + dx + .02, y + (0 if out < 0 else .34), z, xf, coll=False)


def meter_box(xf, x, y, z, out=-1):
    box("metal_gray", x - .18, y + (-.09 if out < 0 else 0), z,
        x + .18, y + (0 if out < 0 else .09), z + .34, xf, coll=False)
    box("glass_dark", x - .13, y + (-.10 if out < 0 else .08), z + .06,
        x + .13, y + (-.08 if out < 0 else .10), z + .26, xf, coll=False)


def downpipe(xf, x, y, z0, z1, out=-1):
    B.add_cylinder(MATS["metal_gray"], x, y + out * .05, z0, z1, .035, seg=6, xf=xf)
    for zz in (z0 + .3, (z0 + z1) / 2, z1 - .3):
        box("metal_gray", x - .05, y + out * .02, zz - .02, x + .05, y + out * .08, zz + .02,
            xf, coll=False)


def wall_lamp(xf, x, y, z, out=-1):
    box("metal_black", x - .05, y + (-.12 if out < 0 else 0), z,
        x + .05, y + (0 if out < 0 else .12), z + .05, xf, coll=False)
    B.add_cylinder(MATS["lamp"], x, y + out * .16, z - .10, z, .09, seg=8, xf=xf)


def awning(xf, x, y, z, w, depth, mat="cloth_red", out=-1):
    x0, x1 = x - w / 2, x + w / 2
    xm = (x0 + x1) / 2
    y0, y1 = (y, y + out * depth) if out < 0 else (y + out * depth, y)
    # toldo em dois panos, com o meio caído: lê como tecido, não como placa
    B.add_quad(MATS[mat], [xf.p(x0, y0, z + .45), xf.p(xm, y0, z + .45),
                            xf.p(xm, y1, z - .07), xf.p(x0, y1, z)],
               [(0, 0), (w / 3, 0), (w / 3, 1), (0, 1)])
    B.add_quad(MATS[mat], [xf.p(xm, y0, z + .45), xf.p(x1, y0, z + .45),
                            xf.p(x1, y1, z), xf.p(xm, y1, z - .07)],
               [(0, 0), (w / 3, 0), (w / 3, 1), (0, 1)])
    # sanefa pendurada na borda de fora, com ondulação
    for (a, b) in ((x0, xm), (xm, x1)):
        za = z if a != xm else z - .07
        zb = z if b != xm else z - .07
        B.add_quad(MATS[mat], [xf.p(a, y1, za), xf.p(b, y1, zb),
                                xf.p(b, y1, zb - .17), xf.p(a, y1, za - .17)],
                   [(0, 0), (1, 0), (1, 1), (0, 1)])
    for xx in (x0, xm, x1):
        B.add_tube(MATS["metal_gray"], [xf.p(xx, y, z + .45), xf.p(xx, y + out * depth, z)],
                   radius=.015, sides=4)


def sign(xf, x, y, z, mat, w=2.2, h=.55, out=-1):
    yy = y + out * .025
    # A ordem dos vértices define a normal. Para a placa virada para +Y, inverte
    # a ordem em X (normal +Y) e mantém o U crescendo para a direita de quem lê.
    # Antes a placa de +Y ficava com a normal -Y e o texto aparecia espelhado.
    if out < 0:
        pts = [xf.p(x - w / 2, yy, z), xf.p(x + w / 2, yy, z),
               xf.p(x + w / 2, yy, z + h), xf.p(x - w / 2, yy, z + h)]
    else:
        pts = [xf.p(x + w / 2, yy, z), xf.p(x - w / 2, yy, z),
               xf.p(x - w / 2, yy, z + h), xf.p(x + w / 2, yy, z + h)]
    B.add_quad(MATS[mat], pts, [(0, 0), (1, 0), (1, 1), (0, 1)])
    # chapa de metal atrás da placa (a moldura na frente escondia o letreiro)
    box("metal_gray", x - w / 2 - .03, y - .012, z - .03, x + w / 2 + .03,
        y + .012, z + h + .03, xf, coll=False)


def bottle(xf, x, y, z, mat="glass_dark", h=.26):
    """Garrafa simples com bojo, gargalo e boca (lê melhor que um prisma)."""
    B.add_cylinder(MATS[mat], x, y, z, z + h * .60, .042, seg=6,
                   xf=xf, coll=False)
    B.add_cylinder(MATS[mat], x, y, z + h * .60, z + h * .84, .030,
                   seg=6, xf=xf, coll=False, r_top=.014)
    B.add_cylinder(MATS[mat], x, y, z + h * .84, z + h, .014, seg=6,
                   xf=xf, coll=False)


def shop_front(xf, w, d, base, sign_mat="sign_2", open_a=None, open_b=None,
               stair_side=-1):
    """Bar aberto: balcão à direita, passagem à esquerda.

    A escada interna fica no canto esquerdo da frente. O balcão recuado
    ocupa a direita e sobra uma passagem de ~0,9 m entre os dois; antes o
    balcão tapava o vão inteiro e só dava para entrar pulando.
    """
    cy = -d / 2 + 1.10
    ow = min(4.4, w * .80)          # vão da fachada
    oa = -ow / 2 if open_a is None else open_a
    ob = ow / 2 if open_b is None else open_b
    cw = min(2.0, ow - 1.95)        # largura do balcão
    cx = ow / 2 - .05 - cw / 2      # centro do balcão, encostado à direita
    bx0, bx1 = cx - cw / 2, cx + cw / 2
    # escada no lado direito: espelha o balcão para a esquerda, senão ele
    # avança sobre os degraus (casas largas, ex. mercado_leste/mercado_rua)
    if stair_side > 0:
        bx0, bx1 = -bx1, -bx0
        cx = -cx
    # balcão de madeira com tampo de concreto
    box("wood_dark", bx0, cy - .30, base, bx1, cy + .30,
        base + 1.00, xf, coll=True, tag="wood")
    n = max(4, int(cw / .28))
    for i in range(n):
        x = bx0 + .08 + i * (cw - .16) / (n - 1)
        box("wood", x - .05, cy - .33, base + .06, x + .05, cy - .29,
            base + .94, xf, coll=False)
    box("concrete_light", bx0 - .08, cy - .34, base + 1.00,
        bx1 + .08, cy + .34, base + 1.06, xf, coll=False)
    # garrafas, copos, chopeira e caixa no balcão
    for i in range(5):
        x = bx0 + .26 + i * (cw - .46) / 4
        bottle(xf, x, cy + .16, base + 1.06, "glass_dark", h=.24)
        if i % 2 == 0:
            bottle(xf, x + .10, cy + .28, base + 1.06,
                   "paint_green" if i % 4 == 0 else "paint_yellow", h=.20)
    for i in range(3):
        B.add_cylinder(MATS["glass_dark"], cx - .62 + i * .16, cy + .28,
                       base + 1.06, base + 1.14, .035, seg=6,
                       xf=xf, coll=False)
    # chopeira: base, torre, torneira e alavanca
    tx = bx1 - .38
    B.add_box(MATS["metal_gray"], tx - .15, cy + .04, base + 1.06,
              tx + .15, cy + .32, base + 1.12, xf=xf, coll=False)
    B.add_cylinder(MATS["metal_gray"], tx, cy + .18, base + 1.12,
                   base + 1.47, .075, seg=8, xf=xf, coll=False, r_top=.055)
    B.add_cylinder(MATS["metal_black"], tx, cy + .18, base + 1.47,
                   base + 1.50, .058, seg=8, xf=xf, coll=False)
    B.add_box(MATS["metal_black"], tx - .03, cy + .06, base + 1.21,
              tx + .03, cy + .10, base + 1.27, xf=xf, coll=False)
    B.add_box(MATS["metal_black"], tx - .02, cy + .04, base + 1.27,
              tx + .01, cy + .14, base + 1.31, xf=xf, coll=False)
    # tábua com limões e tigela de frutas no balcão
    B.add_box(MATS["wood"], bx0 + .55, cy + .03, base + 1.06,
              bx0 + 1.03, cy + .31, base + 1.09, xf=xf, coll=False)
    for i in range(4):
        B.add_cylinder(MATS["paint_green"], bx0 + .63 + i * .10,
                       cy + .12, base + 1.09, base + 1.16, .043,
                       seg=8, xf=xf, coll=False)
    fx = bx1 - .95
    B.add_cylinder(MATS["paint_white"], fx, cy + .18, base + 1.06,
                   base + 1.14, .13, seg=10, xf=xf, coll=False)
    for i in range(3):
        B.add_cylinder(MATS["paint_orange" if i % 2 else "paint_red"],
                       fx + (i - 1) * .06, cy + .18, base + 1.14,
                       base + 1.20, .048, seg=8, xf=xf, coll=False)
    B.add_box(MATS["metal_black"], bx0 + .12, cy + .02, base + 1.06,
              bx0 + .62, cy + .28, base + 1.28, xf=xf, coll=False)
    # banquetas na calçada, em frente ao balcão
    for sx in (bx0 + .35, cx, bx1 - .35):
        B.add_cylinder(MATS["metal_gray"], sx, -d / 2 - .52, base,
                       base + .62, .035, seg=6, xf=xf, coll=False)
        B.add_cylinder(MATS["wood"], sx, -d / 2 - .52, base + .62,
                       base + .68, .17, seg=8, xf=xf, coll=False)
    # prateleiras atrás do balcão (segmentos sólidos da parede)
    bottles = ("paint_green", "paint_yellow", "paint_blue", "glass_dark")
    for (sx0, sx1) in ((bx0 + .05, cx - .10), (cx + .10, bx1 - .05)):
        if sx1 - sx0 < .6:
            continue
        for i in range(2):
            z = base + 1.22 + i * .46
            box("wood", sx0, -.98, z, sx1, -.90, z + .05, xf, coll=False)
            n2 = max(2, int((sx1 - sx0) / .34))
            for j in range(n2):
                gx = sx0 + .18 + j * (sx1 - sx0 - .36) / max(1, n2 - 1)
                bottle(xf, gx, -.94, z + .05,
                       bottles[(i + j) % 4], h=.24)
    # balcão de apoio atrás, sob as prateleiras
    bc0, bc1 = bx0 + .05, bx1 - .35
    box("wood_dark", bc0, -.99, base, bc1, -.58, base + .86,
        xf, coll=True, tag="wood")
    box("concrete_light", bc0 - .03, -1.02, base + .86, bc1 + .03, -.55,
        base + .90, xf, coll=False)
    for i in range(2):
        a = bc0 + .04 + i * (bc1 - bc0 - .08) / 2
        b = a + (bc1 - bc0 - .08) / 2 - .03
        box("wood", a, -.575, base + .08, b, -.56, base + .80,
            xf, coll=False)
    # caixas e garrafas de reserva no balcão de apoio
    box("wood", bc0 + .12, -.94, base + .90, bc0 + .52, -.70,
        base + 1.04, xf, coll=False)
    bottle(xf, bc0 + .72, -.80, base + .90, "paint_green", h=.24)
    bottle(xf, bc0 + .86, -.80, base + .90, "paint_yellow", h=.24)
    # lousa de menu na parede, abaixo da viga
    sign(xf, cx, -.87, base + 1.90, "menu_1", w=1.3, h=.45, out=-1)
    # pôster na parede lateral direita, para equilibrar o fundo do bar
    decal_y(xf, w / 2, -2.55, -1.75, base + 1.30, base + 2.00,
            mat="poster_3", out=-1)
    # pôster na parede de fundo, ao lado da porta da cozinha
    decal_x(xf, -0.80, 1.75, 2.55, base + 1.32, base + 1.98,
            mat="poster_2", out=-1, t=TI)
    # luminária pendente sobre o balcão
    B.add_cylinder(MATS["lamp"], cx, cy, base + 2.25, base + 2.42, .10,
                   seg=8, xf=xf, coll=False)
    # toldo e placa
    awning(xf, 0, -d / 2, base + 2.58, min(4.6, w * .72), 1.15,
           mat="cloth_red", out=-1)
    # a face de reboco fica ~9 cm à frente do plano nominal; a placa precisa
    # ficar à frente dela, senão some dentro da parede
    sign(xf, 0, -d / 2 - .09, base + 3.18, sign_mat, w=3.0, h=.62, out=-1)
    # azulejo até 1,10 m nas laterais da fachada, como nos bares de esquina
    # (só nos trechos de parede que realmente existem ao lado do vão)
    for (a, b) in ((-w / 2, oa - .05), (ob + .05, w / 2)):
        if b - a < .05:
            continue
        box("tile_white", a, -d / 2 - .105, base + .02, b, -d / 2 - .045,
            base + 1.10, xf, coll=False)
        box("paint_black", a, -d / 2 - .11, base + 1.10, b, -d / 2 - .04,
            base + 1.14, xf, coll=False)

def potted(xf, x, y, z, size=0.6, seed=0):
    rnd = random.Random(seed)
    B.add_cylinder(MATS["paint_orange"], x, y, z, z + size * .55, size * .26, seg=8,
                   xf=xf, r_top=size * .30)
    for ang in (0, math.pi / 2):
        c, s = math.cos(ang), math.sin(ang)
        s2 = size * .9
        B.add_quad(MATS["leaf_broad"], [xf.p(x - s2 / 2 * c, y - s2 / 2 * s, z + size * .4),
                                         xf.p(x + s2 / 2 * c, y + s2 / 2 * s, z + size * .4),
                                         xf.p(x + s2 / 2 * c, y + s2 / 2 * s, z + size * 1.25),
                                         xf.p(x - s2 / 2 * c, y - s2 / 2 * s, z + size * 1.25)],
                   [(0, 0), (1, 0), (1, 1), (0, 1)])


def graffiti_house(xf, x, y, z, facing, mat):
    """Pequeno grafite na parede, sem cobrir vão."""
    B.add_quad(MATS[mat], [xf.p(x, y, z), xf.p(x + 2.4 * facing, y, z),
                            xf.p(x + 2.4 * facing, y, z + 1.1), xf.p(x, y, z + 1.1)],
               [(0, 0), (1, 0), (1, 1), (0, 1)])


# ---------------------------------------------------------------- móveis
def sofa(xf, x, y, z, w=1.7, d=.68, mat="cloth_red", flip=False):
    """Sofá; flip=True coloca as costas no lado -Y (olhando para +Y)."""
    box(mat, x - w / 2, y, z, x + w / 2, y + d, z + .42, xf, coll=True, tag="wood")
    by0, by1 = (y, y + .12) if flip else (y + d - .12, y + d)
    box(mat, x - w / 2, by0, z + .42, x + w / 2, by1, z + .92, xf, coll=False)
    for dx in (-1, 1):
        box(mat, x + dx * (w / 2 - .10) - .10, y, z + .42,
            x + dx * (w / 2 - .10) + .10, y + d, z + .68, xf, coll=False)
    # almofadas encostadas nas costas
    cy = y + .10 if flip else y + d - .40
    for i in range(2):
        cx = x - w / 2 + .28 + i * (w - .56) / 1.4
        box("cloth_yellow" if i == 0 else "cloth_white", cx - .22, cy, z + .42,
            cx + .22, cy + .30, z + .58, xf, coll=False)


def tv_set(xf, x, y, z, w=1.1, facing=1):
    """TV apoiada na parede em y; facing=-1 deixa a tela virada para -Y."""
    y0, y1 = (y - .42, y) if facing < 0 else (y, y + .42)
    box("wood_dark", x - w / 2, y0, z, x + w / 2, y1, z + .50, xf, coll=True, tag="wood")
    sy = y - .42 if facing < 0 else y + .40
    box("metal_black", x - w / 2 + .06, sy, z + .58, x + w / 2 - .06, sy + .02,
        z + 1.08, xf, coll=False)
    box("glass_dark", x - w / 2 + .10, sy - .001, z + .63, x + w / 2 - .10,
        sy + .001, z + 1.03, xf, coll=False)


def sofa_y(xf, x, y, z, w=1.8, d=.68, mat="cloth_red", face=1):
    """Sofá com o comprimento em Y; face=1 olha para +X, face=-1 para -X."""
    leg = .12
    # pés de madeira e quadro do assento (recuado, lê como móvel, não caixote)
    for lx in (x + .08, x + d - .08):
        for ly in (y - w / 2 + .08, y + w / 2 - .08):
            box("wood_dark", lx - .035, ly - .035, z, lx + .035, ly + .035,
                z + leg, xf, coll=False)
    box(mat, x + .03, y - w / 2 + .03, z + leg, x + d - .03,
        y + w / 2 - .03, z + .40, xf, coll=True, tag="wood")
    # almofadas do assento (duas, com junta no meio)
    for i in range(2):
        cy = y - w / 2 + .10 + i * (w - .20) / 2
        box(mat, x + .08, cy + .015, z + .40, x + d - .10,
            cy + (w - .20) / 2 - .015, z + .54, xf, coll=False)
    # encosto e braços
    bx0, bx1 = (x + .03, x + .17) if face > 0 else (x + d - .17, x + d - .03)
    box(mat, bx0, y - w / 2 + .03, z + .40, bx1, y + w / 2 - .03, z + .94,
        xf, coll=False)
    # almofadas do encosto
    for i in range(2):
        cy = y - w / 2 + .12 + i * (w - .24) / 2
        box(mat, bx0 + (.02 if face > 0 else -.02),
            cy + .02, z + .56, bx1 + (.10 if face > 0 else -.10),
            cy + (w - .24) / 2 - .02, z + .88, xf, coll=False)
    for dy in (-1, 1):
        box(mat, x + .03, y + dy * (w / 2 - .10) - .10, z + .40,
            x + d - .03, y + dy * (w / 2 - .10) + .10, z + .70, xf, coll=False)
    cx = x + .12 if face > 0 else x + d - .42
    for i in range(2):
        cy = y - w / 2 + .30 + i * (w - .60) / 1.4
        box("cloth_yellow" if i == 0 else "cloth_white", cx, cy - .22,
            z + .54, cx + .30, cy + .22, z + .72, xf, coll=False)


def tv_set_y(xf, x, y, z, w=1.15, facing=-1):
    """TV em rack na parede em X; facing=-1 deixa a tela virada para -X."""
    x0, x1 = (x - .42, x) if facing < 0 else (x, x + .42)
    # rack vazado: tampo, prateleira inferior e laterais
    box("wood_dark", x0, y - w / 2, z + .46, x1, y + w / 2, z + .50,
        xf, coll=True, tag="wood")
    box("wood_dark", x0, y - w / 2, z + .12, x1, y + w / 2, z + .16,
        xf, coll=False)
    for sy in (y - w / 2 + .02, y + w / 2 - .06):
        box("wood_dark", x0 + .02, sy, z + .12, x1 - .02, sy + .04,
            z + .46, xf, coll=False)
    for lx in (x0 + .05, x1 - .09):
        for ly in (y - w / 2 + .05, y + w / 2 - .09):
            box("metal_black", lx, ly, z, lx + .04, ly + .04, z + .12,
                xf, coll=False)
    # tela em cima do rack, com moldura e pescoço
    sx = x0 - .02 if facing < 0 else x1 + .02
    box("metal_black", sx, y - w / 2 + .05, z + .50, sx + .03,
        y + w / 2 - .05, z + 1.06, xf, coll=False)
    box("glass_blue", sx - .001 if facing < 0 else sx + .001,
        y - w / 2 + .09, z + .55, sx + .031 if facing < 0 else sx + .032,
        y + w / 2 - .09, z + 1.01, xf, coll=False)
    box("metal_black", (sx + .015) - .06, y - .06, z + .50,
        (sx + .015) + .06, y + .06, z + .56, xf, coll=False)
    # soundbar e roteador com antenas
    box("metal_black", x0 + .08, y - .28, z + .50, x1 - .08, y + .28,
        z + .56, xf, coll=False)
    box("metal_black", x0 + .06, y + .30, z + .50, x0 + .20, y + .44,
        z + .56, xf, coll=False)
    for ax in (x0 + .09, x0 + .17):
        box("metal_black", ax, y + .36, z + .56, ax + .012, y + .372,
            z + .72, xf, coll=False)


def table(xf, x, y, z, w=1.0, d=.6, h=.75, mat="wood"):
    box(mat, x - w / 2, y - d / 2, z + h - .05, x + w / 2, y + d / 2, z + h, xf,
        coll=True, tag="wood")
    for dx in (-1, 1):
        for dy in (-1, 1):
            box("wood_dark", x + dx * (w / 2 - .06) - .03, y + dy * (d / 2 - .06) - .03,
                z, x + dx * (w / 2 - .06) + .03, y + dy * (d / 2 - .06) + .03, z + h - .05,
                xf, coll=False)


def chair(xf, x, y, z, yaw=0, mat="paint_white"):
    c, s = math.cos(yaw), math.sin(yaw)
    def P(px, py):
        return (x + px * c - py * s, y + px * s + py * c)
    for dx in (-.20, .20):
        for dy in (-.20, .20):
            px, py = P(dx, dy)
            box("metal_gray", px - .018, py - .018, z, px + .018, py + .018, z + .44,
                xf, coll=False)
    x0, y0 = P(-.22, -.22); x1, y1 = P(.22, .22)
    box(mat, min(x0, x1), min(y0, y1), z + .42, max(x0, x1), max(y0, y1),
        z + .47, xf, coll=False)
    x0, y0 = P(-.22, .18); x1, y1 = P(.22, .22)
    box(mat, min(x0, x1), min(y0, y1), z + .47, max(x0, x1), max(y0, y1),
        z + .90, xf, coll=False)


def bed(xf, x, y, z, w=1.4, l=1.9, mat="wood_dark", sheet="cloth_white"):
    box(mat, x - w / 2, y, z, x + w / 2, y + l, z + .38, xf, coll=True, tag="wood")
    box(sheet, x - w / 2 + .04, y + .04, z + .38, x + w / 2 - .04, y + l - .04,
        z + .55, xf, coll=False)
    box(sheet, x - w / 2 + .04, y + l - .45, z + .55, x + w / 2 - .04, y + l - .04,
        z + .66, xf, coll=False)
    for i, cx in enumerate((x - w / 4, x + w / 4)):
        box("cloth_white", cx - .28, y + .12, z + .55, cx + .28, y + .48, z + .68,
            xf, coll=False)
    box(mat, x - w / 2 - .05, y - .08, z, x + w / 2 + .05, y, z + .95, xf, coll=False)


def wardrobe(xf, x, y, z, w=1.0, d=.55, h=2.0, face=1):
    box("wood", x - w / 2, y, z, x + w / 2, y + d, z + h, xf, coll=True, tag="wood")
    fy = y + d if face > 0 else y
    o = .01 if face > 0 else -.01
    box("wood_dark", x - w / 2 + .03, fy - .01, z + .04, x - .01, fy + .01, z + h - .04,
        xf, coll=False)
    box("wood_dark", x + .01, fy - .01, z + .04, x + w / 2 - .03, fy + .01, z + h - .04,
        xf, coll=False)
    # puxadores e fresta central, para ler como armário e não como caixote
    for hx in (x - .055, x + .055):
        box("chrome", hx - .012, fy + o, z + 1.02, hx + .012,
            fy + o * 3.5, z + 1.24, xf, coll=False)
    box("wood_dark", x - .008, fy + o, z + .04, x + .008, fy + o * 1.4,
        z + h - .04, xf, coll=False)


def fridge(xf, x, y, z):
    box("paint_white", x - .34, y, z, x + .34, y + .68, z + 1.72, xf, coll=True, tag="metal")
    # porta de frente (+Y)
    box("metal_gray", x - .34, y + .66, z + .95, x + .34, y + .69, z + .98, xf, coll=False)
    box("metal_gray", x + .24, y + .68, z + 1.05, x + .30, y + .71, z + 1.35, xf, coll=False)
    # porta lateral (+X), que é o lado visto do bar
    box("metal_gray", x + .335, y + .10, z + .95, x + .365, y + .58, z + .98, xf, coll=False)
    box("metal_gray", x + .335, y + .50, z + 1.05, x + .365, y + .56, z + 1.35, xf, coll=False)
    box("metal_black", x + .335, y + .20, z + 1.42, x + .360, y + .40, z + 1.52, xf, coll=False)


def stove(xf, x, y, z):
    box("metal_gray", x - .30, y, z, x + .30, y + .60, z + .88, xf, coll=True, tag="metal")
    box("metal_black", x - .27, y + .03, z + .88, x + .27, y + .57, z + .91, xf, coll=False)
    for dx in (-.14, .14):
        for dy in (.16, .44):
            B.add_cylinder(MATS["metal_black"], x + dx, y + dy, z + .91, z + .925, .09,
                           seg=10, xf=xf)
    box("glass_dark", x - .25, y - .01, z + .18, x + .25, y + .01, z + .55, xf, coll=False)


def kitchen_counter(xf, x0, x1, y, z, d=.60):
    box("wood", x0, y, z, x1, y + d, z + .88, xf, coll=True, tag="wood")
    box("concrete_light", x0 - .02, y - .02, z + .88, x1 + .02, y + d + .02, z + .92,
        xf, coll=False)
    # portas
    n = max(1, int((x1 - x0) / .55))
    for i in range(n):
        a = x0 + (x1 - x0) * i / n
        b = x0 + (x1 - x0) * (i + 1) / n
        box("wood_dark", a + .02, y + d, z + .08, b - .02, y + d + .012, z + .82, xf,
            coll=False)


def sink_unit(xf, x, y, z):
    box("metal_gray", x - .28, y + .10, z + .92, x + .28, y + .50, z + .94, xf, coll=False)
    box("metal_gray", x - .23, y + .15, z + .90, x + .23, y + .45, z + .93, xf, coll=False)
    B.add_cylinder(MATS["chrome"], x, y + .10, z + .92, z + 1.12, .018, seg=6, xf=xf)
    box("chrome", x - .02, y + .08, z + 1.10, x + .02, y + .22, z + 1.13, xf, coll=False)


def toilet(xf, x, y, z):
    box("plaster_white", x - .20, y, z + .55, x + .20, y + .20, z + .82, xf, coll=False)
    B.add_cylinder(MATS["plaster_white"], x, y + .38, z + .25, z + .42, .20, seg=12,
                   xf=xf, r_top=.17)
    B.add_cylinder(MATS["plaster_white"], x, y + .38, z + .42, z + .46, .19, seg=12,
                   xf=xf, r_top=.17)
    box("plaster_white", x - .16, y + .22, z + .46, x + .16, y + .52, z + .50, xf,
        coll=False)


def bath_sink(xf, x, y, z):
    B.add_cylinder(MATS["plaster_white"], x, y, z + .72, z + .82, .20, seg=12, xf=xf)
    B.add_cylinder(MATS["chrome"], x, y, z + .82, z + .94, .015, seg=6, xf=xf)
    box("glass_dark", x - .28, y - .02, z + 1.15, x + .28, y + .02, z + 1.65, xf,
        coll=False)


def shower(xf, x0, x1, y0, y1, z):
    box("tile_white", x0, y0, z, x1, y1, z + .06, xf, coll=False)
    # paredes revestidas até 1,6 m
    box("tile_white", x0, y0, z, x0 + .02, y1, z + 1.6, xf, coll=False)
    box("tile_white", x0, y0, z, x1, y0 + .02, z + 1.6, xf, coll=False)
    B.add_cylinder(MATS["chrome"], x1 - .10, y0 + .10, z + 1.6, z + 2.05, .016, seg=6, xf=xf)
    box("chrome", x1 - .18, y0 + .06, z + 2.02, x1 - .10, y0 + .12, z + 2.05, xf, coll=False)
    # cortina
    box("cloth_white", x0 + .06, y0 + .02, z + .10, x0 + .09, y1 - .05, z + 1.95, xf,
        coll=False)


def ceiling_lamp(xf, x, y, z):
    box("metal_black", x - .012, y - .012, z, x + .012, y + .012, z + .22, xf, coll=False)
    B.add_cylinder(MATS["lamp"], x, y, z - .10, z, .11, seg=8, xf=xf)


def ceiling_fan(xf, x, y, z):
    B.add_cylinder(MATS["metal_black"], x, y, z, z + .18, .02, seg=6, xf=xf)
    B.add_cylinder(MATS["metal_gray"], x, y, z - .10, z, .13, seg=10, xf=xf)
    for i in range(3):
        a = 2 * math.pi * i / 3
        dx, dy = math.cos(a), math.sin(a)
        B.add_quad(MATS["wood"], [xf.p(x + dx * .10, y + dy * .10, z - .06),
                                   xf.p(x + dx * .70 - dy * .08, y + dy * .70 + dx * .08, z - .06),
                                   xf.p(x + dx * .70 + dy * .08, y + dy * .70 - dx * .08, z - .04),
                                   xf.p(x + dx * .10, y + dy * .10, z - .04)],
                   [(0, 0), (1, 0), (1, 1), (0, 1)])


def curtain(xf, x, y, z0, z1, width, mat="fabric_cream"):
    """Duas cortinas com dobras, vara e sanefa."""
    for dx in (-1, 1):
        cx = x + dx * width / 2
        # três faixas com profundidades alternadas: a luz marca as dobras
        for k, off in enumerate((-.052, 0, .052)):
            dep = .022 + (.014 if k == 1 else 0)
            box(mat, cx - .075 + off, y, z0,
                cx + .075 + off, y + dep, z1, xf, coll=False)
    # vara de metal e sanefa, para não ler como painel solto
    B.add_tube(MATS["metal_gray"],
               [xf.p(x - width / 2 - .14, y + .035, z1 + .03),
                xf.p(x + width / 2 + .14, y + .035, z1 + .03)],
               radius=.012, sides=5)
    box(mat, x - width / 2 - .14, y, z1 - .03,
        x + width / 2 + .14, y + .045, z1 + .10, xf, coll=False)


def rug(xf, x, y, z, w=1.6, d=1.0, mat="cloth_yellow"):
    box(mat, x - w / 2, y - d / 2, z, x + w / 2, y + d / 2, z + .008, xf, coll=False)


def picture(xf, x, y, z, w=.6, h=.45, out=1, mat="paint_cream"):
    """Quadro numa parede que corre em X (normal ±Y)."""
    if out >= 0:
        f0, f1, p0, p1 = y, y + .03, y + .03, y + .05
    else:
        f0, f1, p0, p1 = y - .03, y, y - .05, y - .03
    box("wood_dark", x - w / 2, f0, z, x + w / 2, f1, z + h, xf, coll=False)
    box(mat, x - w / 2 + .04, p0, z + .04, x + w / 2 - .04, p1,
        z + h - .04, xf, coll=False)


def picture_y(xf, x, y, z, w=.6, h=.45, out=-1, mat="paint_cream"):
    """Quadro numa parede que corre em Y (normal ±X)."""
    if out >= 0:
        f0, f1, p0, p1 = x, x + .03, x + .03, x + .05
    else:
        f0, f1, p0, p1 = x - .03, x, x - .05, x - .03
    box("wood_dark", f0, y - w / 2, z, f1, y + w / 2, z + h, xf, coll=False)
    box(mat, p0, y - w / 2 + .04, z + .04, p1, y + w / 2 - .04,
        z + h - .04, xf, coll=False)


def frame_x(xf, y, x0, x1, z0, z1, mat="poster_4", out=-1):
    """Chapa de madeira + cartaz numa parede em X (normal ±Y)."""
    if mat not in MATS:
        return
    a, b = (y - .006, y - .001) if out < 0 else (y + .001, y + .006)
    t = .045
    box("wood_dark", x0 - t, a, z0 - t, x1 + t, b, z1 + t,
        xf, coll=False)
    decal_x(xf, y + out * .014, x0, x1, z0, z1, mat, out=out, t=0)


def frame_y(xf, x, y0, y1, z0, z1, mat="poster_3", out=-1):
    """Chapa de madeira + cartaz numa parede em Y (normal ±X)."""
    if mat not in MATS:
        return
    a, b = (x - .016, x - .009) if out < 0 else (x + .001, x + .007)
    t = .045
    box("wood_dark", a, y0 - t, z0 - t, b, y1 + t, z1 + t,
        xf, coll=False)
    decal_y(xf, x + out * .014, y0, y1, z0, z1, mat, out=out, t=0)


def shelf_y(xf, x, y, z, w=.9, out=-1):
    """Prateleira de parede (normal ±X) com livros, acima do sofá/cama."""
    x0, x1 = sorted((x, x + out * .20))
    box("wood_dark", x0, y - w / 2, z, x1, y + w / 2, z + .035,
        xf, coll=False)
    for dy in (-w / 2 + .06, w / 2 - .06):
        box("metal_black", x0 + .02, y + dy - .02, z - .16,
            x1 - .02, y + dy + .02, z, xf, coll=False)
    cols = ["paint_red", "paint_blue", "paint_yellow", "paint_green"]
    for i in range(4):
        by = y - w / 2 + .09 + i * .17
        box(cols[i], x0 + .03, by, z + .035, x1 - .03, by + .12,
            z + .255, xf, coll=False)


# ---------------------------------------------------------------- casa
def build_house(x, y, z, w, d, floors=2, yaw=0, seed=0, style=None,
                enterable=True, shop=False, open_shop=False, roof="flat",
                detail=True, name="", layout=None, plan=None,
                sign_mat="sign_2"):
    rnd = random.Random(seed)
    if layout is None:
        layout = seed % 3
    # planta da casca: 0 clássica (escada oeste), 1 porta central + TV no
    # painel da escada, 2 espelhada (escada leste, porta leste, TV oeste)
    if plan is None:
        plan = 2 if layout == 2 else (1 if layout == 1 else 0)
    stair_side = 1 if plan == 2 else -1
    door_side = 1 if plan in (1, 2) else -1
    # cozinha/banheiro sempre do lado oposto à escada. A planta 1 também
    # espelhava o banheiro para o lado da escada e a parede do box cortava
    # a subida no meio.
    mx = -1 if plan == 2 else 1
    if style is None:
        front = rnd.choice(PAINTS)
        if rnd.random() < 0.24:
            front = rnd.choice(BRICKS)
        upper = front if rnd.random() < .45 else rnd.choice(PAINTS + BRICKS)
        style = {"front": front, "upper": upper,
                 "side": rnd.choice(SIDES), "back": rnd.choice(SIDES)}
    xf = Xf(x, y, z, yaw)
    top = floors * FH
    STATS["houses"] += 1
    info = {"name": name, "x": x, "y": y, "z": z, "w": w, "d": d,
            "floors": floors, "enterable": enterable, "shop": shop,
            "open_shop": open_shop, "yaw": yaw, "columns": 0, "beams": 0,
            "lintels": 0, "rooms": [], "doors": 0, "windows": 0,
            "layout": layout, "plan": plan}
    door_start = len(DOORS)

    # ---- fundação / embasamento
    box("concrete_dark", -w / 2 - .10, -d / 2 - .10, -0.80,
        w / 2 + .10, d / 2 + .10, BASE, xf, coll=True, tag="concrete")
    # piso do térreo
    floor_finish(xf, -w / 2 + TE, -d / 2 + TE, w / 2 - TE, d / 2 - TE, BASE)

    # ---- escada interna (frente esquerda na planta 0; frente direita na 2)
    stair_w = 1.00
    if stair_side < 0:
        sx0 = -w / 2 + .10
        sx1 = sx0 + stair_w
    else:
        sx1 = w / 2 - .10
        sx0 = sx1 - stair_w
    sy0 = -d / 2 + .45
    run = .26
    # O último degrau não pode entrar na parede dos fundos (local y=2.00):
    # era isso que prendia o jogador no topo da escada do bar, entre a laje
    # do beco e a parede do quarto, e deixava ele atravessar a parede ao
    # apertar S. Limita o número de degraus para sobrar 0,35 m (o raio do
    # jogador) entre o degrau e a face sul dessa parede.
    steps = max(10, int(round((FH - BASE) / .18)))
    fit = int(math.floor((2.00 - TI / 2 - .35 - sy0) / run))
    steps = max(10, min(steps, fit))
    rise = (FH - BASE) / steps
    sy1 = sy0 + steps * run
    has_stair = floors > 1
    # o vão da laje vai até a parede: sobrar uma tira de 10 cm entre a parede
    # e a escada criava um "corrimão" de piso em y=2,85 dentro do vão. O
    # jogador andava sobre essa tira (o raio de 0,35 m encostava nela) e não
    # descia a escada.
    hx0 = sx0 - .10 if stair_side < 0 else sx0
    hx1 = sx1 + .10 if stair_side > 0 else sx1
    hole = (hx0, sy0, hx1, sy1) if has_stair else None

    # ---- paredes externas do térreo
    door_cx = door_side * (1.05 if w >= 4.6 else w * .18)
    win_cx = -door_side * (1.35 if w >= 4.6 else w * .20)
    front_open = []
    if shop:
        if open_shop:
            # vão largo: o balcão (shop_front) ocupa a direita e sobra a
            # passagem da esquerda, ao lado da escada interna. O vão precisa
            # cobrir a largura da escada: antes o batente ficava a 10 cm do
            # círculo do jogador e ele não conseguia alinhar para subir.
            a, b = -min(4.4, w * .80) / 2, min(4.4, w * .80) / 2
            if stair_side < 0:
                a = min(a, sx0)
            else:
                b = max(b, sx1)
            front_open.append(((a + b) / 2, b - a, BASE, BASE + 2.55))
        else:
            front_open.append((0.0, min(2.6, w * .52), BASE, BASE + 2.40))
    else:
        front_open.append((door_cx, .92, BASE, BASE + DOOR_H))
        front_open.append((win_cx, 1.15, BASE + WIN_Z0, BASE + WIN_Z1))
    back_open = [(-w * .18, .80, BASE + 1.10, BASE + 2.10),
                 (w * .22, .80, BASE + 1.10, BASE + 2.10)]
    side_l_open = [(-2.9, .80, BASE + 1.10, BASE + 2.10),
                   (3.2, .80, BASE + 1.10, BASE + 2.10)]
    side_r_open = [(-2.9, .80, BASE + 1.10, BASE + 2.10),
                   (0.2, .50, BASE + 1.75, BASE + 2.15),
                   (3.2, .80, BASE + 1.10, BASE + 2.10)]
    wall_x(xf, -d / 2, -w / 2, w / 2, BASE, FH, TE, front_open, style["front"], tag="brick")
    wall_x(xf, d / 2, -w / 2, w / 2, BASE, FH, TE, back_open, style["back"], tag="brick")
    wall_y(xf, -w / 2, -d / 2, d / 2, BASE, FH, TE, side_l_open, style["side"], tag="brick")
    wall_y(xf, w / 2, -d / 2, d / 2, BASE, FH, TE, side_r_open, style["side"], tag="brick")
    info["lintels"] += len(front_open) + len(back_open) + len(side_l_open) + len(side_r_open)
    info["door_local"] = [round(0.0 if shop else door_cx, 3), round(-d / 2, 3)]
    info["base"] = BASE

    # ---- paredes internas do térreo
    # layout 1/2 espelham cozinha/banheiro; a parede da cozinha começa depois
    # da escada, então o vão de passagem acompanha o lado da escada
    wx0 = -w / 2 + 1.25 if stair_side < 0 else -w / 2
    wx1 = w / 2 if stair_side < 0 else w / 2 - 1.25
    wall_x(xf, -0.80, wx0, wx1, BASE, FH, TI,
           [(stair_side * 0.45, 2.25, BASE, BASE + 2.20)], "plaster_gray", tag="plaster")
    # banheiro x = ±0,70 (layout 1 inverte o lado)
    wall_y(xf, mx * 0.70, -0.80, 1.20, BASE, FH, TI,
           [(0.05, .72, BASE, BASE + 2.00)], "plaster_white", tag="plaster")
    # fundo do banheiro
    bx0, bx1 = sorted((mx * 0.70, mx * w / 2))
    wall_x(xf, 1.20, bx0, bx1, BASE, FH, TI, [], "plaster_white", tag="plaster")
    # parede do quarto dos fundos, com porta
    wall_x(xf, 2.00, -w / 2, w / 2, BASE, FH, TI,
           [(mx * 1.55, .82, BASE, BASE + 2.05)], "plaster_gray", tag="plaster")
    info["rooms"] += ["sala", "cozinha", "banheiro", "quarto_fundos"]
    info["doors"] += 1

    # ---- esquadrias do térreo
    if shop:
        if open_shop:
            # bar aberto para a rua/beco
            shop_front(xf, w, d, BASE, sign_mat=sign_mat, open_a=a, open_b=b,
                       stair_side=stair_side)
        else:
            # vão de loja (porta de enrolar)
            door(xf, "x", -d / 2, 0.0, min(2.6, w * .52), BASE, 2.40,
                 mat="metal_gate", angle=0.0, coll=False, ext=True)
        info["doors"] += 1
    else:
        door(xf, "x", -d / 2, door_cx, .92, BASE, DOOR_H,
             mat=rnd.choice(["metal_door_blue", "metal_door_green", "wood_dark"]),
             angle=-rnd.uniform(1.25, 1.65) if enterable else 0.0,
             coll=not enterable, ext=True)
        info["doors"] += 1
        if rnd.random() < .45:
            awning(xf, door_cx, -d / 2, BASE + 2.32, 1.7, .95,
                   mat=rnd.choice(["cloth_red", "cloth_yellow", "cloth_blue",
                                   "tarp_blue", "tarp_gray"]), out=-1)
        window(xf, "x", -d / 2, win_cx, 1.15, BASE + WIN_Z0, BASE + WIN_Z1,
               out=-1, bars=rnd.random() < .7, shutter=rnd.random() < .2,
               inside=enterable)
        info["windows"] += 1
    for (cx, ww, oz0, oz1) in back_open:
        window(xf, "x", d / 2, cx, ww, oz0, oz1, out=1,
               bars=rnd.random() < .5, inside=enterable)
        info["windows"] += 1
    for (cy, ww, oz0, oz1) in side_l_open:
        window(xf, "y", -w / 2, cy, ww, oz0, oz1, out=-1,
               bars=rnd.random() < .5, inside=enterable)
        info["windows"] += 1
    for (cy, ww, oz0, oz1) in side_r_open:
        window(xf, "y", w / 2, cy, ww, oz0, oz1, out=1,
               bars=rnd.random() < .5, inside=enterable)
        info["windows"] += 1

    # ---- laje do térreo / pavimento superior
    if floors > 1:
        slab(xf, -w / 2, -d / 2, w / 2, d / 2, FH, hole=hole)
        # guarda-corpo do vão
        rail_x = sx1 if stair_side < 0 else sx0
        # deixa o trecho final sem grade: é por ali que se sai da escada
        # para o corredor de cima (antes a grade visual atravessava o corpo).
        railing_y(xf, rail_x, sy0, sy1 - 1.25, FH)
        railing(xf, sx0, sy0, sx1, FH)
        # escada
        stair(xf, (sx0 + sx1) / 2, sy0, BASE, stair_w, steps, rise, run,
              rail=True, rail_side=-stair_side)

    # ---- pavimentos superiores
    for f in range(1, floors):
        fz = f * FH
        # paredes externas com janelas
        if shop and f == 1:
            ufront = [(-1.15, 1.0, fz + WIN_Z0, fz + WIN_Z1),
                      (1.15, 1.0, fz + WIN_Z0, fz + WIN_Z1)]
        else:
            ufront = [(-1.15, 1.0, fz + WIN_Z0, fz + WIN_Z1),
                      (1.15, 1.0, fz + WIN_Z0, fz + WIN_Z1)]
        uback = [(-1.15, .95, fz + WIN_Z0, fz + WIN_Z1),
                 (1.15, .95, fz + WIN_Z0, fz + WIN_Z1)]
        uside_l = [(-2.9, .85, fz + WIN_Z0, fz + WIN_Z1)]
        uside_r = [(-2.9, .85, fz + WIN_Z0, fz + WIN_Z1),
                   (0.2, .50, fz + 1.75, fz + 2.15)]
        wall_x(xf, -d / 2, -w / 2, w / 2, fz, fz + FH, TE, ufront, style["upper"], tag="brick")
        wall_x(xf, d / 2, -w / 2, w / 2, fz, fz + FH, TE, uback, style["back"], tag="brick")
        wall_y(xf, -w / 2, -d / 2, d / 2, fz, fz + FH, TE, uside_l, style["side"], tag="brick")
        wall_y(xf, w / 2, -d / 2, d / 2, fz, fz + FH, TE, uside_r, style["side"], tag="brick")
        info["lintels"] += len(ufront) + len(uback) + len(uside_l) + len(uside_r)
        for (cx, ww, oz0, oz1) in ufront:
            window(xf, "x", -d / 2, cx, ww, oz0, oz1, out=-1,
                   bars=rnd.random() < .55, shutter=rnd.random() < .2)
            info["windows"] += 1
        for (cx, ww, oz0, oz1) in uback:
            window(xf, "x", d / 2, cx, ww, oz0, oz1, out=1,
                   bars=rnd.random() < .5)
            info["windows"] += 1
        for (cy, ww, oz0, oz1) in uside_l:
            window(xf, "y", -w / 2, cy, ww, oz0, oz1, out=-1,
                   bars=rnd.random() < .5)
            info["windows"] += 1
        for (cy, ww, oz0, oz1) in uside_r:
            window(xf, "y", w / 2, cy, ww, oz0, oz1, out=1,
                   bars=rnd.random() < .5)
            info["windows"] += 1
        # varanda saliente na fachada
        if detail and rnd.random() < .55:
            balcony(xf, 0.0, -d / 2, fz, w=min(2.6, w * .55), depth=.80,
                    rail_mat=("metal_green"
                              if style["front"] in ("plaster_teal", "plaster_green")
                              else "metal_black"))

        # paredes internas do pavimento superior
        # corredor junto à escada; quarto da frente do lado oposto. O corredor
        # tem de sobrar mais que o diâmetro do jogador (0,70 m): com a parede
        # em 0,60 sobravam 0,74 m e não dava para andar até o quarto da frente.
        ux = stair_side
        wall_y(xf, ux * 0.45, -d / 2, -0.80, fz, fz + FH, TI,
               [(-1.55, .82, fz, fz + 2.05)], "plaster_gray", tag="plaster")
        # banheiro
        wall_y(xf, -ux * 0.70, -0.80, 1.20, fz, fz + FH, TI,
               [(0.05, .72, fz, fz + 2.00)], "plaster_white", tag="plaster")
        wall_x(xf, 1.20, *sorted((-ux * 0.70, -ux * w / 2)), fz, fz + FH, TI,
               [], "plaster_white", tag="plaster")
        wall_x(xf, -0.80, *sorted((ux * 0.60, -ux * w / 2)), fz, fz + FH, TI,
               [], "plaster_white", tag="plaster")
        # quarto dos fundos
        wall_x(xf, 2.00, -w / 2, w / 2, fz, fz + FH, TI,
               [(ux * 0.05, .82, fz, fz + 2.05)], "plaster_gray", tag="plaster")
        info["rooms"] += ["quarto_frente", "quarto_fundos", "banheiro", "circulacao"]
        info["doors"] += 2
        # portas internas
        door(xf, "y", ux * 0.45, -1.55, .82, fz, 2.05,
             mat="wood_dark", angle=1.35, coll=False)
        door(xf, "y", -ux * 0.70, 0.05, .72, fz, 2.00,
             mat="wood_dark", angle=1.30, coll=False)
        door(xf, "x", 2.00, ux * 0.05, .82, fz, 2.05,
             mat="wood_dark", angle=1.40, coll=False)
        if enterable:
            # forro claro: a laje crua deixava o teto preto nos stills
            forro(xf, w, d, fz, hole if f < floors - 1 else None)
            # luminária e parede do fundo decorada (poster + prateleira)
            lx = ux * max(.8, (w / 2 - .75) * .55)
            ceiling_lamp(xf, lx, 1.55, fz + FH - .12)
            poster = ["poster_1", "poster_3", "poster_5",
                      "poster_7"][(seed + f) % 4]
            face = w / 2 - TE / 2 - .002
            frame_y(xf, face, 1.32, 1.84, fz + .96, fz + 1.58,
                    poster, out=-1)
            shelf_y(xf, w / 2 - TE / 2, 1.58, fz + 1.92,
                    w=.68, out=-1)
            # interruptor e eletroduto, para a parede não ficar chapada
            sx0, sx1 = sorted((w / 2 - TE / 2, w / 2 - TE / 2 - .018))
            box("metal_white", sx0, 1.25, fz + 1.05, sx1, 1.33,
                fz + 1.17, xf, coll=False)
            px0, px1 = sorted((w / 2 - TE / 2, w / 2 - TE / 2 - .010))
            box("metal_gray", px0, 1.285, fz + .06, px1, 1.295,
                fz + 1.05, xf, coll=False)
        if f < floors - 1:
            # lance seguinte, empilhado sobre o primeiro, com vão na laje
            stair(xf, (sx0 + sx1) / 2, sy0, fz, stair_w, steps, rise, run,
                  rail=True, rail_side=-stair_side)
            slab(xf, -w / 2, -d / 2, w / 2, d / 2, fz + FH, hole=hole)
            info["note"] = "escada interna até o último pavimento"

    # ---- cintas e colunas (por fora, cobrindo todos os níveis)
    columns_perimeter(xf, w, d, BASE, top + BEAM, shop=shop)
    info["columns"] = (3 if w >= 4.6 else 2) * (3 if d >= 7 else 2) + (4 if d > 8.2 else 0)
    if shop:
        info["columns"] -= 1  # coluna central da frente não é desenhada
    for f in range(floors + 1):
        ring_beams(xf, w, d, f * FH)
        info["beams"] += 4

    # ---- telhado
    if roof == "gable" and floors == 1:
        # duas águas simples com beiral
        along_x = w >= d
        rh = 1.15
        pmat = style["side"]
        if along_x:
            hw, hd = w / 2 + .40, d / 2 + .40
            B.add_quad(MATS["roof_rust"], [xf.p(-hw, -hd, top), xf.p(hw, -hd, top),
                                            xf.p(hw, 0, top + rh), xf.p(-hw, 0, top + rh)],
                       [(0, 0), (w / 1.6, 0), (w / 1.6, d / 3.2), (0, d / 3.2)])
            B.add_quad(MATS["roof_rust"], [xf.p(hw, hd, top), xf.p(-hw, hd, top),
                                            xf.p(-hw, 0, top + rh), xf.p(hw, 0, top + rh)],
                       [(0, 0), (w / 1.6, 0), (w / 1.6, d / 3.2), (0, d / 3.2)])
            B.add_tri(MATS[pmat], [xf.p(-w/2, -d/2, top), xf.p(-w/2, d/2, top),
                                    xf.p(-w/2, 0, top + rh)], [(0,0),(d/2,0),(d/4,rh/2)])
            B.add_tri(MATS[pmat], [xf.p(w/2, d/2, top), xf.p(w/2, -d/2, top),
                                    xf.p(w/2, 0, top + rh)], [(0,0),(d/2,0),(d/4,rh/2)])
        else:
            hw, hd = w / 2 + .40, d / 2 + .40
            B.add_quad(MATS["roof_rust"], [xf.p(-hw, hd, top), xf.p(-hw, -hd, top),
                                            xf.p(0, -hd, top + rh), xf.p(0, hd, top + rh)],
                       [(0, 0), (d / 1.6, 0), (d / 1.6, w / 3.2), (0, w / 3.2)])
            B.add_quad(MATS["roof_rust"], [xf.p(hw, -hd, top), xf.p(hw, hd, top),
                                            xf.p(0, hd, top + rh), xf.p(0, -hd, top + rh)],
                       [(0, 0), (d / 1.6, 0), (d / 1.6, w / 3.2), (0, w / 3.2)])
            B.add_tri(MATS[pmat], [xf.p(w/2, -d/2, top), xf.p(-w/2, -d/2, top),
                                    xf.p(0, -d/2, top + rh)], [(0,0),(w/2,0),(w/4,rh/2)])
            B.add_tri(MATS[pmat], [xf.p(-w/2, d/2, top), xf.p(w/2, d/2, top),
                                    xf.p(0, d/2, top + rh)], [(0,0),(w/2,0),(w/4,rh/2)])
        # cumeeira
        box("metal_gray", -w/2 - .4 if along_x else -.05, -.05 if along_x else -d/2 - .4,
            top + rh - .04, w/2 + .4 if along_x else .05, .05 if along_x else d/2 + .4,
            top + rh + .06, xf, coll=False)
        # mureta de arremate
        box("plaster_white", -w/2, -d/2, top, w/2, -d/2 + .12, top + .45, xf, coll=False)
    else:
        roof_flat(xf, w, d, top, parapet=.72,
                  parapet_mat=(style["upper"] if floors > 1 else style["front"]))
        # manchas de ferrugem/musgo na laje: no aéreo e no mirante o telhado
        # não pode ser uma placa cinza uniforme
        for k in range(2):
            sx = rnd.uniform(-w / 2 + .35, w / 2 - .35)
            sy = rnd.uniform(-d / 2 + .35, d / 2 - .35)
            sw = rnd.uniform(.55, 1.55)
            sd = rnd.uniform(.35, 1.0)
            B.add_quad(MATS["stain_rust" if k == 0 else "stain_green"],
                       [xf.p(sx - sw / 2, sy - sd / 2, top + SLAB + .002),
                        xf.p(sx + sw / 2, sy - sd / 2, top + SLAB + .002),
                        xf.p(sx + sw / 2, sy + sd / 2, top + SLAB + .002),
                        xf.p(sx - sw / 2, sy + sd / 2, top + SLAB + .002)],
                       [(0, 0), (1, 0), (1, 1), (0, 1)])
        # barracão em algumas lajes
        if detail and rnd.random() < .45 and w >= 4.2 and d >= 6.5:
            bw, bd = min(2.2, w * .45), min(2.0, d * .28)
            bx = rnd.uniform(-w / 2 + bw / 2 + .3, w / 2 - bw / 2 - .3)
            by = rnd.uniform(-d / 2 + bd / 2 + .3, d / 2 - bd / 2 - .3)
            bz = top + SLAB
            box(style["side"], bx - bw / 2, by - bd / 2, bz, bx + bw / 2, by + bd / 2,
                bz + 2.05, xf, coll=True, tag="brick")
            box("roof_rust", bx - bw / 2 - .18, by - bd / 2 - .18, bz + 2.05,
                bx + bw / 2 + .18, by + bd / 2 + .18, bz + 2.13, xf, coll=False)
            box("wood_dark", bx - .32, by - bd / 2 - .02, bz, bx + .32, by - bd / 2 + .02,
                bz + 1.95, xf, coll=False)
        # caixa d'água em quase todas as casas
        if rnd.random() < .95:
            tx = rnd.choice([-w / 2 + .85, w / 2 - .85])
            ty = rnd.choice([-d / 2 + .85, d / 2 - .85])
            water_tank(xf, tx, ty, top + SLAB,
                       mat=rnd.choice(["water_tank", "water_tank",
                                       "tank_black", "tank_black",
                                       "tank_white"]))
        if detail:
            if rnd.random() < .45:
                sat_dish(xf, rnd.uniform(-w / 2 + .6, w / 2 - .6),
                         rnd.uniform(-d / 2 + .6, d / 2 - .6), top + SLAB)
            if rnd.random() < .40:
                antenna(xf, rnd.uniform(-w / 2 + .5, w / 2 - .5),
                        rnd.uniform(-d / 2 + .5, d / 2 - .5), top + SLAB)
            if w >= 4.6:
                clothesline(xf, -w / 2 + .6, rnd.uniform(-d / 2 + 1.0, d / 2 - 1.0),
                            w / 2 - .6, rnd.uniform(-d / 2 + 1.0, d / 2 - 1.0),
                            top + SLAB)
            # segundo varal, caixas e tambor: laje habitada
            if w >= 4.2 and rnd.random() < .55:
                clothesline(xf, -w / 2 + .5, rnd.uniform(-d / 2 + 1.1, d / 2 - 1.1),
                            w / 2 - .5, rnd.uniform(-d / 2 + 1.1, d / 2 - 1.1),
                            top + SLAB + .06)
            for _ in range(rnd.randint(1, 3)):
                bx = rnd.uniform(-w / 2 + .6, w / 2 - .6)
                by = rnd.uniform(-d / 2 + .6, d / 2 - .6)
                box("wood_dark", bx - .25, by - .20, top + SLAB,
                    bx + .25, by + .20, top + SLAB + rnd.uniform(.25, .45),
                    xf, coll=False)
            if rnd.random() < .35:
                B.add_cylinder(MATS["tank_black"],
                               rnd.uniform(-w / 2 + .6, w / 2 - .6),
                               rnd.uniform(-d / 2 + .6, d / 2 - .6),
                               top + SLAB, top + SLAB + .9, .32, seg=10,
                               xf=xf, coll=False)
            for _ in range(rnd.randint(0, 3)):
                potted(xf, rnd.uniform(-w / 2 + .5, w / 2 - .5),
                       rnd.uniform(-d / 2 + .5, d / 2 - .5), top + SLAB,
                       size=rnd.uniform(.45, .8), seed=rnd.randint(0, 999))
            # escada/ladder de acesso à laje
            ladder(xf, w / 2 - .15, d / 2 - .35, top - 1.8, top + SLAB + .15)

    # ---- detalhes de fachada
    if detail:
        # ar-condicionado
        if rnd.random() < .55 and floors >= 1:
            ac_unit(xf, rnd.choice([-w * .30, w * .30]), -d / 2 - .01,
                    FH + 1.55, out=-1)
        # medidor e tubulação
        meter_box(xf, -w / 2 + .45, -d / 2 - .01, BASE + 1.35, out=-1)
        downpipe(xf, w / 2 - .18, -d / 2 - .01, BASE, top - .15, out=-1)
        # cano de água na lateral
        B.add_cylinder(MATS["metal_gray"], w / 2 + .10, -d / 2 + .5, BASE, top - .2,
                       .028, seg=6, xf=xf)
        # luminária sobre a porta
        wall_lamp(xf, door_cx, -d / 2 - .01, BASE + 2.35, out=-1)
        # vasos
        if rnd.random() < .55:
            potted(xf, -w / 2 + .35, -d / 2 - .35, 0, size=.55, seed=rnd.randint(0, 999))
        if shop:
            sign(xf, 0.0, -d / 2, BASE + 2.52, f"sign_{rnd.randint(1, 10)}",
                 w=min(3.0, w * .55), h=.55, out=-1)
            awning(xf, 0.0, -d / 2, BASE + 2.45, min(3.4, w * .62), 1.25,
                   mat="cloth_red" if rnd.random() < .5 else "cloth_yellow", out=-1)
        # grafite nas laterais
        if rnd.random() < .55:
            side = rnd.choice([-1, 1])
            xg = side * (w / 2 + TE / 2 + .005)
            yg = rnd.uniform(-d / 2 + .8, d / 2 - 2.2)
            B.add_quad(MATS[f"graffiti_{rnd.randint(1, 4)}"],
                       [xf.p(xg, yg, .45), xf.p(xg, yg + 2.2, .45),
                        xf.p(xg, yg + 2.2, 1.55), xf.p(xg, yg, 1.55)],
                       [(0, 0), (1, 0), (1, 1), (0, 1)] if side > 0 else
                       [(1, 0), (0, 0), (0, 1), (1, 1)])
        # mural grande no andar de cima: as empenas cegas eram o maior
        # vazio branco visto do mirante e da praça
        if floors >= 2 and rnd.random() < .40:
            side = rnd.choice([-1, 1])
            xg = side * (w / 2 + TE / 2 + .005)
            yg = -d / 2 + .45
            gw = min(1.55, d - 1.4)
            B.add_quad(MATS[f"graffiti_{rnd.randint(1, 4)}"],
                       [xf.p(xg, yg, FH + 1.15), xf.p(xg, yg + gw, FH + 1.15),
                        xf.p(xg, yg + gw, FH + 2.35), xf.p(xg, yg, FH + 2.35)],
                       [(0, 0), (1, 0), (1, 1), (0, 1)] if side > 0 else
                       [(1, 0), (0, 0), (0, 1), (1, 1)])
        # varal na fachada
        if rnd.random() < .30 and floors >= 2:
            clothesline(xf, -w * .25, -d / 2 - .55, w * .25, -d / 2 - .55, FH + .15)

    # ---- sujeira e umidade nas fachadas
    if detail:
        # faixa de umidade na base, recortada nos vãos do térreo
        cuts = sorted((c - ww / 2, c + ww / 2)
                      for (c, ww, oz0, oz1) in front_open
                      if oz0 <= BASE + .05)
        a = -w / 2 + .05
        for (c0, c1) in cuts + [(w / 2 - .05, w / 2 - .05)]:
            b = min(c0, w / 2 - .05)
            if b - a > .12:
                decal_x(xf, -d / 2, a, b, BASE, BASE + .34,
                        "stain_green", out=-1)
            a = max(a, c1)
        # escorridos sob a janela e ao lado da porta (lojas não têm esses panos)
        if not shop:
            decal_x(xf, -d / 2, win_cx - .55, win_cx + .55,
                    BASE + WIN_Z0 - .55, BASE + WIN_Z0 - .02,
                    "stain_dark", out=-1)
            for s in (-1, 1):
                e = door_cx + s * .50
                decal_x(xf, -d / 2, min(e, e + s * .32),
                        max(e, e + s * .32), BASE, BASE + .55,
                        "stain_dark", out=-1)
        # fundos e laterais
        for (cx, ww, oz0, oz1) in back_open:
            decal_x(xf, d / 2, cx - ww / 2 - .05, cx + ww / 2 + .05,
                    oz0 - .45, oz0 - .02, "stain_dark", out=1)
        for (cy, ww, oz0, oz1) in side_l_open:
            decal_y(xf, -w / 2, cy - ww / 2 - .05, cy + ww / 2 + .05,
                    oz0 - .45, oz0 - .02, "stain_dark", out=-1)
        for (cy, ww, oz0, oz1) in side_r_open:
            decal_y(xf, w / 2, cy - ww / 2 - .05, cy + ww / 2 + .05,
                    oz0 - .45, oz0 - .02, "stain_dark", out=1)
        # andares superiores
        for f in range(1, floors):
            fz = f * FH
            for cx in (-1.15, 1.15):
                decal_x(xf, -d / 2, cx - .45, cx + .45, fz + WIN_Z0 - .50,
                        fz + WIN_Z0 - .02, "stain_dark", out=-1)
                decal_x(xf, d / 2, cx - .42, cx + .42, fz + WIN_Z0 - .45,
                        fz + WIN_Z0 - .02, "stain_dark", out=1)
            # escorridos longos nas empenas: são as faces que o mirante vê
            for side in (-1, 1):
                if rnd.random() < .62:
                    yy = rnd.uniform(-d / 2 + .7, d / 2 - 1.5)
                    decal_y(xf, side * w / 2, yy, yy + rnd.uniform(.7, 1.4),
                            fz + .55, fz + FH - .22,
                            rnd.choice(["stain_dark", "stain_green"]),
                            out=side)
        # manchas aleatórias no tijolo das laterais
        for side in (-1, 1):
            for _ in range(2):
                yy = rnd.uniform(-d / 2 + .8, d / 2 - 1.0)
                decal_y(xf, side * w / 2, yy, yy + rnd.uniform(.6, 1.5),
                        BASE + .2, BASE + rnd.uniform(1.2, 2.6),
                        rnd.choice(["stain_dark", "stain_green"]), out=side)

    # ---- interior (só casas enteráveis; as demais ficam com paredes e laje)
    if enterable:
        yf, yb = -d / 2, d / 2
        # sala: três layouts de mobília/uso (plantas distintas entre as casas)
        sofa_mat = ["fabric_rust", "fabric_teal", "fabric_cream"][seed % 3]
        rug_mat = ["rug_red", "rug_blue", "rug_cream"][(seed // 3) % 3]
        posters = rnd.sample([f"poster_{i}" for i in (1, 2, 3, 4, 5, 7, 8)], 5)
        sy = yf + rnd.choice([1.75, 2.0, 2.25])
        accent = rnd.choice(["plaster_teal", "plaster_yellow",
                             "plaster_blue", "plaster_peach"])
        # lado da TV/sofá acompanha a planta (2 = espelhada)
        tv_side = -1 if plan in (1, 2) else 1
        sofa_side = -tv_side
        # forro e piso valem para os três layouts.
        # base_z=0: o teto do térreo é FH (não BASE+FH); o forro fica sob a laje.
        forro(xf, w, d, 0.0, hole)
        box("tile_white", -w / 2 + TE, yf + TE, BASE + .001,
            w / 2 - TE, -.85, BASE + .012, xf, coll=False, tile=1.2)
        # parede de destaque no lado da TV (atrás do sofá ou da TV)
        decal_y(xf, tv_side * (w / 2), yf + .85, -0.95,
                BASE + .12, BASE + 2.62, mat=accent, out=-tv_side)
        # parede sólida ao lado da cozinha: faixa creme + quadro
        decal_x(xf, -.86, .72, w / 2 - TE, BASE + .12, BASE + 2.55,
                mat="paint_cream", out=-1, t=TI)
        frame_x(xf, -.86 - TI / 2 - .002, 1.34, 1.90, BASE + .98,
                BASE + 1.54, posters[4], out=-1)
        if w >= 6.2:
            decal_x(xf, -.86, 2.45, min(3.00, w / 2 - TE - .06),
                    BASE + 1.30, BASE + 1.90, mat=posters[1],
                    out=-1, t=TI)
        # cortinas na janela da sala: quebra a parede nua e dá escala
        if w >= 4.6:
            curtain(xf, win_cx, yf + TE + .012, BASE + WIN_Z0 - .06,
                    BASE + WIN_Z1 + .10, 1.36,
                    mat=rnd.choice(["fabric_cream", "fabric_rust",
                                    "fabric_cream"]))
        # rodapé na lateral da TV
        bx0, bx1 = sorted((tv_side * (w / 2 - TE - .05), tv_side * (w / 2 - TE)))
        box("wood_dark", bx0, yf + TE, BASE, bx1, -0.85, BASE + .12,
            xf, coll=False)
        potted(xf, tv_side * (w / 2 - .48), yf + 3.35, BASE, size=.52,
               seed=910 + seed)

        if layout == 1 and not shop:
            # ---- layout 1: sofá oposto à escada, TV no painel da escada
            l1_sofa = -stair_side
            l1_tv = stair_side
            l1_table = stair_side * .55
            sofa_y(xf, l1_sofa * (w / 2 - TE - .68), sy, BASE, w=1.8, d=.68,
                   mat=sofa_mat, face=-l1_sofa)
            bx0, bx1 = sorted((l1_tv * (w / 2 - 1.12), l1_tv * (w / 2 - 1.20)))
            box("wood_dark", bx0, sy - 1.05, BASE, bx1, sy + 1.05,
                BASE + 1.58, xf, coll=True, tag="wood")
            tv_set_y(xf, l1_tv * (w / 2 - 1.20), sy, BASE, w=1.15,
                     facing=-l1_tv)
            table(xf, l1_table, sy, BASE, w=1.05, d=.55, h=.40,
                  mat=rnd.choice(["wood", "wood_dark"]))
            rug(xf, l1_table, sy, BASE + .021, w=1.3, d=2.0, mat=rug_mat)
            ox0, ox1 = sorted((l1_table - .17, l1_table - .00))
            box("metal_black", ox0, yf + 1.90, BASE + .40, ox1, yf + 1.96,
                BASE + .425, xf, coll=False)
            B.add_cylinder(MATS["paint_white"], l1_table + .33, yf + 2.12,
                           BASE + .40, BASE + .48, .040, seg=8, xf=xf, coll=False)
            B.add_cylinder(MATS["paint_white"], l1_table + .21, yf + 2.18,
                           BASE + .40, BASE + .48, .040, seg=8, xf=xf, coll=False)
            ceiling_lamp(xf, l1_table, yf + 1.20, FH - .12)
            # pôster acima do sofá, na parede do sofá
            frame_y(xf, l1_sofa * (w / 2 - TE / 2 - .002), yf + 1.35, yf + 2.30,
                    BASE + 1.15, BASE + 1.90, posters[2], out=-l1_sofa)
        elif layout == 2 and not shop:
            # ---- layout 2: sala de jantar / casa em mudança
            t2x = -tv_side * .55
            table(xf, t2x, sy, BASE, w=1.10, d=.80, h=.74, mat="wood")
            for (dx, dy, yaw) in [(-.82, 0, math.pi / 2),
                                   (.82, 0, -math.pi / 2),
                                   (0, -.66, 0), (0, .66, math.pi)]:
                chair(xf, t2x + dx, sy + dy, BASE, yaw=yaw,
                      mat=rnd.choice(["paint_white", "paint_red",
                                      "paint_blue"]))
            tv_set_y(xf, tv_side * (w / 2 - TE - .01), sy, BASE, w=1.15,
                     facing=-tv_side)
            rug(xf, t2x, sy, BASE + .021, w=1.6, d=1.3, mat=rug_mat)
            ceiling_lamp(xf, t2x, yf + 1.20, FH - .12)
            frame_y(xf, tv_side * (w / 2 - TE / 2 - .002), yf + 2.35, yf + 2.98,
                    BASE + 1.58, BASE + 2.10, posters[3], out=-tv_side)
            # caixas de mudança no canto da escada + colchão em cima
            for (bx, by, bw, bd, bh) in [
                    (w / 2 - 1.55, yf + .42, .55, .44, .42),
                    (w / 2 - .95, yf + .42, .48, .40, .34),
                    (w / 2 - 1.50, yf + .92, .46, .38, .30)]:
                x0, x1 = sorted((stair_side * bx, stair_side * (bx + bw)))
                box("wood", x0, by, BASE, x1, by + bd, BASE + bh,
                    xf, coll=True, tag="wood")
            x0, x1 = sorted((stair_side * (w / 2 - 1.55),
                             stair_side * (w / 2 - 1.0)))
            box("cloth_white", x0, yf + .42, BASE + .42,
                x1, yf + .86, BASE + .55, xf, coll=False)
        elif layout == 3 and not shop:
            # ---- layout 3: quarto/estúdio (sala usada como dormitório)
            win_side = -door_side
            bed(xf, tv_side * (w / 2 - TE - .675), yf + .15, BASE,
                w=1.35, l=1.90)
            wardrobe(xf, tv_side * .75, -1.42, BASE, w=1.0, d=.55, h=2.0,
                     face=-1)
            # escrivaninha sob a janela da frente + cadeira
            dx0, dx1 = sorted((win_side * -.30, win_side * .90))
            box("wood", dx0, yf + .12, BASE + .72, dx1, yf + .62,
                BASE + .76, xf, coll=True, tag="wood")
            for dx in (win_side * -.22, win_side * .82):
                lx0, lx1 = sorted((dx - .02, dx + .02))
                box("metal_gray", lx0, yf + .16, BASE, lx1,
                    yf + .20, BASE + .72, xf, coll=False)
                box("metal_gray", lx0, yf + .54, BASE, lx1,
                    yf + .58, BASE + .72, xf, coll=False)
            chair(xf, win_side * .30, yf + 1.05, BASE, yaw=math.pi)
            rug(xf, win_side * .30, yf + 1.55, BASE + .021, w=1.1, d=1.5,
                mat=rug_mat)
            ceiling_lamp(xf, win_side * .30, yf + 1.55, FH - .12)
            # pôster acima da cabeceira, na parede da cama
            frame_y(xf, tv_side * (w / 2 - TE / 2 - .002), yf + .25, yf + 1.05,
                    BASE + 1.20, BASE + 1.78, posters[2], out=-tv_side)
            # caixa de mudança e mala ao pé da cama
            cx0, cx1 = sorted((tv_side * (w / 2 - 1.55),
                               tv_side * (w / 2 - 1.05)))
            box("wood", cx0, -1.30, BASE, cx1, -.95, BASE + .38,
                xf, coll=True, tag="wood")
            mx0, mx1 = sorted((tv_side * (w / 2 - 1.50),
                               tv_side * (w / 2 - 1.10)))
            box("cloth_yellow", mx0, -1.26, BASE + .38, mx1, -.99,
                BASE + .52, xf, coll=False)
        elif not shop:
            # ---- layout 0: sala clássica (sofá de um lado, TV do outro)
            sofa_y(xf, sofa_side * (w / 2 - 1.30), sy, BASE, w=1.8, d=.68,
                   mat=sofa_mat, face=-sofa_side)
            tv_set_y(xf, tv_side * (w / 2 - TE - .01), sy, BASE, w=1.15,
                     facing=-tv_side)
            t0x = -sofa_side * .55
            table(xf, t0x, sy, BASE, w=1.05, d=.55, h=.40,
                  mat=rnd.choice(["wood", "wood_dark"]))
            rug(xf, t0x, sy, BASE + .021, w=1.3, d=2.0, mat=rug_mat)
            # controle e copos sobre a mesa de centro
            ox0, ox1 = sorted((t0x - .17, t0x))
            box("metal_black", ox0, yf + 1.90, BASE + .40, ox1, yf + 1.96,
                BASE + .425, xf, coll=False)
            B.add_cylinder(MATS["paint_white"], t0x + .33, yf + 2.12,
                           BASE + .40, BASE + .48, .040, seg=8, xf=xf, coll=False)
            B.add_cylinder(MATS["paint_white"], t0x + .21, yf + 2.18,
                           BASE + .40, BASE + .48, .040, seg=8, xf=xf, coll=False)
            ceiling_lamp(xf, t0x, yf + 1.20, FH - .12)
            # pôster na parede do sofá
            frame_y(xf, sofa_side * (w / 2 - TE / 2 - .002), yf + 1.35,
                    yf + 2.30, BASE + 1.15, BASE + 1.90, posters[2],
                    out=-sofa_side)
            # pôster e prateleira acima da TV
            frame_y(xf, tv_side * (w / 2 - TE / 2 - .002), yf + 2.35,
                    yf + 2.98, BASE + 1.58, BASE + 2.10, posters[3],
                    out=-tv_side)
            sx0, sx1 = sorted((tv_side * (w / 2 - TE - .30),
                               tv_side * (w / 2 - TE - .02)))
            box("wood", sx0, yf + 1.25, BASE + 1.12, sx1, yf + 2.75,
                BASE + 1.17, xf, coll=False)
            # livros e latinhas na prateleira
            for bi in range(7):
                bh = .15 + (bi * 37 % 9) * .013
                bmat = ["cloth_red", "cloth_blue", "cloth_yellow",
                        "paint_white", "paint_red", "fabric_rust"][bi % 6]
                y0 = yf + 1.33 + bi * .074
                box(bmat, (sx0 + sx1) / 2 - .085, y0, BASE + 1.17,
                    (sx0 + sx1) / 2 + .085, y0 + .045,
                    BASE + 1.17 + bh, xf, coll=False)
            # variação por casa: cadeira e cesto
            if rnd.random() < .55:
                chair(xf, tv_side * (w / 2 - .95), yf + .55, BASE,
                      yaw=-tv_side * math.pi / 2)
            if rnd.random() < .45:
                B.add_cylinder(MATS["cloth_yellow"], sofa_side * (w / 2 - .55),
                               yf + 1.15, BASE, BASE + .38, .22, seg=10,
                               xf=xf, coll=False)
                B.add_cylinder(MATS["cloth_white"], sofa_side * (w / 2 - .55),
                               yf + 1.15, BASE + .10, BASE + .36, .18,
                               seg=10, xf=xf, coll=False)
        # rodapés do térreo: madeira escura, 10 cm, descontando portas/vãos
        xin = w / 2 - TE / 2
        yf_in = yf + TE / 2
        yb_in = -0.80 - TI / 2

        def base_x(y, x0, x1, out):
            if x1 - x0 > .05:
                a, b = (y - .012, y) if out < 0 else (y, y + .012)
                box("wood_dark", x0, a, BASE, x1, b, BASE + .10, xf,
                    coll=False)

        def base_y(x, y0, y1, out):
            if y1 - y0 > .05:
                a, b = (x - .012, x) if out < 0 else (x, x + .012)
                box("wood_dark", a, y0, BASE, b, y1, BASE + .10, xf,
                    coll=False)

        base_y(-xin, yf_in + .02, yb_in - .02, out=1)
        base_y(xin, yf_in + .02, yb_in - .02, out=-1)
        oc = stair_side * .45
        base_x(yb_in, -xin + .02, oc - 1.125, out=-1)
        base_x(yb_in, oc + 1.125, xin - .02, out=-1)
        base_x(yf_in, -xin + .02, door_cx - .46, out=1)
        base_x(yf_in, door_cx + .46, xin - .02, out=1)
        # cozinha: bancada rente à parede (layout 1 troca de lado)
        kitchen_counter(xf, *sorted((mx * -1.45, mx * -.85)), -.55, BASE, d=2.30)
        sink_unit(xf, mx * -1.15, -.45, BASE)
        stove(xf, mx * -1.15, .55, BASE)
        fridge(xf, mx * -1.45, 1.20, BASE)
        ceiling_lamp(xf, mx * -.25, .55, FH - .12)
        # banheiro
        toilet(xf, mx * 2.18, .55, BASE)
        bath_sink(xf, mx * 1.05, .80, BASE)
        shower(xf, *sorted((mx * .85, mx * 2.45)), -0.62, .30, BASE)
        tx0, tx1 = sorted((mx * .70, mx * w / 2))
        ax0, ax1 = sorted((mx * (w / 2 - .03), mx * w / 2))
        box("tile_white", tx0, -.80, BASE, tx1, -.77, BASE + 1.6, xf, coll=False)
        box("tile_white", ax0, -.80, BASE, ax1, 1.20, BASE + 1.6, xf, coll=False)
        box("tile_white", tx0, 1.17, BASE, tx1, 1.20, BASE + 1.6, xf, coll=False)
        ceiling_lamp(xf, mx * 1.55, .20, FH - .12)
        # quarto dos fundos
        bed(xf, -.55, yb - 1.95, BASE, w=1.35, l=1.90)
        if stair_side < 0:
            # com a escada a leste o armário ficaria em cima dos degraus
            wardrobe(xf, 1.65, yb - 2.35, BASE, w=1.0, d=.55, h=2.0)
        box("wood_dark", .25, yb - .55, BASE, .65, yb - .15, BASE + .52, xf, coll=True, tag="wood")
        ceiling_lamp(xf, -.20, yb - .95, FH - .12)
        curtain(xf, 1.05, yb - TE - .02, BASE + 1.10, BASE + 2.10, 1.1)
        # pavimento superior
        for f in range(1, floors):
            fz = f * FH
            # forro do pavimento (esconde a laje e o piso de madeira de cima)
            forro(xf, w, d, fz, hole)
            # sala da frente: o quarto é raso e a faixa oeste é o vão da
            # escada. Cama e armário ficavam pendurados no vazio, na frente
            # da cabeça de quem subia. Vira uma salinha de estar.
            sxr = -ux * 0.95
            rug(xf, sxr, yf + .95, fz + .021, w=1.6, d=1.0, mat=rug_mat)
            table(xf, sxr, yf + .95, fz, w=.85, d=.55, h=.70, mat="wood")
            chair(xf, sxr - .60, yf + .95, fz, yaw=math.pi / 2,
                  mat="paint_white")
            chair(xf, sxr + .60, yf + .95, fz, yaw=-math.pi / 2,
                  mat="paint_red")
            potted(xf, -ux * 2.02, yf + .30, fz, size=.55, seed=700 + seed)
            ceiling_lamp(xf, sxr, yf + 1.20, fz + FH - .12)
            ceiling_fan(xf, sxr, yf + 2.40, fz + FH - .10)
            curtain(xf, ux * -1.15, yf + TE + .02, fz + 1.10, fz + 2.10, 1.1)
            # andar de cima: sem cama/armário/baú. A laje é estreita, o vão
            # da escada come a faixa oeste e os móveis ficavam atravessados
            # na cabeça de quem subia ou na saída da escada. Fica o banheiro,
            # a salinha da frente e o corredor — tudo andável.
            ceiling_lamp(xf, ux * -.20, yb - .95, fz + FH - .12)
            curtain(xf, ux * 1.15, yb - TE - .02, fz + 1.10, fz + 2.10, 1.1)
            # banheiro
            toilet(xf, -ux * 2.18, .55, fz)
            bath_sink(xf, -ux * 1.05, .80, fz)
            shower(xf, *sorted((-ux * .85, -ux * 2.45)), -0.62, .30, fz)
            bx0, bx1 = sorted((-ux * .70, -ux * w / 2))
            ax0, ax1 = sorted((-ux * (w / 2 - .03), -ux * w / 2))
            box("tile_white", bx0, -.80, fz, bx1, -.77, fz + 1.6, xf, coll=False)
            box("tile_white", ax0, -.80, fz, ax1, 1.20, fz + 1.6, xf, coll=False)
            box("tile_white", bx0, 1.17, fz, bx1, 1.20, fz + 1.6, xf, coll=False)
            ceiling_lamp(xf, -ux * 1.55, .20, fz + FH - .12)
            # circulação
            ceiling_lamp(xf, ux * -1.10, 1.20, fz + FH - .12)

    # reboco caído nas fachadas de reboco: tijolo exposto no pé da parede
    yf0, yb0 = -d / 2, d / 2
    if style["front"].startswith("plaster") and not shop:
        pw = rnd.uniform(.55, 1.15)
        ph = rnd.uniform(.38, .95)
        px = -door_side * (w / 2 - .70)
        px = max(-w / 2 + .18 + pw / 2,
                 min(w / 2 - .18 - pw / 2, px))
        brick_patch_x(xf, yf0, px - pw / 2, px + pw / 2,
                      BASE + .08, BASE + .08 + ph,
                      mat=rnd.choice(["brick_red", "brick_dark"]), out=-1,
                      lip_mat=style["front"])
    if style["side"].startswith("plaster"):
        for s in (-1, 1):
            if rnd.random() < .65:
                pw = rnd.uniform(.50, 1.0)
                ph = rnd.uniform(.35, .80)
                py = yb0 - rnd.uniform(.7, 1.9)
                py = max(yf0 + .18 + pw / 2,
                         min(yb0 - .18 - pw / 2, py))
                brick_patch_y(xf, s * (w / 2), py - pw / 2, py + pw / 2,
                              BASE + .08, BASE + .08 + ph,
                              mat=rnd.choice(["brick_red", "brick_dark"]),
                              out=s, lip_mat=style["side"])

    info["door_records"] = DOORS[door_start:]
    HOUSES.append(info)
    return xf
