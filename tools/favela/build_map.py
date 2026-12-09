"""Quarteirão de teste do mapa FAVELA (60 x 60 m).

Layout (Blender, Z para cima):
  rua asfaltada/paralelepípedo em y=-20..-12, z=0
  calçadas em y=-22..-20 e y=-12..-10, z=0.14
  muro de contenção da rua em y=-10, terraço 1 em z=3.0
  beco central em x=-3.5..3.5 com 3 lances de escada (z=0 -> 3 -> 6 -> 9)
  terraços 2 e 3 em z=6 e z=9; praça/mirante em y=23..28
  casas reais nos dois lados do beco, na rua e na fileira externa
  cenário: prédios altos, morros, Cristo e casas de fundo
"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)

import bpy
from mathutils import Vector
import core
from core import B, MATS, MAT_TILE, Xf, add_coll, STATS
import housegen as H
import props as P
import models as M

# ------------------------------------------------------------------ layout
X0, X1 = -30.0, 30.0
STREET_Y0, STREET_Y1 = -20.0, -12.0
SOUTH_WALK_Y0, SOUTH_WALK_Y1 = -22.0, -20.0
NORTH_WALK_Y0, NORTH_WALK_Y1 = -12.0, -10.0
HOUSE_S_Y0 = -30.0
WALL1_Y = -10.0
WALL2_Y = 1.0
WALL3_Y = 12.0
PLAZA_Y0, PLAZA_Y1 = 23.0, 28.0
Z1, Z2, Z3 = 3.0, 6.0, 9.0
BX0, BX1 = -1.6, 1.6
BECO_W = 3.2
BECO_W_VIS = 2.4              # largura visível dos lances (a passagem livre continua >= 2,2 m)
BECO_OFF = .30                # deslocamento lateral dos lances: o beco deixa de ser um corredor reto
BECO_STEPS = 8                # 8 degraus por lance (6 lances = 9 m de subida)
STEPS = 16
RISE = 0.1875
RUN = 0.30
FLIGHT = BECO_STEPS * RUN     # 2,4 m por lance
WALL_T = 0.60
WALK_Z = 0.14

rnd = random.Random(2026)


# ------------------------------------------------------------------ helpers
def box(mat, x0, y0, z0, x1, y1, z1, coll=True, tag="concrete", tile=None):
    B.add_box(MATS[mat], x0, y0, z0, x1, y1, z1, coll=coll, tag=tag,
              tile=tile if tile is not None else MAT_TILE.get(mat, 2.0))


def quad(mat, pts, uvs):
    B.add_quad(MATS[mat], pts, uvs)


def cyl(mat, x, y, z0, z1, r, seg=10, coll=False, tag="concrete", r_top=None):
    B.add_cylinder(MATS[mat], x, y, z0, z1, r, seg=seg, coll=coll, tag=tag,
                   r_top=r_top)


def stain_y(x, y0, y1, z0, z1, mat="stain_dark", facing=1, flip=False):
    """Mancha numa face vertical que corre em Y (normal ±X)."""
    if mat not in MATS:
        return
    if facing >= 0:
        pts = [(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)]
    else:
        pts = [(x, y1, z0), (x, y0, z0), (x, y0, z1), (x, y1, z1)]
    uvs = [(1, 0), (0, 0), (0, 1), (1, 1)] if flip else [(0, 0), (1, 0), (1, 1), (0, 1)]
    quad(mat, pts, uvs)


def stain_x(y, x0, x1, z0, z1, mat="stain_dark", facing=1, flip=False):
    """Mancha numa face vertical que corre em X (normal ±Y)."""
    if mat not in MATS:
        return
    if facing >= 0:
        pts = [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]
    else:
        pts = [(x1, y, z0), (x0, y, z0), (x0, y, z1), (x1, y, z1)]
    uvs = [(1, 0), (0, 0), (0, 1), (1, 1)] if flip else [(0, 0), (1, 0), (1, 1), (0, 1)]
    quad(mat, pts, uvs)


def vines_x(y, x0, x1, z_top, drop=1.2, mat="ivy", facing=1):
    """Trepadeira pendurada numa face que corre em X."""
    if mat not in MATS:
        return
    if facing >= 0:
        pts = [(x0, y, z_top), (x1, y, z_top), (x1, y, z_top - drop),
               (x0, y, z_top - drop)]
    else:
        pts = [(x1, y, z_top), (x0, y, z_top), (x0, y, z_top - drop),
               (x1, y, z_top - drop)]
    u = max(1.0, (x1 - x0) / 1.4)
    quad(mat, pts, [(0, 0), (u, 0), (u, 1), (0, 1)])


def vines_y(x, y0, y1, z_top, drop=1.2, mat="ivy", facing=1):
    """Trepadeira pendurada numa face que corre em Y."""
    if mat not in MATS:
        return
    if facing >= 0:
        pts = [(x, y0, z_top), (x, y1, z_top), (x, y1, z_top - drop),
               (x, y0, z_top - drop)]
    else:
        pts = [(x, y1, z_top), (x, y0, z_top), (x, y0, z_top - drop),
               (x, y1, z_top - drop)]
    u = max(1.0, (y1 - y0) / 1.4)
    quad(mat, pts, [(0, 0), (u, 0), (u, 1), (0, 1)])


def wood_rail(x, y0, z0, steps, rise, run, h=.95):
    """Corrimão de madeira subindo a escada (referência SUG)."""
    pts = [(x, y0 + i * run, z0 + i * rise + h) for i in range(steps + 1)]
    B.add_tube(MATS["wood_dark"], pts, radius=.035, sides=6)
    pts2 = [(x, y0 + i * run, z0 + i * rise + h * .55)
            for i in range(steps + 1)]
    B.add_tube(MATS["wood_dark"], pts2, radius=.018, sides=4)
    for i in range(0, steps + 1, 4):
        box("wood_dark", x - .045, y0 + i * run - .045, z0 + i * rise,
            x + .045, y0 + i * run + .045, z0 + i * rise + h,
            coll=False, tag="wood")


def metal_rail(x, y0, z0, steps, rise, run, h=.95, mat="metal_rust"):
    """Corrimão de tubo galvanizado enferrujado, como na referência do beco."""
    pts = [(x, y0 + i * run, z0 + i * rise + h) for i in range(steps + 1)]
    B.add_tube(MATS[mat], pts, radius=.030, sides=6)
    pts2 = [(x, y0 + i * run, z0 + i * rise + h * .55)
            for i in range(steps + 1)]
    B.add_tube(MATS[mat], pts2, radius=.016, sides=4)
    for i in range(0, steps + 1, 3):
        B.add_cylinder(MATS[mat], x, y0 + i * run,
                       z0 + i * rise, z0 + i * rise + h,
                       .026, seg=6, coll=False)


def stair_nosing(x0, x1, y0, z0, steps=BECO_STEPS, rise=RISE, run=RUN):
    """Faixa clara no nariz de cada degrau: faz a escada ler como escada."""
    for i in range(steps):
        y = y0 + (i + 1) * run
        z = z0 + (i + 1) * rise
        box("concrete", x0 + .02, y - .052, z + .003,
            x1 - .02, y - .004, z + .014, coll=False, tile=1.0)


def fence(x0, y, x1, z, h=1.0, mat="metal_green", step=.24):
    """Grade metálica simples ao longo de X."""
    n = max(1, int((x1 - x0) / step))
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        box(mat, x - .012, y - .012, z, x + .012, y + .012, z + h, coll=False,
            tag="metal")
    box(mat, x0, y - .018, z + h - .04, x1, y + .018, z + h, coll=False, tag="metal")
    box(mat, x0, y - .015, z + .05, x1, y + .015, z + .08, coll=False, tag="metal")


def fence_y(x, y0, y1, z, h=1.0, mat="metal_green", step=.24):
    n = max(1, int((y1 - y0) / step))
    for i in range(n + 1):
        y = y0 + (y1 - y0) * i / n
        box(mat, x - .012, y - .012, z, x + .012, y + .012, z + h, coll=False,
            tag="metal")
    box(mat, x - .018, y0, z + h - .04, x + .018, y1, z + h, coll=False, tag="metal")


def wood_fence_y(x, y0, y1, z, h=1.0, step=1.15):
    """Cerca de madeira do mirante: mourões grossos e duas travessas."""
    n = max(1, int((y1 - y0) / step))
    for i in range(n + 1):
        y = y0 + (y1 - y0) * i / n
        box("wood_dark", x - .055, y - .055, z, x + .055, y + .055, z + h,
            coll=False, tag="wood")
    for zz in (z + h * .42, z + h * .82):
        box("wood", x - .035, y0, zz, x + .035, y1, zz + .075,
            coll=False, tag="wood")


# ------------------------------------------------------------------ chão
def ground():
    # rua
    core.platform(X0, STREET_Y0, X1, STREET_Y1, 0.0, top_mat="asphalt",
                  base_mat="concrete_dark", top_th=.06, base_th=.8)
    # calçadas
    core.platform(X0, SOUTH_WALK_Y0, X1, SOUTH_WALK_Y1, WALK_Z,
                  top_mat="sidewalk", base_mat="concrete_dark", top_th=.04, base_th=.3)
    core.platform(X0, NORTH_WALK_Y0, X1, NORTH_WALK_Y1, WALK_Z,
                  top_mat="sidewalk", base_mat="concrete_dark", top_th=.04, base_th=.3)
    # lote das casas da rua (sul)
    core.platform(X0, HOUSE_S_Y0, X1, SOUTH_WALK_Y0, WALK_Z,
                  top_mat="concrete_light", base_mat="concrete_dark", top_th=.04,
                  base_th=.9)
    # lote vazio entre as casas da rua: terra batida, não uma praça de concreto
    box("dirt", -5.9, HOUSE_S_Y0 + .15, WALK_Z + .004, 5.9,
        SOUTH_WALK_Y0 - .15, WALK_Z + .022, coll=False, tile=4.0)
    # meio-fios e sarjetas
    for y in (STREET_Y0, STREET_Y1):
        box("concrete_dark", X0, y - .35, .01, X1, y + .35, .03, coll=False,
            tag="floor", tile=2.0)
        for i in range(0, int(X1 - X0), 4):
            a = X0 + i
            b = min(X1, a + 4)
            mat = "curb_green" if (i // 4) % 3 != 2 else "concrete"
            box(mat, a, y - .11, 0.0, b, y + .11, .15, coll=False, tag="concrete")
    # remendos, poças, tampas
    for i, (x, y, w, d, mat) in enumerate([
        (-18, -16.5, 3.2, 2.1, "asphalt"), (-8, -14.0, 2.4, 1.4, "paver_dark"),
        (4, -17.2, 3.8, 1.8, "paver_dark"), (15, -15.0, 2.2, 1.2, "asphalt"),
        (24, -18.0, 3.0, 1.5, "paver_dark"), (-25, -13.4, 2.0, 1.1, "asphalt"),
    ]):
        box(mat, x - w / 2, y - d / 2, .002, x + w / 2, y + d / 2, .014,
            coll=False, tag="floor")
    for (x, y) in [(-14, -15.2), (2, -13.6), (19, -16.4), (-3, -18.4)]:
        # tampa de ferro velha, não um disco branco no meio do asfalto
        cyl("metal_black", x, y, .002, .018, .34, seg=14)
        cyl("metal_gray", x, y, .018, .021, .055, seg=8)
        box("metal_black", x - .30, y - .02, .018, x + .30, y + .02, .022,
            coll=False)
    # sem poças na rua: os discos de água liam como elipses verde-água no
    # asfalto (J-04). A umidade fica nas manchas finas de óleo/barro acima.
    for (x, y, r) in []:
        core.puddle(x, y, .006, r=r)
    # óleo, borra de pneu e umidade: o asfalto não é novo
    for (x, y, w, d, m) in [
            (-21.0, -15.1, 2.8, 1.1, "stain_dark"),
            (-12.2, -18.4, 2.2, .9, "stain_dark"),
            (-4.1, -14.6, 1.8, .8, "stain_dark"),
            (3.2, -18.9, 2.6, 1.0, "stain_dark"),
            (9.6, -13.1, 1.6, .7, "stain_dark"),
            (17.1, -18.7, 3.0, 1.2, "stain_dark"),
            (23.2, -14.3, 1.9, .8, "stain_dark"),
            (-28.2, -17.7, 2.1, .9, "stain_dark"),
            (30.1, -15.9, 2.4, 1.0, "stain_dark"),
            (-16.0, -20.2, 1.3, .6, "stain_rust"),
            (7.4, -20.6, 1.1, .5, "stain_rust")]:
        quad(m, [(x-w/2, y-d/2, .0075), (x+w/2, y-d/2, .0075),
                 (x+w/2, y+d/2, .0075), (x-w/2, y+d/2, .0075)],
             [(0, 0), (1, 0), (1, 1), (0, 1)])
    # rachaduras finas e ramificadas: o asfalto cede nas bordas e nas juntas
    def asphalt_crack(ax, ay, bx, by, seed=0):
        rr = random.Random(seed)
        mx = (ax + bx) / 2 + rr.uniform(-.35, .35)
        my = (ay + by) / 2 + rr.uniform(-.30, .30)
        pts = [(ax, ay), (mx, my), (bx, by)]
        for k in range(2):
            (x0, y0), (x1, y1) = pts[k], pts[k + 1]
            dx, dy = x1 - x0, y1 - y0
            ln = max(.001, math.hypot(dx, dy))
            nx, ny = -dy / ln * .022, dx / ln * .022
            quad("stain_dark",
                 [(x0 + nx, y0 + ny, .0105), (x1 + nx, y1 + ny, .0105),
                  (x1 - nx, y1 - ny, .0105), (x0 - nx, y0 - ny, .0105)],
                 [(0, 0), (1, 0), (1, 1), (0, 1)])
    for i, (ax, ay, bx, by) in enumerate([
            (-25.5, -17.4, -23.0, -16.2), (-18.8, -13.0, -16.2, -14.1),
            (-9.5, -19.2, -7.0, -18.2), (-2.0, -15.5, .8, -16.4),
            (5.8, -12.7, 8.4, -14.0), (11.5, -18.4, 14.2, -17.2),
            (18.8, -15.0, 21.8, -14.2), (24.0, -19.0, 26.5, -18.0),
            (-21.5, -11.9, -19.8, -13.4), (1.2, -20.0, 3.0, -18.6)]):
        asphalt_crack(ax, ay, bx, by, seed=4400 + i)
    # terra vermelha lavada das encostas, acumulada nas guias
    for i, x in enumerate((-28.0, -22.5, -15.0, -8.5, -1.0, 6.0,
                           13.5, 20.0, 26.5)):
        w = rnd.uniform(.55, 1.15)
        yy = STREET_Y0 + .18 if i % 2 == 0 else STREET_Y1 - .18
        dy = rnd.uniform(.10, .24)
        quad("dirt",
             [(x-w/2, yy-dy, .016), (x+w/2, yy-dy*.7, .016),
              (x+w/2, yy+dy, .016), (x-w/2, yy+dy*.8, .016)],
             [(0, 0), (1, 0), (1, 1), (0, 1)])
    # mato nas juntas do meio-fio e lixo acumulado
    for i, x in enumerate((-31.0, -23.5, -15.0, -8.5, -1.0, 6.5, 13.0, 20.5, 27.5)):
        P.grass(x, STREET_Y1 + .10, .03, size=rnd.uniform(.20, .34), seed=3100 + i)
        if i % 3 == 0:
            P.grass(x + .7, STREET_Y0 - .08, .03, size=.26, seed=3200 + i)
    for i, (x, y) in enumerate([(-9.6, -20.6), (14.6, -20.4), (-26.0, -20.3)]):
        P.trash(x, y, .05, seed=3300 + i)
    # faixa de pedestres / pintura gasta
    for i in range(5):
        box("paint_white", -2.2 + i * 1.1, -20.4, .005, -1.7 + i * 1.1, -19.6, .012,
            coll=False, tag="floor")
    # rua de favela não tem faixa central pintada: o asfalto é remendado,
    # com poças e óleo. A pintura clara só aparece gasta na faixa de pedestres.


# ------------------------------------------------------------------ muros/terraços
def street_wall(x0, x1):
    """Muro de contenção da rua + platibanda + cerca."""
    if x1 - x0 < .2:
        return
    box("concrete_form", x0, WALL1_Y, 0.0, x1, WALL1_Y + WALL_T, Z1, tile=2.2)
    # base mais grossa (embasamento) e pilastras
    box("concrete_dark", x0, WALL1_Y - .28, 0.0, x1, WALL1_Y, 1.0, tile=3.0)
    np = max(1, int((x1 - x0) / 4.5))
    for i in range(np):
        px = x0 + (x1 - x0) * (i + .5) / np
        box("concrete_light", px - .16, WALL1_Y - .14, .12, px + .16, WALL1_Y,
            2.92, tile=2.6)
        stain_x(WALL1_Y - .155, px - .13, px + .13, .2, 2.7, mat="stain_dark",
                facing=1)
    # pedras aflorando e canos
    for i in range(max(1, int((x1 - x0) / 3.2))):
        rx = rnd.uniform(x0 + .6, x1 - .6)
        rr = rnd.uniform(.35, .95)
        cyl("rock", rx, WALL1_Y - .12, 0.0, rr * 1.5, rr, seg=6)
    for i in range(max(1, int((x1 - x0) / 9))):
        px = x0 + 2.5 + i * 9
        cyl("metal_gray", px, WALL1_Y - .10, .1, 3.35, .045, seg=6)
    # vegetação no topo
    for i in range(max(1, int((x1 - x0) / 2.4))):
        gx = x0 + .8 + i * 2.4
        P.grass(gx, WALL1_Y + .06, Z1 + .82, size=rnd.uniform(.45, .8),
                seed=int(gx * 7 + 1))
    for i in range(max(1, int((x1 - x0) / 4.2))):
        gx = x0 + 1.0 + i * 4.2
        if rnd.random() < .75:
            vines_x(WALL1_Y - .035, gx, gx + rnd.uniform(1.2, 2.2), Z1 + .80,
                    drop=rnd.uniform(.5, 1.2), mat="ivy", facing=1)
    # manchas de umidade
    n = max(1, int((x1 - x0) / 2.6))
    for i in range(n):
        a = x0 + (x1 - x0) * i / n
        b = x0 + (x1 - x0) * (i + 1) / n
        if rnd.random() < .75:
            stain_x(WALL1_Y - .012, a + .15, b - .15, .25, 2.75,
                    mat=rnd.choice(["stain_dark", "stain_green"]), facing=1)
        if rnd.random() < .35:
            stain_x(WALL1_Y - .013, a + .3, b - .3, 1.6, 2.9,
                    mat="stain_rust", facing=1)
    # grafites (poucos, gastos e menores)
    for i in range(max(1, int((x1 - x0) / 15))):
        gx = x0 + 2.0 + i * 13.5
        g1 = gx + min(2.8, x1 - gx - .3)
        # deixa livre o trecho do muro verde com a tag vermelha
        if gx + 2.8 < x1 and not (g1 > 2.8 and gx < 13.2):
            core.graffiti_x(WALL1_Y - .014, gx, g1,
                            .55, 1.85, mat=f"graffiti_{rnd.choice([2, 3, 6])}",
                            facing=1)
    # platibanda em segmentos com altura variável
    n = max(1, int((x1 - x0) / 2.2))
    for i in range(n):
        a = x0 + (x1 - x0) * i / n
        b = x0 + (x1 - x0) * (i + 1) / n
        h = .78 + .14 * ((i * 7 + int(abs(x0))) % 3)
        box("concrete_light", a, WALL1_Y - .02, Z1, b, WALL1_Y + .20, Z1 + h,
            tag="concrete", tile=2.8)
        box("concrete_dark", a - .02, WALL1_Y - .04, Z1 + h, b + .02, WALL1_Y + .22,
            Z1 + h + .06, coll=False, tile=2.8)
        if i % 3 == 1:
            stain_x(WALL1_Y - .025, a + .1, b - .1, Z1 + .1, Z1 + h - .05,
                    mat="stain_dark", facing=1)
    # cerca azul em trechos
    for (a, b) in [(x0, x1)]:
        if b - a > 8 and rnd.random() < .55:
            aa = a + (b - a) * .18
            bb = a + (b - a) * .82
            fence(aa, WALL1_Y + .09, bb, Z1 + 1.0, h=.95)
    # ralo no pé do muro
    for i in range(max(1, int((x1 - x0) / 9))):
        x = x0 + 2 + i * 9
        box("metal_gray", x - .18, WALL1_Y - .45, .02, x + .18, WALL1_Y - .05, .05,
            coll=False)


def terrace_wall(y, z_bottom, z_top, x_segments, mat="concrete_dark", fence_h=.9):
    """Muro entre terraços, com platibanda e manchas."""
    for (x0, x1) in x_segments:
        if x1 - x0 < .2:
            continue
        box(mat, x0, y, z_bottom, x1, y + WALL_T, z_top, tile=3.3)
        n = max(1, int((x1 - x0) / 2.8))
        for i in range(n):
            a = x0 + (x1 - x0) * i / n
            b = x0 + (x1 - x0) * (i + 1) / n
            if rnd.random() < .7:
                stain_x(y - .012, a + .1, b - .1, z_bottom + .2, z_top - .15,
                        mat=rnd.choice(["stain_dark", "stain_green"]), facing=1)
            if rnd.random() < .22:
                core.graffiti_x(y - .014, a + .3, min(b - .3, a + 2.4),
                                z_bottom + .45, min(z_top - .2, z_bottom + 1.55),
                                mat=f"graffiti_{rnd.choice([2, 3, 6])}", facing=1)
        # platibanda
        for i in range(n):
            a = x0 + (x1 - x0) * i / n
            b = x0 + (x1 - x0) * (i + 1) / n
            h = .78 + .12 * ((i + int(abs(y))) % 3)
            box("concrete_light", a, y - .02, z_top, b, y + .20, z_top + h,
                tag="concrete", tile=2.8)
            box("concrete_dark", a - .02, y - .04, z_top + h, b + .02, y + .22,
                z_top + h + .06, coll=False, tile=2.8)
        if fence_h > 0 and x1 - x0 > 7:
            fence(x0 + .8, y + .09, x1 - .8, z_top + 1.0, h=fence_h)


def beco_wall_dressing(side, y0, y1, z0, z1, seed=0, sign_mat=None):
    """Portas, janelas, tubos e grafites para quebrar o muro liso do beco."""
    r = random.Random(seed)
    xin = side * BX1
    face = xin - side * .013
    xp = xin - side * .055

    def fq(ya, yb, za, zb, mat):
        if side < 0:
            pts = [(face, ya, za), (face, yb, za),
                   (face, yb, zb), (face, ya, zb)]
        else:
            pts = [(face, yb, za), (face, ya, za),
                   (face, ya, zb), (face, yb, zb)]
        B.add_quad(MATS[mat], pts, [(0, 0), (1, 0), (1, 1), (0, 1)])

    # porta de serviço no pé do lance
    if r.random() < .72:
        dy0, dy1 = y0 + .32, y0 + 1.14
        dz0, dz1 = z0 + .22, z0 + 2.14
        fq(dy0, dy1, dz0, dz1, "paint_black")
        box(r.choice(["wood_dark", "metal_door_blue", "metal_door_green"]),
            xin, dy0 + .05, dz0 + .04, xp, dy1 - .05, dz1 - .04,
            coll=False)
        box("concrete_light", xin, dy0 - .07, dz0 - .03, xp, dy0,
            dz1 + .10, coll=False, tile=2.4)
        box("concrete_light", xin, dy1, dz0 - .03, xp, dy1 + .07,
            dz1 + .10, coll=False, tile=2.4)
        box("concrete_light", xin, dy0 - .07, dz1, xp, dy1 + .07,
            dz1 + .12, coll=False, tile=2.4)
        box("concrete_light", xin, dy0 - .10, z0, xin - side * .28,
            dy1 + .10, dz0, coll=False, tile=2.4)
        box("metal_gray", xin - side * .04, dy1 - .20, dz0 + .92,
            xin - side * .07, dy1 - .14, dz0 + 1.00, coll=False)
    else:
        # vão brickado, como se a porta tivesse sido fechada
        fq(y0 + .38, y0 + 1.10, z0 + .30, z0 + 1.85, "brick_dark")

    # janela alta, com grades
    if r.random() < .60:
        wy0, wy1 = y1 - 1.86, y1 - .92
        wz0, wz1 = z1 - 1.24, z1 - .42
        fq(wy0, wy1, wz0, wz1, "glass_dark")
        box("concrete_light", xin, wy0 - .07, wz0 - .05, xp, wy0,
            wz1 + .07, coll=False, tile=2.4)
        box("concrete_light", xin, wy1, wz0 - .05, xp, wy1 + .07,
            wz1 + .07, coll=False, tile=2.4)
        box("concrete_light", xin, wy0 - .07, wz0 - .07, xp, wy1 + .07,
            wz0, coll=False, tile=2.4)
        box("concrete_light", xin, wy0 - .07, wz1, xp, wy1 + .07,
            wz1 + .07, coll=False, tile=2.4)
        for k in range(1, 4):
            yy = wy0 + (wy1 - wy0) * k / 4
            box("metal_black", xin, yy - .012, wz0, xp, yy + .012, wz1,
                coll=False)
        box("metal_black", xin, wy0, wz0 + .40, xp, wy1, wz0 + .44,
            coll=False)
        box("concrete_light", xin, wy0 - .10, wz0 - .07,
            xin - side * .15, wy1 + .10, wz0, coll=False, tile=2.4)

    # tubulação elétrica e caixa de medidor
    if r.random() < .55:
        yy = y1 - .16
        cyl("metal_gray", xin - side * .07, yy, z0, z1 - .04, .035, seg=6)
        for zz in (z0 + .45, z0 + 1.35, z0 + 2.35):
            box("metal_gray", xin, yy - .06, zz, xp, yy + .06, zz + .05,
                coll=False)
    if r.random() < .38:
        yy = y0 + 2.25
        box("metal_gray", xin, yy, z0 + 1.42, xp, yy + .34, z0 + 1.78,
            coll=False)
        box("glass_dark", xin - side * .01, yy + .05, z0 + 1.48,
            xp, yy + .29, z0 + 1.72, coll=False)

    # luminária e vaso no degrau
    if r.random() < .45:
        yy = y0 + 2.55
        box("metal_gray", xin, yy - .02, z1 - .48, xp, yy + .18, z1 - .44,
            coll=False)
        # cúpula metálica + bulbo, em vez de um cubo branco solto
        lx = xin - side * .16
        B.add_cylinder(MATS["metal_black"], lx, yy + .09, z1 - .52,
                       z1 - .40, .12, seg=8, r_top=.045, coll=False)
        B.add_cylinder(MATS["lamp"], lx, yy + .09, z1 - .44, z1 - .395,
                       .055, seg=8, coll=False)
    if r.random() < .42:
        yy = y0 + 1.55
        si = max(0, min(BECO_STEPS - 1, int((yy - y0) / RUN)))
        zz = z0 + (si + 1) * RISE
        H.potted(Xf(0, 0, 0), xin - side * .30, yy, zz,
                 size=r.uniform(.32, .46), seed=int(abs(y0) * 7 + si))

    # grafite alto, acima do corrimão
    if r.random() < .62:
        gy0 = y0 + r.uniform(2.1, 2.8)
        gy1 = min(y1 - .15, gy0 + r.uniform(1.0, 1.7))
        if gy1 - gy0 > .7:
            core.graffiti_y(xin - side * .016, gy0, gy1,
                            z0 + 1.35, min(z1 - .15, z0 + 2.55),
                            mat=r.choice(["tag_1", "graffiti_3",
                                          "graffiti_4"]), facing=-side)


def beco_wall(side, y0, y1, z_bottom, z_top, thick=WALL_T,
              sign_mat=None):
    """Muro lateral do beco; face interna em x=±BX1.

    Tijolo aparente full-height com pilares/vigas de concreto, como a escadaria
    de referência (sug_0037/osx_0008), em vez do reboco claro de rua comercial.
    """
    xin = side * BX1
    xout = xin + side * thick
    a, b = min(xin, xout), max(xin, xout)
    box("brick_dark", a, y0, z_bottom, b, y1, z_top, tile=2.2)
    # pilares de concreto e viga de coroamento: quebram o pano de tijolo
    ncol = max(2, int((y1 - y0) / 3.2) + 1)
    pa, pb = sorted((xin, xin - side * .12))
    for i in range(ncol):
        yy = y0 + (y1 - y0) * i / (ncol - 1)
        box("concrete_form", pa, yy - .11, z_bottom, pb, yy + .11, z_top,
            coll=False, tile=2.4)
    ba, bb = sorted((xin, xin - side * .10))
    box("concrete_form", ba, y0, z_top - .22, bb, y1, z_top,
        coll=False, tile=2.4)
    # faixa de umidade/musgo na base
    stain_y(xin - side * .011, y0 + .15, y1 - .15, z_bottom + .02,
            z_bottom + .85, mat="stain_green", facing=-side)
    # pedras, canos e vegetação na face do beco
    door_zone = (y0 + .18, y0 + 1.32)
    win_zone = (y1 - 2.02, y1 - .78)
    nrock = max(1, int((y1 - y0) / 1.8))
    for i in range(nrock):
        yy = y0 + (y1 - y0) * (i + .5) / nrock + rnd.uniform(-.35, .35)
        if door_zone[0] - .15 < yy < door_zone[1] + .15:
            continue
        if win_zone[0] - .15 < yy < win_zone[1] + .15:
            continue
        rr = rnd.uniform(.30, .88)
        cyl("rock", xin - side * .11, yy, z_bottom, z_bottom + rr * 1.3, rr, seg=6)
    for i in range(max(1, int((y1 - y0) / 4.5))):
        yy = y0 + 1.2 + i * 4.5
        cyl("metal_gray", xin - side * .06, yy, z_bottom + .1, z_top - .1, .04,
            seg=6)
    for i in range(max(1, int((y1 - y0) / 2.0))):
        yy = y0 + .7 + i * 2.0
        if door_zone[0] - .1 < yy < door_zone[1] + .1:
            continue
        P.grass(xin - side * .08, yy, z_bottom, size=rnd.uniform(.4, .8),
                seed=int(yy * 5 + 3))
    for i in range(max(1, int((y1 - y0) / 4.2))):
        yy = y0 + .9 + i * 4.2
        if rnd.random() < .70:
            vines_y(xin - side * .035, yy, yy + rnd.uniform(1.0, 1.8), z_top,
                    drop=rnd.uniform(.8, 1.6), mat="ivy", facing=-side)
    # rebocos que caíram: manchas de tijolo exposto
    for i in range(max(1, int((y1 - y0) / 3.6))):
        yy = y0 + rnd.uniform(.5, max(.6, y1 - y0 - 1.8))
        ww = rnd.uniform(.8, 1.6)
        hh = rnd.uniform(.55, 1.1)
        zz = z_bottom + rnd.uniform(.25, max(.3, (z_top - z_bottom) - hh - .25))
        face = xin - side * .008
        if side < 0:
            pts = [(face, yy, zz), (face, yy + ww, zz),
                   (face, yy + ww, zz + hh), (face, yy, zz + hh)]
        else:
            pts = [(face, yy + ww, zz), (face, yy, zz),
                   (face, yy, zz + hh), (face, yy + ww, zz + hh)]
        B.add_quad(MATS["brick_red" if i % 2 else "brick_dark"], pts,
                   [(0, 0), (ww, 0), (ww, hh), (0, hh)])
    # capeamento
    box("concrete_light", a - .02, y0 - .02, z_top, b + .02, y1 + .02, z_top + .08,
        coll=False, tile=2.8)
    # manchas na face do beco
    n = max(1, int((y1 - y0) / 2.4))
    for i in range(n):
        ya = y0 + (y1 - y0) * i / n
        yb = y0 + (y1 - y0) * (i + 1) / n
        face = xin - side * .012
        if rnd.random() < .55:
            stain_y(face, ya + .1, yb - .1, z_bottom + .2, z_top - .12,
                    mat="stain_dark" if rnd.random() < .78 else "stain_green",
                    facing=-side)
        if rnd.random() < .45:
            stain_y(face - side * .002, ya + .2, yb - .2, z_bottom + .8, z_top - .2,
                    mat="stain_rust", facing=-side)
    # grafite no pé do muro (esparso)
    for i in range(max(1, int((y1 - y0) / 15))):
        ya = y0 + 1.2 + i * 13.0
        if ya + 2.4 < y1:
            core.graffiti_y(xin - side * .016, ya, ya + 2.2,
                            z_bottom + .45, z_bottom + 1.65,
                            mat=f"graffiti_{rnd.choice([2, 3, 6])}", facing=-side)
    # topo quebrado: blocos irregulares
    for i in range(max(1, int((y1 - y0) / 3.5))):
        ya = y0 + (y1 - y0) * (i + .25) / max(1, int((y1 - y0) / 3.5))
        h = rnd.uniform(.10, .32)
        box("concrete_dark", a + .03, ya, z_top, b - .03, ya + rnd.uniform(.5, 1.4),
            z_top + h, coll=False, tile=2.6)
    beco_wall_dressing(side, y0, y1, z_bottom, z_top,
                       seed=int(abs(y0) * 13 + (0 if side < 0 else 1)),
                       sign_mat=sign_mat)


def terraces():
    # plataformas dos terraços (dois lados do beco)
    for (y0, y1, z) in [(-10, 1, Z1), (1, 12, Z2), (12, 23, Z3)]:
        for (a, b) in [(X0, BX0), (BX1, X1)]:
            core.platform(a, y0, b, y1, z, top_mat="concrete_light",
                          base_mat="concrete_dark", top_th=.06, base_th=z + .5)
        # faixa de concreto do beco no patamar
    # muro da rua
    street_wall(X0, BX0)
    street_wall(BX1, X1)
    street_fronts()
    # muros entre terraços
    terrace_wall(WALL2_Y, Z1, Z2, [(X0, BX0), (BX1, X1)])
    terrace_wall(WALL3_Y, Z2, Z3, [(X0, BX0), (BX1, X1)])
    # muros laterais do quarteirão
    for x in (X0, X1):
        side = 1 if x > 0 else -1
        for (y0, y1, z0, z1) in [(-10, 1, 0, Z1), (1, 12, Z1, Z2), (12, 23, Z2, Z3),
                                 (23, 28, Z3, Z3 + 1.0)]:
            if x > 0 and y0 == 23:
                continue  # o lado leste da praça é o mirante, não um muro
            a, b = (x, x + side * WALL_T) if side > 0 else (x - WALL_T, x)
            box("concrete_form", a, y0, z0, b, y1, z1, tile=2.2)
            box("concrete_light", a - .02, y0 - .02, z1, b + .02, y1 + .02, z1 + .07,
                coll=False, tile=2.8)
            stain_y(x - side * .01, y0 + .3, y1 - .3, z0 + .3, z1 - .2,
                    mat="stain_dark", facing=-side)
    # praça no topo
    core.platform(X0, PLAZA_Y0, X1, PLAZA_Y1, Z3, top_mat="concrete_light",
                  base_mat="concrete_dark", top_th=.06, base_th=Z3 + .5)
    # mirante leste: parapeito contínuo de pedra/concreto, 1,05 m com capeamento
    # (sem lajes soltas nem muretas em alturas diferentes na borda)
    box("concrete_form", X1 - .60, PLAZA_Y0, Z3, X1, PLAZA_Y1, Z3 + .93,
        tag="rock", tile=1.2)
    box("concrete_light", X1 - .68, PLAZA_Y0 - .04, Z3 + .93,
        X1 + .04, PLAZA_Y1 + .04, Z3 + 1.05, coll=False, tile=1.6)
    core.add_coll(X1 - .68, PLAZA_Y0, Z3, X1, PLAZA_Y1, Z3 + 1.05, "rock")
    for i in range(9):
        P.grass(X1 - 1.02 - rnd.uniform(0, .45),
                PLAZA_Y0 + .6 + i * .55, Z3 + .01,
                size=rnd.uniform(.40, .62), seed=1500 + i)
    # meio-fio baixo no pé do talude (a praça encosta no morro, não é mirante)
    box("concrete_light", X0, PLAZA_Y1 - .02, Z3, X1, PLAZA_Y1 + .46, Z3 + .30,
        tag="concrete", tile=2.8)
    for i in range(8):
        x = X0 + 2.5 + i * 7.5
        stain_x(PLAZA_Y1 - .03, x, x + 3.0, Z3 + .04, Z3 + .24,
                mat="stain_dark", facing=1)


def beco_pad(y0, y1, z, bottom=None):
    """Patamar do beco: piso de concreto com remendos, poça e junta gasta."""
    if bottom is None:
        bottom = z - .2
    box("concrete_dark", BX0, y0, bottom, BX1, y1, z - .06, tag="concrete")
    box("concrete", BX0, y0, z - .06, BX1, y1, z, coll=False, tag="floor")
    for i in range(3):
        yy = rnd.uniform(y0 + .15, y1 - .15)
        sw = rnd.uniform(.35, .85)
        sx = rnd.uniform(-1.25, 1.05)
        quad(rnd.choice(["stain_dark", "stain_green"]),
             [(sx - sw / 2, yy - .07, z + .004),
              (sx + sw / 2, yy - .07, z + .004),
              (sx + sw / 2, yy + .10, z + .004),
              (sx - sw / 2, yy + .10, z + .004)],
             [(0, 0), (1, 0), (1, 1), (0, 1)])
    if y1 - y0 > 1.2:
        core.puddle(rnd.uniform(-1.05, 1.05), rnd.uniform(y0 + .25, y1 - .25),
                    z + .006, r=.35)


def beco_flight(y0, z0, xoff):
    """Lance curto de 8 degraus, deslocado do eixo e com paredes laterais.

    A largura visível é 2,4 m (a passagem livre continua acima de 2,2 m); o vão
    que sobra até o muro é preenchido por uma parede-encosto de concreto, como
    os lances encaixados entre casas na referência.
    """
    x0, x1 = xoff - BECO_W_VIS / 2, xoff + BECO_W_VIS / 2
    H.stair(Xf(0, 0, 0), xoff, y0, z0, BECO_W_VIS, BECO_STEPS, RISE, RUN,
            rail=False, step_mat="concrete_light")
    stair_nosing(x0, x1, y0, z0)
    metal_rail(x0 + .06, y0, z0, BECO_STEPS, RISE, RUN)
    metal_rail(x1 - .06, y0, z0, BECO_STEPS, RISE, RUN)
    # parede-encosto do lado que sobra: o lance fica embutido, não solto no vão
    top = z0 + BECO_STEPS * RISE
    if x0 > BX0 + .04:
        box("concrete_dark", BX0, y0, z0, x0, y0 + FLIGHT, top, tag="concrete")
        P.bush((BX0 + x0) / 2, y0 + FLIGHT * .44, top, size=.42,
               seed=int(abs(y0) * 11 + 1))
        P.grass((BX0 + x0) / 2 + .08, y0 + FLIGHT * .72, top, size=.34,
                seed=int(abs(y0) * 13 + 2))
    if x1 < BX1 - .04:
        box("concrete_dark", x1, y0, z0, BX1, y0 + FLIGHT, top, tag="concrete")
        P.bush((x1 + BX1) / 2, y0 + FLIGHT * .44, top, size=.42,
               seed=int(abs(y0) * 11 + 3))
        P.grass((x1 + BX1) / 2 - .08, y0 + FLIGHT * .72, top, size=.34,
                seed=int(abs(y0) * 13 + 4))
    # degraus gastos: lascas, manchas e mato nas juntas
    for i in range(5):
        idx = rnd.randint(0, BECO_STEPS - 1)
        yy = y0 + idx * RUN + rnd.uniform(.02, .08)
        zz = z0 + (idx + 1) * RISE
        xx = rnd.uniform(x0 + .10, x1 - .28)
        box("concrete_dark", xx, yy, zz - .018, xx + .18, yy + .06,
            zz + .002, coll=False)
    for i in range(4):
        idx = rnd.randint(0, BECO_STEPS - 1)
        yy = y0 + (idx + rnd.uniform(.1, .9)) * RUN
        zz = z0 + (idx + 1) * RISE + .004
        sw = rnd.uniform(.30, .80)
        sx = rnd.uniform(x0 + .18, x1 - .18)
        quad(rnd.choice(["stain_green", "stain_dark"]),
             [(sx - sw / 2, yy - .05, zz), (sx + sw / 2, yy - .05, zz),
              (sx + sw / 2, yy + .12, zz), (sx - sw / 2, yy + .12, zz)],
             [(0, 0), (1, 0), (1, 1), (0, 1)])


def beco_bridge(y, z):
    """Passarela de madeira entre as casas, sobre o beco (não é acessível)."""
    box("wood", BX0, y - .55, z - .10, BX1, y + .55, z, coll=False)
    for x in (BX0 + .06, BX1 - .06):
        box("metal_black", x - .045, y - .55, z - .17, x + .045, y + .55,
            z - .10, coll=False)
    for sy in (-1, 1):
        yy = y + sy * .55
        for x in (-1.45, 0.0, 1.45):
            cyl("metal_black", x, yy, z, z + .95, .025, seg=4)
        box("metal_black", BX0, yy - .028, z + .90, BX1, yy + .028, z + .95,
            coll=False)
        box("metal_black", BX0, yy - .022, z + .46, BX1, yy + .022, z + .50,
            coll=False)
    # tábua solta e um varal curto embaixo
    box("wood_dark", -.55, y - .50, z + .01, .25, y - .38, z + .05,
        coll=False)
    P.wire((BX0, y - .30, z - .18), (BX1, y + .30, z - .30), sag=.18)


def beco():
    # ---- 6 lances curtos, alternando o eixo (o beco deixa de ser reto) ----
    # lance A1 (rua -> patamar 1,5 m)
    beco_flight(-11.5, 0.0, -BECO_OFF)
    beco_pad(-9.1, -7.6, 1.5, bottom=0.0)
    # lance A2 (patamar 1,5 m -> terraço 1)
    beco_flight(-7.6, 1.5, BECO_OFF)
    beco_pad(-5.2, 1.0, Z1)
    # ombreira de rocha no patamar A: estreita a passagem e obriga a curva
    P.rock_outcrop(.85, 1.60, -4.9, -3.4, Z1, Z1 + 1.10, seed=1203,
                   flat="x0")
    P.bush(1.15, -4.2, Z1 + .92, size=.55, seed=1203)
    P.grass(1.05, -3.7, Z1 + .95, size=.45, seed=1204)
    core.graffiti_y(.845, -4.7, -3.6, Z1 + .15, Z1 + .95,
                    mat="graffiti_3", facing=-1)
    # lona azul pendurada no muro do primeiro lance
    B.add_quad(MATS["tarp_blue"],
               [(-1.585, -9.5, 1.05), (-1.585, -7.3, 1.05),
                (-1.585, -7.3, 2.72), (-1.585, -9.5, 2.72)],
               [(0, 0), (1, 0), (1, 1), (0, 1)])
    beco_wall(-1, -11.5, -5.2, 0.0, Z1)
    beco_wall(1, -11.5, -5.2, 0.0, Z1)

    # ---- lance B1, patamar intermediário, lance B2 ----
    beco_flight(1.0, Z1, BECO_OFF)
    beco_pad(3.4, 4.9, 4.5, bottom=Z1)
    beco_flight(4.9, 4.5, -BECO_OFF)
    beco_pad(7.3, 12.0, Z2)
    # ombreira oposta no patamar B: a passagem volta para o outro lado
    P.rock_outcrop(-1.60, -.65, 8.0, 9.35, Z2, Z2 + 1.20, seed=1205,
                   flat="x1")
    P.bush(-1.10, 8.8, Z2 + 1.00, size=.60, seed=1205)
    P.grass(-.90, 9.2, Z2 + 1.04, size=.45, seed=1206)
    core.graffiti_y(-.645, 8.1, 9.3, Z2 + .15, Z2 + 1.05,
                    mat="graffiti_4", facing=1)
    beco_wall(-1, 1.0, 7.3, Z1, Z2)
    beco_wall(1, 1.0, 7.3, Z1, Z2)
    # afloramento de rocha no lance B, para dentro do beco
    P.rock_outcrop(.95, 1.60, 2.0, 5.55, Z1, Z1 + 2.35, seed=1201,
                   flat="x0")
    P.bush(1.10, 2.75, Z1 + 2.02, size=.60, seed=1201)
    core.graffiti_y(.945, 2.45, 4.85, Z1 + .55, Z1 + 1.78,
                    mat="graffiti_4", facing=-1)
    # segundo afloramento, no lance C, do lado oeste
    P.rock_outcrop(-1.60, -1.02, 12.6, 15.3, Z2, Z2 + 2.05, seed=1202,
                   flat="x1")
    P.bush(-1.12, 13.6, Z2 + 1.72, size=.52, seed=1202)
    core.graffiti_y(-1.015, 12.9, 15.0, Z2 + .50, Z2 + 1.60,
                    mat="graffiti_2", facing=1)

    # ---- lance C1, patamar intermediário, lance C2 ----
    beco_flight(12.0, Z2, -BECO_OFF)
    beco_pad(14.4, 15.9, 7.5, bottom=Z2)
    beco_flight(15.9, 7.5, BECO_OFF)
    beco_pad(18.3, 23.0, Z3)
    beco_wall(-1, 12.0, 18.3, Z2, Z3)
    beco_wall(1, 12.0, 18.3, Z2, Z3)
    # passarelas entre as casas, no nível dos segundos pavimentos
    beco_bridge(-4.2, Z1 + H.FH + H.SLAB)
    beco_bridge(8.8, Z2 + H.FH + H.SLAB)
    # passagem coberta removida: a praça precisa abrir o céu no topo do beco
    # detalhes: ralos, poças, lixo
    for (y, z) in [(-4.8, Z1), (8.0, Z2), (19.0, Z3)]:
        box("metal_gray", -2.7, y - .18, z + .002, -2.34, y + .18, z + .02,
            coll=False)
        core.puddle(-1.2, y + .7, z + .006, r=.45)
    # vasos e entulho nos cantos
    for (x, y, z) in [(-1.15, -4.6, Z1), (1.15, 8.1, Z2), (-1.15, 19.0, Z3)]:
        H.potted(Xf(0, 0, 0), x, y, z, size=rnd.uniform(.5, .8), seed=rnd.randint(0, 999))
    # mato nos cantos dos patamares, encostado nas paredes
    for (x, y, z) in [(-1.35, -4.8, Z1), (1.35, 7.7, Z2), (-1.35, 18.7, Z3)]:
        P.bush(x, y, z, size=rnd.uniform(.55, .9), seed=int(abs(x * 17 + y)))
    # vida nos terraços acima dos muros (aparece no alto do beco)
    for (x, y, h, sd) in [(3.15, 14.2, 2.3, 811), (-3.15, 15.0, 2.5, 812),
                          (3.55, 15.6, 2.1, 813), (-3.50, 13.6, 2.2, 814)]:
        P.banana(x, y, Z3, h=h, seed=sd, leaf=.75)
    # varais atravessando a praça, presos nas casas laterais e em postes
    H.clothesline(Xf(0, 0, 0), -16.0, 18.6, -2.4, 18.6, Z3 + 3.1)
    H.clothesline(Xf(0, 0, 0), 2.4, 18.6, 14.9, 18.6, Z3 + 3.1)
    # (a cerca azul fica no muro da rua, não na frente das casas)
    # mato nas bordas dos degraus
    for (y0, z0) in [(-11.5, 0.0), (-7.6, 1.5), (1.0, Z1), (4.9, 4.5),
                     (12.0, Z2), (15.9, 7.5)]:
        for side in (-1, 1):
            for i in range(5):
                yy = y0 + rnd.uniform(.2, FLIGHT - .2)
                idx = min(BECO_STEPS - 1, int((yy - y0) / RUN))
                zz = z0 + (idx + 1) * RISE
                P.grass(side * rnd.uniform(1.05, 1.55), yy, zz,
                        size=rnd.uniform(.30, .60),
                        seed=int(abs(yy * 9 + side + i)))
    # ---- grafites de rua espalhados pelo beco (6+), em alturas diferentes
    core.graffiti_y(1.585, -9.8, -8.2, .80, 2.00,
                    mat="graffiti_2", facing=-1)
    core.graffiti_y(-1.585, -10.8, -9.7, .75, 1.95,
                    mat="graffiti_1", facing=1)
    core.graffiti_y(1.585, 13.0, 14.6, Z2 + .75, Z2 + 2.05,
                    mat="graffiti_2", facing=-1)
    core.graffiti_y(-1.585, 18.0, 19.5, Z3 + .55, Z3 + 1.75,
                    mat="graffiti_1", facing=1)
    core.graffiti_y(1.585, -3.6, -2.9, Z1 + .35, Z1 + .85,
                    mat="tag_1", facing=-1)
    core.graffiti_y(-1.585, 6.4, 7.1, Z2 + .35, Z2 + .85,
                    mat="tag_2", facing=1)
    # ---- entulho nos cantos dos patamares (fora do eixo de subida)
    P.trash(-1.24, -4.2, Z1, seed=1301)
    P.crate(-1.20, -3.6, Z1, size=.40, mat="wood", rot=.2)
    P.trash(1.22, 8.3, Z2, seed=1302)
    P.tire_stack(1.16, 8.0, Z2, n=2, seed=1303)
    P.crate(1.20, 9.20, Z2, size=.38, mat="wood", rot=-.15)
    P.trash(-1.20, 19.2, Z3, seed=1304)
    P.crate(-1.14, 19.9, Z3, size=.42, mat="wood", rot=.1)
    # entulho extra nos patamares intermediários (3+ clusters no beco)
    P.trash(-1.22, -8.20, 1.5, seed=1311)
    P.crate(1.18, -8.45, 1.5, size=.36, mat="wood", rot=-.2)
    P.trash(1.20, 4.15, 4.5, seed=1312)
    P.tire_stack(-1.14, 4.40, 4.5, n=2, seed=1313)
    P.trash(-1.20, 15.05, 7.5, seed=1314)
    P.crate(1.15, 15.35, 7.5, size=.38, mat="wood", rot=.15)
    for (x, y, z) in [(-1.20, -4.0, Z1), (1.18, 8.6, Z2),
                      (-1.15, 19.4, Z3)]:
        box("concrete_dark", x - .20, y - .20, z, x + .20, y + .20, z + .16,
            coll=False)
        cyl("metal_rust", x + .10, y + .10, z, z + .90, .018, seg=4)
    # ---- degraus gastos: lascas no nariz e mais mato nas juntas
    for (y0, z0) in [(-11.5, 0.0), (-7.6, 1.5), (1.0, Z1), (4.9, 4.5),
                     (12.0, Z2), (15.9, 7.5)]:
        for i in range(5):
            idx = rnd.randint(0, BECO_STEPS - 1)
            yy = y0 + idx * RUN + rnd.uniform(.02, .08)
            zz = z0 + (idx + 1) * RISE
            xx = rnd.uniform(-1.45, 1.10)
            box("concrete_dark", xx, yy, zz - .018, xx + .18, yy + .06,
                zz + .002, coll=False)
        for i in range(2):
            idx = rnd.randint(0, BECO_STEPS - 1)
            yy = y0 + (idx + rnd.uniform(.1, .9)) * RUN
            zz = z0 + (idx + 1) * RISE + .004
            sw = rnd.uniform(.30, .80)
            sx = rnd.uniform(-1.25, 1.25)
            quad("stain_green",
                 [(sx - sw/2, yy - .05, zz), (sx + sw/2, yy - .05, zz),
                  (sx + sw/2, yy + .12, zz), (sx - sw/2, yy + .12, zz)],
                 [(0, 0), (1, 0), (1, 1), (0, 1)])
    # moto encostada no canto do patamar
    # (a segunda moto saiu: uma CB750 na rua já conta a história e economiza 8k tris)
    # cartazes pregados nas paredes do beco
    H.sign(Xf(1.59, -4.0, 0, -math.pi / 2), 0, 0, Z1 + 1.05, "poster_1",
           w=.50, h=.70, out=-1)
    H.sign(Xf(-1.59, 10.5, 0, math.pi / 2), 0, 0, Z2 + .95, "poster_4",
           w=.50, h=.70, out=-1)
    H.sign(Xf(1.59, 16.5, 0, -math.pi / 2), 0, 0, Z3 + 1.10, "poster_2",
           w=.50, h=.70, out=-1)


# ------------------------------------------------------------------ casas
def house(x, y, z, w, d, floors=2, yaw=0, seed=0, enterable=True, shop=False,
          open_shop=False, front=None, upper=None, side=None, detail=True,
          name="", roof="flat", layout=None, plan=None):
    style = None
    if front:
        style = {"front": front, "upper": upper or front,
                 "side": side or "brick_red", "back": side or "brick_red"}
    return H.build_house(x, y, z, w, d, floors=floors, yaw=yaw, seed=seed,
                         style=style, enterable=enterable, shop=shop,
                         open_shop=open_shop, roof=roof, detail=detail,
                         name=name, layout=layout, plan=plan)


def roof_shack(cx, cy, z, w=2.4, d=1.9, h=2.05, mat="cinder_gray"):
    """Barraco de laje, com telha de zinco e porta de madeira."""
    x0, x1 = cx - w / 2, cx + w / 2
    y0, y1 = cy - d / 2, cy + d / 2
    box(mat, x0, y0, z, x1, y1, z + h, tag="cinder")
    B.add_quad(MATS["roof_rust"],
               [(x0 - .18, y0 - .18, z + h + .30),
                (x1 + .18, y0 - .18, z + h + .30),
                (x1 + .18, y1 + .18, z + h + .02),
                (x0 - .18, y1 + .18, z + h + .02)],
               [(0, 0), (1, 0), (1, 1), (0, 1)])
    box("wood_dark", cx - .34, y0 - .03, z, cx + .34, y0 + .01, z + 1.85,
        coll=False)
    box("metal_gray", cx - .38, y0 - .05, z + 1.85, cx + .38, y0 - .01,
        z + 1.92, coll=False)
    box("glass_dark", x1 - .01, cy - .40, z + 1.0, x1 + .02, cy + .40,
        z + 1.52, coll=False)
    box("metal_gray", x1 - .02, cy - .44, z + .96, x1 + .03, cy + .44,
        z + 1.00, coll=False)


def street_fronts():
    """Oficina, janela de bar, cartazes e mural no muro da rua."""
    yf = WALL1_Y - .02
    # oficina com porta de enrolar
    x0, x1 = 14.8, 18.2
    box("paint_black", x0, yf, .0, x1, yf + .03, 2.32, coll=False)
    n = 14
    for i in range(n):
        zz = .03 + i * (2.32 - .04) / n
        mat = "metal_gray" if i % 2 == 0 else "metal_rust"
        box(mat, x0 + .06, yf - .02, zz, x1 - .06, yf + .01,
            zz + (2.32 - .04) / n - .012, coll=False)
    box("concrete_light", x0 - .15, yf - .05, 2.32, x1 + .15, yf + .05,
        2.48, coll=False)
    H.sign(Xf(0, 0, 0), (x0 + x1) / 2, yf - .05, 2.58, "sign_7",
           w=2.5, h=.44, out=-1)
    # janela de bar à esquerda: interior quente (window_day) com caixilhos,
    # em vez do retângulo preto chapado que parecia um buraco/starfield.
    bx0, bx1 = -17.2, -14.2
    box("paint_black", bx0, yf + .02, .98, bx1, yf + .06, 2.20, coll=False)
    B.add_quad(MATS["window_day"],
               [(bx0 + .14, yf - .008, 1.08), (bx1 - .14, yf - .008, 1.08),
                (bx1 - .14, yf - .008, 2.10), (bx0 + .14, yf - .008, 2.10)],
               [(0, 0), (1, 0), (1, 1), (0, 1)])
    for xx in (bx0 + 1.0, bx1 - 1.0):
        box("wood_dark", xx - .025, yf - .012, 1.08, xx + .025, yf - .004,
            2.10, coll=False)
    box("wood_dark", bx0 + .14, yf - .012, 1.56, bx1 - .14, yf - .004, 1.60,
        coll=False)
    # garrafas no peitoril, para ler como bar e não como vitrine vazia
    for i in range(3):
        cyl("paint_green" if i % 2 == 0 else "paint_brown",
            bx0 + .55 + i * .34, yf - .16, 1.04, 1.30, .042, seg=6)
    box("wood", bx0 - .12, yf - .30, .92, bx1 + .12, yf, 1.04, coll=False)
    box("concrete_light", bx0 - .14, yf - .05, 2.20, bx1 + .14, yf + .02,
        2.34, coll=False)
    H.sign(Xf(0, 0, 0), (bx0 + bx1) / 2, yf - .06, 2.55, "menu_1",
           w=1.6, h=.42, out=-1)
    B.add_quad(MATS["cloth_red"],
               [(bx0 - .2, yf - .02, 2.34), (bx1 + .2, yf - .02, 2.34),
                (bx1 + .2, yf - .95, 2.05), (bx0 - .2, yf - .95, 2.05)],
               [(0, 0), (1, 0), (1, 1), (0, 1)])
    for sx in (bx0 + .25, bx1 - .25):
        cyl("metal_gray", sx, yf - .88, 1.98, 2.05, .022, seg=5)
    H.chair(Xf(0, 0, 0), bx0 + .55, yf - .85, WALK_Z, yaw=math.pi / 2)
    H.chair(Xf(0, 0, 0), bx1 - .55, yf - .85, WALK_Z, yaw=-math.pi / 2)
    # cartazes
    for (px, pz, pm) in [(20.6, 1.35, "poster_2"), (23.2, 1.45, "poster_4"),
                         (-8.2, 1.30, "poster_1")]:
        H.sign(Xf(0, 0, 0), px, yf - .03, pz, pm, w=.52, h=.72, out=-1)
    # mural no trecho leste
    core.graffiti_x(yf - .012, 19.4, 24.6, .34, 2.26,
                    mat="graffiti_4", facing=1)
    # vasos e botijões na calçada
    H.potted(Xf(0, 0, 0), 13.9, yf - .55, WALK_Z, size=.55, seed=88)
    P.gas_bottle(19.0, yf - .55, WALK_Z, color="paint_blue", seed=89)
    P.crate(18.6, yf - 1.0, WALK_Z, size=.42, mat="wood", rot=.2)


def street_shop(x0, x1, h=2.42, seed=0):
    """Botequim fechado, embutido no muro da rua (porta de enrolar)."""
    rnd = random.Random(seed)
    yf = WALL1_Y - .34
    # pilares, verga e laje do balcão
    box("concrete_light", x0, yf, 0.0, x0 + .18, WALL1_Y, h + .10,
        tag="concrete", tile=2.4)
    box("concrete_light", x1 - .18, yf, 0.0, x1, WALL1_Y, h + .10,
        tag="concrete", tile=2.4)
    box("concrete_light", x0, yf, h - .18, x1, WALL1_Y, h + .10,
        tag="concrete", tile=2.4)
    box("concrete_dark", x0 - .08, yf - .12, h + .10, x1 + .08, WALL1_Y + .04,
        h + .20, coll=False, tile=2.6)
    # vão escuro + porta de enrolar em tiras
    box("paint_black", x0 + .18, yf + .02, 0.0, x1 - .18, yf + .05, h - .18,
        coll=False)
    n = 12
    for i in range(n):
        zz = .04 + i * (h - .26) / n
        mat = "metal_gray" if i % 2 == 0 else "metal_rust"
        box(mat, x0 + .22, yf - .02, zz, x1 - .22, yf + .01,
            zz + (h - .26) / n - .015, coll=False)
    box("metal_black", (x0 + x1) / 2 - .28, yf - .04, .16,
        (x0 + x1) / 2 + .28, yf - .01, .21, coll=False)
    # placa e luminária
    H.sign(Xf(0, 0, 0), (x0 + x1) / 2, yf - .04, h + .18, "sign_9",
           w=min(2.4, x1 - x0 - .5), h=.42, out=-1)
    box("lamp", (x0 + x1) / 2 - .16, yf - .22, h + .02,
        (x0 + x1) / 2 + .16, yf - .18, h + .06, coll=False)
    # toldo de chapa inclinado
    B.add_quad(MATS["roof_rust"],
               [(x0 - .05, yf - .02, h + .22), (x1 + .05, yf - .02, h + .22),
                (x1 + .05, yf - .95, h - .10), (x0 - .05, yf - .95, h - .10)],
               [(0, 0), (1, 0), (1, 1), (0, 1)])
    for sx in (x0 + .12, x1 - .12):
        cyl("metal_gray", sx, yf - .92, 1.85, h - .10, .022, seg=5)
    # banqueta e caixote na calçada
    H.chair(Xf(0, 0, 0), x0 + .55, yf - .75, WALK_Z, yaw=math.pi / 2)
    P.crate(x1 - .55, yf - .78, WALK_Z, size=.42, mat="wood",
            rot=rnd.uniform(-.2, .2))
    P.gas_bottle(x0 + .30, yf - 1.05, WALK_Z, color="paint_blue", seed=seed + 3)


def construction_site(cx, cy, z, w=4.4, d=4.4, floors=2, seed=0):
    """Obra parada: colunas de concreto, tijolo exposto, ferros e lona azul."""
    rnd = random.Random(seed)
    xf = Xf(cx, cy, z, 0)
    FH = H.FH
    top = floors * FH
    # colunas e ferros de espera
    for ix in (-w / 2 + .12, 0, w / 2 - .12):
        for iy in (-d / 2 + .12, 0, d / 2 - .12):
            B.add_box(MATS["concrete_light"], ix - .11, iy - .11, 0,
                      ix + .11, iy + .11, top + .30, xf=xf, coll=True,
                      tag="concrete")
            for k in range(3):
                B.add_cylinder(MATS["metal_rust"], ix - .04 + k * .04, iy,
                               top + .30, top + 1.05, .012, seg=4, xf=xf)
    # lajes
    for f in range(floors + 1):
        B.add_box(MATS["concrete"], -w / 2, -d / 2, f * FH, w / 2, d / 2,
                  f * FH + .12, xf=xf, coll=(f > 0), tag="concrete")
    # alvenaria: fundo e lateral esquerda fechados
    B.add_box(MATS["brick_red"], -w / 2, d / 2 - .15, 0, w / 2, d / 2, top,
              xf=xf, coll=True, tag="brick")
    B.add_box(MATS["brick_dark"], -w / 2, -d / 2, 0, -w / 2 + .15, d / 2, top,
              xf=xf, coll=True, tag="brick")
    # lateral direita e frente só no térreo, com vãos enormes
    B.add_box(MATS["brick_red"], w / 2 - .15, -d / 2, 0, w / 2, -d / 2 + 1.5,
              FH, xf=xf, coll=True, tag="brick")
    B.add_box(MATS["brick_red"], w / 2 - .15, d / 2 - 1.2, 0, w / 2, d / 2,
              FH, xf=xf, coll=True, tag="brick")
    B.add_box(MATS["brick_dark"], -w / 2, -d / 2, 0, -w / 2 + 1.5,
              -d / 2 + .15, FH, xf=xf, coll=True, tag="brick")
    B.add_box(MATS["concrete_light"], -w / 2 + 1.5, -d / 2, FH - .18,
              w / 2, -d / 2 + .16, FH, xf=xf, coll=False)
    # lona azul pendurada na frente
    B.add_quad(MATS["tarp_blue"],
               [xf.p(-w / 2 + .05, -d / 2 - .03, .55),
                xf.p(-w / 2 + 2.05, -d / 2 - .03, .55),
                xf.p(-w / 2 + 2.05, -d / 2 - .03, 2.75),
                xf.p(-w / 2 + .05, -d / 2 - .03, 2.75)],
               [(0, 0), (1, 0), (1, 1), (0, 1)])
    # entulho na frente da obra: monte de areia e pilha de tijolos
    B.add_cylinder(MATS["dirt"], w / 2 - .75, -d / 2 - 1.05, 0, .62, .95,
                   seg=9, xf=xf, coll=True, tag="dirt", r_top=.16)
    for i in range(10):
        bx = -w / 2 + .35 + (i % 2) * .34
        by = -d / 2 - 1.35 + (i // 2) * .27
        B.add_box(MATS["brick_red"], bx, by, 0, bx + .32, by + .25, .13,
                  xf=xf, coll=False)
    for i in range(3):
        B.add_box(MATS["wood"], -w / 2 + .2, -d / 2 - 1.95 + i * .06, 0,
                  -w / 2 + 2.0, -d / 2 - 1.89 + i * .06, .04, xf=xf, coll=False)


def houses():
    H.DOORS.clear()
    # ---- casas do beco, encostadas na escada (fachada em x=±1,6)
    house(-5.6, -3.0, Z1, 6.4, 8.0, floors=2, yaw=math.pi / 2, seed=11,
          enterable=True, front="plaster_teal", upper="plaster_teal",
          side="brick_red", name="beco_t1_esq", layout=2, plan=2)
    house(5.6, -3.0, Z1, 6.4, 8.0, floors=2, yaw=-math.pi / 2, seed=12,
          enterable=False, shop=True, open_shop=True, front="brick_red",
          upper="plaster_yellow", side="brick_dark", name="beco_t1_dir")
    # fundo do bar do beco: geladeira, mesa, cadeiras e cartaz
    xf_beco_bar = Xf(5.6, -3.0, Z1, -math.pi / 2)
    B.add_box(MATS["metal_white"], -1.05, 1.40, .15, -0.40, 2.08, 1.95,
              xf=xf_beco_bar, coll=False)
    B.add_box(MATS["metal_gray"], -1.07, 1.38, 1.12, -0.38, 1.40, 1.16,
              xf=xf_beco_bar, coll=False)
    B.add_box(MATS["chrome"], -0.46, 1.34, 1.28, -0.40, 1.40, 1.62,
              xf=xf_beco_bar, coll=False)
    H.frame_x(xf_beco_bar, 3.80, -0.95, 0.25, 2.00, 2.70,
              mat="poster_3", out=-1)
    # ---- terraço 2
    house(-5.6, 8.8, Z2, 5.6, 8.0, floors=2, yaw=math.pi / 2, seed=13,
          enterable=True, front="plaster_pink", upper="plaster_white",
          side="brick_red", name="beco_t2_esq", layout=1, plan=1)
    house(5.6, 8.8, Z2, 5.6, 8.0, floors=3, yaw=-math.pi / 2, seed=14,
          enterable=True, front="plaster_blue", upper="plaster_white",
          side="brick_dark", name="beco_t2_dir", layout=2, plan=0)
    # ---- terraço 3: as duas casas centrais saíram para abrir a praça.
    # As casas laterais (fileira externa) emolduram a praça e agora são entráveis.
    # (as antigas beco_t3_esq/dir ficavam em x=±5,6 e transformavam a praça
    #  num corredor de 5 m; a praça precisa de 20+ m de largura)
    # obra parada no terraço 1, visível por cima do muro da rua
    construction_site(11.2, -5.0, Z1, 4.0, 4.2, floors=2, seed=901)

    # ---- detalhes nas fachadas sul das casas do beco (viradas para a rua)
    wf = Xf(0, 0, 0)
    H.balcony(wf, -8.6, -7.0, Z1 + H.FH, w=1.8, depth=.80,
              rail_mat="metal_green")
    H.clothesline(wf, -9.3, -7.55, -7.9, -7.55, Z1 + H.FH + 1.05)
    H.ac_unit(wf, -2.7, -7.01, Z1 + H.FH + 1.35, out=-1)
    H.meter_box(wf, -2.15, -7.01, Z1 + 1.15, out=-1)
    H.awning(wf, -8.8, -7.0, Z1 + 2.28, 1.55, .90, mat="cloth_red", out=-1)
    vines_x(-7.02, -9.2, -2.0, Z1 + 1.45, drop=1.25, mat="ivy",
            facing=-1)
    H.balcony(wf, 2.7, -7.0, Z1 + H.FH, w=1.6, depth=.75,
              rail_mat="metal_green")
    H.clothesline(wf, 1.9, -7.55, 3.5, -7.55, Z1 + H.FH + 1.05)
    H.ac_unit(wf, 2.7, -7.01, Z1 + H.FH + 1.35, out=-1)
    H.meter_box(wf, 7.6, -7.01, Z1 + 1.15, out=-1)
    H.awning(wf, 2.7, -7.0, Z1 + 2.28, 1.45, .85, mat="cloth_blue", out=-1)
    vines_x(-7.02, 2.0, 8.4, Z1 + 1.35, drop=1.15, mat="ivy",
            facing=-1)
    # barraco na laje da casa esquerda do beco
    roof_shack(-5.6, -5.0, Z1 + 2 * H.FH + H.SLAB, w=2.4, d=1.9,
               h=2.05, mat="cinder_gray")

    # ---- fileira externa (fundo dos terraços, casas variadas)
    layout_map = {1: 0, 2: 1, 4: 3, 5: 3}
    plan_map = {1: 1, 2: 2, 4: 0, 5: 2}
    for i, (x, y, z, w, d, fl) in enumerate([
        (-19.0, -4.0, Z1, 7.4, 6.8, 2), (20.2, -4.2, Z1, 6.2, 7.2, 3),
        (-18.2, 7.6, Z2, 6.0, 7.6, 3), (19.2, 8.2, Z2, 7.8, 6.6, 2),
        (-19.4, 18.6, Z3, 6.6, 7.0, 2), (18.4, 19.2, Z3, 7.0, 7.4, 3),
    ]):
        side = 1 if x < 0 else -1
        house(x, y, z, w, d, floors=fl, yaw=side * math.pi / 2,
              seed=30 + i, enterable=(i <= 2 or i >= 4), detail=True,
              layout=layout_map.get(i), plan=plan_map.get(i),
              front=rnd.choice(["plaster_white", "plaster_gray", "plaster_peach",
                                "plaster_blue", "brick_red", "plaster_pink"]),
              upper=rnd.choice(["plaster_white", "plaster_gray", "brick_dark",
                                "plaster_yellow", "plaster_teal"]),
              side=rnd.choice(["brick_red", "brick_dark", "cinder_gray",
                               "plaster_white", "plaster_gray", "plaster_peach",
                               "plaster_teal", "plaster_yellow"]),
              name=f"externo_{i}")

    # ---- fachada oeste da casa externo_5, de frente para a praça
    # (era um paredão branco no enquadramento da praça; ganha janelas, ar,
    #  varal, manchas e uma tag sem inflar o orçamento)
    xf5 = Xf(18.4, 19.2, Z3, -math.pi / 2)
    for lx in (-2.35, 2.25):
        H.window(xf5, "x", -7.4 / 2, lx, 1.02,
                 H.BASE + H.WIN_Z0, H.BASE + H.WIN_Z1, out=-1, bars=True)
    H.ac_unit(xf5, .55, -3.72, H.BASE + H.FH + 1.32, out=-1)
    stain_y(14.69, 15.8, 18.4, .30, 2.60, mat="stain_green", facing=-1)
    stain_y(14.69, 19.4, 22.4, .40, 3.20, mat="stain_dark", facing=-1)
    core.graffiti_y(14.68, 16.1, 18.3, .55, 1.90, mat="tag_2", facing=-1)
    # lateral leste da externo_5, que é o paredão visto de quem está no
    # mirante: varanda, janela, tubulação, ar-condicionado, tag e vasos para
    # a parede não ler como um bloco de tijolo liso.
    ew = 22.11
    H.window(Xf(0, 0, 0), "y", ew, 20.20, 1.05, 11.95, 13.18,
             out=1, bars=False)
    box("concrete_light", ew, 19.18, 11.72, ew + .86, 21.38, 11.84,
        tag="concrete", coll=False)
    for yy in (19.26, 21.30):
        box("metal_black", ew + .79, yy - .03, 11.84, ew + .85, yy + .03,
            12.86, coll=False)
    box("metal_black", ew + .79, 19.23, 12.82, ew + .85, 21.33, 12.88,
        coll=False)
    box("metal_black", ew + .79, 19.23, 12.35, ew + .85, 21.33, 12.41,
        coll=False)
    for yy in (19.95, 20.65):
        box("metal_black", ew + .01, yy - .02, 11.84, ew + .05, yy + .02,
            12.86, coll=False)
    H.potted(Xf(0, 0, 0), ew + .44, 20.10, 11.84, size=.44, seed=921)
    # tubulação e ar-condicionado na lateral
    B.add_cylinder(MATS["metal_gray"], ew + .04, 22.52, 9.05, 14.45,
                   .045, seg=6, coll=False)
    box("metal_white", ew, 17.58, 12.95, ew + .34, 18.26, 13.47,
        coll=False)
    box("metal_gray", ew + .33, 17.66, 13.03, ew + .35, 18.18, 13.39,
        coll=False)
    for yy in (17.72, 18.12):
        box("metal_gray", ew, yy - .02, 12.88, ew + .38, yy + .02, 12.94,
            coll=False)
    # manchas, tag e vasos no pé da parede
    stain_y(ew + .006, 20.6, 22.4, 9.25, 11.55, mat="stain_dark", facing=1)
    stain_y(ew + .008, 16.2, 17.9, 9.30, 10.45, mat="stain_green", facing=1)
    core.graffiti_y(ew + .012, 20.85, 22.30, 9.45, 10.62,
                    mat="tag_2", facing=1)
    H.potted(Xf(0, 0, 0), ew + .34, 22.62, 9.00, size=.52, seed=922)
    H.potted(Xf(0, 0, 0), ew + .30, 21.88, 9.00, size=.40, seed=923)

    # ---- casas da rua (sul), frente para o norte
    house(-19.0, -26.0, WALK_Z, 10.0, 8.0, floors=2, yaw=math.pi, seed=40,
          enterable=False, shop=True, open_shop=True, front="plaster_pink",
          upper="plaster_yellow", side="brick_red", name="bar_rua")
    # fachada e vida do bar da rua: split, luminária, relógio, jardineira
    xf_bar = Xf(-19.0, -26.0, WALK_Z, math.pi)
    H.ac_unit(xf_bar, 3.55, -4.0, 3.42, out=1)
    B.add_box(MATS["metal_gray"], 3.22, -4.34, 3.55, 3.88, -4.32, 3.58,
              xf=xf_bar, coll=False)
    B.add_box(MATS["metal_black"], -.12, -4.06, 3.82, .12, -4.0, 3.88,
              xf=xf_bar, coll=False)
    B.add_box(MATS["lamp"], -.09, -4.10, 3.74, .09, -4.04, 3.81,
              xf=xf_bar, coll=False)
    # tubo de luz sob o toldo, para o balcão não ficar uma caverna
    B.add_box(MATS["lamp"], -2.20, -3.99, 2.52, 2.20, -3.93, 2.57,
              xf=xf_bar, coll=False)
    B.add_box(MATS["metal_gray"], -4.25, -4.06, 2.18, -3.90, -4.0, 2.58,
              xf=xf_bar, coll=False)
    B.add_tube(MATS["metal_black"], [xf_bar.p(-4.08, -4.03, 2.18),
                                      xf_bar.p(-4.08, -4.03, 1.15),
                                      xf_bar.p(-4.08, -4.03, .08)],
               radius=.012, sides=3)
    B.add_box(MATS["wood_dark"], -4.10, -4.12, 3.55, -2.95, -3.98, 3.73,
              xf=xf_bar, coll=False)
    # escorridos sob as janelas do pavimento superior
    for xx in (-2.9, 2.9):
        H.decal_x(xf_bar, -4.0, xx - .45, xx + .45, 3.18, 3.62,
                  "stain_dark", out=-1)
    for i in range(3):
        P.bush(-19.0 + 3.80 - i * .36, -26.0 + 4.16, WALK_Z + 3.68,
               size=.24, seed=950 + i)
    # interior: geladeira, mesa, ventilador e cartaz na parede do fundo
    B.add_box(MATS["metal_white"], -4.72, 1.10, .15, -4.00, 1.78, 1.95,
              xf=xf_bar, coll=False)
    B.add_box(MATS["metal_gray"], -4.70, 1.08, 1.12, -4.02, 1.10, 1.16,
              xf=xf_bar, coll=False)
    B.add_box(MATS["chrome"], -4.10, 1.04, 1.28, -4.04, 1.10, 1.62,
              xf=xf_bar, coll=False)
    H.table(xf_bar, 2.55, 1.75, .15, w=.80, d=.60, h=.72)
    H.chair(xf_bar, 2.00, 1.75, .15, yaw=math.pi / 2)
    H.chair(xf_bar, 3.10, 1.75, .15, yaw=-math.pi / 2)
    H.ceiling_fan(xf_bar, 0.0, 1.0, 2.65)
    H.frame_x(xf_bar, 3.80, -1.25, 0.05, 1.45, 2.25, mat="poster_2", out=-1)
    house(-9.0, -26.45, WALK_Z, 6.0, 8.0, floors=2, yaw=math.pi, seed=41,
          enterable=True, front="plaster_white", upper="plaster_white",
          side="brick_dark", name="casa_rua_1", layout=0, plan=2)
    # porta de garagem e grafite no muro cego leste da casa da rua
    gate_x = -6.02
    for gy in (-28.42, -26.98):
        box("metal_black", gate_x, gy - .035, WALK_Z, gate_x + .05,
            gy + .035, WALK_Z + 2.15, coll=False)
    box("metal_black", gate_x, -28.46, WALK_Z + 2.08, gate_x + .05,
        -26.94, WALK_Z + 2.15, coll=False)
    for i in range(7):
        gy = -28.28 + i * .21
        box("metal_gray", gate_x + .015, gy - .012, WALK_Z + .08,
            gate_x + .035, gy + .012, WALK_Z + 2.05, coll=False)
    B.add_quad(MATS["graffiti_2"],
               [(gate_x + .045, -29.62, WALK_Z + .48),
                (gate_x + .045, -28.82, WALK_Z + .48),
                (gate_x + .045, -28.82, WALK_Z + 1.02),
                (gate_x + .045, -29.62, WALK_Z + 1.02)],
               [(0, 0), (1, 0), (1, 1), (0, 1)])
    B.add_quad(MATS["poster_2"],
               [(gate_x + .045, -28.05, WALK_Z + 2.32),
                (gate_x + .045, -27.35, WALK_Z + 2.32),
                (gate_x + .045, -27.35, WALK_Z + 2.78),
                (gate_x + .045, -28.05, WALK_Z + 2.78)],
               [(0, 0), (1, 0), (1, 1), (0, 1)])
    B.add_cylinder(MATS["metal_gray"], -5.95, -30.05, WALK_Z,
                   WALK_Z + 5.9, .05, seg=6, coll=False)
    # tubulação e ar-condicionado na empena leste, para a parede não ficar nua
    B.add_cylinder(MATS["metal_gray"], -5.94, -23.10, WALK_Z,
                   WALK_Z + 5.8, .045, seg=6, coll=False)
    box("metal_white", -6.02, -24.05, WALK_Z + 3.02, -5.74, -23.40,
        WALK_Z + 3.52, coll=False)
    box("metal_gray", -5.745, -24.00, WALK_Z + 3.08, -5.725, -23.45,
        WALK_Z + 3.46, coll=False)
    box("metal_black", -5.75, -23.95, WALK_Z + 3.14, -5.72, -23.50,
        WALK_Z + 3.40, coll=False)
    # sujeira, cartazes e lixo na empena leste da casa da rua
    stain_y(-5.994, -29.4, -27.6, .18, 1.15, mat="stain_green", facing=1)
    stain_y(-5.993, -25.3, -23.5, .20, 1.25, mat="stain_dark", facing=1)
    stain_y(-5.992, -24.25, -23.35, 2.52, 3.02, mat="stain_rust", facing=1)
    core.graffiti_y(-5.994, -26.45, -25.75, 1.30, 1.98,
                    mat="poster_5", facing=1)
    core.graffiti_y(-5.994, -25.55, -24.85, 1.42, 2.10,
                    mat="poster_7", facing=1)
    core.graffiti_y(-5.994, -26.95, -26.05, 2.32, 2.62,
                    mat="sign_13", facing=1)
    P.trash(-4.6, -22.35, WALK_Z, seed=72)
    P.bush(-5.25, -22.75, WALK_Z, size=.42, seed=773)
    H.potted(Xf(0, 0, 0), -5.55, -29.0, WALK_Z, size=.52, seed=771)
    house(10.0, -25.72, WALK_Z, 8.0, 8.0, floors=2, yaw=math.pi, seed=42,
          enterable=True, front="plaster_blue", upper="plaster_blue",
          side="plaster_white", name="casa_rua_2", layout=2, plan=1)
    house(21.0, -26.58, WALK_Z, 10.0, 8.0, floors=3, yaw=math.pi, seed=43,
          enterable=False, front="plaster_green", upper="plaster_gray",
          side="plaster_gray", name="casa_rua_3")
    # casa de esquina oeste, menor
    house(-27.5, -26.22, WALK_Z, 4.8, 8.0, floors=1, yaw=math.pi, seed=44,
          enterable=False, front="plaster_gray", upper="plaster_gray",
          side="plaster_teal", name="casa_rua_0", roof="gable")
    # varais atravessando o beco, na altura das lajes
    for (yy, zz) in [(-4.0, 8.75), (0.0, 8.75), (7.5, 11.75),
                     (9.5, 11.75), (18.0, 14.75), (20.0, 14.75)]:
        H.clothesline(Xf(0, 0, 0), -1.58, yy, 1.58, yy, zz)


def bar_inside(x, y, z, w, d, yaw=0):
    """Balcão e prateleiras simples dentro do bar."""
    xf = Xf(x, y, z, yaw)
    # balcão ao fundo
    B.add_box(MATS["wood_dark"], -w / 2 + .8, d / 2 - 1.6, .0,
              w / 2 - .8, d / 2 - 1.0, 1.05, xf=xf, coll=True, tag="wood")
    B.add_box(MATS["concrete_light"], -w / 2 + .75, d / 2 - 1.65, 1.05,
              w / 2 - .75, d / 2 - .95, 1.10, xf=xf, coll=False)
    # prateleiras
    for i in range(2):
        B.add_box(MATS["wood"], -w / 2 + 1.0, d / 2 - .35, .9 + i * .55,
                  w / 2 - 1.0, d / 2 - .25, .96 + i * .55, xf=xf, coll=False)
    # mesas
    for i in range(2):
        cx = -w / 4 + i * w / 2
        B.add_box(MATS["wood"], cx - .55, -d / 2 + 1.2, .72,
                  cx + .55, -d / 2 + 1.8, .78, xf=xf, coll=True, tag="wood")
        for dx in (-.45, .45):
            B.add_box(MATS["metal_gray"], cx + dx - .03, -d / 2 + 1.3, 0,
                      cx + dx + .03, -d / 2 + 1.36, .72, xf=xf, coll=False)


def barraca(x, y, z, w=2.4, d=1.5, yaw=0, tarp="tarp_blue"):
    """Barraca de feira simples: mesa, caixotes de fruta, postes e lona."""
    xf = Xf(x, y, z, yaw)
    B.add_box(MATS["wood"], -w / 2, -d / 2, .78, w / 2, d / 2, .84,
              xf=xf, coll=True, tag="wood")
    for sx in (-w / 2 + .08, w / 2 - .08):
        for sy in (-d / 2 + .08, d / 2 - .08):
            B.add_box(MATS["wood_dark"], sx - .04, sy - .04, 0, sx + .04,
                      sy + .04, .78, xf=xf, coll=False)
    # caixotes com frutas
    for i in range(3):
        cx = -w / 2 + .45 + i * (w - .9) / 2
        B.add_box(MATS["wood_dark"], cx - .28, -.25, .84, cx + .28, .25, 1.02,
                  xf=xf, coll=False)
        for j in range(5):
            B.add_cylinder(MATS["paint_orange" if (i + j) % 2 else "paint_yellow"],
                           cx - .18 + (j % 3) * .16, -.08 + (j // 3) * .16,
                           1.02, 1.10, .055, seg=6, xf=xf, coll=False)
    # postes e lona
    for sx in (-w / 2 + .05, w / 2 - .05):
        for sy in (-d / 2 + .05, d / 2 - .05):
            B.add_cylinder(MATS["metal_gray"], sx, sy, 0, 2.28, .03, seg=5,
                           xf=xf, coll=False)
    B.add_quad(MATS[tarp], [xf.p(-w / 2 - .2, -d / 2 - .2, 2.28),
                            xf.p(w / 2 + .2, -d / 2 - .2, 2.28),
                            xf.p(w / 2 + .2, d / 2 + .2, 2.05),
                            xf.p(-w / 2 - .2, d / 2 + .2, 2.05)],
               [(0, 0), (1, 0), (1, 1), (0, 1)])
    H.sign(xf, 0, -d / 2 - .02, 1.78, "sign_11", w=min(1.8, w * .7), h=.35,
           out=-1)


# ------------------------------------------------------------------ rua/props
def street_props():
    # o bar da esquina usa o balcão aberto de shop_front (housegen)
    # quiosque encostado no muro, lado esquerdo do beco
    kx0, kx1, ky0, ky1 = -9.6, -4.6, -11.7, -9.95
    box("concrete_dark", kx0, ky0, WALK_Z, kx1, ky1, WALK_Z + .10, tag="concrete")
    box("concrete_light", kx0, ky0, WALK_Z + .10, kx1, ky1, WALK_Z + .14,
        coll=False, tag="floor")
    # balcão
    box("wood_dark", kx0 + .3, ky1 - .85, WALK_Z + .14, kx1 - .3, ky1 - .35,
        WALK_Z + 1.15, tag="wood")
    box("concrete_light", kx0 + .25, ky1 - .90, WALK_Z + 1.15, kx1 - .25, ky1 - .30,
        WALK_Z + 1.20, coll=False)
    # telhado de zinco inclinado, com ripas e beiral
    rz0, rz1 = WALK_Z + 2.82, WALK_Z + 2.16
    B.add_quad(MATS["roof_rust"], [(kx0 - .28, ky0 - .28, rz0),
                                   (kx1 + .28, ky0 - .28, rz0),
                                   (kx1 + .28, ky1 + .28, rz1),
                                   (kx0 - .28, ky1 + .28, rz1)],
               [(0, 0), (1.6, 0), (1.6, 1.2), (0, 1.2)])
    for i in range(9):
        rx = kx0 - .25 + (kx1 - kx0 + .5) * i / 8
        B.add_tube(MATS["metal_rust"],
                   [(rx, ky0 - .28, rz0 + .02), (rx, ky1 + .28, rz1 + .02)],
                   radius=.016, sides=4)
    box("wood_dark", kx0 - .3, ky1 + .24, rz1 - .10, kx1 + .3, ky1 + .34,
        rz1 + .02, coll=False, tag="wood")
    # lona cinza estendida sobre o balcão
    B.add_quad(MATS["tarp_gray"],
               [(kx0 - .3, ky1 + .30, rz1 + .02),
                (kx1 + .3, ky1 + .30, rz1 + .02),
                (kx1 + .3, ky1 + 1.15, rz1 - .24),
                (kx0 - .3, ky1 + 1.15, rz1 - .24)],
               [(0, 0), (1, 0), (1, 1), (0, 1)])
    for sx in (kx0 - .22, kx1 + .22):
        cyl("wood_dark", sx, ky1 + 1.08, WALK_Z, rz1 - .22, .035, seg=5)
    # faixa/fachada do quiosque
    box("paint_green", kx0 - .08, ky1 - .10, WALK_Z + 2.05, kx1 + .08, ky1 + .04,
        WALK_Z + 2.40, coll=False)
    H.sign(Xf(0, 0, 0), (kx0 + kx1) / 2, ky1 - .12, WALK_Z + 2.10,
           "sign_3" if "sign_3" in MATS else "sign_1", w=2.0, h=.42, out=-1)
    # placa perpendicular, visível de quem vem da rua
    box("metal_gray", -4.64, -10.64, WALK_Z + 2.30, -4.58, -10.58,
        WALK_Z + 2.78, coll=False)
    H.sign(Xf(-4.58, -10.61, 0, math.pi / 2), 0, 0, WALK_Z + 2.36,
           "sign_1" if "sign_1" in MATS else "sign_3", w=1.10, h=.30, out=1)
    # luz quente sob o telhado
    box("lamp", kx0 + .4, ky1 - .55, WALK_Z + 2.28, kx1 - .4, ky1 - .40,
        WALK_Z + 2.30, coll=False)
    # banquetas
    for i in range(4):
        bx = kx0 + .8 + i * 1.0
        cyl("metal_gray", bx, ky1 - 1.25, WALK_Z + .14, WALK_Z + .72, .05, seg=6)
        cyl("wood_dark", bx, ky1 - 1.25, WALK_Z + .72, WALK_Z + .78, .20, seg=10)
    # garrafas e copos no balcão
    for i in range(6):
        cyl("paint_green" if i % 2 else "paint_brown", kx0 + .7 + i * .45,
            ky1 - .62, WALK_Z + 1.20, WALK_Z + 1.48, .045, seg=6)
    # caixotes e gás
    for i in range(3):
        P.crate(kx1 - .7, ky0 + .8 + i * .55, WALK_Z + .14, size=.45,
                mat="wood", rot=rnd.uniform(-.2, .2))
    P.gas_bottle(kx0 + .55, ky1 - .55, WALK_Z + .14, color="paint_blue", seed=3)
    P.gas_bottle(kx0 + .55, ky1 - .95, WALK_Z + .14, color="paint_red" if "paint_red" in MATS else "paint_blue", seed=4)
    # cardápio na parede do fundo do quiosque
    H.sign(Xf(0, 0, 0), (kx0 + kx1) / 2, ky1 - .02, WALK_Z + 1.02,
           "menu_1" if "menu_1" in MATS else "sign_2", w=.62, h=.86, out=-1)

    # carros reais (Objaverse CC-BY) estacionados ao longo da guia
    M.place("uno", -6.2, -18.7, 0.02, math.pi / 2 + .04)
    M.place("kombi", 14.2, -18.9, 0.02, -math.pi / 2 + .03)
    M.place("fusca", 5.8, -18.8, 0.02, math.pi / 2 - .02)
    M.place("chevette", 22.5, -18.8, 0.02, math.pi / 2 + .02)
    # CB750 inteira e sem encostar no Uno: antes ela dividia espaço com o carro
    # e a roda dianteira ficava escondida/atravessada no para-choque.
    M.place("cb750", -10.2, -18.1, 0.02, math.pi / 2 + .06)
    M.place("uno", -27.2, -17.4, 0.02, math.pi / 2 - .10)
    # mais dois carros reais: um na rua de trás e outro no fim da rua
    M.place("uno", 27.5, -14.6, 0.02, -math.pi / 2 + .05)
    M.place("uno", 28.0, -34.4, 0.02, math.pi / 2 + .08)
    P.crate(-23.4, -20.9, WALK_Z, size=.42, mat="wood", rot=.2)
    P.crate(-23.4, -20.9, WALK_Z + .42, size=.42, mat="wood", rot=-.1)
    P.gas_bottle(-15.1, -20.9, WALK_Z, color="paint_blue", seed=17)
    # botequim fechado no muro, à direita do beco
    street_shop(3.3, 6.0, seed=920)
    # barraca de frutas na calçada (à direita, fora do eixo da escada)
    barraca(12.5, -20.9, WALK_Z, w=2.2, d=1.4, yaw=math.pi, tarp="tarp_gray")
    # caçambas de lixo
    P.dumpster(-7.6, -20.8, WALK_Z, yaw=.04, color="paint_orange", seed=12)
    P.dumpster(17.2, -20.7, WALK_Z, yaw=-.05, color="paint_green", seed=13)
    # entulho, pneus e botijões espalhados na calçada
    P.tire_stack(-5.6, -20.15, WALK_Z, n=3, seed=31)
    P.tire_stack(21.4, -20.05, WALK_Z, n=2, seed=32)
    P.tire_stack(12.1, -10.85, WALK_Z, n=2, seed=33)
    P.gas_bottle(-3.1, -21.0, WALK_Z, color="paint_blue", seed=34)
    P.gas_bottle(-2.5, -20.9, WALK_Z, color="paint_red", seed=35)
    P.gas_bottle(8.1, -20.9, WALK_Z, color="paint_blue", seed=36)
    P.crate(6.3, -20.75, WALK_Z, size=.42, mat="wood", rot=.3)
    P.crate(6.3, -20.33, WALK_Z, size=.42, mat="wood", rot=-.2)
    P.crate(24.2, -20.6, WALK_Z, size=.45, mat="wood", rot=.1)
    H.clothesline(Xf(0, 0, 0), -10.6, -21.35, -7.6, -21.35, WALK_Z + 2.55)
    H.clothesline(Xf(0, 0, 0), 8.4, -21.35, 11.6, -21.35, WALK_Z + 2.55)
    # primeiro plano da rua: caixas e galões no lote em frente ao beco
    P.crate(-3.9, -26.6, WALK_Z, size=.46, mat="wood", rot=.25)
    P.crate(-3.9, -26.1, WALK_Z, size=.40, mat="wood", rot=-.2)
    P.gas_bottle(-4.9, -26.7, WALK_Z, color="paint_red", seed=42)
    # cartazes no muro de contenção
    H.sign(Xf(0, 0, 0), -13.5, WALL1_Y - .02, .95, "poster_2",
           w=.50, h=.70, out=-1)
    H.sign(Xf(0, 0, 0), 21.5, WALL1_Y - .02, 1.30, "poster_3",
           w=.50, h=.70, out=-1)
    H.sign(Xf(0, 0, 0), -3.35, WALL1_Y - .02, 1.05, "poster_1",
           w=.48, h=.68, out=-1)
    # luminária e tubulação junto ao beco
    box("lamp", -2.42, WALL1_Y - .20, 2.34, -2.06, WALL1_Y - .15, 2.41,
        coll=False)
    cyl("metal_gray", -1.98, WALL1_Y - .12, 0.0, 3.25, .035, seg=6)
    for zz in (.35, 1.35, 2.35):
        box("metal_gray", -2.05, WALL1_Y - .17, zz, -1.91, WALL1_Y - .08,
            zz + .05, coll=False)
    P.trash(2.35, -11.15, WALK_Z, seed=71)
    # lixo, pneus, entulho
    P.tire_stack(-4.6, -20.6, WALK_Z, n=4, seed=6)
    P.trash(-13.5, -21.2, WALK_Z, seed=7)
    P.trash(3.6, -21.1, WALK_Z, seed=8)
    for i in range(3):
        P.crate(-3.6 + i * .5, -21.6, WALK_Z, size=.5, mat="wood",
                rot=rnd.uniform(-.3, .3))
    P.gas_bottle(6.0, -21.4, WALK_Z, color="paint_blue", seed=9)
    # mesas do bar na calçada
    for i, (x, y) in enumerate([(-21.5, -20.8), (-17.2, -20.8), (-15.0, -20.8)]):
        H.table(Xf(0, 0, 0), x, y, WALK_Z, w=.75, d=.55, h=.72)
        # cadeiras monobloc reais (Poly Haven CC0), uma de cada lado
        M.place("chair", x - .58, y, WALK_Z, math.pi / 2, tag="wood")
        M.place("chair", x + .58, y, WALK_Z, -math.pi / 2, tag="wood")
    # lousa de menu, caixotes e planta na calçada do bar
    xf_menu = Xf(-16.35, -21.55, WALK_Z, .28)
    B.add_box(MATS["wood_dark"], -.28, -.02, 0.0, .28, .02, .92,
              xf=xf_menu, coll=False)
    H.sign(xf_menu, 0, .025, .18, "menu_1", w=.46, h=.58, out=1)
    for i in range(3):
        P.crate(-22.8, -21.45, WALK_Z + i * .34, size=.44, mat="wood",
                rot=rnd.uniform(-.18, .18))
    H.potted(Xf(0, 0, 0), -20.6, -21.85, WALK_Z, size=.55, seed=933)
    H.potted(Xf(0, 0, 0), -14.4, -21.85, WALK_Z, size=.48, seed=934)
    # mato e entulho no lote vazio em frente ao beco
    for i in range(14):
        P.bush(rnd.uniform(-5.4, 5.4), rnd.uniform(-29.3, -22.7),
               WALK_Z + .02, size=rnd.uniform(.35, .8),
               seed=int(4000 + i * 7))
    # montinho fora do site A (o lote virou área de bomba)
    cyl("dirt", 5.2, -28.9, WALK_Z + .02, WALK_Z + .55, .85, seg=10,
        r_top=.08)
    P.tire_stack(-2.2, -28.6, WALK_Z + .02, n=2, seed=941)
    P.tire_stack(-5.0, -28.0, WALK_Z + .02, n=3, seed=942)
    P.tire_stack(1.2, -24.4, WALK_Z + .02, n=2, seed=943)
    P.tire_stack(10.5, -10.8, WALK_Z, n=2, seed=944)
    P.tire_stack(-23.5, -20.9, WALK_Z, n=2, seed=945)
    P.tire_stack(19.5, -10.9, WALK_Z, n=2, seed=946)
    P.tire_stack(-17.5, -21.0, WALK_Z, n=3, seed=947)
    P.tire_stack(8.6, -27.2, WALK_Z + .02, n=2, seed=951)
    P.tire_stack(15.2, -21.0, WALK_Z, n=2, seed=952)
    P.gas_bottle(-5.0, -24.0, WALK_Z, color="paint_blue", seed=948)
    P.gas_bottle(-4.6, -24.3, WALK_Z, color="paint_red", seed=949)
    P.gas_bottle(4.8, -24.0, WALK_Z, color="paint_blue", seed=950)
    # muro inacabado, vergalhões e blocos no lote vazio
    box("brick_red", -5.40, -23.16, WALK_Z + .02, -2.20, -23.00,
        WALK_Z + 1.05, coll=True, tag="wall")
    box("concrete_light", -5.46, -23.22, WALK_Z + 1.05, -2.14, -22.94,
        WALK_Z + 1.13, coll=False)
    for i in range(5):
        cyl("metal_rust", -5.15 + i * .68, -23.08, WALK_Z + 1.13,
            WALK_Z + 1.52, .012, seg=4)
    H.sign(Xf(-3.80, -23.16, WALK_Z + .48, 0), 0, 0, 0, "sign_13",
           w=.92, h=.30, out=-1)
    # quarto inacabado no fundo do lote: três paredes, pilares e vergalhão
    box("brick_red", -5.10, -28.90, WALK_Z + .02, -1.30, -28.72,
        WALK_Z + 2.30, coll=True, tag="wall")
    box("brick_red", -5.10, -28.90, WALK_Z + .02, -4.92, -25.60,
        WALK_Z + 2.30, coll=True, tag="wall")
    box("brick_red", -1.48, -28.90, WALK_Z + .02, -1.30, -26.10,
        WALK_Z + 2.30, coll=True, tag="wall")
    for (cx, cy) in [(-5.0, -28.8), (-1.4, -28.8), (-5.0, -26.0), (-1.4, -26.0)]:
        box("concrete", cx - .10, cy - .10, WALK_Z, cx + .10, cy + .10,
            WALK_Z + 2.55, coll=True, tag="concrete")
        for k in range(3):
            cyl("metal_rust", cx - .05 + k * .05, cy, WALK_Z + 2.55,
                WALK_Z + 2.95, .008, seg=4)
    box("concrete_light", -5.20, -29.00, WALK_Z + 2.30, -1.20, -25.50,
        WALK_Z + 2.42, coll=False, tile=2.6)
    # grafite e cartaz na face sul do quarto inacabado (muro cego da rua)
    B.add_quad(MATS["graffiti_3"],
               [(-4.95, -28.905, WALK_Z + .50),
                (-3.35, -28.905, WALK_Z + .50),
                (-3.35, -28.905, WALK_Z + 1.72),
                (-4.95, -28.905, WALK_Z + 1.72)],
               [(0, 0), (1, 0), (1, 1), (0, 1)])
    B.add_quad(MATS["poster_4"],
               [(-3.10, -28.905, WALK_Z + .95),
                (-2.35, -28.905, WALK_Z + .95),
                (-2.35, -28.905, WALK_Z + 1.70),
                (-3.10, -28.905, WALK_Z + 1.70)],
               [(0, 0), (1, 0), (1, 1), (0, 1)])
    H.potted(Xf(0, 0, 0), -3.55, -29.25, WALK_Z + .02, size=.48, seed=772)
    box("cinder_gray", -4.4, -27.2, WALK_Z + .02, -3.4, -26.8,
        WALK_Z + .40, coll=False)
    # barraco de obra no canto leste do lote
    box("cinder_gray", 3.2, -29.0, WALK_Z + .02, 5.2, -27.2,
        WALK_Z + 2.15, tag="cinder")
    box("roof_rust", 3.0, -29.2, WALK_Z + 2.15, 5.4, -27.0,
        WALK_Z + 2.25, coll=False)
    box("wood_dark", 3.9, -27.22, WALK_Z + .02, 4.5, -27.14,
        WALK_Z + 1.95, coll=False)
    for i in range(3):
        for j in range(2):
            box("cinder_gray", .20 + i * .40, -28.05 + j * .23,
                WALK_Z + .02, .58 + i * .40, -27.83 + j * .23,
                WALK_Z + .22, coll=False)
    # canteiro de obras: pilhas de tijolo, areia, lona, tábua e carrinho
    for (px, py) in [(-3.4, -26.0), (-1.4, -26.4), (0.6, -26.1)]:
        box("wood_dark", px - .48, py - .32, WALK_Z + .02, px + .48,
            py + .32, WALK_Z + .10, coll=False)
        for k in range(2):
            for j in range(2):
                box("brick_red", px - .40 + k * .40, py - .24 + j * .24,
                    WALK_Z + .10, px - .06 + k * .40, py + .04 + j * .24,
                    WALK_Z + .24, coll=False)
    cyl("sand", 4.1, -25.8, WALK_Z + .02, WALK_Z + .66, 1.02, seg=12,
        r_top=.12)
    box("tarp_blue", 2.6, -25.2, WALK_Z + .02, 4.4, -23.8, WALK_Z + .58,
        coll=False)
    box("wood", 2.9, -23.2, WALK_Z + .02, 4.9, -22.95, WALK_Z + .12,
        coll=False)
    # carrinho de mão
    box("metal_rust", -4.6, -25.6, WALK_Z + .34, -3.5, -24.9,
        WALK_Z + .62, coll=False)
    box("metal_gray", -4.55, -24.95, WALK_Z + .02, -4.45, -24.85,
        WALK_Z + .40, coll=False)
    box("metal_gray", -3.65, -24.95, WALK_Z + .02, -3.55, -24.85,
        WALK_Z + .40, coll=False)
    cyl("metal_black", -4.0, -24.9, WALK_Z + .02, WALK_Z + .30, .15, seg=8)
    # vegetação da rua
    box("concrete_dark", -5.45, -21.65, WALK_Z, -4.15, -20.35, WALK_Z + .38,
        tag="concrete")
    box("dirt_dark", -5.35, -21.55, WALK_Z + .38, -4.25, -20.45, WALK_Z + .42,
        coll=False)
    P.palm(-4.8, -21.0, WALK_Z + .42, h=7.2, seed=21, crown=.80)
    P.banana(-2.8, -11.2, WALK_Z, h=2.7, seed=22)
    P.banana(3.0, -11.3, WALK_Z, h=2.5, seed=23)
    P.mango(-26.0, -16.5, WALK_Z, h=5.0, seed=24, size=.9)
    # árvores grandes na calçada norte, copa sobre a rua
    P.mango(13.8, -11.05, WALK_Z, h=6.6, seed=25, size=1.15)
    P.mango(-11.2, -11.05, WALK_Z, h=6.2, seed=26, size=1.05)
    P.palm(4.8, -21.15, WALK_Z, h=7.8, seed=27, crown=.82)
    P.mango(20.5, -11.1, WALK_Z, h=5.8, seed=28, size=1.0)
    for (x, y, s) in [(-11.5, -20.9, .7), (12.8, -21.0, .8), (24.0, -20.8, .7),
                      (-24.0, -12.6, .6), (14.0, -12.5, .6)]:
        P.bush(x, y, WALK_Z, size=s, seed=int(x * 13 + y))
    for (x, y) in [(-2.0, -20.9), (4.8, -12.4), (-9.0, -12.3), (17.0, -20.7)]:
        P.grass(x, y, WALK_Z, size=.7, seed=int(x * 7 + y))
    # postes e fios
    poles = [(-26.0, -11.6), (-14.0, -11.4), (12.0, -11.4),
             (25.0, -11.6)]
    for i, (x, y) in enumerate(poles):
        P.pole(x, y, WALK_Z, h=8.0 + (i % 2) * .6, seed=30 + i)
    for i in range(len(poles) - 1):
        a, b = poles[i], poles[i + 1]
        # A-01: 4 fios por vão, com alturas/offsets diferentes (spaghetti)
        for dz, dx, sag in [(0.0, 0.00, .50), (0.22, 0.16, .62),
                            (-0.25, -0.14, .75), (-0.50, 0.08, .90)]:
            P.wire((a[0] + dx, a[1], WALK_Z + 7.2 + dz),
                   (b[0] + dx, b[1], WALK_Z + 7.0 + dz), sag=sag)
    # ligações (drops) dos postes para as casas dos dois lados da rua
    for i, (x, y) in enumerate(poles):
        P.wire((x, y, WALK_Z + 6.9), (x + 1.7, -10.4, WALK_Z + 4.6),
               sag=.35)
        P.wire((x, y, WALK_Z + 6.7), (x - 2.1, -21.9, WALK_Z + 4.2),
               sag=.80)
        P.wire((x, y, WALK_Z + 6.5), (x + .6, -21.0, WALK_Z + 5.1),
               sag=.60)
    # transformador extra no poste central
    box("metal_gray", -14.55, -11.62, WALK_Z + 6.15, -14.05, -11.18,
        WALK_Z + 6.85, coll=False)
    # fios cruzando a rua (mais camadas)
    for (x, y0, y1) in [(-24.0, -11.4, -20.6), (-14.0, -11.4, -20.6),
                        (-2.0, -11.4, -20.6), (6.0, -11.4, -20.6),
                        (12.0, -11.4, -20.6), (20.0, -11.6, -20.6),
                        (26.0, -11.6, -20.6)]:
        P.wire((x, y0, WALK_Z + 7.0),
               (x + rnd.uniform(-1.5, 1.5), y1, WALK_Z + 6.2), sag=.8)
        P.wire((x + .22, y0, WALK_Z + 6.6),
               (x + rnd.uniform(-1.2, 1.8), y1, WALK_Z + 5.7), sag=.95)
    # fio longitudinal na calçada norte, entre os postes
    P.wire((-27.0, -11.2, WALK_Z + 6.9), (27.0, -11.2, WALK_Z + 6.7),
           sag=1.15)
    # fios subindo o beco
    P.pole(-4.3, -8.8, Z1, h=7.0, seed=50)
    P.pole(4.3, 3.2, Z2, h=7.0, seed=51)
    P.pole(-4.3, 14.0, Z3, h=7.0, seed=52)
    P.wire((-4.3, -8.8, Z1 + 6.4), (4.3, 3.2, Z2 + 6.4), sag=.8)
    P.wire((-4.3, -8.8, Z1 + 6.0), (-4.3, 14.0, Z3 + 6.0), sag=1.2)
    P.wire((4.3, 3.2, Z2 + 6.2), (-4.3, 14.0, Z3 + 6.2), sag=1.0)
    # A-01: camadas extras e drops dos postes para dentro do beco
    P.wire((-4.3, -8.8, Z1 + 5.7), (4.3, 3.2, Z2 + 5.9), sag=.75)
    P.wire((4.3, 3.2, Z2 + 5.6), (-4.3, 14.0, Z3 + 5.8), sag=.95)
    for px, py, pz, wx in [(-4.3, -8.8, Z1, 1.58),
                           (4.3, 3.2, Z2, -1.58),
                           (-4.3, 14.0, Z3, 1.58)]:
        for k in range(3):
            P.wire((px, py, pz + 6.2 - k * .45),
                   (wx, py + 1.2 + k * .3, pz + 5.4 - k * .2), sag=.25)
    # varais atravessando o beco
    for (y, z) in [(-4.0, Z1 + 5.6), (7.0, Z2 + 5.6), (18.0, Z3 + 5.6)]:
        P.wire((-1.55, y, z), (1.55, y, z), sag=.25)
    # vasos nos terraços
    for (x, y, z) in [(-4.6, -8.2, Z1), (4.6, -7.8, Z1), (-4.6, 3.0, Z2),
                      (4.6, 9.8, Z2), (-4.6, 14.2, Z3), (4.6, 21.0, Z3)]:
        H.potted(Xf(0, 0, 0), x, y, z, size=rnd.uniform(.45, .7),
                 seed=int(x * 11 + y))
    # bananeiras e capim nos pés de muro
    for (x, y, z, h) in [(-4.4, -10.6, Z1, 2.4), (4.4, 2.4, Z2, 2.6),
                         (-4.4, 12.8, Z3, 2.3), (17.5, 12.8, Z3, 2.4)]:
        P.banana(x, y, z, h=h, seed=int(abs(x * 7 + y)))
    # sacos de lixo no beco
    P.trash(-1.2, -0.5, Z1, seed=61)
    P.trash(1.2, 9.0, Z2, seed=62)
    # grafites extras no muro da rua
    core.graffiti_x(WALL1_Y - .02, -26.5, -23.7, .55, 1.9, mat="graffiti_2", facing=1)
    # muro verde/musgo com tag vermelha (referência SUG 3:24)
    stain_x(WALL1_Y - .018, 5.6, 13.0, .25, 2.85, mat="stain_green", facing=1)
    stain_x(WALL1_Y - .018, 4.0, 9.5, .35, 2.4, mat="stain_dark", facing=1)
    core.graffiti_x(WALL1_Y - .02, 6.5, 11.8, .45, 2.35, mat="tag_1", facing=1)
    # tag vermelha grande do outro lado da rua
    core.graffiti_x(WALL1_Y - .02, -15.2, -10.8, .55, 2.20,
                    mat="graffiti_1", facing=1)


# ------------------------------------------------------------------ praça
def plaza():
    # árvores e bancos
    for i, x in enumerate((-25.5, -12.5, 4.0, 20.0)):
        P.bush(x, 27.75, Z3, size=.7, seed=1250 + i)
    # varais atravessando a praça, como no beco
    # varais a 2,6 m: postes de 2,6 m apoiados no piso da praça (antes a base
    # ficava 2,4–3,2 m no ar e os fios terminavam no céu).
    for (xx, zz) in [(-19.5, 11.6), (-7.0, 12.1), (6.5, 11.4), (14.0, 12.3)]:
        H.clothesline(Xf(0, 0, 0), xx, 23.15, xx, 27.85, Z3, pole_h=2.60)
    P.palm(18.0, 27.0, Z3, h=9.0, seed=71, crown=.85)
    # bananeira saiu do eixo da fonte: as folhas caiam sobre a bacia no
    # enquadramento da praça e pareciam uma planta dentro da água (H-11)
    P.banana(-10.5, 27.0, Z3, h=2.8, seed=72)
    # mangueira atrás da fonte: fecha o fundo com copa escura em vez da
    # esquina branca do casario, como na referência osx_0009 (H-11)
    P.mango(2.4, 27.7, Z3, h=7.2, seed=73, size=1.15)
    # fonte no eixo do beco: três níveis e 2,7 m de bacia, o ponto focal da praça
    P.fountain(0.0, 25.3, Z3, r=2.70)
    # campinho de futsal no lado leste da praça (piso e linhas)
    box("concrete_dark", 2.4, 14.2, Z3 + .001, 14.0, 22.0, Z3 + .012,
        coll=False, tile=3.0)
    for (x0, y0, x1, y1) in [(2.4, 14.2, 14.0, 14.34), (2.4, 21.86, 14.0, 22.0),
                             (2.4, 14.2, 2.54, 22.0), (13.86, 14.2, 14.0, 22.0),
                             (8.13, 14.2, 8.27, 22.0)]:
        box("paint_white", x0, y0, Z3 + .012, x1, y1, Z3 + .022,
            coll=False)
    P.goal(13.2, 18.1, Z3 + .012, yaw=-math.pi / 2)
    # o segundo gol fica no outro fundo da quadra, virado para o gol leste:
    # a rede de malha substitui o leque de canos que dominava a câmera
    P.goal(3.4, 18.1, Z3 + .012, yaw=math.pi / 2)
    # bola e cones: o campinho não é um piso vazio
    P.ball(7.9, 18.2, Z3 + .012)
    for i, (cx, cy) in enumerate([(5.2, 15.6), (9.6, 16.9), (11.8, 20.3)]):
        P.cone(cx, cy, Z3 + .012)
    # lixeira de tambor e poças no concreto
    B.add_cylinder(MATS["paint_blue"], 14.75, 21.1, Z3, Z3 + .70, .25,
                   seg=10, coll=True, tag="metal")
    B.add_cylinder(MATS["metal_black"], 14.75, 21.1, Z3 + .70, Z3 + .74,
                   .27, seg=10, coll=False)
    core.puddle(6.2, 20.8, Z3 + .014, r=.55, seed=3550)
    core.puddle(11.6, 15.5, Z3 + .014, r=.42, seed=3551)
    # fios baixos cruzando a praça, na altura dos telhados: cada ponta tem
    # poste (antes os fios nasciam e morriam no ar, parecendo flutuar).
    # postes escuros e grossos: os fios precisam de âncora visível contra o céu
    for (px, py, ph, sd) in ((4.6, 23.25, 5.30, 1), (4.6, 28.25, 5.12, 2),
                             (14.0, 23.25, 5.36, 5), (16.0, 27.20, 5.20, 6)):
        P.pole(px, py, Z3, h=ph, seed=sd, mat="metal_gray", r=.14)
    # o poste oeste saiu de x=2,0: da câmera da praça ele ficava no eixo da
    # fonte (H-11). A 4,6 m ainda ancora o varal e sai do quadro.
    P.wire((4.6, 23.25, Z3 + 5.25), (4.6, 28.25, Z3 + 5.05), sag=.30)
    P.wire((14.0, 23.25, Z3 + 5.30), (16.0, 27.20, Z3 + 5.14), sag=.20)
    # banco de reservas e tralha de campinho fora da linha da fonte
    for (x, y, yaw) in [(5.2, 19.6, math.pi), (10.8, 19.6, math.pi)]:
        P.bench(x, y, Z3, yaw=yaw)
    for i, (x, y) in enumerate([(7.6, 16.2), (9.8, 17.4), (8.4, 19.8)]):
        P.grass(x, y, Z3 + .012, size=.22, seed=3400 + i)
    # tralha de campinho: sacos encostados na grade
    P.trash(1.9, 15.0, Z3 + .012, seed=3450)
    P.trash(13.2, 21.1, Z3 + .012, seed=3451)
    # três palmeiras em volta da praça, como na referência PENHA
    P.palm(-29.0, 9.5, Z3, h=8.6, seed=76, crown=.9)
    P.palm(20.5, 13.0, Z3, h=7.8, seed=77, crown=.85)
    P.palm(26.5, 16.5, Z3, h=8.2, seed=78, crown=.8)
    # capim alto no pé do talude e nas bordas
    for i, (x, y) in enumerate([(-14.0, 27.4), (-10.0, 27.3), (-6.0, 27.5),
                                 (6.0, 27.4), (10.0, 27.5), (14.0, 27.3),
                                 (-15.2, 13.4), (15.2, 13.2)]):
        P.grass(x, y, Z3, size=.55, seed=1400 + i)
    # bancos extras na área aberta
    for (x, y, yaw) in [(-13.0, 19.0, math.pi / 2), (2.6, 13.0, 0),
                         (18.5, 13.0, 0), (18.5, 20.8, -math.pi / 2)]:
        P.bench(x, y, Z3, yaw=yaw)
    # mangueira na borda oeste da praça (saiu da frente da fonte)
    P.mango(-10.8, 26.4, Z3, h=6.8, seed=75, size=1.05)
    P.bush(5.2, 25.0, Z3, size=.9, seed=73)
    P.bush(-20.0, 24.4, Z3, size=.8, seed=74)
    for (x, y, yaw) in [(-7.5, 24.6, 0), (-18.5, 24.6, 0), (-21.0, 27.3, 0)]:
        P.bench(x, y, Z3, yaw=yaw)
    # barracas de feira no mirante
    barraca(12.5, 25.7, Z3, w=2.4, d=1.5, tarp="tarp_gray")
    barraca(-16.0, 25.7, Z3, w=2.2, d=1.4, tarp="tarp_blue")
    # mesas de plástico na praça
    H.table(Xf(0, 0, 0), -21.5, 24.3, Z3, w=.72, d=.52, h=.70)
    H.chair(Xf(0, 0, 0), -22.0, 24.3, Z3, yaw=math.pi / 2, mat="paint_red")
    H.chair(Xf(0, 0, 0), -21.0, 24.3, Z3, yaw=-math.pi / 2, mat="paint_blue")
    H.table(Xf(0, 0, 0), 16.8, 25.9, Z3, w=.72, d=.52, h=.70)
    H.chair(Xf(0, 0, 0), 16.3, 25.9, Z3, yaw=math.pi / 2, mat="paint_red")
    H.chair(Xf(0, 0, 0), 17.3, 25.9, Z3, yaw=-math.pi / 2, mat="paint_blue")
    H.table(Xf(0, 0, 0), 17.6, 23.7, Z3, w=.72, d=.52, h=.70)
    H.chair(Xf(0, 0, 0), 17.1, 23.7, Z3, yaw=math.pi / 2, mat="paint_yellow")
    H.chair(Xf(0, 0, 0), 18.1, 23.7, Z3, yaw=-math.pi / 2, mat="paint_red")
    # quiosque da praça: encostado no muro norte e virado para o campinho
    # (antes ficava atravessado no corredor do mirante e tapava a vista)
    kxf = Xf(20.5, 26.9, Z3, 0.0)
    B.add_box(MATS["concrete_dark"], -1.6, -1.0, 0, 1.6, 1.0, .10,
              xf=kxf, tag="concrete")
    B.add_box(MATS["plaster_white"], -1.5, -1.0, .10, 1.5, 1.0, 2.45,
              xf=kxf, tag="concrete")
    B.add_box(MATS["roof_rust"], -1.9, -1.1, 2.45, 1.9, 1.1, 2.55,
              xf=kxf, coll=False)
    # interior do quiosque (prateleiras/garrafas/cardápio) no lugar da vista externa.
    # Quad com UV 0..1: como caixa, o tile de 1 m repetia o cardápio 2,2 vezes.
    B.add_quad(MATS.get("kiosk_interior", MATS["window_day"]),
               [kxf.p(-1.1, -1.04, .9), kxf.p(1.1, -1.04, .9),
                kxf.p(1.1, -1.04, 1.9), kxf.p(-1.1, -1.04, 1.9)],
               [(0, 0), (1, 0), (1, 1), (0, 1)])
    for xx in (-.36, .36):
        B.add_box(MATS["metal_black"], xx - .022, -1.045, .9, xx + .022,
                  -1.02, 1.9, xf=kxf, coll=False)
    B.add_box(MATS["metal_black"], -1.1, -1.045, 1.38, 1.1, -1.02, 1.42,
              xf=kxf, coll=False)
    # garrafas e copos no balcão, para ler como quiosque em funcionamento
    for i, xx in enumerate((-.9, -.72, -.54, .52, .70, .88)):
        B.add_cylinder(MATS["paint_green" if i % 2 == 0 else "paint_brown"],
                       xx, -1.18, .88, 1.12 + (i % 3) * .03, .045,
                       seg=6, xf=kxf, coll=False)
    H.sign(kxf, 0, -1.66, 2.18, "menu_1", w=1.6, h=.26, out=-1)
    # lado leste do quiosque, que é o primeiro plano do mirante: cardápio,
    # cartaz e cano para não ser uma parede branca
    H.frame_y(kxf, 1.52, -0.62, 0.42, 1.08, 1.82, mat="menu_1", out=1)
    H.frame_y(kxf, 1.52, 0.60, 0.92, 1.30, 1.94, mat="poster_5", out=1)
    B.add_box(MATS["metal_gray"], 1.51, -0.94, .14, 1.535, -0.90, 2.32,
              xf=kxf, coll=False)
    stain_y(22.015, 25.96, 27.84, .18, 1.20, mat="stain_dark", facing=1)
    # toldo, balcão e banquetas para o quiosque não ser uma caixa branca
    B.add_box(MATS["cloth_red"], -1.75, -1.62, 2.18, 1.75, -1.0, 2.24,
              xf=kxf, coll=False)
    B.add_box(MATS["cloth_red"], -1.75, -1.65, 2.08, 1.75, -1.60, 2.18,
              xf=kxf, coll=False)
    B.add_box(MATS["wood"], -1.35, -1.20, .82, 1.35, -.72, .88,
              xf=kxf, coll=True, tag="wood")
    for sx in (-.65, 0.0, .65):
        B.add_cylinder(MATS["metal_black"], sx, -1.48, 0, .64, .035,
                       seg=5, xf=kxf, coll=False)
        B.add_cylinder(MATS["paint_red"], sx, -1.48, .64, .70, .16,
                       seg=6, xf=kxf, coll=False)
    # pichação no pé do talude do morro
    core.graffiti_x(PLAZA_Y1 + .42, -19.0, -13.0, Z3 + .35, Z3 + 1.85,
                    mat="graffiti_2", facing=1)
    core.graffiti_x(PLAZA_Y1 + .42, 3.0, 9.0, Z3 + .30, Z3 + 1.70,
                    mat="graffiti_1", facing=1)
    # manchas e remendos no piso da praça
    for (x, y, w, d) in [(-18.0, 24.2, 3.0, 1.3), (-6.0, 26.4, 2.4, 1.0),
                         (9.0, 24.0, 3.2, 1.1), (22.0, 26.0, 2.0, .9)]:
        quad("stain_dark",
             [(x-w/2, y-d/2, Z3+.066), (x+w/2, y-d/2, Z3+.066),
              (x+w/2, y+d/2, Z3+.066), (x-w/2, y+d/2, Z3+.066)],
             [(0, 0), (1, 0), (1, 1), (0, 1)])
    # vasos e banco de alvenaria. Os vasos de (-1,5; 24,0) e (1,0; 27,55)
    # caíam DENTRO da bacia de 2,7 m: o vaso laranja e a moita apareciam
    # boiando na água (H-11). Saíram para fora do raio da fonte.
    for x in (-25.0, -4.8, 16.0):
        H.potted(Xf(0, 0, 0), x, 24.0, Z3, size=.65, seed=int(abs(x)))
    # vasos no pé do talude, para a parede não ficar nua
    for i, x in enumerate((-27.0, -20.5, -10.0, 5.2, 9.0, 15.0, 26.5)):
        H.potted(Xf(0, 0, 0), x, 27.55, Z3, size=.55, seed=1200 + i)
    # banco do mirante, virado para a vista
    P.bench(27.8, 24.0, Z3, yaw=-math.pi / 2)
    # palmeiras abaixo do mirante: emolduram a vista sem tapar o skyline
    P.palm(35.2, 22.0, 0.0, h=8.2, seed=1301, crown=.82)
    P.palm(35.8, 28.6, 0.0, h=8.8, seed=1302, crown=.85)
    box("concrete_light", -26.0, 23.4, Z3, -23.0, 24.2, Z3 + .45, tag="concrete")
    box("wood", -25.9, 23.5, Z3 + .45, -23.1, 24.1, Z3 + .50, coll=False)
    # detalhes na fachada sul da praça: ar-condicionado, tubulação e luminária
    H.ac_unit(Xf(0, 0, 0), -8.0, 23.0, 11.2, out=-1)
    # a tubulação estava em x=-3,55 e caía no eixo da fonte na câmera da praça
    # (H-11); vai para a ponta oeste da mesma fachada, fora do quadro.
    box("metal_gray", -11.8, 23.02, Z3, -11.7, 23.10, Z3 + 3.2, coll=False)
    box("lamp", -10.0, 23.02, 11.9, -9.7, 23.14, 12.02, coll=False)


# ------------------------------------------------------------------ fundo
def morro():
    """Encosta terraçada ao fundo, com casario denso em patamares menores."""
    r = random.Random(777)
    mats = ["plaster_pink", "plaster_teal", "plaster_yellow",
            "plaster_gray", "brick_red", "plaster_peach",
            "cinder_gray", "plaster_blue", "plaster_terracotta"]
    tiers = []
    y0 = 28.5
    hw = 34.0
    z = 12.0
    for i in range(7):
        depth = 5.9
        tiers.append((y0, y0 + depth, z, hw))
        y0 += depth
        hw = max(22.0, hw - 1.7)
        z += 3.0
    # duas escadarias cortam o morro de baixo a cima (antes eram 7 faixas
    # contínuas de pedra, que liam como fortaleza). As casas desviam delas.
    stair_x = (-18.0, 18.0)
    gap = 1.7
    for ti, (y0, y1, zt, hw) in enumerate(tiers):
        zprev = 9.0 if ti == 0 else tiers[ti - 1][2]
        # bloco maciço do patamar em 3 segmentos, com frente levemente
        # irregular e materiais alternados
        cuts = [(-hw, stair_x[0] - gap), (stair_x[0] + gap, stair_x[1] - gap),
                (stair_x[1] + gap, hw)]
        for si, (xa, xb) in enumerate(cuts):
            if xb - xa < .8:
                continue
            yf = y0 + r.uniform(-.38, .38)
            box("rock" if si % 2 else "rock_dark", xa, yf, 0.0, xb, y1, zt,
                coll=False, tile=3.4)
            box("dirt", xa, yf, zt, xb, y1, zt + .18, coll=False, tile=6.0)
            box("concrete_form", xa, yf - .06, zprev, xb, yf + .22, zt,
                coll=False, tile=2.4)
            # faixa de umidade e trepadeiras na face, por segmento
            stain_x(yf - .08, xa + .6, xb - .6, zprev + .08, zprev + .46,
                    mat="stain_green", facing=1)
            vines_x(yf - .07, xa + .7, xb - .7, zt,
                    drop=r.uniform(1.0, 2.2), mat="ivy", facing=1)
        # escadaria dentro do vão: 10 degraus por patamar, com corrimão
        for sx in stair_x:
            nstep = 10
            for k in range(nstep):
                za = zprev + (zt - zprev) * k / nstep
                zb = zprev + (zt - zprev) * (k + 1) / nstep
                ya = y0 - 1.25 + k * .30
                yb = ya + .34
                box("concrete_light", sx - gap + .25, ya, za,
                    sx + gap - .25, yb, zb, coll=False, tile=1.4)
            for side in (-1, 1):
                px = sx + side * (gap - .28)
                B.add_cylinder(MATS["metal_gray"], px, y0 - 1.10, zprev,
                               zt + .85, .035, seg=6, coll=False)
                for k in range(4):
                    zz = zprev + .55 + (zt - zprev) * k / 3.0
                    B.add_box(MATS["metal_gray"], px - .025,
                              y0 - 1.10 - .04, zz, px + .025,
                              y0 - 1.10 + .04, zz + .06, coll=False)
            # lixo/entulho no pé da escada
            for i in range(2):
                P.crate(sx + r.uniform(-1.2, 1.2), y0 - 1.9,
                        zprev + .02, size=r.uniform(.24, .38),
                        mat="wood", rot=r.uniform(0, 1.2))
        # casario do patamar, com vãos de viela e sem cobrir as escadas
        x = -hw + 2.4
        k = 0
        while x < hw - 2.4:
            w = r.uniform(4.2, 6.6)
            d = r.uniform(4.2, 5.4)
            if r.random() < .13 or any(x < sx + gap + .4 and x + w > sx - gap - .4
                                       for sx in stair_x):
                x += r.uniform(1.6, 3.2)
                continue
            P.background_house(
                x + w / 2, y0 + 2.55, zt + .18, w, d,
                r.uniform(3.2, 7.6), seed=1500 + ti * 30 + k,
                mat=r.choice(mats), yaw=r.uniform(-.05, .05))
            x += w + r.uniform(.35, 1.8)
            k += 1
        # vegetação na borda do patamar
        for i in range(int(2 * hw / 2.6)):
            bx = -hw + 1.1 + i * 2.6
            P.bush(bx, y0 + .16, zt + .18, size=r.uniform(.45, .85),
                   seed=1610 + ti * 20 + i)
        for i in range(int(2 * hw / 1.7)):
            bx = -hw + .9 + i * 1.7
            P.grass(bx, y0 + .10, zt + .18, size=r.uniform(.35, .65),
                    seed=1620 + ti * 30 + i)
        # trepadeiras nas faces laterais do patamar
        for side in (-1, 1):
            vines_y(side * (hw + .02), y0 + .4, y1 - .4, zt,
                    drop=r.uniform(1.4, 2.8), mat="ivy", facing=side)
        # trepadeiras caídas na borda
        for i in range(int(2 * hw / 6.0)):
            bx = -hw + 2.0 + i * 6.0
            vines_x(y0 - .04, bx, bx + 2.2, zt + .18,
                    drop=r.uniform(.8, 1.7), mat="ivy", facing=1)
        # mato no pé do talude
        for i in range(6):
            P.bush(r.uniform(-hw, hw), y0 - .22, .0,
                   size=r.uniform(.6, 1.2), seed=1600 + ti * 10 + i)
        # palmeiras e bananeiras entre as casas
        for i in range(3):
            vx = r.uniform(-hw + 2, hw - 2)
            kind = i % 3
            lod = 1 if ti >= 2 else 0
            if kind == 0:
                P.palm(vx, y0 + 2.0, zt + .18, h=r.uniform(5.0, 8.0),
                       seed=1650 + ti * 10 + i, lod=lod)
            elif kind == 1:
                P.mango(vx, y0 + 2.1, zt + .18, h=r.uniform(4.0, 6.0),
                        seed=1660 + ti * 10 + i, size=.9, lod=lod)
            else:
                P.banana(vx, y0 + 2.0, zt + .18, h=r.uniform(2.6, 3.8),
                         seed=1670 + ti * 10 + i, lod=lod)
    # árvores altas no primeiro patamar, fechando o vão de céu do beco
    P.mango(0.0, 30.6, tiers[0][2] + .18, h=10.2, seed=2700, size=1.25)
    P.mango(-5.5, 31.2, tiers[0][2] + .18, h=7.6, seed=2701, size=1.0)
    # platô largo atrás do morro, com casario denso (background_district)
    box("rock", -85, 70, 0.0, 85, 108, 30.0, coll=False, tile=4.0)
    box("dirt", -85, 70, 30.0, 85, 108, 30.18, coll=False, tile=8.0)
    # encostas do platô: rocha exposta, cornijas quebradas e mata
    for side in (-1, 1):
        xa, xb = 24.0, 84.0
        # cornijas de rocha em segmentos, em quatro alturas
        for li, lz in enumerate((6.5, 13.0, 19.5, 26.0)):
            x0 = xa + (li % 2) * 3.0
            x1 = xb - ((li + 1) % 2) * 2.5
            for s in range(4):
                sx0 = x0 + (x1 - x0) * s / 4 + rnd.uniform(0.0, 1.1)
                sx1 = x0 + (x1 - x0) * (s + 1) / 4 - rnd.uniform(.8, 1.8)
                if sx1 - sx0 < 2.5:
                    continue
                a, b = sorted((side * sx0, side * sx1))
                box("rock", a, 68.3, lz, b, 70.0, lz + .30,
                    coll=False, tile=2.6)
                box("dirt", a, 68.34, lz + .30, b, 69.96,
                    lz + .42, coll=False, tile=4.0)
                n = max(2, int((sx1 - sx0) / 2.6))
                for i in range(n):
                    bx = sx0 + .8 + i * (sx1 - sx0 - 1.6) / max(1, n - 1)
                    P.bush(side * bx, 68.75, lz + .42,
                           size=rnd.uniform(.55, 1.1),
                           seed=2300 + li * 90 + s * 20 + i +
                           (0 if side < 0 else 45))
                for i in range(max(1, n // 2)):
                    bx = sx0 + 1.2 + i * 5.0
                    vx0, vx1 = sorted((side * bx, side * (bx + 2.8)))
                    vines_x(68.28, vx0, vx1, lz + .42,
                            drop=rnd.uniform(1.0, 2.4), mat="ivy",
                            facing=1)
                # barracos apoiados em algumas cornijas
                if (li + s) % 3 == 0:
                    bx = (sx0 + sx1) / 2
                    bw, bd, bh = 2.4, 1.7, 2.4
                    by = 69.0
                    mat = rnd.choice(["plaster_white", "plaster_pink",
                                      "plaster_teal", "brick_red",
                                      "cinder_gray", "plaster_yellow"])
                    box(mat, side * (bx - bw / 2), by - bd / 2, lz + .42,
                        side * (bx + bw / 2), by + bd / 2, lz + .42 + bh,
                        coll=False, tile=2.0)
                    box("roof_rust", side * (bx - bw / 2 - .18),
                        by - bd / 2 - .15, lz + .42 + bh,
                        side * (bx + bw / 2 + .18), by + bd / 2 + .10,
                        lz + .42 + bh + .08, coll=False, tile=1.2)
                    box("glass_dark", side * (bx - .22), by - bd / 2 - .006,
                        lz + .42 + .85, side * (bx + .22), by - bd / 2,
                        lz + .42 + 1.55, coll=False)
        # afloramentos de rocha salientes
        for i in range(24):
            bx = xa + 1.5 + i * 2.5 + rnd.uniform(-.8, .8)
            bz = rnd.uniform(1.5, 27.0)
            bw = rnd.uniform(1.2, 3.0)
            bh = rnd.uniform(1.0, 3.2)
            a, b = sorted((side * (bx - bw / 2), side * (bx + bw / 2)))
            box("rock_dark", a, 69.10, bz, b, 69.96, bz + bh,
                coll=False, tile=2.0)
            P.bush(side * (bx + bw * .2), 69.02, bz + bh,
                   size=rnd.uniform(.5, .9),
                   seed=2400 + i + (0 if side < 0 else 30))
        # trepadeiras e manchas na rocha
        for i in range(24):
            bx = xa + 1.5 + i * 2.5
            sx0, sx1 = sorted((side * bx, side * (bx + 3.0)))
            stain_x(69.99, sx0, sx1,
                    rnd.uniform(2.0, 10.0), rnd.uniform(14.0, 26.0),
                    mat="stain_dark" if i % 3 else "stain_green", facing=1)
            vx0, vx1 = sorted((side * bx, side * (bx + 3.2)))
            vines_x(69.98, vx0, vx1,
                    rnd.uniform(8.0, 26.0), drop=rnd.uniform(1.2, 3.4),
                    mat="ivy", facing=1)
        # barracos pendurados na rocha, em alturas diferentes
        rows = 4 if side > 0 else 1
        for i, bz in enumerate((7.0, 13.0, 19.0, 25.0)):
            for j in range(rows):
                bx = xa + 5.0 + j * 14.0 + i * 2.2 + rnd.uniform(-1.0, 1.0)
                if bx > xb - 3.0:
                    continue
                bw = rnd.uniform(2.2, 3.2)
                bd, bh = 1.6, rnd.uniform(2.1, 2.8)
                by = 69.2
                mat = rnd.choice(["plaster_pink", "plaster_teal",
                                  "brick_red", "cinder_gray",
                                  "plaster_yellow", "plaster_peach"])
                # laje de apoio na rocha
                a, b = sorted((side * (bx - bw / 2 - .2),
                               side * (bx + bw / 2 + .2)))
                box("rock_dark", a, 68.2, bz - .2, b, 70.0, bz,
                    coll=False, tile=2.0)
                box(mat, side * (bx - bw / 2), by - bd / 2, bz,
                    side * (bx + bw / 2), by + bd / 2, bz + bh,
                    coll=False, tile=2.0)
                box("roof_rust", side * (bx - bw / 2 - .18),
                    by - bd / 2 - .15, bz + bh,
                    side * (bx + bw / 2 + .18), by + bd / 2 + .10,
                    bz + bh + .08, coll=False, tile=1.2)
                box("glass_dark", side * (bx - .22), by - bd / 2 - .006,
                    bz + .85, side * (bx + .22), by - bd / 2, bz + 1.55,
                    coll=False)
                if j % 2 == 0:
                    P.bush(side * (bx + bw * .55), 68.9, bz + .05,
                           size=rnd.uniform(.45, .8),
                           seed=2500 + i * 40 + j + (0 if side < 0 else 20))
    # borda do platô: mato e trepadeiras
    vines_x(69.97, -83, 83, 30.0, drop=2.4, mat="ivy", facing=1)
    for i in range(42):
        P.bush(-82 + i * 4.0, 70.15, 30.18, size=rnd.uniform(.6, 1.1),
               seed=1800 + i)
    for i in range(14):
        P.palm(-78 + i * 12.0, 71.0, 30.18, h=rnd.uniform(5.0, 8.5),
               seed=1900 + i, lod=1)


def background_district():
    """Casario denso e ruas no entorno do quarteirão, para o aéreo e o horizonte."""
    r = random.Random(4242)
    mats = ["plaster_white", "plaster_pink", "plaster_teal",
            "plaster_yellow", "plaster_gray", "brick_red",
            "plaster_peach", "cinder_gray", "plaster_blue"]

    def inside_core(x, y):
        return -36 < x < 36 and -42 < y < 28

    def inside_morro(x, y):
        # só o volume do morro/platô; as encostas laterais ficam livres
        if 26 < y < 70:
            return -37 < x < 37
        if 70 <= y < 112:
            return -86 < x < 86
        return False

    occupied = []

    def put(x, y, z=0.0, yaw=None, detail=True, hmax=None):
        if inside_core(x, y) or inside_morro(x, y):
            return
        w = r.uniform(4.6, 8.0)
        d = r.uniform(4.2, 6.8)
        h = r.uniform(2.8, 3.5) if r.random() < .16 else r.uniform(4.2, 10.5)
        if hmax is not None:
            h = min(h, hmax)
        yy = yaw if yaw is not None else r.choice([0, math.pi / 2])
        P.background_house(x, y, z, w, d, h,
                           seed=r.randrange(10000),
                           mat=r.choice(mats),
                           yaw=yy + r.uniform(-.05, .05),
                           detail=detail)
        occupied.append((x, y))

    def west_house(x, y):
        """Casa barata da costa oeste: silhueta e cor, sem interiores/props.

        A fileira fica a 70-90 m do eixo e só é vista no aéreo; o
        `background_house` completo custava ~120 tris por casa e estourava
        o orçamento. Corpo + laje + caixa d'água + janela bastam.
        """
        w = r.uniform(4.4, 7.2)
        d = r.uniform(4.2, 6.4)
        h = r.uniform(3.2, 5.6)
        mat = r.choice(mats)
        box(mat, x - w / 2, y - d / 2, 0.0, x + w / 2, y + d / 2, h,
            coll=False, tile=3.0)
        box("concrete_dark", x - w / 2 - .10, y - d / 2 - .10, h,
            x + w / 2 + .10, y + d / 2 + .10, h + .14, coll=False, tile=3.2)
        if r.random() < .5:
            tx = x + r.uniform(-w * .28, w * .28)
            ty = y + r.uniform(-d * .28, d * .28)
            box("tank_black", tx - .42, ty - .42, h + .14,
                tx + .42, ty + .42, h + 1.19, coll=False)
        if r.random() < .7:
            wx = x + r.uniform(-w * .28, w * .28)
            box("window_day", wx - .36, y - d / 2 - .03, 1.15,
                wx + .36, y - d / 2 + .01, 2.05, coll=False)

    # ---- fileiras ao sul (primeiro plano do aéreo)
    for row, y in enumerate((-46.0, -56.0)):
        x = -92.0
        while x < 92.0:
            if r.random() < .14:
                x += r.uniform(4.0, 7.0)
                continue
            put(x + r.uniform(-.8, .8), y + r.uniform(-1.6, 1.6))
            x += r.uniform(7.0, 10.5)
        # viela entre as fileiras
        box("asphalt", -94, y - 3.4, -.06, 94, y - 2.8, -.02,
            coll=False, tile=4.0)

    # ---- fileiras laterais leste/oeste
    for side in (-1, 1):
        for col, x in enumerate((37.0, 46.0, 57.0)):
            y = -40.0
            while y < 34.0:
                if r.random() < .16:
                    y += r.uniform(3.5, 6.0)
                    continue
                # a rua principal termina em x=30; a fileira de x=37 tapava
                # o eixo com uma fachada cega. Deixa o corredor y=-20..-12
                # livre para a rua encontrar a via transversal em x=41,5.
                if abs(y + 15.5) < 10.0:
                    y += r.uniform(3.5, 6.0)
                    continue
                # a fileira leste é o telhado visto do mirante: fica abaixo
                # da praça (z=9) para não tapar a vista
                hmax = (5.2, 6.4, 7.8)[col] if side > 0 else None
                put(side * (x + r.uniform(-1.2, 1.2)),
                    y + r.uniform(-.8, .8), yaw=math.pi / 2,
                    detail=(col < 2), hmax=hmax)
                y += r.uniform(7.0, 10.0)
        box("asphalt", side * 41.5 - 2.4, -42, -.06,
            side * 41.5 + 2.4, 34, -.02, coll=False, tile=4.0)
    # ---- costa oeste: o aéreo ainda tinha uma faixa grande de terra batida
    # entre as fileiras de x=-57 e a serra (H-09). Entram três fileiras baixas,
    # uma via de terra com postes/fios e vegetação nos vazios; a silhueta
    # deixa de terminar em chão vazio.
    for col, x in enumerate((-68.0, -80.0, -92.0)):
        y = -38.0
        while y < 32.0:
            if r.random() < .18:
                y += r.uniform(3.5, 6.5)
                continue
            west_house(x + r.uniform(-1.4, 1.4), y + r.uniform(-1.2, 1.2))
            y += r.uniform(6.6, 9.6)
    box("dirt", -74.0, -40.0, -.04, -71.5, 32.0, .02, coll=False, tile=4.0)
    pys = (-34.0, -18.0, -2.0, 14.0, 28.0)
    for i, y in enumerate(pys):
        P.pole(-72.7, y, .02, h=6.3, seed=7200 + i)
        if i:
            P.wire((-72.7, pys[i - 1], 5.95), (-72.7, y, 5.95), sag=.55)
    for i in range(22):
        qx = r.uniform(-98.0, -60.0)
        qy = r.uniform(-37.0, 31.0)
        if any(abs(qx - ox) < 4.0 and abs(qy - oy) < 4.0
               for ox, oy in occupied):
            continue
        if r.random() < .62:
            P.bush(qx, qy, .02, size=r.uniform(.8, 1.4),
                   seed=7300 + i)
        else:
            P.mango(qx, qy, .02, h=r.uniform(3.8, 5.6),
                    seed=7300 + i, size=.9, lod=1)
    # ligação da rua principal com a transversal leste (T no fim da rua).
    # A rua continua para leste (H-12): antes o eixo batia na fachada cega da
    # fileira x=61; agora ela vira um corredor até a serra, com casas dos dois
    # lados, postes e fios em fuga. O T deixa de ser um paredão.
    box("asphalt", 30.0, -20.0, -.06, 96.0, -12.0, -.02, coll=False, tile=4.0)
    box("paver_gray", 30.0, -12.0, -.02, 96.0, -10.8, .10, coll=False, tile=2.0)
    box("paver_gray", 30.0, -21.2, -.02, 96.0, -20.0, .10, coll=False, tile=2.0)
    pxs = (48.0, 60.0, 72.0, 84.0, 94.0)
    for i, x in enumerate(pxs):
        P.pole(x, -19.55, .02, h=6.7, seed=6200 + i)
        if i:
            P.wire((pxs[i - 1], -19.55, 6.45), (x, -19.55, 6.45), sag=.45)

    # ---- casas no sopé oeste do platô (preenchem o plano do aéreo)
    for i in range(6):
        put(-96.0 + r.uniform(-3.0, 3.0), 74.0 + i * 5.0,
            yaw=r.choice([0.0, math.pi / 2]), detail=False)
    for i in range(4):
        P.mango(-98.0 + i * 5.0, 77.0 + i * 7.0, 0.0,
                h=r.uniform(4.0, 6.0), seed=2600 + i, size=.9, lod=1)

    # ---- vale ao norte, dos dois lados do morro
    for side in (-1, 1):
        for x in (44.0, 56.0, 68.0):
            y = 30.0
            while y < 68.0:
                if r.random() < .22:
                    y += r.uniform(3.5, 6.0)
                    continue
                put(side * (x + r.uniform(-1.4, 1.4)),
                    y + r.uniform(-1.0, 1.0), yaw=r.choice([0, math.pi / 2]),
                    detail=(x < 60))
                y += r.uniform(7.0, 10.5)

    # ---- vegetação nas encostas laterais e nos vazios do entorno
    for side in (-1, 1):
        for _ in range(55):
            x = side * r.uniform(39.0, 92.0)
            y = r.uniform(-38.0, 66.0)
            if inside_core(x, y) or inside_morro(x, y):
                continue
            if any(abs(x - ox) < 4.5 and abs(y - oy) < 4.5
                   for ox, oy in occupied):
                continue
            if r.random() < .55:
                P.bush(x, y, 0.0, size=r.uniform(.6, 1.25),
                       seed=r.randrange(10000))
            else:
                P.mango(x, y, 0.0, h=r.uniform(4.0, 6.5),
                        seed=r.randrange(10000), size=.8, lod=1)

    # ---- platô do morro: quatro fileiras densas (a última some na bruma)
    for row, y in enumerate((74.0, 82.0, 90.0, 98.0)):
        x = -82.0
        while x < 82.0:
            if row == 0 and -13.0 < x < 13.0:   # clareira da capela
                x += 3.0
                continue
            if r.random() < .14:
                x += r.uniform(3.5, 6.0)
                continue
            P.background_house(
                x + r.uniform(-1.0, 1.0), y + r.uniform(-1.2, 1.2), 30.18,
                r.uniform(4.2, 6.8), r.uniform(4.0, 5.8),
                r.uniform(3.2, 8.2), seed=r.randrange(10000),
                mat=r.choice(mats), yaw=r.uniform(-.04, .04),
                detail=(row < 2))
            occupied.append((x, y))
            x += r.uniform(6.4, 9.0)
    # ---- capela no alto do platô, marco visível da praça e do aéreo
    capela(0.0, 74.5, 30.18)

    # ---- manchas de vegetação e terra batida no chão
    for i in range(26):
        x = r.uniform(-120, 120)
        y = r.uniform(-100, 120)
        if inside_core(x, y) or inside_morro(x, y):
            continue
        w = r.uniform(4.0, 16.0)
        d = r.uniform(3.0, 12.0)
        mat = r.choice(["foliage", "dirt_dark", "foliage", "dirt"])
        B.add_quad(MATS[mat],
                   [(x - w / 2, y - d / 2, -.045), (x + w / 2, y - d / 2, -.045),
                    (x + w / 2, y + d / 2, -.045), (x - w / 2, y + d / 2, -.045)],
                   [(0, 0), (w / 6, 0), (w / 6, d / 6), (0, d / 6)])

    # ---- árvores de rua e quintal
    for i in range(58):
        x = r.uniform(-96, 96)
        y = r.uniform(-58, 118)
        if inside_core(x, y) or inside_morro(x, y):
            continue
        if any((x - hx) ** 2 + (y - hy) ** 2 < 20 for hx, hy in occupied):
            continue
        kind = r.random()
        # leste (lado do Cristo): nada de palmeiras na linha da serra; a
        # referência osx_0007 mostra a encosta urbanizada, não coqueiros.
        if kind < .40 and x < 30:
            P.palm(x, y, 0.0, h=r.uniform(5.0, 9.0), seed=5000 + i, lod=1)
        elif kind < .78:
            P.mango(x, y, 0.0, h=r.uniform(4.0, 6.8), seed=5000 + i,
                    size=r.uniform(.75, 1.2), lod=1)
        else:
            P.banana(x, y, 0.0, h=r.uniform(2.4, 3.6), seed=5000 + i, lod=1)

    # ---- muros baixos e postes ao longo das ruas
    for (x0, x1, y) in ((-94, 94, -40.2), (-94, 94, -70.2),
                        (-40.2, 40.2, 31.0)):
        for k in range(int((x1 - x0) / 12)):
            a = x0 + k * 12
            if r.random() < .35:
                continue
            box("concrete_form", a, y, -.02, min(x1, a + 7.0), y + .16,
                1.05, coll=False, tile=2.4)
    for (x, y) in [(-42, -43), (42, -43), (-42, 32), (42, 32),
                   (-20, -42), (20, -42)]:
        P.pole(x, y, 0.0, h=7.2, seed=int(abs(x) + abs(y)))


def alley_shack(x, y, z, w, d, h, mat, seed=0):
    """Barraco simples nos terraços laterais da praça (fundo do aéreo)."""
    box(mat, x - w / 2, y - d / 2, z, x + w / 2, y + d / 2, z + h,
        coll=False, tile=3.0)
    box("concrete", x - w / 2 - .06, y - d / 2 - .06, z + h,
        x + w / 2 + .06, y + d / 2 + .06, z + h + .12, coll=False)
    box("wood_dark", x - .38, y - d / 2 - .03, z, x + .38, y - d / 2 + .02,
        z + 1.95, coll=False)
    box("glass_dark", x + .50, y - d / 2 - .02, z + 1.15, x + 1.00,
        y - d / 2 + .02, z + 1.85, coll=False)
    if seed % 2:
        cyl("water_tank", x, y, z + h + .12, z + h + 1.0, .40, seg=8)


def capela(x, y, z):
    """Capela simples no alto do platô: nave, telhado de duas águas, torre e cruz."""
    # nave
    box("plaster_white", x - 4.4, y - 3.4, z, x + 4.4, y + 3.4, z + 6.2,
        tag="plaster", tile=2.2)
    # telhado de duas águas (cumeeira no eixo y)
    for side in (-1, 1):
        xb = x + side * 5.2
        B.add_quad(MATS["roof_tile"],
                   [(x, y - 3.8, z + 8.0), (xb, y - 3.8, z + 6.1),
                    (xb, y + 3.8, z + 6.1), (x, y + 3.8, z + 8.0)],
                   [(0, 0), (2, 0), (2, 2), (0, 2)])
    # oitões (triângulos) na frente e no fundo
    B.add_tri(MATS["plaster_white"],
              [(x - 4.4, y - 3.42, z + 6.2), (x + 4.4, y - 3.42, z + 6.2),
               (x, y - 3.42, z + 8.0)],
              [(0, 0), (1, 0), (.5, 1)])
    B.add_tri(MATS["plaster_white"],
              [(x + 4.4, y + 3.42, z + 6.2), (x - 4.4, y + 3.42, z + 6.2),
               (x, y + 3.42, z + 8.0)],
              [(0, 0), (1, 0), (.5, 1)])
    # torre central na fachada
    box("plaster_white", x - 1.25, y - 4.1, z, x + 1.25, y - 1.7, z + 9.4,
        tag="plaster", tile=2.2)
    box("concrete_light", x - 1.45, y - 4.3, z + 9.4, x + 1.45, y - 1.5,
        z + 9.62, coll=False)
    # sino/abertura escura e porta
    box("glass_dark", x - .55, y - 4.12, z + 7.3, x + .55, y - 4.05, z + 8.6,
        coll=False)
    box("wood_dark", x - .8, y - 4.12, z + .02, x + .8, y - 4.02, z + 2.7,
        coll=False)
    # cruz no alto
    box("paint_white", x - .12, y - 3.0, z + 9.62, x + .12, y - 2.76,
        z + 11.2, coll=False)
    box("paint_white", x - .55, y - 2.94, z + 10.35, x + .55, y - 2.82,
        z + 10.6, coll=False)
    # janelas laterais e calçada da capela
    for side in (-1, 1):
        box("glass_dark", x + side * 4.42 - .06, y - 1.6, z + 2.4,
            x + side * 4.42 + .06, y + 1.6, z + 4.4, coll=False)
    box("paver_gray", x - 7.0, y - 7.0, z + .01, x + 7.0, y - 3.5,
        z + .09, coll=False, tile=2.0)
    for sx in (-1, 1):
        box("rock", x + sx * 7.0 - .35, y - 7.2, z, x + sx * 7.0 + .35,
            y - 3.4, z + .65, coll=False, tile=2.6)
    P.palm(x - 5.6, y - 5.4, z + .09, h=6.4, seed=3301)
    P.palm(x + 5.6, y - 5.4, z + .09, h=6.0, seed=3302)


def backdrop():
    # chão geral (bem largo para a borda sumir na névoa do aéreo)
    box("dirt", -3000, -3000, -1.2, 3000, 3000, -.05, coll=False, tile=8.0)
    # ---- chão andável do vale (o núcleo tem plataformas próprias)
    core.add_coll(-100, -85, -.30, 100, 26, 0.0, "floor")
    core.add_coll(-100, 26, -.30, -37, 70, 0.0, "floor")
    core.add_coll(37, 26, -.30, 100, 70, 0.0, "floor")
    # ---- limites invisíveis do mapa (200 x 155 m jogáveis + morro)
    core.add_coll(-100.8, -85, 0, -100, 70, 8, "wall")
    core.add_coll(100, -85, 0, 100.8, 70, 8, "wall")
    core.add_coll(-100, -85.8, 0, 100, -85, 8, "wall")
    core.add_coll(-100, 70, 0, 100, 70.8, 8, "wall")
    # ---- morro/platô: volume bloqueado (a encosta não é escalável)
    core.add_coll(-37, 28.5, 0, 37, 70, 30, "wall")
    morro()
    background_district()
    # rua de trás do quarteirão: preenche a faixa de terra do aéreo
    box("asphalt", -94, -37.2, -.06, 94, -31.2, -.02, coll=False, tile=4.0)
    box("paver_gray", -94, -31.2, -.02, 94, -30.2, .10, coll=False, tile=2.0)
    box("paver_gray", -94, -38.2, -.02, 94, -37.2, .10, coll=False, tile=2.0)
    for k in range(-90, 91, 9):
        box("paint_white", k, -34.5, -.015, k + 3.0, -34.1, .0, coll=False)
    for x in (-72, -24, 24, 72):
        P.pole(x, -38.6, .10, h=7.0, seed=int(abs(x)) + 700)
    # fios da rua de trás: linha entre postes e travessias para as casas
    for (x0, x1) in ((-72, -24), (-24, 24), (24, 72)):
        P.wire((x0, -38.6, 6.75), (x1, -38.6, 6.65), sag=1.05)
        P.wire((x0, -38.6, 6.25), (x1, -38.6, 6.15), sag=1.35)
    for x in (-72, -24, 24, 72):
        P.wire((x, -38.6, 6.4), (x + rnd.uniform(-1.0, 1.0), -31.3, 5.6),
               sag=.8)
    for x in (-70, -44, -18, 8, 34, 60, 86):
        P.bush(x, -39.8, .0, size=rnd.uniform(.9, 1.4),
               seed=int(abs(x)) + 800)
    # quadrilátero sudoeste: o aéreo tinha uma área grande de terra vazia
    # no canto inferior esquerdo; entra um quarteirão baixo, com rua de terra
    box("dirt", -98, -78, -.02, -42, -44, .10, coll=False, tile=5.0)
    box("asphalt", -74, -80, .0, -66, -40, .06, coll=False, tile=4.0)
    sw_mats = ["plaster_white", "plaster_pink", "plaster_teal",
               "plaster_yellow", "plaster_gray", "brick_red",
               "plaster_peach", "cinder_gray", "plaster_blue"]
    for i in range(34):
        side = -1 if i % 2 == 0 else 1
        x = -96.0 + (i % 6) * 8.4 + rnd.uniform(-1.2, 1.2)
        y = -76.0 + (i // 6) * 9.5 + rnd.uniform(-1.4, 1.4)
        if -67.0 < x < -63.0:
            x += 5.0
        P.background_block(x, y, .0, rnd.uniform(3.0, 5.4),
                           rnd.uniform(3.0, 5.0), rnd.uniform(2.4, 5.6),
                           seed=4200 + i, mat=sw_mats[i % len(sw_mats)],
                           yaw=rnd.choice([0.0, math.pi / 2]))
        if i % 4 == 0:
            P.bush(x + rnd.uniform(-2.4, 2.4), y + rnd.uniform(-2.2, 2.2),
                   .02, size=rnd.uniform(.5, 1.0), seed=4300 + i)
    for x in (-88, -58, -48):
        P.pole(x, -60.0, .10, h=6.2, seed=int(abs(x)) + 900)
    P.wire((-88, -60.0, 6.0), (-58, -60.0, 5.9), sag=1.0)
    P.wire((-58, -60.0, 5.9), (-48, -60.0, 5.8), sag=.5)
    for i in range(7):
        P.mango(-90 + i * 7.0, -42.5 + rnd.uniform(-1.0, 1.0), .02,
                h=rnd.uniform(3.8, 5.4), seed=4400 + i, size=.9, lod=1)
    # talude norte da praça: terraços de pedra com barracos, não uma rampa
    for side in (-1, 1):
        for k in range(3):
            zt = Z3 * (3 - k) / 3.0
            zl = Z3 * (2 - k) / 3.0
            y0 = PLAZA_Y1 + k * 4.0
            y1 = y0 + 4.0
            xa, xb = sorted((side * X1, side * 48.0))
            # terraço sólido (o quad solto deixava um vão preto na borda)
            box("dirt", xa, y0, zl, xb, y1 - .40, zt, coll=False, tile=4.0)
            box("rock", xa, y1 - .40, zl, xb, y1, zt, coll=False, tile=2.6)
            box("dirt", xa, y1 - .40, zt, xb, y1, zt + .10,
                coll=False, tile=4.0)
            for i in range(3):
                P.bush(side * rnd.uniform(33.0, 47.0), y0 + rnd.uniform(.4, 3.2),
                       zt + .02, size=rnd.uniform(.6, 1.1),
                       seed=2700 + k * 20 + i + (0 if side < 0 else 8))
            for i in range(2):
                hx = side * (35.0 + i * 7.0 + rnd.uniform(-1.0, 1.0))
                P.background_house(
                    hx, y0 + 2.0, zt + .02, 3.4, 3.0, rnd.uniform(2.3, 2.9),
                    seed=2800 + k * 10 + i + (0 if side < 0 else 5),
                    mat=rnd.choice(["plaster_white", "plaster_pink",
                                    "plaster_teal", "plaster_yellow",
                                    "brick_red", "cinder_gray"]), yaw=0)
    # taludes laterais (leste/oeste): terraços de rocha, não uma rampa lisa
    for x, side in ((X0, -1), (X1, 1)):
        for k in range(4):
            zt = Z3 * (4 - k) / 4.0
            zl = Z3 * (3 - k) / 4.0
            xa = x + side * 3.0 * k
            xb = x + side * 3.0 * (k + 1)
            xlo, xhi = sorted((xa, xb))
            # piso do terraço
            B.add_quad(MATS["dirt"], [(xlo, -10, zt), (xhi, -10, zt),
                                      (xhi, 23, zt), (xlo, 23, zt)],
                       [(0, 0), (3, 0), (3, 11), (0, 11)])
            # muro de contenção na borda externa
            wx = xb - side * .38
            a, b = sorted((wx, xb))
            box("rock", a, -10, zl, b, 23, zt, coll=False, tile=2.8)
            box("dirt", a, -10, zt, b, 23, zt + .10, coll=False, tile=4.0)
            # H-08: o muro vertical de 33 m lia como fortaleza. Na frente dele
            # entra um barranco de terra/rocha inclinado, com mato; a borda
            # reta some e a encosta lê como favela, não como muralha.
            # barranco: pé no terraço de baixo (zl) e encosta no muro até
            # ~55% da altura; cobre a base reta do muro
            zwall = zl + (zt - zl) * .55
            sx0 = xb
            sx1 = xb + side * 1.35
            pts = [(sx0, -10, zwall), (sx1, -10, zl),
                   (sx1, 23, zl), (sx0, 23, zwall)]
            uvs = [(0, 0), (1.4, 0), (1.4, 11), (0, 11)]
            if side < 0:
                pts.reverse()
                uvs.reverse()
            B.add_quad(MATS["dirt"], pts, uvs)
            for i in range(4):
                yy = rnd.uniform(-9.0, 22.0)
                t = rnd.uniform(.08, .9)
                zz = zl + (zwall - zl) * t + .02
                xx = sx1 + (sx0 - sx1) * t
                P.bush(xx, yy, zz, size=rnd.uniform(.6, 1.1),
                       seed=2550 + k * 20 + i + (0 if side < 0 else 7))
            # vegetação e pedras soltas
            for i in range(4):
                yy = -8.0 + i * 9.0 + rnd.uniform(-1.5, 1.5)
                P.grass(xa + side * rnd.uniform(.5, 2.4), yy, zt + .02,
                        size=rnd.uniform(.4, .8), seed=int(abs(yy) * 7 + k))
            for i in range(3):
                P.bush(xa + side * rnd.uniform(.9, 2.6),
                       rnd.uniform(-9.0, 22.0), zt + .02,
                       size=rnd.uniform(.55, 1.0),
                       seed=2500 + k * 30 + i * 7 + (0 if side < 0 else 5))
            if k < 3:
                for i in range(4):
                    y0 = -8.0 + rnd.uniform(0, 18.0)
                    y1 = y0 + rnd.uniform(1.2, 2.6)
                    vines_y(wx + side * .012, y0, y1, zt,
                            drop=rnd.uniform(.5, 1.3), mat="ivy", facing=side)
    # barracos no corredor leste/oeste e nos terraços leste da praça
    for (sx, sy, sz, sw, sd, sh, sm, ss) in [
        (31.8, 1.0, Z3, 2.2, 3.2, 3.4, "plaster_teal", 901),
        (31.8, 14.0, Z3, 2.2, 3.0, 3.0, "brick_red", 902),
        (-31.8, 8.0, Z3, 2.2, 3.2, 3.2, "plaster_yellow", 903),
        (34.5, 0.0, Z3 * .75, 2.2, 3.0, 3.0, "plaster_pink", 904),
        (34.5, 12.0, Z3 * .75, 2.2, 3.0, 2.8, "cinder_gray", 905),
        (37.5, 6.0, Z3 * .50, 2.2, 2.8, 2.8, "plaster_white", 906),
        (40.5, 16.0, Z3 * .25, 2.2, 2.8, 2.6, "plaster_blue", 907),
        (34.5, -5.0, Z3 * .75, 2.2, 3.0, 2.8, "plaster_yellow", 908),
        (34.5, 20.0, Z3 * .75, 2.2, 2.8, 3.0, "plaster_teal", 909),
        (37.5, 0.0, Z3 * .50, 2.2, 2.8, 2.7, "brick_red", 910),
        (37.5, 14.0, Z3 * .50, 2.2, 2.8, 3.1, "plaster_pink", 911),
        (37.5, 20.0, Z3 * .50, 2.2, 2.6, 2.6, "cinder_gray", 912),
        (40.5, 4.0, Z3 * .25, 2.2, 2.8, 2.8, "plaster_white", 913),
        (40.5, 10.0, Z3 * .25, 2.2, 2.8, 2.7, "plaster_yellow", 914),
        (40.5, 20.0, Z3 * .25, 2.2, 2.6, 2.6, "brick_dark", 915),
        (34.5, 6.0, Z3 * .75, 2.2, 2.8, 2.9, "plaster_gray", 916),
        (34.5, 16.0, Z3 * .75, 2.2, 2.8, 2.7, "plaster_white", 917),
        (37.5, -6.0, Z3 * .50, 2.2, 2.8, 2.8, "plaster_teal", 918),
        (37.5, 8.0, Z3 * .50, 2.2, 2.8, 3.0, "plaster_yellow", 919),
        (40.5, -4.0, Z3 * .25, 2.2, 2.8, 2.7, "plaster_pink", 920),
        (40.5, 14.0, Z3 * .25, 2.2, 2.8, 2.6, "cinder_gray", 921),
    ]:
        alley_shack(sx, sy, sz, sw, sd, sh, sm, seed=ss)
    # Os 4 prédios altos de y=310-342 saíram na revisão J: ficavam 4x além
    # do limite do mapa, atrás do morro e da bruma, e nunca apareciam em
    # nenhuma vista — mas custavam ~9 mil triângulos (janelas/varandas).
    # O orçamento de 320k volta a caber com a costa oeste e a escarpa novas.
    # prédios laterais bem afastados: saíram os dois blocos genéricos que
    # apareciam no mirante; no lugar entra o morro verde com o Cristo.
    # casario descendo a encosta leste, visto do mirante (telhados abaixo).
    # Grade densa de 40 casas, alturas e cores variadas: a vista do mirante
    # precisa ler como favela, não como quatro caixas soltas.
    mats = ["plaster_white", "plaster_pink", "plaster_teal",
            "plaster_yellow", "plaster_gray", "brick_red",
            "plaster_peach", "cinder_gray", "plaster_blue",
            "plaster_terracotta"]
    for i in range(40):
        row = i // 5
        x = 60.0 + (i % 5) * 7.4 + rnd.uniform(-2.6, 2.6) + (row % 2) * 1.2
        y = -44.0 + row * 11.4 + rnd.uniform(-4.2, 4.2)
        if rnd.random() < .12:
            continue
        # a fileira de y=-18 fechava a rua no T (H-12). Ela recua 6 m para o
        # sul, abrindo o corredor y=-21..-9 sem deixar um vazio no mirante.
        if -19.5 < y < -16.5:
            y -= 6.0
        h = rnd.uniform(2.8, 9.4)
        P.background_house(
            x, y, 0.0, rnd.uniform(4.4, 7.2), rnd.uniform(4.0, 6.2),
            h, seed=3100 + i, mat=rnd.choice(mats),
            yaw=rnd.choice([0.0, math.pi / 2]),
            detail=(i % 3 == 0))
    # serra a leste, com a crista no eixo Y: o mirante vê a encosta, não a
    # tampa lateral do morro (que parecia uma parede verde). Duas camadas,
    # a de trás mais clara, para dar profundidade e ar.
    P.mountain_side(100, 20, 0, 220, 14, 60, seed=31, mat="mountain_east")
    P.mountain_side(145, 20, 0, 230, 24, 80, seed=32, mat="mountain_far")
    # Cristo na crista da serra leste: em pé no próprio relevo, sem pico
    # artificial e sem flutuar. A referência osx_0007 mostra o Cristo pequeno
    # (~7% da altura) sobre uma encosta densamente urbanizada. Antes ele tinha
    # 30 m + pedestal de 8 m e ocupava 28–32% do quadro; agora tem 10,2 m
    # (escala .34) e pedestal baixo, escondido pelo casario.
    chx, chy, chz = 181.0, 20.0, 14.0
    box("rock_dark", chx - 3.4, chy - 3.4, chz, chx + 3.4, chy + 3.4,
        chz + .55, coll=False)
    box("rock", chx - 2.1, chy - 2.1, chz + .55,
        chx + 2.1, chy + 2.1, chz + 1.75, coll=False)
    # braços abertos de frente para o mirante: com -90° a estátua ficava de
    # perfil e os braços sumiam no eixo da câmera (parecia de braços baixos).
    M.place("christ", chx, chy, chz + 1.75, math.pi / 2, collide=False,
            scale=.34)
    # mata no pé e na face da serra: tira o aspecto de faixa verde lisa.
    # A altura vem da própria função da encosta, para nada flutuar.
    def east_face_z(px, py):
        t = (py + 90.0) / 220.0
        ridge = (0.55 + 0.26 * math.sin(t * 5.3 + 31 * .7)
                 + 0.13 * math.sin(t * 11.7 + 31 * 1.9)
                 + 0.06 * math.sin(t * 23.1 + 31 * 3.1))
        ridge = max(0.18, min(1.0, ridge))
        pz = 14.0 * (0.30 + 0.70 * ridge)
        return pz * max(0.0, min(1.0, (px - 100.0) / 27.0))

    # encosta leste urbanizada: casas pequenas em socalcos acompanhando a
    # face do morro. É o que a referência osx_0007 mostra atrás do Cristo;
    # sem isso a estátua fica num morro verde vazio, com palmeiras.
    slope_mats = ["plaster_white", "plaster_pink", "plaster_teal",
                  "plaster_yellow", "plaster_gray", "brick_red",
                  "plaster_peach", "cinder_gray", "plaster_blue"]
    # x fica entre 104 e 125 (face da serra, antes da crista em x=127):
    # passando disso a casa ficava na vertente de trás e flutuava.
    for i in range(48):
        row, col = divmod(i, 6)
        # grade quebrada: x/y com jitter grande, fileira alternada deslocada e
        # 18% de vazios; a J tinha 8 fileiras alinhadas que liam como
        # arquibancada de casinhas brancas (J-04).
        x = min(124.0, 103.0 + col * 4.8 + rnd.uniform(-2.0, 2.0) + (row % 2) * 1.1)
        y = -54.0 + row * 13.4 + rnd.uniform(-4.6, 4.6)
        if rnd.random() < .18:
            continue
        z = east_face_z(x, y) - .55
        w, d = rnd.uniform(2.4, 4.4), rnd.uniform(2.4, 4.2)
        h = rnd.uniform(2.4, 6.2)
        # socalco de terra/rocha: a casa não flutua na encosta
        box("dirt", x - w / 2 - .35, y - d / 2 - .35, z - 1.0,
            x + w / 2 + .35, y + d / 2 + .35, z, coll=False, tile=3.0)
        B.add_quad(MATS["rock"], [(x - w / 2 - .35, y - d / 2 - .35, z - 1.0),
                                  (x + w / 2 + .35, y - d / 2 - .35, z - 1.0),
                                  (x + w / 2 + .35, y - d / 2 - .35, z),
                                  (x - w / 2 - .35, y - d / 2 - .35, z)],
                   [(0, 0), (1, 0), (1, 1), (0, 1)])
        P.background_house(x, y, z, w, d, h, seed=3800 + i,
                           mat=slope_mats[(i * 3 + row) % len(slope_mats)],
                           yaw=rnd.choice([0.0, math.pi / 2]),
                           detail=(i % 4 == 0))
        if i % 2 == 0:
            P.bush(x + w * rnd.uniform(.6, .9), y - d * rnd.uniform(.5, .8), z + .02,
                   size=rnd.uniform(.45, .95), seed=3900 + i)
    # mata no pé da serra, sem palmeiras na crista do Cristo
    for i in range(30):
        x = rnd.uniform(92.0, 100.0)
        y = rnd.uniform(-60.0, 60.0)
        if i % 3 == 0:
            P.mango(x, y, 0.0, h=rnd.uniform(5.0, 8.0), seed=3200 + i,
                    size=rnd.uniform(.9, 1.25), lod=1)
        elif i % 3 == 1:
            P.banana(x, y, 0.0, h=rnd.uniform(2.8, 4.2), seed=3200 + i,
                     lod=1)
        else:
            P.bush(x, y, 0.0, size=rnd.uniform(1.0, 1.8), seed=3200 + i)
    for i in range(90):
        x = rnd.uniform(101.0, 126.0)
        y = rnd.uniform(-62.0, 62.0)
        z = east_face_z(x, y) - rnd.uniform(.2, .6)
        if i % 5 == 0:
            P.mango(x, y, z, h=rnd.uniform(4.0, 6.5), seed=3300 + i,
                    size=rnd.uniform(.9, 1.3), lod=1)
        else:
            P.bush(x, y, z, size=rnd.uniform(1.3, 2.8), seed=3300 + i)
    # silhueta quebrada na crista: árvores e moitas contra o céu. Nada de
    # bananeira na crista: de longe as folhas radiais leem como palmeira em
    # volta do Cristo (H-07).
    for i in range(16):
        y = -60.0 + i * 8.0 + rnd.uniform(-2.0, 2.0)
        x = 126.0 + rnd.uniform(-1.5, 1.5)
        z = east_face_z(x, y) - rnd.uniform(.3, .7)
        if i % 4 == 0:
            P.bush(x, y, z, size=rnd.uniform(1.5, 2.3), seed=3500 + i)
        else:
            P.mango(x, y, z, h=rnd.uniform(3.6, 5.6), seed=3500 + i,
                    size=rnd.uniform(.8, 1.1), lod=1)
    # moitas na linha da crista: a serra não pode ser uma faixa verde lisa
    for i in range(36):
        y = -66.0 + i * (132.0 / 35.0) + rnd.uniform(-1.2, 1.2)
        x = 125.8 + rnd.uniform(-1.2, 1.4)
        z = east_face_z(x, y) - rnd.uniform(.15, .55)
        P.bush(x, y, z, size=rnd.uniform(1.7, 3.1), seed=3700 + i)
    # casario de fundo agora é gerado por background_district()
    # vegetação no pé do morro
    for i in range(10):
        P.palm(rnd.uniform(-30, 30), rnd.uniform(27.0, 28.2), 0.0,
               h=rnd.uniform(5.0, 9.0), seed=600 + i)
    # morros e Cristo
    P.mountain(-95, 120, 0, 110, 38, 60, seed=11, mat="mountain")
    P.mountain(85, 140, 0, 130, 48, 70, seed=12, mat="mountain_far")
    P.mountain(-20, 160, 0, 150, 32, 60, seed=13, mat="mountain_far")
    P.mountain(-62, 108, 0, 48, 34, 34, seed=14, mat="mountain")
    # serra a oeste, para o aéreo não terminar em planície de terra
    P.mountain(-190, -30, 0, 170, 42, 70, seed=21, mat="mountain_far")
    P.mountain(-200, 80, 0, 190, 58, 80, seed=22, mat="mountain")
    # contrafortes baixos entre a praça e a serra (tiram a planície vazia)
    P.mountain(-135, 45, 0, 90, 26, 55, seed=23, mat="mountain")
    P.mountain(-110, 15, 0, 70, 18, 45, seed=24, mat="mountain_far")
    # (o Cristo fica na serra leste, visível do mirante)
    # rochas e vegetação no talude
    for i in range(14):
        x = rnd.uniform(X0 - 8, X1 + 8)
        y = rnd.uniform(PLAZA_Y1 + 1, PLAZA_Y1 + 9)
        z = rnd.uniform(0, 6)
        B.add_cylinder(MATS["rock"], x, y, z, z + rnd.uniform(.6, 1.8),
                       rnd.uniform(.5, 1.4), seg=6, coll=False)
        if i % 2 == 0:
            P.bush(x + rnd.uniform(-1, 1), y, z + 1.0, size=rnd.uniform(.6, 1.1),
                   seed=200 + i)
    # vegetação no talude lateral (leste/oeste)
    for side in (-1, 1):
        for i in range(14):
            x = side * rnd.uniform(33.0, 41.0)
            y = rnd.uniform(-9.0, 23.0)
            kind = i % 3
            if kind == 0 and side < 0:
                P.palm(x, y, 0.0, h=rnd.uniform(5.0, 8.5), seed=2100 + i + side * 20)
            elif kind == 1:
                P.mango(x, y, 0.0, h=rnd.uniform(4.0, 6.5), seed=2100 + i + side * 20,
                        size=rnd.uniform(.8, 1.1))
            else:
                P.banana(x, y, 0.0, h=rnd.uniform(2.5, 3.8), seed=2100 + i + side * 20)
        for i in range(8):
            x = side * rnd.uniform(31.0, 39.0)
            y = rnd.uniform(-8.0, 22.0)
            z = rnd.uniform(0.0, 2.5)
            B.add_cylinder(MATS["rock"], x, y, z, z + rnd.uniform(.6, 1.5),
                           rnd.uniform(.5, 1.2), seg=6, coll=False)
    # quintal no terraço leste, sem invadir as casas
    for i in range(4):
        P.banana(23.2 + i * 1.6, -7.0 + rnd.uniform(-1.2, 1.2), Z1,
                 h=rnd.uniform(2.6, 3.6), seed=300 + i)
    P.palm(27.4, -6.2, Z1, h=6.8, seed=310)
    P.mango(24.6, -2.4, Z1, h=5.2, seed=311, size=.9)


# ------------------------------------------------------------------ luz/câmera
def setup_world():
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 900
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    try:
        scene.eevee.taa_render_samples = 64
    except Exception:
        pass
    try:
        scene.eevee.use_raytracing = True
    except Exception:
        pass
    try:
        scene.view_settings.look = "AgX - Punchy"
    except Exception:
        pass
    scene.view_settings.exposure = 0.95

    # céu panorâmico
    world = bpy.data.worlds.new("FavelaSky")
    world.use_nodes = True
    nt = world.node_tree
    bg = next(n for n in nt.nodes if n.type == "BACKGROUND")
    hdr_path = os.path.join(core.TEXDIR, "sky_kloofendal_2k.hdr")
    sky_path = os.path.join(core.TEXDIR, "sky_pano4_seamless.jpg")
    if not os.path.exists(sky_path):
        sky_path = os.path.join(core.TEXDIR, "sky_pano4.jpg")
    base_path = sky_path if os.path.exists(sky_path) else hdr_path
    if os.path.exists(base_path):
        env = nt.nodes.new("ShaderNodeTexEnvironment")
        env.image = bpy.data.images.load(base_path, check_existing=True)
        env.location = (-600, 0)
        tc = nt.nodes.new("ShaderNodeTexCoord")
        tc.location = (-1000, 0)
        # NÃO passar o Generated por um Mapping: no world ele já é a direção do
        # olhar e a rotação em Z fazia o pano renderizar chapado (sem nuvens).
        nt.links.new(tc.outputs["Generated"], env.inputs["Vector"])
        # gradiente vertical de céu encoberto frio: nada de pêssego no
        # horizonte (H-10). O pano já é azul-acinzentado; o gradiente fecha a
        # base com névoa clara e o zênite com azul profundo.
        tc2 = nt.nodes.new("ShaderNodeTexCoord")
        tc2.location = (-940, -260)
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        sep.location = (-760, -260)
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.location = (-560, -260)
        ramp.color_ramp.elements[0].position = 0.0
        ramp.color_ramp.elements[0].color = (.66, .69, .72, 1)
        e = ramp.color_ramp.elements.new(.14)
        e.color = (.60, .64, .69, 1)
        e = ramp.color_ramp.elements.new(.34)
        e.color = (.52, .58, .66, 1)
        e = ramp.color_ramp.elements.new(.52)
        e.color = (.43, .51, .62, 1)
        e = ramp.color_ramp.elements.new(.72)
        e.color = (.33, .42, .55, 1)
        ramp.color_ramp.elements[-1].position = 1.0
        ramp.color_ramp.elements[-1].color = (.22, .30, .44, 1)
        nt.links.new(tc2.outputs["Generated"], sep.inputs["Vector"])
        nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
        gmix = nt.nodes.new("ShaderNodeMixRGB")
        gmix.blend_type = "MIX"
        gmix.inputs["Fac"].default_value = 0.10
        gmix.location = (-400, 60)
        nt.links.new(env.outputs["Color"], gmix.inputs["Color1"])
        nt.links.new(ramp.outputs["Color"], gmix.inputs["Color2"])
        # leve correção fria, sem lavar o céu de roxo
        mix = nt.nodes.new("ShaderNodeMixRGB")
        mix.blend_type = "MULTIPLY"
        mix.inputs["Fac"].default_value = .08
        mix.inputs["Color2"].default_value = (.94, .97, 1.0, 1)
        mix.location = (-320, 0)
        nt.links.new(gmix.outputs["Color"], mix.inputs["Color1"])
        # saturação baixa: dia encoberto, não fim de tarde
        hs = nt.nodes.new("ShaderNodeHueSaturation")
        hs.inputs["Saturation"].default_value = 1.20
        hs.inputs["Value"].default_value = 1.0
        hs.location = (80, 0)
        nt.links.new(mix.outputs["Color"], hs.inputs["Color"])
        nt.links.new(hs.outputs["Color"], bg.inputs["Color"])
        bg.inputs["Strength"].default_value = 0.80
    elif os.path.exists(sky_path):
        env = nt.nodes.new("ShaderNodeTexEnvironment")
        env.image = bpy.data.images.load(sky_path, check_existing=True)
        env.location = (-400, 0)
        nt.links.new(env.outputs["Color"], bg.inputs["Color"])
        bg.inputs["Strength"].default_value = 1.1
    else:
        bg.inputs[0].default_value = (.45, .62, .82, 1)
        bg.inputs[1].default_value = .8
    scene.world = world

    # sol baixo de dia encoberto: quente, mas sem estourar o branco dos muros
    sd = bpy.data.lights.new("Sun", "SUN")
    sd.energy = 3.8
    sd.angle = math.radians(2.4)
    sd.color = (1.0, .80, .62)
    sun = bpy.data.objects.new("Sun", sd)
    scene.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(72), 0, math.radians(-55))

    # rebatida fria do céu: sol secundário sem sombra, bem mais fraco
    # (o preenchimento exagerado era o que apagava o contraste do beco)
    bd = bpy.data.lights.new("SkyBounce", "SUN")
    bd.energy = 0.85
    bd.angle = math.radians(70)
    bd.color = (.58, .72, 1.0)
    bd.use_shadow = False
    bo = bpy.data.objects.new("SkyBounce", bd)
    scene.collection.objects.link(bo)
    bo.rotation_euler = (math.radians(55), 0, math.radians(125))

    # preenchimento frio do céu
    ad = bpy.data.lights.new("Fill", "AREA")
    ad.energy = 90
    ad.size = 28
    ad.color = (.68, .82, 1.0)
    fill = bpy.data.objects.new("Fill", ad)
    scene.collection.objects.link(fill)
    fill.location = (-8, -38, 24)
    d = Vector((0, 0, 6)) - fill.location
    fill.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

    # luz quente rebatida dentro do beco (fraca: só para não virar breu)
    bd = bpy.data.lights.new("BecoFill", "AREA")
    bd.energy = 240
    bd.size = 8
    bd.color = (1.0, .78, .55)
    bl = bpy.data.objects.new("BecoFill", bd)
    scene.collection.objects.link(bl)
    bl.location = (0, -5, 9.5)
    d = Vector((0, 8, 5)) - bl.location
    bl.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

    # luz frontal nos espelhos da escadaria, bem reduzida
    bd = bpy.data.lights.new("StairFill", "AREA")
    bd.energy = 120
    bd.size = 6
    bd.color = (.86, .90, 1.0)
    bd.use_shadow = False
    sf = bpy.data.objects.new("StairFill", bd)
    scene.collection.objects.link(sf)
    sf.location = (0, -4, 4.0)
    d = Vector((0, 2, 2.0)) - sf.location
    sf.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

    # luz difusa da praça: levanta o muro de contenção, que fica na sombra
    bd = bpy.data.lights.new("PlazaFill", "AREA")
    bd.energy = 90
    bd.size = 14
    bd.color = (.78, .86, 1.0)
    bd.use_shadow = False
    pf = bpy.data.objects.new("PlazaFill", bd)
    scene.collection.objects.link(pf)
    pf.location = (-6, 16, 14)
    d = Vector((0, 27, 10)) - pf.location
    pf.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

    # luz extra no trecho oeste da praça, onde o muro fica na sombra das casas
    bd = bpy.data.lights.new("PlazaWestFill", "AREA")
    bd.energy = 55
    bd.size = 10
    bd.color = (.80, .86, 1.0)
    bd.use_shadow = False
    pw = bpy.data.objects.new("PlazaWestFill", bd)
    scene.collection.objects.link(pw)
    pw.location = (-25, 18, 13)
    d = Vector((-28, 27, 10)) - pw.location
    pw.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

    # preenchimento no muro norte atrás da fonte: a sombra do quiosque da
    # fonte caía como uma mancha marrom enorme na parede
    bd = bpy.data.lights.new("PlazaNorthFill", "AREA")
    bd.energy = 50
    bd.size = 12
    bd.color = (.82, .87, 1.0)
    bd.use_shadow = False
    pn = bpy.data.objects.new("PlazaNorthFill", bd)
    scene.collection.objects.link(pn)
    pn.location = (0, 15.5, 11.5)
    d = Vector((0, 28, 10.2)) - pn.location
    pn.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

    # luz no alto do beco: a descida ficava preta no contraluz
    bd = bpy.data.lights.new("BecoTopFill", "AREA")
    bd.energy = 120
    bd.size = 8
    bd.color = (.82, .87, 1.0)
    bd.use_shadow = False
    bt = bpy.data.objects.new("BecoTopFill", bd)
    scene.collection.objects.link(bt)
    bt.location = (0, 10.5, 14.5)
    d = Vector((0, -2, 4)) - bt.location
    bt.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

    # luz no afloramento de rocha do lance B, para não virar massa preta
    bd = bpy.data.lights.new("BecoRockFill", "AREA")
    bd.energy = 45
    bd.size = 3.5
    bd.color = (.95, .82, .68)
    bd.use_shadow = False
    br = bpy.data.objects.new("BecoRockFill", bd)
    scene.collection.objects.link(br)
    br.location = (-0.4, 3.6, Z1 + 3.0)
    d = Vector((1.8, 3.6, Z1 + 1.2)) - br.location
    br.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

    # luz do mirante leste, para o muro de pedra não virar uma massa preta
    bd = bpy.data.lights.new("MiranteFill", "AREA")
    bd.energy = 65
    bd.size = 8
    bd.color = (.80, .86, 1.0)
    bd.use_shadow = False
    mf = bpy.data.objects.new("MiranteFill", bd)
    scene.collection.objects.link(mf)
    mf.location = (26, 20, 12)
    d = Vector((29, 27, 10)) - mf.location
    mf.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

    # luz no quintal de terra a leste do mirante (ficava um buraco preto)
    bd = bpy.data.lights.new("YardFill", "AREA")
    bd.energy = 55
    bd.size = 6
    bd.color = (.80, .86, 1.0)
    bd.use_shadow = False
    yf = bpy.data.objects.new("YardFill", bd)
    scene.collection.objects.link(yf)
    yf.location = (37, 25, 14)
    d = Vector((38, 28.3, 9)) - yf.location
    yf.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

    # preenchimento na parede de blocos a oeste do quintal (ficava preta no mirante)
    bd = bpy.data.lights.new("YardWallFill", "AREA")
    bd.energy = 250
    bd.size = 8
    bd.color = (.85, .88, 1.0)
    bd.use_shadow = False
    yw = bpy.data.objects.new("YardWallFill", bd)
    scene.collection.objects.link(yw)
    yw.location = (37.0, 27.5, 8.5)
    d = Vector((42.3, 27.5, 7.2)) - yw.location
    yw.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

    # preenchimento no talude leste do platô, que fica na sombra no aéreo
    bd = bpy.data.lights.new("CliffFill", "AREA")
    bd.energy = 160
    bd.size = 24
    bd.color = (.80, .86, 1.0)
    bd.use_shadow = False
    cf = bpy.data.objects.new("CliffFill", bd)
    scene.collection.objects.link(cf)
    cf.location = (52, 48, 28)
    d = Vector((54, 69, 14)) - cf.location
    cf.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

    # luzes quentes dos quiosques/bares
    for (nm, x, y, z, energy) in (("KioskLight", -7.1, -10.9, 1.85, 80),
                                  ("BarLight", -19.0, -23.0, 2.35, 450),
                                  ("BarBackLight", -19.0, -27.2, 2.40, 160),
                                  ("BecoBarLight", 4.4, -3.0, 5.1, 90),
                                  ("BecoBarBack", 7.0, -3.0, 5.0, 90)):
        ld = bpy.data.lights.new(nm, "POINT")
        ld.energy = energy
        ld.color = (1.0, .72, .45)
        ld.shadow_soft_size = .35
        lo = bpy.data.objects.new(nm, ld)
        scene.collection.objects.link(lo)
        lo.location = (x, y, z)

    # névoa de profundidade (mist) no compositor
    try:
        scene.view_layers[0].use_pass_mist = True
        scene.world.mist_settings.start = 55
        scene.world.mist_settings.depth = 420
        scene.world.mist_settings.falloff = "QUADRATIC"
        scene.use_nodes = True
        nt2 = scene.node_tree
        for n in list(nt2.nodes):
            nt2.nodes.remove(n)
        rl = nt2.nodes.new("CompositorNodeRLayers")
        mix = nt2.nodes.new("CompositorNodeMixRGB")
        mix.blend_type = "MIX"
        mix.inputs[2].default_value = (0.86, 0.78, 0.70, 1)
        # o passe Mist vale 1.0 no céu; anula o fator no fundo para o pano aparecer
        lt = nt2.nodes.new("CompositorNodeMath")
        lt.operation = "LESS_THAN"
        lt.inputs[1].default_value = 0.97
        mul = nt2.nodes.new("CompositorNodeMath")
        mul.operation = "MULTIPLY"
        nt2.links.new(rl.outputs["Mist"], lt.inputs[0])
        nt2.links.new(rl.outputs["Mist"], mul.inputs[0])
        nt2.links.new(lt.outputs[0], mul.inputs[1])
        nt2.links.new(mul.outputs[0], mix.inputs[0])
        nt2.links.new(rl.outputs["Image"], mix.inputs[1])
        comp = nt2.nodes.new("CompositorNodeComposite")
        nt2.links.new(mix.outputs[0], comp.inputs[0])
    except Exception as e:
        print("mist desativado:", e)

    # névoa do compositor desligada: o passe Mist é antialiasado e cria um
    # contorno bege nas silhuetas (folhagem, roupas, grades). A profundidade
    # atmosférica fica no jogo (fog 70..430) e no próprio céu panorâmico.
    scene.use_nodes = False


def add_camera(name, loc, target, lens=35):
    scene = bpy.context.scene
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.clip_start = .05
    cd.clip_end = 600
    cam = bpy.data.objects.new(name, cd)
    scene.collection.objects.link(cam)
    cam.location = loc
    d = Vector(target) - Vector(loc)
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return cam


def render_views():
    scene = bpy.context.scene
    views = [
        ("street_wide", (-1.0, -28.5, 2.6), (0.0, -4.0, 4.8), 24),
        ("beco_up", (0.0, -13.2, 2.0), (0.0, 8.0, 6.8), 26),
        ("beco_mid", (0.0, -1.0, 4.8), (0.0, 16.0, 9.8), 28),
        ("beco_down", (0.0, 21.0, 11.8), (0.0, -6.0, 3.2), 28),
        ("plaza", (0.0, 26.2, 10.6), (0.0, 55.0, 20.0), 30),
        ("mirante", (27.4, 24.8, 10.5), (80.0, 14.0, 9.9), 28),
        ("kiosk", (18.0, 23.5, 10.6), (20.5, 26.9, 11.1), 18),
        ("bar_front", (-18.0, -13.5, 2.2), (-19.0, -24.0, 2.8), 30),
        ("aerial", (72.0, -96.0, 76.0), (0.0, 14.0, 10.0), 35),
    ]
    os.makedirs(core.RENDERS, exist_ok=True)
    for name, loc, target, lens in views:
        cam = add_camera("cam_" + name, loc, target, lens)
        scene.camera = cam
        scene.render.filepath = os.path.join(core.RENDERS, name + ".png")
        print("renderizando", name, "...")
        bpy.ops.render.render(write_still=True)


# ------------------------------------------------------------------ main
def main():
    core.reset()
    core.init_materials()
    M.prepare()
    ground()
    terraces()
    beco()
    houses()
    street_props()
    plaza()
    backdrop()
    B.flush()
    M.finalize()
    print("STATS", STATS, "casas", len(H.HOUSES), "colliders", len(core.COLL))
    # exportações
    os.makedirs(core.OUTDIR, exist_ok=True)
    core.export_colliders(os.path.join(core.OUTDIR, "colliders_test.json"),
                          {"minX": -100, "maxX": 100, "minZ": -70,
                           "maxZ": 85})
    core.export_glb(os.path.join(core.OUTDIR, "favela_test.glb"))
    import json
    with open(os.path.join(core.OUTDIR, "houses_test.json"), "w",
              encoding="utf-8") as f:
        json.dump(H.HOUSES, f, ensure_ascii=False, indent=1)
    with open(os.path.join(core.OUTDIR, "stats_test.json"), "w",
              encoding="utf-8") as f:
        json.dump({"stats": STATS, "houses": len(H.HOUSES),
                   "colliders": len(core.COLL),
                   "materials": sorted(MATS.keys()),
                   "material_tiles": {m: MAT_TILE.get(m) for m in MATS},
                   "stairs": {"steps": BECO_STEPS, "rise": RISE, "run": RUN,
                              "width": BECO_W_VIS,
                              "flights": [[-11.5, 0.0, -BECO_OFF], [-7.6, 1.5, BECO_OFF],
                                          [1.0, Z1, BECO_OFF], [4.9, 4.5, -BECO_OFF],
                                          [12.0, Z2, -BECO_OFF], [15.9, 7.5, BECO_OFF]]}},
                  f, ensure_ascii=False, indent=1)
    setup_world()
    # câmera fixa de conferência: sem ela o QA acusa "cena sem câmera" quando
    # o build roda com FAVELA_NORENDER=1. Não vai para o GLB.
    cam = add_camera("cam_qa", (-22.0, -15.5, 2.4), (20.0, -15.5, 3.0), 26)
    bpy.context.scene.camera = cam
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(core.RENDERS, "favela_test.blend"))
    if not os.environ.get("FAVELA_NORENDER"):
        render_views()
    print("OK")


if __name__ == "__main__":
    main()
