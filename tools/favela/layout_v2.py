"""FAVELA V2 — reconstrução da encosta (rua no vale + 3 patamares + praça).

Roda dentro do Blender pelo build_map.py (padrão) ou direto:

    blender -b -P tools/favela/layout_v2.py

Convenções do Blender: X leste, Y norte, Z cima. O jogo usa Z sul = -Y.

Macroplanta em docs/favela/MACROPLANTA-V2.md.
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
STREET_Y0, STREET_Y1 = -24.0, -17.0
WALK_S_Y0, WALK_S_Y1 = -25.8, -24.0
WALK_N_Y0, WALK_N_Y1 = -17.0, -15.2
SOUTH_FACE, SOUTH_BACK = -25.8, -33.8
ROW0_FACE, ROW0_BACK = -15.2, -10.6
ROW1_FACE, ROW1_BACK = -7.6, -1.6
ROW2_FACE, ROW2_BACK = 1.4, 7.8
PLAZA_Y0, PLAZA_Y1 = 8.0, 24.0
PLAZA_X0, PLAZA_X1 = -24.0, 22.0
Z1, Z2, Z3 = 3.0, 6.0, 9.0
WALK_Z = 0.14
CORE_X0, CORE_X1 = -32.0, 32.0
BOUND_X0, BOUND_X1 = -52.0, 46.0
BOUND_Y0, BOUND_Y1 = -44.0, 40.0

# vãos das escadas nas fileiras (larguras mais perto da referência: 2,2–2,6 m)
A_X0, A_X1 = 7.6, 10.2
A_GAP = (A_X0 - .26, A_X1 + .26)
B_FLIGHTS = [(-23.7, -21.5), (-19.3, -17.1), (-14.9, -12.7)]
B_CENTERS = [-22.6, -18.2, -13.8]
B_W = 2.2

# lajes que ligam um beco ao patamar de cima
ROW0_LAJES = [(-18.0, -13.0), (18.0, 23.0)]
ROW1_LAJES = [(11.0, 17.0)]
ROW2_LAJES = [(-22.0, -17.0), (-4.0, 2.0), (12.0, 18.0)]

R = random.Random(20261206)

MATS_BG = ["plaster_white", "plaster_gray", "brick_red", "plaster_terracotta",
           "cinder_gray", "plaster_peach", "plaster_yellow", "plaster_pink",
           "plaster_teal", "plaster_blue", "plaster_green", "brick_dark"]
W_BG = [18, 14, 16, 12, 9, 7, 5, 4, 3, 3, 2, 7]


# ------------------------------------------------------------------ helpers
def box(mat, x0, y0, z0, x1, y1, z1, coll=True, tag="concrete", tile=None):
    B.add_box(MATS[mat], x0, y0, z0, x1, y1, z1, coll=coll, tag=tag,
              tile=tile if tile is not None else MAT_TILE.get(mat, 2.0))


def quad(mat, pts, uvs):
    B.add_quad(MATS[mat], pts, uvs)


def cyl(mat, x, y, z0, z1, r, seg=10, coll=False, tag="concrete", r_top=None):
    B.add_cylinder(MATS[mat], x, y, z0, z1, r, seg=seg, coll=coll, tag=tag,
                   r_top=r_top)


def platform(x0, y0, x1, y1, z, top="concrete_light", base="concrete_dark",
             top_th=.06, base_th=.35):
    core.platform(x0, y0, x1, y1, z, top_mat=top, base_mat=base,
                  top_th=top_th, base_th=base_th)


def wall_y(x, y0, y1, z0, z1, mat="brick_dark", thick=.30, tag="brick",
           coll=True, tile=2.2, coping=True):
    """Muro que corre em Y, centrado em x."""
    box(mat, x - thick / 2, y0, z0, x + thick / 2, y1, z1, coll=coll,
        tag=tag, tile=tile)
    if coping:
        box("concrete_light", x - thick / 2 - .04, y0 - .02, z1,
            x + thick / 2 + .04, y1 + .02, z1 + .09, coll=False, tile=2.8)


def wall_x(y, x0, x1, z0, z1, mat="brick_dark", thick=.30, tag="brick",
           coll=True, tile=2.2, coping=True):
    """Muro que corre em X, centrado em y."""
    box(mat, x0, y - thick / 2, z0, x1, y + thick / 2, z1, coll=coll,
        tag=tag, tile=tile)
    if coping:
        box("concrete_light", x0 - .02, y - thick / 2 - .04, z1,
            x1 + .02, y + thick / 2 + .04, z1 + .09, coll=False, tile=2.8)


def span_list(x0, x1, gaps):
    """Trechos livres de [x0,x1] descontando os vãos (ordenados ou não)."""
    spans = [(x0, x1)]
    for (g0, g1) in sorted(gaps):
        out = []
        for (a, b) in spans:
            if g1 <= a or g0 >= b:
                out.append((a, b))
                continue
            if g0 > a:
                out.append((a, g0))
            if g1 < b:
                out.append((g1, b))
        spans = out
    return [(a, b) for (a, b) in spans if b - a > .6]


def mat_pick(rnd):
    return rnd.choices(MATS_BG, weights=W_BG)[0]


def door_decal(x, y, z, out=1, mat="door_bg_1", w=1.05, h=2.16):
    """Porta de atlas numa face que corre em X (normal ±Y)."""
    if out > 0:
        pts = [(x - w / 2, y, z), (x + w / 2, y, z),
               (x + w / 2, y, z + h), (x - w / 2, y, z + h)]
    else:
        pts = [(x + w / 2, y, z), (x - w / 2, y, z),
               (x - w / 2, y, z + h), (x + w / 2, y, z + h)]
    quad(mat, pts, [(0, 0), (1, 0), (1, 1), (0, 1)])


def window_decal(x, y, z, out=1, w=.82, h=1.0, kind=0):
    u0 = 0.0 if kind in (0, 2) else .5
    v0 = .5 if kind in (0, 1) else 0.0
    u0, v0 = u0 + .004, v0 + .004
    u1, v1 = u0 + .492, v0 + .492
    if out > 0:
        pts = [(x - w / 2, y, z), (x + w / 2, y, z),
               (x + w / 2, y, z + h), (x - w / 2, y, z + h)]
    else:
        pts = [(x + w / 2, y, z), (x - w / 2, y, z),
               (x - w / 2, y, z + h), (x + w / 2, y, z + h)]
    quad("window_atlas", pts, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])


def back_dressing(x0, x1, y, zbase, ztop, seed=0, out=1):
    """Portas, janelas, ar-condicionado e tubulação no fundo de uma fileira.

    É o que faz o beco de 3 m ler como rua habitada, e não como corredor de
    fundos cego.
    """
    r = random.Random(seed)
    if x1 - x0 < 2.0:
        return
    # porta
    if ztop - zbase > 2.35 and x1 - x0 > 3.0:
        dx = r.uniform(x0 + 1.0, x1 - 1.0)
        door_decal(dx, y, zbase + .04, out=out,
                   mat=r.choice(["door_bg_1", "door_bg_2", "door_bg_3",
                                 "door_bg_4"]))
        if r.random() < .38:
            aw = r.uniform(.65, .95)
            tarp = r.choice(["tarp_gray", "tarp_gray", "roof_rust",
                             "cloth_red", "cloth_yellow", "tarp_blue"])
            if out > 0:
                pts = [(dx - .85, y - .02, zbase + 2.28),
                       (dx + .85, y - .02, zbase + 2.28),
                       (dx + .85, y + aw, zbase + 2.05),
                       (dx - .85, y + aw, zbase + 2.05)]
            else:
                pts = [(dx + .85, y + .02, zbase + 2.28),
                       (dx - .85, y + .02, zbase + 2.28),
                       (dx - .85, y - aw, zbase + 2.05),
                       (dx + .85, y - aw, zbase + 2.05)]
            quad(tarp, pts, [(0, 0), (1, 0), (1, 1), (0, 1)])
    # janelas
    nw = max(1, int((x1 - x0) / 3.0))
    for i in range(nw):
        wx = x0 + (x1 - x0) * (i + .5) / nw
        if r.random() < .85:
            window_decal(wx, y, zbase + 1.02, out=out,
                         w=r.uniform(.62, .9), h=r.uniform(.85, 1.0),
                         kind=r.randrange(4))
    # ar-condicionado e medidor
    if r.random() < .55:
        ax = r.uniform(x0 + .5, x1 - .5)
        box("metal_white", ax - .38, y + (0 if out > 0 else -0.32),
            zbase + 1.85, ax + .38, y + (.32 if out > 0 else 0),
            zbase + 2.37, coll=False)
    if r.random() < .45:
        px = x1 - .18
        cyl("metal_gray", px, y + out * .05, zbase, ztop - .1, .035, seg=6)
    # grafite/mancha
    if r.random() < .5:
        gx = r.uniform(x0 + .4, max(x0 + .5, x1 - 2.4))
        gw = min(2.0, x1 - gx - .3)
        if gw > .8:
            if out > 0:
                pts = [(gx, y + .012, zbase + .25), (gx + gw, y + .012, zbase + .25),
                       (gx + gw, y + .012, zbase + 1.35),
                       (gx, y + .012, zbase + 1.35)]
            else:
                pts = [(gx + gw, y - .012, zbase + .25), (gx, y - .012, zbase + .25),
                       (gx, y - .012, zbase + 1.35),
                       (gx + gw, y - .012, zbase + 1.35)]
            quad(r.choice(["graffiti_1", "graffiti_2", "graffiti_3",
                           "graffiti_4"]), pts,
                 [(0, 0), (1, 0), (1, 1), (0, 1)])


# ------------------------------------------------------------------ chão/rua
def ground():
    # base geral do vale (some na névoa, não colide)
    box("dirt", -140, -80, -1.2, 140, 90, -.05, coll=False, tile=8.0)
    # rua, calçadas e guias
    platform(-52, STREET_Y0, 46, STREET_Y1, 0.0, top="asphalt",
             base="concrete_dark", top_th=.06, base_th=.65)
    platform(-52, WALK_S_Y0, 46, WALK_S_Y1, WALK_Z, top="sidewalk",
             base="concrete_dark", top_th=.04, base_th=.45)
    platform(-52, WALK_N_Y0, 46, WALK_N_Y1, WALK_Z, top="sidewalk",
             base="concrete_dark", top_th=.04, base_th=.45)
    core.curb(-52, STREET_Y1, 46, STREET_Y1, .0, h=.13, w=.22,
              mat="concrete_light", along="x")
    core.curb(-52, STREET_Y0, 46, STREET_Y0, .0, h=.13, w=.22,
              mat="concrete_light", along="x")
    # faixa de meio-fio verde em trechos (referência da rua do vale)
    for (a, b) in [(-44, -32), (-12, -2), (18, 30)]:
        core.curb(a, STREET_Y1, b, STREET_Y1, .13, h=.02, w=.20,
                  mat="curb_green", along="x")
    # calha de pedra entre o asfalto e a guia (sug_0055): faixa de 0,45 m
    # que quebra o cinza liso da rua e assenta os carros estacionados
    for y0, y1 in ((STREET_Y1 - .45, STREET_Y1),
                   (STREET_Y0, STREET_Y0 + .45)):
        box("paver_dark", -52, y0, .004, 46, y1, .012, coll=False, tile=1.2)
    # lote sul (atrás da fileira) e pátio dos atacantes
    platform(-34, -40.0, 34, SOUTH_BACK, WALK_Z, top="dirt",
             base="concrete_dark", top_th=.04, base_th=.45)
    # passagem do spawn entre as casas (x=-4.4..4.4)
    platform(-4.4, SOUTH_BACK, 4.4, SOUTH_FACE, WALK_Z, top="concrete",
             base="concrete_dark", top_th=.05, base_th=.4)
    # muros do pátio
    wall_x(-40.2, -16, 16, 0, 2.6, mat="concrete_form", thick=.35,
           tag="concrete")
    wall_y(-16.2, -40.2, -33.8, 0, 2.8, mat="brick_dark", thick=.3)
    wall_y(16.2, -40.2, -33.8, 0, 2.8, mat="brick_dark", thick=.3)
    # portão de entrada do pátio para a passagem
    for x in (-4.8, 4.8):
        box("concrete_form", x - .18, SOUTH_BACK - .15, 0.0, x + .18,
            SOUTH_BACK + .15, 3.1, tag="concrete")
    box("concrete_form", -4.8, SOUTH_BACK - .15, 2.75, 4.8,
        SOUTH_BACK + .15, 3.1, tag="concrete")
    # cenário do pátio: pilha de pneus, caixas, lixo e caçamba encostados
    # nas laterais, deixando livre o corredor central dos spawns
    P.tire_stack(-8.6, -36.4, WALK_Z, n=3, seed=311)
    P.crate(8.0, -36.0, WALK_Z, size=.7)
    P.crate(7.4, -37.1, WALK_Z, size=.55, rot=.35)
    P.trash(8.4, -38.3, WALK_Z, seed=312)
    P.dumpster(-8.4, -34.6, WALK_Z, yaw=.02, color="paint_blue", seed=313)
    # poças da rua (a referência não tem faixa central pintada; o asfalto
    # é remendado e sujo, com poças junto à guia)
    for (x, y, r) in [(-18, -20.0, .55), (6, -22.0, .45), (28, -19.4, .5)]:
        core.puddle(x, y, .006, r=r, seed=int(x))
    # ralos junto à guia norte
    for x in (-30, -8, 16, 34):
        box("metal_gray", x - .22, STREET_Y1 + .10, .002, x + .22,
            STREET_Y1 + .34, .022, coll=False)


# ------------------------------------------------------------------ patamares
def terraces():
    # piso dos becos e das fileiras (a casa assenta no piso do patamar)
    platform(CORE_X0, ROW0_BACK, CORE_X1, ROW1_BACK, Z1,
             top="concrete", base="concrete_dark", base_th=.45)
    platform(CORE_X0, ROW1_BACK, CORE_X1, ROW2_BACK, Z2,
             top="concrete", base="concrete_dark", base_th=.45)
    # praça e mirante leste
    platform(PLAZA_X0, PLAZA_Y0, PLAZA_X1, PLAZA_Y1, Z3,
             top="paver_gray", base="concrete_dark", base_th=.5)
    platform(PLAZA_X1, 18.0, 32.0, PLAZA_Y1, Z3, top="concrete_light",
             base="concrete_dark", base_th=.5)
    # massa sob a praça e o mirante: sem isso a laje fica flutuando 9 m
    box("dirt", PLAZA_X0, PLAZA_Y0, 0.0, PLAZA_X1, PLAZA_Y1, Z3 - .5,
        coll=False, tile=5.0)
    box("dirt", PLAZA_X1, 18.0, 0.0, 32.0, PLAZA_Y1, Z3 - .5,
        coll=False, tile=5.0)
    # base do morro entre a praça e o primeiro patamar (sustenta o escadão
    # e os prédios do fundo; o topo fica no nível do piso da praça)
    box("dirt", -55.0, PLAZA_Y1, 0.0, 55.0, 30.2, Z3 - .02, coll=False,
        tile=6.0)
    # piso do eixo do Cristo sob o escadão; o portão é quem fecha o acesso
    platform(-2.6, PLAZA_Y1, 2.6, 30.2, Z3, top="concrete",
             base="concrete_dark", base_th=.4)
    # muro de contenção sob a borda sul de cada beco, nos vãos das escadas
    # (o resto fica escondido pelos fundos das casas)
    for (ya, zb, zt) in [(ROW0_BACK, 0.0, Z1), (ROW1_BACK, Z1, Z2),
                         (PLAZA_Y0, Z2, Z3)]:
        for (a, b) in span_list(CORE_X0, CORE_X1,
                                [A_GAP, B_FLIGHTS[0], B_FLIGHTS[1],
                                 B_FLIGHTS[2]]):
            wall_x(ya - .18, a, b, zb, zt, mat="concrete_form", thick=.36,
                   tag="concrete", tile=3.0)
    # paredes laterais do quarteirão
    for x in (CORE_X0, CORE_X1):
        wall_y(x, -15.2, PLAZA_Y1, 0.0, Z3, mat="concrete_form", thick=.45,
               tag="concrete", tile=3.0)
        wall_y(x + (1 if x > 0 else -1) * .25, -15.2, PLAZA_Y1, Z3, Z3 + .9,
               mat="concrete_light", thick=.16, tag="concrete", tile=2.4,
               coping=False)
    # As bordas dos becos já são fechadas pelos fundos das casas (2–3 pav.),
    # pelas lajes e pelos lances de escada. Não colocar parapeito contínuo:
    # ele atravessava a boca das escadas e os degraus.
    # mirante leste: parapeito de 1,05 m nos três lados abertos (a praça
    # entra pelo lado oeste, em x=22)
    box("brick_dark", 31.72, 18.0, Z3, 32.06, PLAZA_Y1, Z3 + .95,
        tag="brick", tile=1.8)
    box("concrete_light", 31.62, 17.95, Z3 + .95, 32.16, PLAZA_Y1 + .05,
        Z3 + 1.06, coll=False, tile=1.6)
    wall_x(18.0, 22.0, 32.0, Z3, Z3 + 1.05, mat="brick_dark", thick=.24,
           tag="brick", tile=1.8)
    wall_x(24.0, 14.0, 32.0, Z3, Z3 + 1.05, mat="brick_dark", thick=.24,
           tag="brick", tile=1.8)
    # fecha a borda oeste da praça no trecho que o prédio alto não cobre
    wall_y(PLAZA_X0, 8.0, 10.2, Z3, Z3 + 1.05, mat="brick_dark", thick=.24,
           tag="brick", tile=1.8)
    # borda norte da praça: parapeito só nos trechos sem prédio. O eixo
    # x=-2,2..2,2 fica com o portão do Cristo; o resto é fechado pelo casario.
    for (a, b) in [(-24.0, -20.5), (-13.5, -2.2), (2.2, 4.0),
                   (13.0, 22.0)]:
        wall_x(24.0, a, b, Z3, Z3 + 1.05, mat="brick_dark", thick=.24,
               tag="brick", tile=1.8)
    # portão fechado: o morro/Cristo é cenário, não rota jogável
    add_coll(-2.2, 24.04, Z3, 2.2, 24.26, Z3 + 2.3, "metal")
    for i in range(8):
        P.grass(31.15, 18.6 + i * .7, Z3 + .01, size=R.uniform(.35, .6),
                seed=910 + i)


# ------------------------------------------------------------------ escadas
def stair_flight(cx, x0, x1, y0, z0, steps=16, run=4.6 / 16, rise=Z1 / 16,
                 label=""):
    """Lance de 3 m com degraus gastos, paredes baixas e corrimão de tubo."""
    H.stair(Xf(0, 0, 0), cx, y0, z0, x1 - x0, steps, rise, run,
            rail=False, step_mat="concrete")
    # narizes gastos
    for i in range(steps):
        yy = y0 + (i + 1) * run
        zz = z0 + (i + 1) * rise
        box("concrete_dark", x0 + .03, yy - .045, zz - .016,
            x1 - .03, yy - .006, zz + .006, coll=False, tile=1.0)
    # paredes laterais em degraus (tijolo + capeamento)
    nseg = 4
    seg = steps / nseg
    for k in range(nseg):
        ya = y0 + k * seg * run
        yb = y0 + (k + 1) * seg * run
        zt = z0 + (k + 1) * (Z1 / nseg) + .55
        for xa, xb in ((x0 - .24, x0), (x1, x1 + .24)):
            box("brick_dark", xa, ya, z0, xb, yb, zt, tag="brick", tile=2.0)
            box("concrete_light", xa - .03, ya - .02, zt, xb + .03,
                yb + .02, zt + .08, coll=False, tile=2.6)
    # corrimão de tubo sobre o capeamento dos muros laterais (referência
    # sug_0037). Antes ele corria dentro do vão, solto sobre os degraus.
    for xx in (x0 - .12, x1 + .12):
        pts = []
        for i in range(steps + 1):
            pts.append((xx, y0 + i * run, z0 + i * rise + .92))
        B.add_tube(MATS["metal_rust"], pts, radius=.030, sides=6)
        for i in range(0, steps + 1, 4):
            cyl("metal_rust", xx, y0 + i * run, z0 + i * rise + .30,
                z0 + i * rise + .92, .022, seg=6)
    # lâmpada no meio do lance
    zz = z0 + Z1 * .52
    yy = y0 + 4.6 * .52
    box("metal_black", x0 - .02, yy - .04, zz + 2.0, x0 + .04, yy + .04,
        zz + 2.10, coll=False)
    box("lamp", x0 - .01, yy - .07, zz + 1.93, x0 + .03, yy + .07,
        zz + 2.0, coll=False)
    # mato nas juntas e entulho no pé
    for i in range(6):
        idx = R.randrange(steps)
        P.grass(x0 + R.uniform(.20, x1 - x0 - .20), y0 + idx * run + .1,
                z0 + (idx + 1) * rise + .01, size=R.uniform(.25, .45),
                seed=int(abs(cx * 13 + y0 * 7 + i)))
    core.puddle(cx + R.uniform(-.6, .6), y0 + 4.6 * .72, z0 + Z1 * .72 + .006,
                r=.35, seed=int(abs(cx) + 3))


def stairs():
    # A — escadaria principal reta, 3 lances (2,6 m livres)
    stair_flight(8.9, A_X0, A_X1, -15.2, 0.0)
    stair_flight(8.9, A_X0, A_X1, -7.6, Z1)
    stair_flight(8.9, A_X0, A_X1, 1.4, Z2)
    # patamares do topo (dentro da profundidade da fileira)
    for (y0, y1, z) in [(-3.0, -1.6, Z2), (6.0, 8.0, Z3)]:
        box("concrete_dark", A_X0, y0, z - .14, A_X1, y1, z - .02,
            tag="concrete")
        box("concrete", A_X0, y0, z - .02, A_X1, y1, z, coll=False,
            tag="floor")
    # B — flanco em zigue-zague
    for (x0, x1), cx in zip(B_FLIGHTS, B_CENTERS):
        stair_flight(cx, x0, x1, -15.2 if cx == B_CENTERS[0] else
                     (-7.6 if cx == B_CENTERS[1] else 1.4),
                     0.0 if cx == B_CENTERS[0] else
                     (Z1 if cx == B_CENTERS[1] else Z2), steps=16)
    for (x0, x1), cx in zip(B_FLIGHTS, B_CENTERS):
        for (y0, y1, z) in [(-3.0, -1.6, Z2), (6.0, 8.0, Z3)]:
            if (cx == B_CENTERS[1] and z == Z2) or \
               (cx == B_CENTERS[2] and z == Z3):
                box("concrete_dark", x0, y0, z - .14, x1, y1, z - .02,
                    tag="concrete")
                box("concrete", x0, y0, z - .02, x1, y1, z, coll=False,
                    tag="floor")
    # vãos das escadas: muros baixos de tijolo já vêm no lance; grafites
    for (x0, x1) in B_FLIGHTS:
        core.graffiti_y(x0 - .245, -14.2, -12.6, .35, 1.55,
                        mat="graffiti_3", facing=-1)
    core.graffiti_y(A_X0 - .245, -14.0, -12.2, .35, 1.55,
                    mat="tag_1", facing=-1)
    core.graffiti_y(A_X1 + .245, 2.4, 4.0, Z2 + .35, Z2 + 1.55,
                    mat="graffiti_2", facing=1)
    # canos e fios acompanhando a escadaria A
    for (yy, zz) in [(-14.8, 0.0), (-7.2, Z1), (1.8, Z2)]:
        cyl("metal_gray", 10.5, yy, zz + .2, zz + 2.8, .04, seg=6)
    # (os varais que atravessavam o vão na altura da cabeça saíram: a
    # referência tem tubulação rente às paredes, não fios cruzando a escada)


# ------------------------------------------------------------------ casas
def furnish(x, y, z, w, d, yaw=0, kind="home", seed=0):
    """Mobília mínima para as casas entráveis não serem caixas vazias."""
    r = random.Random(seed)
    xf = Xf(x, y, z, yaw)
    # Lojas/bares já recebem balcão, prateleiras e banqueta no shop_front e
    # cozinha/banheiro/quarto no interior do build_house. Mobiliar de novo
    # aqui só duplicava caixas e entupia a passagem ao lado do balcão.
    if kind not in ("bar", "shop"):
        H.sofa(xf, 0.0, -d / 2 + 1.0, .15, w=1.5)
        H.tv_set(xf, 0.0, -d / 2 + .35, 1.0, w=1.0, facing=-1)
        H.table(xf, 0.0, .4, .15, w=.9, d=.55, h=.72)
        H.bed(xf, w / 2 - 1.0, d / 2 - 1.2, .15, w=1.3, l=1.9)
        H.fridge(xf, -w / 2 + .55, d / 2 - 1.6, .15)


def enterable(x, y, z, w, d, floors=2, yaw=0, seed=0, name="", shop=False,
              open_shop=False, front=None, upper=None, side=None, kind="home"):
    style = None
    if front:
        style = {"front": front, "upper": upper or front,
                 "side": side or "brick_red", "back": side or "brick_red"}
    # cada loja aberta tem letreiro próprio; o antigo "BAR DO ZÉ" repetia em
    # todas as fachadas e aparecia duas vezes na mesma rua.
    sign_mat = {
        "mercado_rua": "sign_3", "loja_siteA": "sign_2",
        "padaria": "sign_1", "farmacia": "sign_8",
        "mercado_leste": "sign_11", "barracao_B": "sign_13",
        "adega": "sign_9", "bar_rua": "sign_4",
        "mercado_sul": "sign_3", "loja_sul": "sign_10",
        "oficina": "sign_7", "cafe_praca": "sign_4",
        "loja_norte": "sign_12", "loja_praca": "sign_5",
    }.get(name, "sign_4")
    h = H.build_house(x, y, z, w, d, floors=floors, yaw=yaw, seed=seed,
                      style=style, enterable=True, shop=shop,
                      open_shop=open_shop, roof="flat", detail=True,
                      name=name, sign_mat=sign_mat)
    furnish(x, y, z + H.BASE, w, d, yaw, kind=kind, seed=seed + 7)
    return h


def laje_house(x0, x1, y0, y1, z, h=2.88, seed=0, mat=None,
               open_north=True, door=True, tank=True):
    """Casa-barracão de um pavimento cuja laje é o piso do patamar de cima.

    Corpo maciço (colide), laje walkable, platibanda baixa nos três lados e
    abertura no lado norte, que encosta no beco/praça superior.
    """
    r = random.Random(seed)
    mat = mat or mat_pick(r)
    box(mat, x0, y0, z, x1, y1, z + h, tag="brick", tile=2.0)
    box("concrete", x0 - .05, y0 - .05, z + h, x1 + .05, y1 + .05,
        z + h + .14, tag="concrete", tile=2.6)
    zp = z + h + .14
    # platibandas: sul, leste, oeste; norte aberto (ou fechado)
    box(mat, x0, y0, zp, x1, y0 + .14, zp + .58, tag="brick", tile=1.8)
    box(mat, x0, y0, zp, x0 + .14, y1, zp + .58, tag="brick", tile=1.8)
    box(mat, x1 - .14, y0, zp, x1, y1, zp + .58, tag="brick", tile=1.8)
    if not open_north:
        box(mat, x0, y1 - .14, zp, x1, y1, zp + .58, tag="brick", tile=1.8)
    # porta e janela na fachada sul
    if door:
        dx = (x0 + x1) / 2 + r.uniform(-.5, .5)
        door_decal(dx, y0 - .012, z + .04, out=-1,
                   mat=r.choice(["door_bg_1", "door_bg_2", "door_bg_3",
                                 "door_bg_4"]))
        if x1 - x0 > 4.0:
            window_decal(x0 + 1.0, y0 - .014, z + 1.05, out=-1,
                         w=.72, h=.92, kind=r.randrange(4))
    # caixa d'água / tambor / varal na laje
    if tank and x1 - x0 > 3.2 and y1 - y0 > 3.0:
        tx = x0 + (x1 - x0) * .72
        ty = y0 + (y1 - y0) * .30
        cyl(r.choice(["water_tank", "tank_black", "tank_white"]),
            tx, ty, zp, zp + 1.05, .42, seg=10, coll=True, tag="metal")
        cyl("metal_gray", tx, ty, zp + 1.05, zp + 1.12, .44, seg=10)
    if x1 - x0 > 4.0:
        H.clothesline(Xf(0, 0, 0), x0 + .7, y0 + (y1 - y0) * .62,
                      x1 - .7, y0 + (y1 - y0) * .48, zp)
    # mancha de ferrugem e musgo na laje
    sw = min(1.4, (x1 - x0) * .35)
    sx = r.uniform(x0 + .6, max(x0 + .7, x1 - .6 - sw))
    sy = r.uniform(y0 + .6, max(y0 + .7, y1 - .6 - sw))
    quad(r.choice(["stain_rust", "stain_green"]),
         [(sx, sy, zp + .003), (sx + sw, sy, zp + .003),
          (sx + sw, sy + sw, zp + .003), (sx, sy + sw, zp + .003)],
         [(0, 0), (1, 0), (1, 1), (0, 1)])
    # empenas laterais: o mirante e os becos enquadram muito estas faces
    for (xx, side) in ((x0, -1), (x1, 1)):
        if r.random() < .75:
            yy = r.uniform(y0 + .5, max(y0 + .6, y1 - 1.6))
            ww = r.uniform(.7, 1.3)
            H.decal_y(Xf(0, 0, 0), xx, yy, min(y1 - .2, yy + ww),
                      z + .35, z + h - .25,
                      r.choice(["stain_dark", "stain_green"]),
                      out=side, t=0)
        if r.random() < .38:
            yy = r.uniform(y0 + .5, max(y0 + .6, y1 - 2.1))
            H.decal_y(Xf(0, 0, 0), xx, yy, min(y1 - .25, yy + 1.55),
                      z + .55, z + 1.75,
                      f"graffiti_{r.randint(1, 4)}", out=side, t=0)


def fill_row(x0, x1, gaps, face_y, depth, z, facing, heights, seed=0,
             detail=True, specials=(), use_bg=True):
    """Preenche uma fileira com casas de fundo baratas, sem buracos."""
    r = random.Random(seed)
    occupied = list(gaps) + list(specials)
    for (a, b) in span_list(x0, x1, occupied):
        n = max(1, int(round((b - a) / 4.8)))
        # larguras iguais com jitter, fechando exatamente no trecho
        edges = [a]
        for i in range(1, n):
            edges.append(a + (b - a) * i / n + r.uniform(-.35, .35))
        edges.append(b)
        edges.sort()
        for i in range(n):
            xa, xb = edges[i], edges[i + 1]
            w = xb - xa - .04
            if w < 2.6:
                continue
            cx = (xa + xb) / 2
            h = r.choice(heights)
            if facing == "south":
                cy = face_y + depth / 2
                yaw = 0.0
            else:
                cy = face_y - depth / 2
                yaw = math.pi
            P.background_house(cx, cy, z, w, depth, h,
                               seed=r.randrange(100000),
                               mat=mat_pick(r), yaw=yaw,
                               detail=detail)
            # toldo/placa em algumas casas de rua
            if detail and h < 2.95 and r.random() < .30 and facing == "south":
                H.sign(Xf(0, 0, 0), cx, face_y - .04, z + 2.30,
                       r.choice(["sign_1", "sign_2", "sign_5", "sign_6"]),
                       w=min(2.2, w * .5), h=.42, out=-1)
            if detail and r.random() < .35:
                P.bush(xb - .4, face_y + (0.35 if facing == "south" else -0.35),
                       z + .02, size=r.uniform(.3, .55),
                       seed=r.randrange(10000))


def houses():
    H.DOORS.clear()
    # vãos de cada fileira: escadas, casas especiais e lajes. A mesma lista
    # alimenta o preenchimento e os decalques dos fundos, para nenhum decalque
    # flutuar sobre um vão.
    row0_gaps = [A_GAP, B_FLIGHTS[0], (-18.0, -13.0), (-9.0, -3.0),
                 (2.2, 7.2), (11.2, 17.2), (18.0, 23.0), (23.0, 32.0),
                 (-32.0, -24.5)]
    row1_gaps = [A_GAP, B_FLIGHTS[1], (-13.0, -5.0), (11.0, 17.0),
                 (18.0, 24.0), (-32.0, -25.0)]
    row2_gaps = [A_GAP, B_FLIGHTS[2], (-22.0, -17.0), (-4.0, 2.0),
                 (12.0, 18.0)]
    # ---------------- fileira 0: frente da rua (norte), fundos no beco 1
    fill_row(CORE_X0, CORE_X1, row0_gaps,
             ROW0_FACE, 4.6, 0.0, "south",
             [5.68, 5.68, 5.68, 8.53],
             seed=100, detail=True)
    # mercado entrável no nível da rua
    enterable(-6.0, -12.9, 0.0, 6.0, 4.6, floors=2, yaw=0, seed=41,
              name="mercado_rua", shop=True, open_shop=True,
              front="plaster_yellow", upper="plaster_yellow",
              side="brick_red", kind="shop")
    H.sign(Xf(0, 0, 0), -6.0, ROW0_FACE - .06, 2.58, "menu_1",
           w=1.7, h=.42, out=-1)
    # loja entrável no largo do site A (frente da rua, ao lado da escada A)
    enterable(4.7, -12.9, 0.0, 5.0, 4.6, floors=2, yaw=0, seed=45,
              name="loja_siteA", shop=True, open_shop=True,
              front="plaster_white", upper="plaster_white",
              side="brick_red", kind="shop")
    # padaria na ponta oeste e farmácia a leste da escada A
    enterable(-28.25, -12.9, 0.0, 7.5, 4.6, floors=2, yaw=0, seed=47,
              name="padaria", shop=True, open_shop=True,
              front="plaster_peach", upper="plaster_peach",
              side="brick_red", kind="shop")
    enterable(14.2, -12.9, 0.0, 6.0, 4.6, floors=2, yaw=0, seed=48,
              name="farmacia", shop=True, open_shop=True,
              front="plaster_teal", upper="plaster_teal",
              side="brick_red", kind="shop")
    # mercadinho que fecha a ponta leste da fileira da rua
    enterable(27.5, -12.9, 0.0, 9.0, 4.6, floors=2, yaw=0, seed=49,
              name="mercado_leste", shop=True, open_shop=True,
              front="plaster_green", upper="plaster_green",
              side="brick_red", kind="shop")
    # lajes da fileira 0 (ligam a rua ao beco 1)
    for i, (a, b) in enumerate(ROW0_LAJES):
        laje_house(a, b, ROW0_FACE + .2, ROW0_BACK, 0.0,
                   mat=("brick_red" if i % 2 == 0 else "cinder_gray"),
                   seed=500 + i)
    # ---------------- fileira 1: fundos no beco 1, frente no beco 2
    fill_row(CORE_X0, CORE_X1, row1_gaps,
             ROW1_FACE, 6.0, Z1, "south",
             [5.68, 5.68, 8.53],
             seed=200, detail=True)
    # barracão do site B (galpão aberto, 2 pavimentos)
    enterable(-9.0, -4.9, Z1, 8.0, 5.4, floors=2, yaw=0, seed=42,
              name="barracao_B", shop=True, open_shop=True,
              front="cinder_gray", upper="brick_dark",
              side="brick_red", kind="bar")
    # casa entrável na ponta oeste e adega a leste do beco 1
    enterable(-28.5, -4.6, Z1, 7.0, 6.0, floors=2, yaw=0, seed=50,
              name="casa_beco1", shop=False, front="plaster_pink",
              upper="plaster_pink", side="brick_red", kind="home")
    enterable(21.0, -4.6, Z1, 6.0, 6.0, floors=2, yaw=0, seed=51,
              name="adega", shop=True, open_shop=True,
              front="plaster_yellow", upper="plaster_yellow",
              side="brick_red", kind="bar")
    for i, (a, b) in enumerate(ROW1_LAJES):
        laje_house(a, b, ROW1_FACE + .2, ROW1_BACK, Z1,
                   mat="brick_red", seed=520 + i)
    # ---------------- fileira 2: frente no beco 2, laje no nível da praça
    fill_row(CORE_X0, CORE_X1, row2_gaps,
             ROW2_FACE, 6.4, Z2, "south",
             [5.68, 5.68, 8.53],
             seed=300, detail=True)
    for i, (a, b) in enumerate(ROW2_LAJES):
        laje_house(a, b, ROW2_FACE + .2, PLAZA_Y0, Z2,
                   mat=("brick_dark" if i % 2 else "brick_red"),
                   seed=540 + i)
    # ---------------- fileira sul: 2–3 andares, lojas, bar
    fill_row(-32, 32, [(-4.6, 4.6), (-23.0, -16.0), (9.0, 15.0),
                       (-32.0, -23.0), (15.0, 23.0)],
             SOUTH_FACE, 8.0, 0.0, "north",
             [5.68, 5.68, 8.53, 8.53, 11.36, 5.68],
             seed=400, detail=True)
    enterable(-19.5, -29.8, 0.0, 7.0, 8.0, floors=2, yaw=math.pi,
              seed=43, name="bar_rua", shop=True, open_shop=True,
              front="plaster_pink", upper="plaster_yellow",
              side="brick_red", kind="bar")
    H.sign(Xf(0, 0, 0), -19.5, SOUTH_FACE + .06, 2.62, "menu_1",
           w=1.8, h=.44, out=1)
    # mercadinho e loja fechando a fileira sul (frente para a rua)
    enterable(-27.5, -29.8, 0.0, 9.0, 8.0, floors=2, yaw=math.pi,
              seed=52, name="mercado_sul", shop=True, open_shop=True,
              front="plaster_white", upper="plaster_white",
              side="brick_red", kind="shop")
    enterable(19.0, -29.8, 0.0, 8.0, 8.0, floors=2, yaw=math.pi,
              seed=53, name="loja_sul", shop=True, open_shop=True,
              front="plaster_blue", upper="plaster_blue",
              side="brick_red", kind="shop")
    # oficina entrável do lado leste da rua (cobertura do spawn)
    enterable(12.0, -29.8, 0.0, 6.0, 8.0, floors=2, yaw=math.pi,
              seed=46, name="oficina", shop=True, open_shop=True,
              front="cinder_gray", upper="brick_dark",
              side="brick_red", kind="shop")
    # ---------------- café da praça (oeste), frente para a fonte.
    # Fachada vinho-escura como o prédio da esquerda em osx_0009; o prédio
    # alto branco fica atrás, como o branco que aparece na borda do quadro.
    enterable(-20.0, 16.0, Z3, 8.0, 4.0, floors=2, yaw=math.pi / 2,
              seed=44, name="cafe_praca", shop=True, open_shop=True,
              front="concrete_red", upper="concrete_red",
              side="brick_dark", kind="bar")
    # ---------------- detalhes dos fundos dos becos
    # face norte real de cada fileira; fica no plano da face (+TE/2) e +.012
    # evita z-fight com a parede. Antes estava no eixo do muro e sumia dentro
    # dos 18 cm de espessura.
    for (a, b) in span_list(CORE_X0, CORE_X1, row0_gaps):
        back_dressing(a + .2, b - .2, ROW0_BACK + .102, Z1,
                      Z1 + 2.7, seed=int(a * 7 + 11), out=1)
    for (a, b) in span_list(CORE_X0, CORE_X1, row1_gaps):
        back_dressing(a + .2, b - .2, ROW1_BACK + .102, Z2,
                      Z2 + 2.7, seed=int(a * 7 + 23), out=1)
    for (a, b) in span_list(PLAZA_X0, PLAZA_X1, row2_gaps):
        back_dressing(a + .2, b - .2, ROW2_BACK + .102, Z3,
                      Z3 + 2.6, seed=int(a * 7 + 37), out=1)


# ------------------------------------------------------------------ praça
def kiosk(x, y, z, yaw=0.0):
    xf = Xf(x, y, z, yaw)
    w, d = 3.6, 2.4
    box("concrete", x - w / 2, y - d / 2, z, x + w / 2, y + d / 2, z + .12,
        tag="concrete")
    for sx in (-w / 2 + .12, w / 2 - .12):
        for sy in (-d / 2 + .12, d / 2 - .12):
            cyl("metal_rust", x + sx, y + sy, z, z + 2.35, .045, seg=6)
    box("wood_dark", x - w / 2 + .15, y - d / 2 + .10, z + .95,
        x + w / 2 - .15, y - d / 2 + .55, z + 1.05, tag="wood")
    box("concrete_light", x - w / 2 + .10, y - d / 2 + .05, z + 1.05,
        x + w / 2 - .10, y - d / 2 + .60, z + 1.10, coll=False)
    # telhado de zinco
    B.add_quad(MATS["roof_rust"],
               [(x - w / 2 - .35, y - d / 2 - .35, z + 2.55),
                (x + w / 2 + .35, y - d / 2 - .35, z + 2.55),
                (x + w / 2 + .35, y + d / 2 + .35, z + 2.30),
                (x - w / 2 - .35, y + d / 2 + .35, z + 2.30)],
               [(0, 0), (2, 0), (2, 1.3), (0, 1.3)])
    box("paint_green", x - w / 2 - .05, y - d / 2 - .06, z + 2.08,
        x + w / 2 + .05, y - d / 2 + .01, z + 2.44, coll=False)
    H.sign(Xf(0, 0, 0), x, y - d / 2 - .08, z + 2.13, "sign_3",
           w=1.8, h=.40, out=-1)
    for i in range(3):
        cyl("metal_gray", x - 1.0 + i * 1.0, y - d / 2 - .85, z, z + .72,
            .05, seg=6)
        cyl("wood_dark", x - 1.0 + i * 1.0, y - d / 2 - .85, z + .72,
            z + .78, .19, seg=10)
    for i in range(4):
        cyl("paint_green" if i % 2 else "paint_brown", x - .9 + i * .6,
            y - d / 2 + .35, z + 1.10, z + 1.38, .04, seg=6)


def plaza():
    # faixa verde estreita a oeste (a referência tem vegetação de calçada,
    # não um gramado de condomínio)
    box("concrete_light", -16.2, 9.4, Z3, -15.0, 23.2, Z3 + .18,
        tag="concrete", tile=2.4)
    box("dirt_dark", -16.1, 9.5, Z3 + .18, -15.1, 23.1, Z3 + .22,
        coll=False, tile=2.0)
    for i in range(12):
        P.grass(-15.6 + R.uniform(-.35, .35),
                10.0 + i * 1.05 + R.uniform(-.25, .25),
                Z3 + .22, size=R.uniform(.4, .7), seed=700 + i)
    # piso da praça: disco escuro em volta da fonte e poças
    B.add_cylinder(MATS["paver_dark"], 0, 17, Z3 + .006, Z3 + .014,
                   5.4, seg=32, coll=False)
    B.add_cylinder(MATS["paver_gray"], 0, 17, Z3 + .015, Z3 + .021,
                   3.2, seg=32, coll=False)
    for (x, y, r, sd) in [(-7.5, 11.5, .65, 71), (6.0, 13.0, .5, 72),
                          (9.0, 21.0, .55, 73), (-4.0, 22.0, .45, 74)]:
        core.puddle(x, y, Z3 + .024, r=r, seed=sd)
    # fonte de três níveis (foco da praça), bacia maior como em osx_0009
    P.fountain(0.0, 17.0, Z3 + .05, r=3.0)
    for i in range(6):
        P.bush(3.75 * math.cos(i * math.pi / 3),
               17 + 3.75 * math.sin(i * math.pi / 3), Z3 + .02,
               size=.45, seed=760 + i)
    # manchas de limo nas lajes, no lugar do gramado artificial: a praça da
    # referência é pedra com juntas verdes e poças, não um jardim. Um quad
    # com a textura de limo lê como mancha; o disco de folhagem lisa virava
    # uma pastilha verde pintada no chão.
    for (x, y, rr, sd) in [(-4.2, 13.2, .95, 780), (3.9, 12.4, .72, 781),
                           (-3.6, 21.1, .8, 782), (4.4, 21.4, .62, 783),
                           (-8.8, 17.8, .55, 784), (8.6, 16.9, .5, 785)]:
        a = R.uniform(0, math.pi)
        ca, sa = math.cos(a), math.sin(a)
        pts = [(x + ca * dx - sa * dy, y + sa * dx + ca * dy, Z3 + .012)
               for dx, dy in ((-rr, -rr), (rr, -rr), (rr, rr), (-rr, rr))]
        quad("stain_green", pts, [(0, 0), (1, 0), (1, 1), (0, 1)])
    # bancos voltados para a fonte
    for (x, y, yaw) in [(-5.5, 12.8, 0), (5.5, 12.8, 0),
                        (-5.5, 21.0, math.pi), (5.5, 21.0, math.pi)]:
        P.bench(x, y, Z3, yaw=yaw)
    # árvores: manga/banana na faixa oeste; palmeira é acento, não default
    P.mango(-15.6, 12.4, Z3 + .22, h=6.4, seed=71, size=1.05)
    P.mango(-15.6, 20.6, Z3 + .22, h=6.8, seed=72, size=1.1)
    P.banana(-21.0, 22.2, Z3, h=3.0, seed=74)
    P.palm(-6.0, 22.2, Z3, h=6.8, seed=75, crown=.75)
    # quiosque no canto sudeste, liberando a parede norte
    kiosk(14.0, 21.7, Z3, yaw=0.0)
    H.clothesline(Xf(0, 0, 0), -18.0, 19.8, -13.0, 20.3, Z3, pole_h=2.7)
    H.clothesline(Xf(0, 0, 0), 4.0, 22.4, 10.0, 22.6, Z3, pole_h=2.8)
    # prédios altos da praça
    P.highrise(-26.0, 17.0, Z3, 8.0, 14.0, 10.0, seed=81,
               facade="plaster_white")
    add_coll(-30.0, 10.0, Z3, -22.0, 24.0, Z3 + 10.0, "concrete")
    # borda norte: casario de 2 pavimentos, com o eixo do Cristo aberto.
    # Os dois blocos verdes de 7 m que formavam um corredor estreito saíram;
    # a referência osx_0009 tem casas baixas e uma ruína de pedra com árvore.
    P.background_house(-17.0, 26.8, Z3, 7.0, 5.2, 5.68, seed=84,
                       mat="plaster_pink", yaw=0.0, detail=True)
    # loja entrável na borda norte, à direita do eixo do Cristo
    enterable(8.5, 26.9, Z3, 9.0, 5.2, floors=2, yaw=0, seed=86,
              name="loja_norte", shop=True, open_shop=True,
              front="plaster_yellow", upper="plaster_yellow",
              side="brick_red", kind="shop")
    # ruína de pedra de dois andares com árvore crescendo do topo
    # (osx_0009: a ruína é o volume mais alto do canto noroeste, não um
    # muretinha). O miolo é vazado e o topo quebrado em dois níveis.
    box("concrete_form", -13.2, 24.9, Z3, -9.8, 27.8, Z3 + 6.1,
        tag="rock", tile=2.4)
    box("rock_dark", -13.2, 24.9, Z3, -12.2, 27.8, Z3 + 6.1,
        tag="rock", tile=2.0)
    box("cinder_gray", -12.4, 25.2, Z3 + 6.1, -10.4, 27.5, Z3 + 7.0,
        tag="rock", tile=2.2)
    # topo quebrado e junta vertical clara
    box("rock_dark", -11.4, 24.9, Z3 + 5.4, -9.9, 27.8, Z3 + 6.1,
        tag="rock", tile=2.0)
    for (x0, z0) in [(-12.4, 1.6), (-11.2, 3.8)]:
        quad("paint_black", [(x0 - .55, 24.888, Z3 + z0),
                              (x0 + .55, 24.888, Z3 + z0),
                              (x0 + .55, 24.888, Z3 + z0 + 1.35),
                              (x0 - .55, 24.888, Z3 + z0 + 1.35)],
             [(0, 0), (1, 0), (1, 1), (0, 1)])
    box("dirt_dark", -12.4, 25.2, Z3 + 7.0, -10.4, 27.5, Z3 + 7.22,
        coll=False, tile=2.0)
    P.mango(-11.4, 26.4, Z3 + 7.22, h=8.2, seed=87, size=1.25)
    for i in range(5):
        P.bush(-12.7 + i * .62, 25.3 + (i % 2) * 1.7, Z3 + 7.22,
               size=.45, seed=1600 + i)
    # loja entrável de 3 pavimentos, frente para a fonte (leste da praça):
    # no osx_0009 o casarão verde tem dois andares sobre a loja e varanda
    enterable(20.0, 13.0, Z3, 8.0, 4.0, floors=3, yaw=-math.pi / 2,
              seed=85, name="loja_praca", shop=True, open_shop=True,
              front="plaster_green", upper="plaster_green",
              side="brick_red", kind="shop")
    # mirante leste: palmeira, banco e vista da serra
    for i in range(10):
        P.grass(31.0 - R.uniform(0, .5), 18.4 + i * .55, Z3 + .01,
                size=R.uniform(.35, .6), seed=880 + i)
    P.palm(24.0, 21.6, Z3, h=7.2, seed=89, crown=.8)
    P.bench(29.0, 20.0, Z3, yaw=-math.pi / 2)
    # poste e fios da praça
    P.pole(-12.0, 9.0, Z3, h=7.6, seed=90)
    P.pole(15.0, 9.2, Z3, h=7.4, seed=91)
    P.wire((-12.0, 9.0, Z3 + 7.1), (-12.0, 23.0, Z3 + 7.0), sag=.8)
    P.wire((15.0, 9.2, Z3 + 6.9), (15.0, 23.0, Z3 + 6.8), sag=.7)
    P.wire((-12.0, 9.0, Z3 + 6.8), (15.0, 9.2, Z3 + 6.7), sag=1.0)


# ------------------------------------------------------------------ morro/Cristo
def hill_stair(x0, x1, y0, y1, z0, z1, n=18):
    """Escadaria visual do eixo do Cristo (fechada ao jogo por um portão).

    As paredes laterais acompanham degrau a degrau. Antes eram duas lajes
    contínuas de 12 m de altura, que tapavam a vista do Cristo.
    """
    rise = (z1 - z0) / n
    run = (y1 - y0) / n
    for i in range(n):
        ya = y0 + i * run
        yb = y0 + (i + 1) * run
        zz = z0 + (i + 1) * rise
        box("concrete", x0, ya, zz - rise, x1, yb, zz + .002,
            coll=False, tile=2.0)
        for (xa, xb) in ((x0 - .22, x0), (x1, x1 + .22)):
            box("concrete_light", xa, ya, z0, xb, yb, zz + .55,
                coll=False, tile=2.4)


def morro():
    """Casario em socalcos subindo até o Cristo, não um platô-muralha.

    A largura dos patamares diminui com a altura e o último é o coroamento
    verde, como em osx_0007. O Cristo fica pequeno e distante (~72 m da
    praça), sobre um pequeno mirante de pedra, em vez de dominar o quadro.
    """
    tiers = [(30.0, 37.0, Z3, 55.0), (37.0, 43.0, Z3 + 3.0, 55.0),
             (43.0, 49.0, Z3 + 6.0, 52.0), (49.0, 55.0, Z3 + 9.0, 48.0),
             (55.0, 61.0, Z3 + 12.0, 43.0), (61.0, 67.0, Z3 + 15.0, 37.0),
             (67.0, 73.0, Z3 + 18.0, 31.0), (73.0, 79.0, Z3 + 21.0, 25.0),
             (79.0, 87.0, Z3 + 24.0, 17.0)]
    r = random.Random(777)
    for ti, (ya, yb, zt, hw) in enumerate(tiers):
        zl = 0.0 if ti == 0 else Z3 + ti * 3.0 - 3.0
        # massa do morro e testa de rocha (o primeiro tier desce até o chão)
        box("dirt", -hw, ya, zl, hw, yb, zt, coll=False, tile=5.0)
        box("rock_dark", -hw, yb - .55, max(zl, 0), hw, yb, zt,
            coll=False, tile=2.6)
        box("dirt", -hw, yb - .55, zt, hw, yb, zt + .10, coll=False,
            tile=4.0)
        if ti == len(tiers) - 1:
            continue  # coroamento verde, sem casas
        # casario denso, duas fileiras por patamar
        for row in range(2):
            yy = ya + 1.8 + row * 3.0
            x = -hw + 4.0
            while x < hw - 4.0:
                w = r.uniform(3.0, 5.2)
                d = r.uniform(2.8, 3.4)
                if abs(x + w / 2) < 3.2:
                    x = 3.2
                    continue
                h = r.uniform(2.5, 4.2) if r.random() < .82 else \
                    r.uniform(4.5, 5.6)
                P.background_house(x + w / 2, yy, zt + .12, w, d, h,
                                   seed=r.randrange(100000),
                                   mat=mat_pick(r), yaw=r.choice([0.0, math.pi]),
                                   detail=(ti < 2 and row == 0))
                x += w + r.uniform(.15, .6)
        # vegetação e varais
        for i in range(8):
            P.bush(r.uniform(-hw + 1.0, hw - 1.0),
                   ya + r.uniform(.5, 5.5), zt + .14,
                   size=r.uniform(.5, 1.0), seed=1200 + ti * 20 + i)
        # mato na testa do patamar, para a faixa de terra não ficar nua
        for i in range(14):
            P.grass(r.uniform(-hw + 1.0, hw - 1.0),
                    ya + r.uniform(.10, .36), zt + .14,
                    size=r.uniform(.45, .85), seed=1300 + ti * 20 + i)
        for i in range(8):
            P.bush(r.uniform(-hw + .8, hw - .8), ya + .28,
                   zt + .14, size=r.uniform(.9, 1.7),
                   seed=1400 + ti * 10 + i)
        for i in range(2 if ti > 4 else 3):
            H.clothesline(Xf(0, 0, 0), r.uniform(-hw + 3, -4.0), ya + 2.0,
                          r.uniform(4.0, hw - 3), ya + 4.5, zt + .16)
    # escadaria do eixo do Cristo (visual; portão na praça)
    hill_stair(-1.55, 1.55, 24.0, 58.0, Z3, Z3 + 12.0, n=24)
    # faixa de mosaico no centro, como as escadarias da referência
    H.mosaic_skin(Xf(0, 0, 0), 0.0, 24.0, Z3, 1.6, 24, .5,
                  34.0 / 24.0)
    # portão que fecha o eixo (o morro é cenário, não rota)
    for x in (-2.2, 2.2):
        box("concrete_form", x - .18, 24.0, Z3, x + .18, 24.35, Z3 + 2.5,
            tag="concrete")
    box("metal_black", -2.2, 24.12, Z3 + 2.2, 2.2, 24.24, Z3 + 2.28,
        coll=False)
    for i in range(6):
        box("metal_black", -1.9 + i * .76, 24.10, Z3 + .1,
            -1.86 + i * .76, 24.22, Z3 + 2.2, coll=False)
    # coroamento verde: a estátua fica acima do casario, num mirante de pedra
    box("dirt", -15.0, 79.0, Z3 + 24.0, 15.0, 87.0, Z3 + 24.6,
        coll=False, tile=3.0)
    box("mountain", -15.0, 79.0, Z3 + 24.60, 15.0, 87.0, Z3 + 24.68,
        coll=False, tile=4.0)
    box("foliage_light", -15.0, 79.0, Z3 + 24.60, 15.0, 87.0,
        Z3 + 24.66, coll=False, tile=3.0)
    box("rock_dark", -3.2, 82.0, Z3 + 24.6, 3.2, 85.2, Z3 + 25.2,
        coll=False)
    box("rock", -2.0, 83.0, Z3 + 25.2, 2.0, 84.6, Z3 + 26.0,
        coll=False)
    M.place("christ", 0.0, 83.8, Z3 + 26.0, yaw=math.pi, collide=False,
            scale=.30)
    for i in range(120):
        P.grass(r.uniform(-14.5, 14.5), r.uniform(79.4, 86.6),
                Z3 + 24.70, size=r.uniform(.5, 1.1), seed=1500 + i)
    for i in range(24):
        P.bush(r.uniform(-14.0, 14.0), r.uniform(79.5, 86.4),
               Z3 + 24.70, size=r.uniform(.7, 1.6), seed=1650 + i)
    for (x, y, sd) in [(-12.0, 83.0, 85), (11.5, 82.0, 86),
                       (-6.5, 85.5, 87), (6.0, 85.0, 88),
                       (-13.5, 80.5, 89), (13.0, 80.0, 90)]:
        P.mango(x, y, Z3 + 24.70, h=5.0, seed=sd, size=.9)
    # cerca baixa no mirante do Cristo
    for x in range(-8, 9, 2):
        box("metal_black", x, 86.7, Z3 + 24.1, x + .04, 86.8,
            Z3 + 25.1, coll=False)



# ------------------------------------------------------------------ fundo
def backdrop():
    r = random.Random(4242)
    # serra leste colada na rua (referência sug_0055), em duas camadas
    P.mountain_side(68, -4, 0, 150, 30, 48, seed=31, mat="mountain_east")
    P.mountain_trees(68, -4, 0, 150, 30, 48, n=76, seed=31, size=1.05)
    P.mountain_side(100, -4, 0, 170, 40, 70, seed=34, mat="mountain_far")
    P.mountain_trees(100, -4, 0, 170, 40, 70, n=68, seed=34, size=1.25)
    # serra norte atrás do Cristo
    P.mountain(0, 76, 0, 240, 32, 70, seed=32, mat="mountain")
    # serra noroeste distante
    P.mountain(-108, 42, 0, 150, 26, 62, seed=33, mat="mountain_far")
    # casario no pé da serra leste
    for i in range(24):
        x = 46.0 + (i % 4) * 3.2 + r.uniform(-1.0, 1.0)
        y = -34.0 + (i // 4) * 10.0 + r.uniform(-2.0, 2.0)
        P.background_house(x, y, 0.0, r.uniform(3.0, 4.8),
                           r.uniform(3.0, 4.4), r.uniform(2.6, 5.0),
                           seed=5000 + i, mat=mat_pick(r),
                           yaw=r.choice([0.0, math.pi / 2]),
                           detail=(i % 3 == 0))
        if i % 2 == 0:
            P.bush(x + r.uniform(-2, 2), y + r.uniform(-2, 2), .05,
                   size=r.uniform(.5, 1.0), seed=5100 + i)
    # encosta leste logo abaixo do mirante: telhados que a vista enquadra
    for i in range(42):
        row, col = divmod(i, 7)
        x = 33.6 + col * 2.0 + r.uniform(-.55, .55)
        y = -12.5 + row * 6.5 + r.uniform(-1.6, 1.6)
        w = r.uniform(2.4, 3.8)
        d = r.uniform(2.4, 3.6)
        h = r.uniform(2.6, 7.2)
        P.background_house(x, y, 0.0, w, d, h, seed=6000 + i,
                           mat=mat_pick(r),
                           yaw=r.choice([0.0, math.pi / 2]),
                           detail=(i % 5 == 0))
        if i % 2 == 0:
            P.bush(x + r.uniform(-1.8, 1.8), y + r.uniform(-1.8, 1.8),
                   .02, size=r.uniform(.4, .9), seed=6100 + i)
    # prédios altos brancos no fundo sul (contraste cidade x favela)
    P.highrise(-38, -46, 0.0, 10.0, 10.0, 30.0, seed=61,
               facade="plaster_white")
    P.highrise(36, -49, 0.0, 9.0, 9.0, 26.0, seed=62,
               facade="plaster_white")
    # quarteirões ao sul do pátio
    for row, y in enumerate((-52.0, -62.0)):
        x = -92.0
        while x < 92.0:
            if r.random() < .12:
                x += r.uniform(4.0, 7.0)
                continue
            P.background_house(x + r.uniform(-1.0, 1.0),
                               y + r.uniform(-2.0, 2.0), 0.0,
                               r.uniform(4.4, 7.2), r.uniform(4.0, 6.0),
                               r.uniform(3.0, 9.0), seed=r.randrange(100000),
                               mat=mat_pick(r),
                               yaw=r.choice([0.0, math.pi / 2]),
                               detail=False)
            x += r.uniform(7.0, 10.0)
    # fileiras laterais leste/oeste
    for side in (-1, 1):
        for col, xx in enumerate((52.0, 64.0, 78.0)):
            y = -40.0
            while y < 34.0:
                if abs(y + 12.0) < 9.0:
                    y += r.uniform(4.0, 7.0)
                    continue
                P.background_house(side * (xx + r.uniform(-1.2, 1.2)),
                                   y + r.uniform(-1.0, 1.0), 0.0,
                                   r.uniform(4.4, 7.0), r.uniform(4.0, 6.0),
                                   r.uniform(3.0, 8.0),
                                   seed=r.randrange(100000), mat=mat_pick(r),
                                   yaw=math.pi / 2, detail=False)
                y += r.uniform(7.0, 10.0)
    # rua de trás e fios
    box("asphalt", -92, -44.2, -.04, 92, -40.8, -.01, coll=False, tile=4.0)
    for x in (-70, -30, 10, 50, 86):
        P.pole(x, -45.0, .02, h=7.2, seed=int(abs(x)) + 200)
    P.wire((-70, -45.0, 6.9), (86, -45.0, 6.7), sag=1.2)
    # limites invisíveis (núcleo jogável)
    core.add_coll(BOUND_X0 - .8, BOUND_Y0, 0, BOUND_X0, BOUND_Y1, 10, "wall")
    core.add_coll(BOUND_X1, BOUND_Y0, 0, BOUND_X1 + .8, BOUND_Y1, 10, "wall")
    core.add_coll(BOUND_X0, BOUND_Y0 - .8, 0, BOUND_X1, BOUND_Y0, 10, "wall")
    core.add_coll(BOUND_X0, BOUND_Y1, 0, BOUND_X1, BOUND_Y1 + .8, 10, "wall")
    # chão do vale fora das plataformas
    core.add_coll(BOUND_X0, BOUND_Y0, -.4, BOUND_X1, BOUND_Y1, 0.0, "floor")


# ------------------------------------------------------------------ props de rua/beco
def street_props():
    # carros velhos estacionados PARALELOS à guia, como em sug_0055: assim
    # a calçada norte fica livre para o site A e para a escada A, e o carro
    # ainda serve de cobertura para quem vem do pátio dos atacantes.
    M.place("uno", -14.0, -18.35, .02, math.pi / 2 + .02)
    M.place("kombi", 18.2, -18.30, .02, math.pi / 2 - .02)
    M.place("fusca", -4.6, -22.65, .02, -math.pi / 2 - .02)
    M.place("chevette", 27.0, -22.75, .02, -math.pi / 2 + .02)
    M.place("cb750", -30.0, -18.2, .02, math.pi / 2 + .05)
    # cobertura do site A (largo da rua): fusca encostado na guia norte, a
    # oeste da loja, para não fechar a vitrine nem a passagem da calçada
    M.place("fusca", -0.5, -18.25, .02, math.pi / 2 + .015)
    # postes e fios da rua
    poles = [(-42, -16.2), (-30, -16.2), (-18, -16.2), (-6, -16.2),
             (13.4, -16.2), (18, -16.2), (30, -16.2), (42, -16.2)]
    for i, (x, y) in enumerate(poles):
        P.pole(x, y, WALK_Z, h=7.8 + (i % 2) * .5, seed=30 + i)
    for i in range(len(poles) - 1):
        a, b = poles[i], poles[i + 1]
        for dz, dx, sag in [(0, 0, .55), (.22, .12, .7), (-.28, -.1, .85)]:
            P.wire((a[0] + dx, a[1], WALK_Z + 7.2 + dz),
                   (b[0] + dx, b[1], WALK_Z + 7.0 + dz), sag=sag)
    for (x, y) in poles[::2]:
        P.wire((x, y, WALK_Z + 6.9), (x + rnd_uniform(-1.5, 1.5),
                                      SOUTH_FACE - .2, WALK_Z + 5.2), sag=.7)
        P.wire((x, y, WALK_Z + 6.6), (x + rnd_uniform(-1.2, 1.2),
                                      ROW0_FACE - .3, WALK_Z + 4.4), sag=.55)
    # fios cruzando a rua
    for x in (-36, -24, -12, 0, 12, 24, 36):
        P.wire((x, STREET_Y1, WALK_Z + 6.6), (x + 1.4, STREET_Y0, WALK_Z + 5.8),
               sag=.8)
    # entulho e vida na calçada sul
    P.dumpster(-9.0, -24.9, WALK_Z, yaw=.03, color="paint_orange", seed=12)
    P.dumpster(22.0, -24.8, WALK_Z, yaw=-.04, color="paint_green", seed=13)
    P.dumpster(1.0, -16.1, WALK_Z, yaw=.02, color="paint_blue", seed=14)
    for (x, y, n, s) in [(-26, -24.9, 3, 31), (12, -24.8, 2, 32),
                         (-4, -16.0, 2, 33), (34, -16.0, 2, 34),
                         (6.5, -16.0, 2, 35)]:
        P.tire_stack(x, y, WALK_Z, n=n, seed=s)
    for (x, y) in [(-33, -24.9), (8, -24.8), (26, -16.0)]:
        P.trash(x, y, WALK_Z, seed=int(abs(x)))
    for (x, y, s) in [(-22, -24.7, .5), (3, -24.8, .45), (15, -16.0, .4)]:
        H.potted(Xf(0, 0, 0), x, y, WALK_Z, size=s, seed=int(abs(x) + 9))
    # barraca de frutas e mesa de bar na calçada
    box("wood", -24.0, -24.9, WALK_Z, -21.0, -24.1, WALK_Z + .78,
        tag="wood")
    for i in range(3):
        B.add_cylinder(MATS["paint_orange" if i % 2 else "paint_yellow"],
                       -23.4 + i * .7, -24.5, WALK_Z + .78,
                       WALK_Z + .90, .12, seg=7)
    H.table(Xf(0, 0, 0), -18.5, -24.7, WALK_Z, w=.8, d=.6, h=.72)
    # vegetação da rua
    for (x, y, h, sd) in [(-40, -24.6, 6.0, 201), (40, -24.6, 5.6, 202),
                          (-8, -25.2, 4.8, 203)]:
        P.mango(x, y, WALK_Z, h=h, seed=sd, size=1.0)
    for (x, y) in [(-28, -25.0), (-16, -25.0), (10, -25.0), (30, -25.0)]:
        P.bush(x, y, WALK_Z, size=.55, seed=int(abs(x) + 8))
    # beco 1: varais, postes, lixo
    for (x0, x1, y) in [(-27, -21, -8.4), (-14, -8, -9.2), (-2, 4, -8.1),
                        (11, 17, -8.8), (20, 25, -9.0)]:
        H.clothesline(Xf(0, 0, 0), x0, y, x1, y, Z1, pole_h=2.55)
    for (x, y, s) in [(-28, -9.8, 60), (-15, -9.6, 61), (3, -9.8, 62),
                      (18, -9.7, 63), (26, -9.9, 64)]:
        P.trash(x, y, Z1, seed=s)
    for (x, y) in [(-26, -8.0), (-12, -8.6), (1, -8.2), (14, -8.4),
                   (24, -8.8)]:
        H.potted(Xf(0, 0, 0), x, y, Z1, size=.5, seed=int(abs(x) + 20))
    # beco 2
    for (x0, x1, y) in [(-28, -22, -2.8), (-18, -11, -3.4), (-2, 5, -2.9),
                        (8, 15, -3.2), (19, 25, -3.0)]:
        H.clothesline(Xf(0, 0, 0), x0, y, x1, y, Z2, pole_h=2.55)
    for (x, y) in [(-29, -1.2), (-14, -1.0), (0, -1.3), (16, -1.1),
                   (26, -1.2)]:
        P.bush(x, y, Z2, size=.55, seed=int(abs(x) + 30))
    for (x, y, n) in [(-24, -1.4, 2), (-6, -1.5, 3), (13, -1.3, 2),
                      (23, -1.2, 2)]:
        P.tire_stack(x, y, Z2, n=n, seed=int(abs(x) + 40))
    # postes e fios dos becos, subindo a encosta
    for (x, y, z, sd) in [(-30, -9.0, Z1, 50), (14, -9.0, Z1, 51),
                          (-30, -3.0, Z2, 52), (14, -3.0, Z2, 53),
                          (-28, 6.0, Z3, 54), (20, 6.0, Z3, 55)]:
        P.pole(x, y, z, h=7.0, seed=sd)
    P.wire((-30, -9.0, Z1 + 6.4), (-30, -3.0, Z2 + 6.4), sag=.7)
    P.wire((14, -9.0, Z1 + 6.4), (14, -3.0, Z2 + 6.4), sag=.7)
    P.wire((-30, -3.0, Z2 + 6.4), (-28, 6.0, Z3 + 6.4), sag=.7)
    P.wire((14, -3.0, Z2 + 6.4), (20, 6.0, Z3 + 6.4), sag=.7)
    P.wire((-30, -9.0, Z1 + 6.0), (14, -9.0, Z1 + 6.0), sag=1.4)
    P.wire((-30, -3.0, Z2 + 6.0), (14, -3.0, Z2 + 6.0), sag=1.4)
    # caixas d'água e barracos visíveis nas lajes
    for (x, y, z, s) in [(-16.0, -12.6, Z1, 550), (20.0, -12.2, Z1, 551),
                         (13.0, -4.5, Z2, 552), (-20.0, 4.8, Z3, 553)]:
        cyl("water_tank", x, y, z, z + 1.1, .45, seg=10, coll=True,
            tag="metal")
    # varais pendurados nas fachadas da rua
    for (x0, x1, y, z) in [(-36, -32, -15.3, 2.9), (-12, -8, -15.3, 3.0),
                           (6, 10, -15.3, 2.8), (26, 30, -15.3, 3.1)]:
        P.wire((x0, y, z + .4), (x1, y, z + .35), sag=.15)
        for i in range(3):
            box("cloth_white" if i % 2 else "cloth_blue",
                x0 + (x1 - x0) * (i + .5) / 3 - .18, y + .01, z - .2,
                x0 + (x1 - x0) * (i + .5) / 3 + .18, y + .03, z + .3,
                coll=False)
    # sacos de lixo e entulho no beco
    P.trash(4.0, -9.6, Z1, seed=88)
    P.crate(-11.0, -9.3, Z1, size=.42, mat="wood", rot=.2)
    P.crate(7.0, -2.9, Z2, size=.4, mat="wood", rot=-.15)
    P.trash(-5.0, -2.6, Z2, seed=89)


def rnd_uniform(a, b):
    return R.uniform(a, b)


# ------------------------------------------------------------------ build
def build_geometry():
    ground()
    terraces()
    stairs()
    houses()
    plaza()
    morro()
    street_props()
    backdrop()


def export_all():
    os.makedirs(core.OUTDIR, exist_ok=True)
    core.export_colliders(os.path.join(core.OUTDIR, "colliders_v2.json"),
                          {"minX": -100, "maxX": 100, "minZ": -70,
                           "maxZ": 85})
    core.export_glb(os.path.join(core.OUTDIR, "favela_v2.glb"))
    import json
    with open(os.path.join(core.OUTDIR, "houses_v2.json"), "w",
              encoding="utf-8") as f:
        json.dump(H.HOUSES, f, ensure_ascii=False, indent=1)
    with open(os.path.join(core.OUTDIR, "stats_v2.json"), "w",
              encoding="utf-8") as f:
        json.dump({"stats": STATS, "houses": len(H.HOUSES),
                   "colliders": len(core.COLL),
                   "materials": sorted(MATS.keys())}, f,
                  ensure_ascii=False, indent=1)


def build(save=True, render=False):
    core.reset()
    core.init_materials()
    M.prepare()
    build_geometry()
    B.flush()
    M.finalize()
    print("STATS", STATS, "casas", len(H.HOUSES), "colliders", len(core.COLL))
    export_all()
    if save:
        # mundo/luz/câmera: reutiliza o setup do build K (o sol e o céu são os
        # mesmos; as luzes de preenchimento antigas são reposicionadas depois)
        import build_map as BM
        BM.setup_world()
        cam = BM.add_camera("cam_v2", (-6.0, -19.5, 2.2), (8.0, 10.0, 6.0), 32)
        bpy.context.scene.camera = cam
        bpy.ops.wm.save_as_mainfile(
            filepath=os.path.join(core.RENDERS, "favela_v2.blend"))
    if render:
        render_quick()
    print("OK V2")


def render_quick():
    """Quatro vistas de conferência (rápidas) em renders/favela/v2_*.png."""
    scene = bpy.context.scene
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.resolution_percentage = 60
    try:
        scene.eevee.taa_render_samples = 24
    except Exception:
        pass
    views = [
        ("v2_rua", (-30.0, -20.5, 1.8), (24.0, -12.0, 7.0), 30),
        ("v2_escada", (8.6, -16.0, 1.7), (8.6, 2.0, 9.5), 28),
        ("v2_beco", (-28.0, -9.2, 4.3), (28.0, -8.0, 6.0), 26),
        ("v2_praca", (16.0, 11.0, 11.0), (-6.0, 22.0, 11.0), 28),
        ("v2_cristo", (0.0, 9.0, 10.9), (0.0, 84.0, 30.0), 38),
        ("v2_aereo", (-18.0, -30.0, 34.0), (4.0, 18.0, 8.0), 30),
    ]
    import build_map as BM
    for (name, loc, tgt, lens) in views:
        cam = BM.add_camera("cam_" + name, loc, tgt, lens)
        scene.camera = cam
        scene.render.filepath = os.path.join(core.RENDERS, name + ".png")
        bpy.ops.render.render(write_still=True)
        print("render", scene.render.filepath)


if __name__ == "__main__":
    build(render=bool(os.environ.get("FAVELA_RENDER")))
