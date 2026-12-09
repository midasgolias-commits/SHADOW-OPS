"""Props, vegetação, carros, fios e cenário de fundo do mapa FAVELA."""
import math
import random
from core import (B, MATS, MAT_TILE, Xf, add_coll, STATS,
                  brick_patch_x)


# ------------------------------------------------------------------ vegetação
def palm(x, y, z, h=8.0, seed=0, crown=1.0, lod=0):
    rnd = random.Random(seed)
    n = 7 if lod == 0 else 5
    px, py = x, y
    for i in range(n):
        t = i / n
        nx = x + math.sin(t * 3.0 + seed) * 0.55 * t
        ny = y + math.cos(t * 2.0 + seed) * 0.25 * t
        z0 = z + h * t
        z1 = z + h * (t + 1 / n)
        r0 = 0.20 * (1 - 0.55 * t)
        r1 = 0.20 * (1 - 0.55 * (t + 1 / n))
        B.add_cylinder(MATS["trunk_palm"], nx, ny, z0, z1, r0,
                       seg=6 if lod else 8, coll=False, r_top=r1)
    tx, ty = x + math.sin(3.0 + seed) * 0.55, y + math.cos(2.0 + seed) * 0.25
    top = z + h
    mat = MATS["leaf_palm"] if "leaf_palm" in MATS else MATS["foliage"]
    # núcleo da coroa (esconde o céu entre as folhas)
    B.add_cylinder(MATS["foliage"], tx, ty, top - .18, top + .20,
                   .26 * crown, seg=6 if lod else 8, coll=False,
                   r_top=.10 * crown)
    # folhas: 18 na coroa + 10 caídas; cada folha tem dois segmentos e
    # curva para baixo, senão a copa lê como estrela de lâminas retas
    nf = 28 if lod == 0 else 18
    for i in range(nf):
        a = 2 * math.pi * i / nf + rnd.uniform(-.10, .10)
        if i < int(nf * .64):
            pitch = rnd.uniform(0.05, 0.45)
            ln = rnd.uniform(2.0, 2.9) * crown
        else:
            pitch = rnd.uniform(0.60, 0.95)
            ln = rnd.uniform(1.6, 2.4) * crown
        wd = ln * 0.40
        dx, dy = math.cos(a), math.sin(a)
        # perpendicular horizontal, com rolagem em torno do eixo da folha
        pxv, pyv = -dy, dx
        roll = rnd.uniform(-.55, .55)
        cr, sr = math.cos(roll), math.sin(roll)
        wx, wy, wz = pxv * cr, pyv * cr, sr
        # meio e ponta com pitch maior = folha arqueada
        pm = min(1.10, pitch + .20)
        pt = min(1.35, pitch + .55)
        lm = ln * .55
        mx = tx + dx * lm * math.cos(pm)
        my = ty + dy * lm * math.cos(pm)
        mz = top - lm * math.sin(pm)
        ex = tx + dx * ln * math.cos(pt)
        ey = ty + dy * ln * math.cos(pt)
        ez = top - ln * math.sin(pt)
        hb, hm, ht = wd * .10, wd * .50, wd * .07
        B.add_quad(mat, [(tx - wx * hb, ty - wy * hb, top - wz * hb),
                         (tx + wx * hb, ty + wy * hb, top + wz * hb),
                         (mx + wx * hm, my + wy * hm, mz + wz * hm),
                         (mx - wx * hm, my - wy * hm, mz - wz * hm)],
                   [(0, 0), (1, 0), (1, .55), (0, .55)])
        B.add_quad(mat, [(mx - wx * hm, my - wy * hm, mz - wz * hm),
                         (mx + wx * hm, my + wy * hm, mz + wz * hm),
                         (ex + wx * ht, ey + wy * ht, ez + wz * ht),
                         (ex - wx * ht, ey - wy * ht, ez - wz * ht)],
                   [(0, .45), (1, .45), (1, 1), (0, 1)])
    # cocos
    for i in range(3 if lod == 0 else 2):
        a = rnd.uniform(0, 6.28)
        B.add_cylinder(MATS["trunk"], tx + math.cos(a) * .35, ty + math.sin(a) * .35,
                       top - .35, top - .15, .12, seg=5 if lod else 7,
                       coll=False)


def banana(x, y, z, h=2.6, seed=0, leaf=1.0, lod=0):
    """Bananeira com folhas curvas em três segmentos (menos 'placa verde')."""
    rnd = random.Random(seed)
    B.add_cylinder(MATS["trunk"], x, y, z, z + h * .55, .12,
                   seg=5 if lod else 7, coll=False, r_top=.08)
    top = z + h * .55
    mat = MATS["leaf_banana"] if "leaf_banana" in MATS else MATS["foliage"]
    for i in range(7 if lod == 0 else 5):
        a = 2 * math.pi * i / (7 if lod == 0 else 5) + rnd.uniform(-.22, .22)
        pitch = rnd.uniform(.20, .55)
        ln = rnd.uniform(1.15, 1.75) * leaf
        wd = ln * .34
        dx, dy = math.cos(a), math.sin(a)
        pxv, pyv = -dy, dx
        prev = None
        for j, t in enumerate((0.0, .38, .72, 1.0)):
            rr = ln * t * math.cos(pitch)
            zz = top + .45 - ln * (math.sin(pitch) * t + .30 * t * t)
            cx, cy = x + dx * rr, y + dy * rr
            half = .055 if j == 0 else wd * (1 - .55 * t) * .5
            left = (cx - pxv * half, cy - pyv * half, zz)
            right = (cx + pxv * half, cy + pyv * half, zz)
            if prev:
                B.add_quad(mat, [prev[0], prev[1], right, left],
                           [(0, 0), (1, 0), (1, 1), (0, 1)])
            prev = (left, right)
    # cacho
    B.add_cylinder(MATS["paint_green"], x + .15, y, top + .35, top + .55,
                   .12, seg=6, coll=False)


def mango(x, y, z, h=5.5, seed=0, size=1.0, lod=0, coll=True):
    rnd = random.Random(seed)
    B.add_cylinder(MATS["trunk"], x, y, z, z + h * .55, .28,
                   seg=6 if lod else 8, coll=False, r_top=.18)
    top = z + h * .55
    # galhos
    for i in range(5 if lod == 0 else 3):
        a = rnd.uniform(0, 6.28)
        ln = rnd.uniform(1.0, 2.0)
        ex, ey, ez = x + math.cos(a) * ln, y + math.sin(a) * ln, top + rnd.uniform(.4, 1.2)
        B.add_tube(MATS["trunk"], [(x, y, top), (x + math.cos(a)*ln*.5, y + math.sin(a)*ln*.5, top + .5), (ex, ey, ez)],
                   radius=.10, sides=4 if lod else 5)
    # copa: núcleo verde escuro + cartões de folhas menores e mais densos
    mat = MATS["leaf_broad"] if "leaf_broad" in MATS else MATS["foliage"]
    # cone invertido: base pequena embaixo (não vira "chapéu de guarda-sol")
    B.add_cylinder(MATS["foliage"], x, y, top + .70, top + 1.70, .30,
                   seg=8 if lod else 10, coll=False, r_top=1.40 * size)
    for i in range(34 if lod == 0 else 22):
        cx = x + rnd.uniform(-h * .40, h * .40) * size
        cy = y + rnd.uniform(-h * .40, h * .40) * size
        cz = top + rnd.uniform(.15, h * .50)
        s = rnd.uniform(1.0, 1.8) * size
        yaw = rnd.uniform(0, 6.28)
        tilt = rnd.uniform(-.85, .85)
        nx, ny = math.cos(yaw), math.sin(yaw)
        ux, uy = -ny, nx
        # eixo "vertical" do cartão inclinado
        vx = -nx * math.sin(tilt)
        vy = -ny * math.sin(tilt)
        vz = math.cos(tilt)
        for (ax, ay) in ((ux, uy), (nx, ny)):
            p0 = (cx - ax * s / 2 - vx * s / 2, cy - ay * s / 2 - vy * s / 2,
                  cz - vz * s / 2)
            p1 = (cx + ax * s / 2 - vx * s / 2, cy + ay * s / 2 - vy * s / 2,
                  cz - vz * s / 2)
            p2 = (cx + ax * s / 2 + vx * s / 2, cy + ay * s / 2 + vy * s / 2,
                  cz + vz * s / 2)
            p3 = (cx - ax * s / 2 + vx * s / 2, cy - ay * s / 2 + vy * s / 2,
                  cz + vz * s / 2)
            B.add_quad(mat, [p0, p1, p2, p3],
                       [(0, 0), (1.4, 0), (1.4, 1.4), (0, 1.4)])
    # tronco colisão
    if coll:
        add_coll(x - .3, y - .3, z, x + .3, y + .3, z + h * .55, "wood")


def bush(x, y, z, size=1.0, seed=0):
    rnd = random.Random(seed)
    for i in range(3):
        a = rnd.uniform(0, 6.28)
        s = size * rnd.uniform(.7, 1.2)
        ux, uy = math.cos(a), math.sin(a)
        nx, ny = -uy, ux
        p0 = (x - ux*s/2, y - uy*s/2, z)
        p1 = (x + ux*s/2, y + uy*s/2, z)
        p2 = (x + ux*s/2, y + uy*s/2, z + s)
        p3 = (x - ux*s/2, y - uy*s/2, z + s)
        B.add_quad(MATS["leaf_broad"], [p0, p1, p2, p3], [(0, 0), (1, 0), (1, 1), (0, 1)])
        p0 = (x - nx*s/2, y - ny*s/2, z)
        p1 = (x + nx*s/2, y + ny*s/2, z)
        p2 = (x + nx*s/2, y + ny*s/2, z + s)
        p3 = (x - nx*s/2, y - ny*s/2, z + s)
        B.add_quad(MATS["leaf_broad"], [p0, p1, p2, p3], [(0, 0), (1, 0), (1, 1), (0, 1)])


def grass(x, y, z, size=0.8, seed=0):
    rnd = random.Random(seed)
    for i in range(2):
        a = rnd.uniform(0, 6.28)
        s = size * rnd.uniform(.7, 1.2)
        ux, uy = math.cos(a), math.sin(a)
        p0 = (x - ux*s/2, y - uy*s/2, z)
        p1 = (x + ux*s/2, y + uy*s/2, z)
        p2 = (x + ux*s/2, y + uy*s/2, z + s)
        p3 = (x - ux*s/2, y - uy*s/2, z + s)
        B.add_quad(MATS["grass_tuft"], [p0, p1, p2, p3], [(0, 0), (1, 0), (1, 1), (0, 1)])


def rock_outcrop(x0, x1, y0, y1, z0, z1, seed=0, mat="rock", flat=None):
    """Afloramento rochoso facetado, com colisão em caixa.

    flat: lado que fica reto/vertical para receber grafite ("x0", "x1",
    "y0" ou "y1"); os outros lados e o topo são irregulares.
    """
    rnd = random.Random(seed)
    n = 9
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    rx, ry = (x1 - x0) / 2, (y1 - y0) / 2
    bot, top = [], []
    for i in range(n):
        a = 2 * math.pi * i / n + rnd.uniform(-.07, .07)
        rr = rnd.uniform(.84, 1.0)
        bx = cx + math.cos(a) * rx * rr
        by = cy + math.sin(a) * ry * rr
        tr = rnd.uniform(.55, .86)
        tx = cx + math.cos(a) * rx * tr + rnd.uniform(-.08, .08)
        ty = cy + math.sin(a) * ry * tr + rnd.uniform(-.08, .08)
        tz = z1 - rnd.uniform(0, (z1 - z0) * .30)
        if flat == "x0":
            bx = max(bx, x0 + .006)
            tx = max(tx, x0 + .012)
        elif flat == "x1":
            bx = min(bx, x1 - .006)
            tx = min(tx, x1 - .012)
        elif flat == "y0":
            by = max(by, y0 + .006)
            ty = max(ty, y0 + .012)
        elif flat == "y1":
            by = min(by, y1 - .006)
            ty = min(ty, y1 - .012)
        bot.append((bx, by, z0))
        top.append((tx, ty, tz))
    t = MAT_TILE.get(mat, 2.6)
    per = 0.0
    for i in range(n):
        j = (i + 1) % n
        seg = math.hypot(bot[j][0] - bot[i][0], bot[j][1] - bot[i][1])
        B.add_quad(MATS[mat], [bot[i], bot[j], top[j], top[i]],
                   [(per / t, z0 / t), ((per + seg) / t, z0 / t),
                    ((per + seg) / t, z1 / t), (per / t, z1 / t)])
        per += seg
    tcx = sum(p[0] for p in top) / n
    tcy = sum(p[1] for p in top) / n
    tcz = sum(p[2] for p in top) / n
    for i in range(n):
        j = (i + 1) % n
        B.add_tri(MATS[mat], [(tcx, tcy, tcz), top[i], top[j]],
                  [(tcx / t, tcy / t), (top[i][0] / t, top[i][1] / t),
                   (top[j][0] / t, top[j][1] / t)])
    add_coll(x0, y0, z0, x1, y1, z1, "rock")


def potted_plant(x, y, z, size=0.6, seed=0):
    B.add_cylinder(MATS["paint_orange"], x, y, z, z + size * .55, size * .28, seg=8, coll=False,
                   r_top=size * .32)
    bush(x, y, z + size * .45, size * .9, seed)


# ------------------------------------------------------------------ carros
CAR_COLORS = ["paint_white", "metal_gray", "paint_red", "paint_blue", "paint_green",
              "paint_black", "paint_yellow"]


def car(x, y, z, yaw=0, kind="hatch", color=None, seed=0):
    rnd = random.Random(seed)
    xf = Xf(x, y, z, yaw)
    color = color or rnd.choice(CAR_COLORS)
    L = {"hatch": 3.8, "sedan": 4.5, "pickup": 4.9, "van": 4.7}[kind]
    W = 1.72
    body_h = .55 if kind != "van" else .9
    cab_h = .55 if kind != "van" else 1.0
    # rodas
    for sx in (-1, 1):
        for sy in (-1, 1):
            B.add_torus(MATS["rubber"], sx * (W/2 - .05), sy * (L/2 - .75), .33,
                        .30, .10, seg=10, sides=5, axis="x", xf=xf)
    # corpo
    B.add_box(MATS[color], -W/2, -L/2, .35, W/2, L/2, .35 + body_h,
              xf=xf, coll=True, tag="metal")
    # capô / porta-malas
    B.add_box(MATS[color], -W/2 + .05, -L/2 + .1, .35 + body_h, W/2 - .05, -L/2 + .9, .35 + body_h + .08,
              xf=xf, coll=False)
    if kind != "van":
        B.add_box(MATS[color], -W/2 + .08, -L/2 + 1.1, .35 + body_h, W/2 - .08, L/2 - .7, .35 + body_h + cab_h,
                  xf=xf, coll=True, tag="metal")
        # vidros
        B.add_box(MATS["glass_dark"], -W/2 + .02, -L/2 + 1.25, .35 + body_h + .12,
                  W/2 - .02, -L/2 + 1.35, .35 + body_h + cab_h - .06, xf=xf, coll=False)
        B.add_box(MATS["glass_dark"], -W/2 + .02, L/2 - .85, .35 + body_h + .12,
                  W/2 - .02, L/2 - .75, .35 + body_h + cab_h - .06, xf=xf, coll=False)
        B.add_box(MATS["glass_dark"], -W/2 + .02, -L/2 + 1.4, .35 + body_h + .12,
                  -W/2 + .06, L/2 - .8, .35 + body_h + cab_h - .06, xf=xf, coll=False)
        B.add_box(MATS["glass_dark"], W/2 - .06, -L/2 + 1.4, .35 + body_h + .12,
                  W/2 - .02, L/2 - .8, .35 + body_h + cab_h - .06, xf=xf, coll=False)
    else:
        B.add_box(MATS[color], -W/2 + .05, -L/2 + .3, .35 + body_h, W/2 - .05, L/2 - .3, .35 + body_h + cab_h,
                  xf=xf, coll=True, tag="metal")
        B.add_box(MATS["glass_dark"], -W/2 + .02, -L/2 + .45, .35 + body_h + .2,
                  W/2 - .02, -L/2 + .55, .35 + body_h + cab_h - .1, xf=xf, coll=False)
        B.add_box(MATS["glass_dark"], -W/2 + .02, L/2 - .55, .35 + body_h + .2,
                  W/2 - .02, L/2 - .45, .35 + body_h + cab_h - .1, xf=xf, coll=False)
        # faixa laranja da Kombi
        B.add_box(MATS["paint_orange"], -W/2 - .012, -L/2 + .32,
                  .35 + body_h * .42, W/2 + .012, L/2 - .32,
                  .35 + body_h * .42 + .17, xf=xf, coll=False)
    # para-choques e faróis
    B.add_box(MATS["chrome"], -W/2 - .03, -L/2 - .03, .38, W/2 + .03, -L/2 + .08, .55, xf=xf, coll=False)
    B.add_box(MATS["chrome"], -W/2 - .03, L/2 - .08, .38, W/2 + .03, L/2 + .03, .55, xf=xf, coll=False)
    for sx in (-1, 1):
        B.add_box(MATS["lamp_off"], sx * (W/2 - .35) - .12, -L/2 - .04, .55,
                  sx * (W/2 - .35) + .12, -L/2 + .01, .68, xf=xf, coll=False)
        B.add_box(MATS["paint_red"], sx * (W/2 - .35) - .12, L/2 - .01, .55,
                  sx * (W/2 - .35) + .12, L/2 + .04, .68, xf=xf, coll=False)
    # placa
    B.add_box(MATS["paint_white"], -.22, -L/2 - .05, .42, .22, -L/2 - .02, .55, xf=xf, coll=False)
    STATS["props"] += 1


def truck(x, y, z, yaw=0, color="olive", seed=0):
    """Caminhão militar de lona (estilo do vídeo SUG 3:24)."""
    xf = Xf(x, y, z, yaw)
    L, W = 5.7, 2.05
    # chassi
    B.add_box(MATS["metal_black"], -W / 2 + .08, -L / 2, .42,
              W / 2 - .08, L / 2, .62, xf=xf, coll=True, tag="metal")
    # cabine e capô
    B.add_box(MATS[color], -W / 2, -L / 2 + .1, .62, W / 2, -L / 2 + 1.85,
              1.78, xf=xf, coll=True, tag="metal")
    B.add_box(MATS[color], -W / 2 + .08, -L / 2 - .05, .62, W / 2 - .08,
              -L / 2 + .55, 1.28, xf=xf, coll=False)
    B.add_box(MATS["glass_dark"], -W / 2 + .02, -L / 2 + .95, 1.08,
              W / 2 - .02, -L / 2 + 1.05, 1.64, xf=xf, coll=False)
    for sx in (-1, 1):
        B.add_box(MATS["glass_dark"], sx * (W / 2) - .02,
                  -L / 2 + 1.08, 1.08, sx * (W / 2) + .02,
                  -L / 2 + 1.72, 1.60, xf=xf, coll=False)
    # caçamba e lona
    B.add_box(MATS[color], -W / 2, -L / 2 + 1.95, .62, W / 2, L / 2,
              1.55, xf=xf, coll=True, tag="metal")
    B.add_box(MATS["canvas_olive"], -W / 2 - .03, -L / 2 + 2.0, 1.55,
              W / 2 + .03, L / 2 - .05, 2.42, xf=xf, coll=True, tag="metal")
    for i in range(5):
        yy = -L / 2 + 2.1 + i * (L - 2.2) / 4
        B.add_box(MATS["canvas_olive"], -W / 2 - .05, yy - .02, 1.55,
                  W / 2 + .05, yy + .02, 2.42, xf=xf, coll=False)
    # rodas (3 eixos)
    for sx in (-1, 1):
        for yy in (-L / 2 + .95, .1, L / 2 - .95):
            B.add_torus(MATS["rubber"], sx * (W / 2 - .04), yy, .46,
                        .43, .14, seg=10, sides=5, axis="x", xf=xf)
    # para-choque, faróis e placa
    B.add_box(MATS["metal_gray"], -W / 2 - .04, -L / 2 - .06, .48,
              W / 2 + .04, -L / 2 + .04, .68, xf=xf, coll=False)
    for sx in (-1, 1):
        B.add_box(MATS["lamp_off"], sx * .62 - .10, -L / 2 - .07, .72,
                  sx * .62 + .10, -L / 2 - .01, .86, xf=xf, coll=False)
    B.add_box(MATS["paint_white"], -.22, -L / 2 - .08, .50,
              .22, -L / 2 - .03, .64, xf=xf, coll=False)
    STATS["props"] += 1


def motorbike(x, y, z, yaw=0, seed=0):
    xf = Xf(x, y, z, yaw)
    B.add_torus(MATS["rubber"], 0, -.65, .32, .30, .09, seg=10, sides=5, axis="x", xf=xf)
    B.add_torus(MATS["rubber"], 0, .65, .32, .30, .09, seg=10, sides=5, axis="x", xf=xf)
    B.add_box(MATS["metal_black"], -.12, -.55, .45, .12, .55, .75, xf=xf, coll=True, tag="metal")
    B.add_box(MATS["paint_red"], -.18, -.25, .72, .18, .25, .9, xf=xf, coll=False)
    B.add_box(MATS["metal_black"], -.22, .45, .75, .22, .6, .82, xf=xf, coll=False)
    B.add_cylinder(MATS["metal_gray"], 0, -.62, .75, .78, .02, seg=5, xf=xf, coll=False)
    B.add_box(MATS["lamp_off"], -.1, -.7, .7, .1, -.6, .8, xf=xf, coll=False)
    STATS["props"] += 1


# ------------------------------------------------------------------ objetos
def tire_stack(x, y, z, n=4, seed=0):
    """Pneu de verdade: banda cilíndrica com aro, não um toro (rosquinha)."""
    for i in range(n):
        zz = z + i * .21
        B.add_cylinder(MATS["rubber"], x, y, zz, zz + .19, .34, seg=14,
                       coll=False)
        B.add_cylinder(MATS["metal_black"], x, y, zz + .015, zz + .175, .165,
                       seg=10, coll=False)
        B.add_cylinder(MATS["metal_gray"], x, y, zz + .17, zz + .19, .06,
                       seg=8, coll=False)
    add_coll(x - .38, y - .38, z, x + .38, y + .38, z + n * .21, "rubber")
    STATS["props"] += 1


def crate(x, y, z, size=.6, mat="wood", rot=0):
    xf = Xf(x, y, z, rot)
    B.add_box(MATS[mat], -size/2, -size/2, 0, size/2, size/2, size,
              xf=xf, coll=True, tag="wood")
    # ripas
    for i in range(3):
        zz = size * (i + .5) / 3
        B.add_box(MATS["wood_dark"], -size/2 - .01, -size/2 - .01, zz - .02,
                  size/2 + .01, -size/2 + .005, zz + .02, xf=xf, coll=False)
        B.add_box(MATS["wood_dark"], -size/2 - .01, size/2 - .005, zz - .02,
                  size/2 + .01, size/2 + .01, zz + .02, xf=xf, coll=False)
    STATS["props"] += 1


def ball(x, y, z, r=.11, mat="paint_white"):
    """Bola de futebol barata: três faixas facetadas (48 tris)."""
    B.add_cylinder(MATS[mat], x, y, z, z + r * .75, r, seg=8,
                   r_top=r * .80, coll=False, caps=False)
    B.add_cylinder(MATS[mat], x, y, z + r * .75, z + r * 1.45, r * .80,
                   seg=8, r_top=r * .48, coll=False, caps=False)
    B.add_cylinder(MATS[mat], x, y, z + r * 1.45, z + r * 1.88, r * .48,
                   seg=8, r_top=.012, coll=False, caps=False)
    STATS["props"] += 1


def cone(x, y, z, h=.32, r=.10, mat="paint_orange"):
    """Cone de treino: base quadrada + corpo de 6 lados."""
    B.add_box(MATS[mat], x - r * 1.5, y - r * 1.5, z,
              x + r * 1.5, y + r * 1.5, z + .025, coll=False)
    B.add_cylinder(MATS[mat], x, y, z + .025, z + h, r, seg=6,
                   r_top=.012, coll=False)
    STATS["props"] += 1


def gas_bottle(x, y, z, color="paint_blue", seed=0):
    B.add_cylinder(MATS[color], x, y, z, z + .62, .18, seg=10, coll=True, tag="metal")
    B.add_cylinder(MATS["metal_gray"], x, y, z + .62, z + .72, .06, seg=6, coll=False)
    B.add_torus(MATS["metal_gray"], x, y, z + .69, .11, .02, seg=8, sides=4, axis="z", coll=False)
    STATS["props"] += 1


def trash(x, y, z, seed=0):
    rnd = random.Random(seed)
    for i in range(rnd.randint(1, 3)):
        cx = x + rnd.uniform(-.3, .3)
        cy = y + rnd.uniform(-.3, .3)
        r = rnd.uniform(.16, .28)
        h = rnd.uniform(.3, .55)
        # saco plástico: bojo largo, ombro e nó no topo (não um cone regular)
        B.add_cylinder(MATS["trash_bag"], cx, cy, z, z + h * .62, r,
                       seg=10, coll=False, r_top=r * .92)
        B.add_cylinder(MATS["trash_bag"], cx + rnd.uniform(-.02, .02),
                       cy + rnd.uniform(-.02, .02), z + h * .62, z + h * .84,
                       r * .88, seg=10, coll=False, r_top=r * .34)
        B.add_cylinder(MATS["trash_bag"], cx, cy, z + h * .84, z + h,
                       r * .22, seg=6, coll=False, r_top=r * .07)
    STATS["props"] += 1


def dumpster(x, y, z, yaw=0, color="paint_orange", seed=0):
    """Caçamba de lixo de rua (1,7 x 1,0 x 1,2 m)."""
    xf = Xf(x, y, z, yaw)
    w, d, h = 1.7, 1.0, 1.15
    B.add_box(MATS[color], -w / 2, -d / 2, .12, w / 2, d / 2, h, xf=xf,
              coll=True, tag="metal")
    B.add_box(MATS["paint_black"], -w / 2 - .02, -d / 2 - .02, h,
              w / 2 + .02, d / 2 + .02, h + .07, xf=xf, coll=False)
    B.add_box(MATS["paint_black"], -w / 2 + .05, -d / 2 + .12, h + .07,
              w / 2 - .05, d / 2 - .12, h + .10, xf=xf, coll=False)
    for sx in (-w / 2 + .16, w / 2 - .16):
        for sy in (-d / 2 + .18, d / 2 - .18):
            B.add_cylinder(MATS["paint_black"], sx, sy, 0, .14, .11, seg=8,
                           xf=xf, coll=False)
    B.add_box(MATS["paint_white"], -w / 2 - .012, -d / 2 - .012, .58,
              w / 2 + .012, d / 2 + .012, .66, xf=xf, coll=False)
    STATS["props"] += 1


def bar_set(x, y, z, seed=0):
    rnd = random.Random(seed)
    # mesa
    B.add_cylinder(MATS["paint_white"], x, y, z + .72, z + .77, .42, seg=10, coll=True, tag="wood")
    B.add_cylinder(MATS["metal_gray"], x, y, z, z + .72, .04, seg=6, coll=False)
    # cadeiras
    for i in range(3):
        a = 2 * math.pi * i / 3 + rnd.uniform(-.2, .2)
        cx, cy = x + math.cos(a) * .8, y + math.sin(a) * .8
        B.add_box(MATS["paint_white"], cx - .2, cy - .2, z + .42, cx + .2, cy + .2, z + .48,
                  coll=True, tag="wood")
        B.add_box(MATS["paint_white"], cx - .2, cy + .16, z + .48, cx + .2, cy + .2, z + .9,
                  coll=False)
        for dx in (-.15, .15):
            for dy in (-.15, .15):
                B.add_box(MATS["metal_gray"], cx + dx - .02, cy + dy - .02, z,
                          cx + dx + .02, cy + dy + .02, z + .42, coll=False)
    # guarda-sol
    B.add_cylinder(MATS["metal_gray"], x, y, z, z + 2.4, .04, seg=6, coll=False)
    B.add_cylinder(MATS["cloth_red"], x, y, z + 2.2, z + 2.45, 1.25, seg=12, coll=False,
                   r_top=.05)
    STATS["props"] += 1


def pole(x, y, z, h=7.5, seed=0, mat="pole_gray", r=.105):
    B.add_cylinder(MATS[mat], x, y, z, z + h, r, seg=8,
                   coll=True, tag="concrete", r_top=r * .67)
    B.add_box(MATS["metal_gray"], x - .55, y - .05, z + h - .55,
              x + .55, y + .05, z + h - .45, coll=False)
    for i in (-.38, 0, .38):
        B.add_cylinder(MATS["metal_white"], x + i, y, z + h - .45,
                       z + h - .32, .04, seg=6, coll=False)
    # transformador
    if seed % 3 == 0:
        B.add_cylinder(MATS["metal_gray"], x + .35, y + .2, z + h - 1.6, z + h - .7, .22, seg=10, coll=False)


def wire(a, b, sag=.5, seed=0):
    ax, ay, az = a
    bx, by, bz = b
    pts = []
    n = 7
    for i in range(n + 1):
        t = i / n
        x = ax + (bx - ax) * t
        y = ay + (by - ay) * t
        z = az + (bz - az) * t - sag * math.sin(math.pi * t)
        pts.append((x, y, z))
    B.add_tube(MATS["metal_black"], pts, radius=.02, sides=3)


# ------------------------------------------------------------------ praça / campinho
def fountain(x, y, z, r=2.0):
    """Fonte de praça: bacia octogonal, faixa de azulejo, coluna e três tigelas."""
    B.add_cylinder(MATS["concrete_light"], x, y, z, z + .16, r + .22, seg=18,
                   coll=True, tag="concrete")
    B.add_cylinder(MATS["tile_blue"], x, y, z + .16, z + .58, r + .06, seg=18,
                   coll=False)
    B.add_cylinder(MATS["concrete_light"], x, y, z + .58, z + .70, r + .14,
                   seg=18, coll=True, tag="concrete", caps=False)
    # água mais escura que o water_clear dos jatos: o disco claro refletia o
    # céu e virava uma tampa branca no meio da praça.
    B.add_cylinder(MATS["water"], x, y, z + .58, z + .64, r - .04,
                   seg=18, coll=False)
    # coluna central e TRÊS tigelas (a referência da praça tem fonte em
    # três níveis; antes eram duas tigelas baixas e um canopy parecia cobri-la)
    # pedestal largo na base: a coluna fina parecia um cano, não alvenaria
    B.add_cylinder(MATS["concrete_light"], x, y, z + .70, z + 1.02, .58,
                   seg=16, coll=True, tag="concrete", r_top=.48)
    B.add_cylinder(MATS["concrete_light"], x, y, z + 1.02, z + 2.62, .40,
                   seg=14, coll=True, tag="concrete", r_top=.30)
    for (zb, rr) in ((1.18, 1.02), (1.82, .76), (2.40, .50)):
        B.add_cylinder(MATS["concrete_light"], x, y, z + zb, z + zb + .21,
                       rr, seg=18, coll=False, r_top=rr * .70)
        B.add_cylinder(MATS["water"], x, y, z + zb + .21,
                       z + zb + .26, rr * .74, seg=18, coll=False)
        # sem os 8 "jatos" verticais por tigela: de longe eles liam como
        # postes segurando as tigelas (fonte-pagode), não como água caindo.
        # A cascata fica sugerida pela água no aro e pelo pedestal central.
    # coroamento e filetes no topo
    B.add_cylinder(MATS["concrete_light"], x, y, z + 2.62, z + 2.78, .30,
                   seg=12, coll=False, r_top=.18)
    for i in range(6):
        a = 2 * math.pi * i / 6
        B.add_cylinder(MATS["water_clear"], x + math.cos(a) * .07,
                       y + math.sin(a) * .07, z + 2.78, z + 3.02, .013,
                       seg=5, coll=False)
    STATS["props"] += 1


def goal(x, y, z, yaw=0):
    xf = Xf(x, y, z, yaw)
    W, H = 3.6, 2.2
    D = 1.45                      # fundo da rede
    for sx in (-1, 1):
        B.add_cylinder(MATS["paint_white"], sx * W/2, 0, 0, H, .06, seg=7,
                       xf=xf, coll=True, tag="metal")
    B.add_cylinder(MATS["paint_white"], 0, 0, H - .06, H, .06, seg=7, xf=xf,
                   coll=False)
    # travessas de apoio no chão (a rede é amarrada nelas)
    B.add_box(MATS["metal_white"], -W/2, D - .028, .02, W/2, D + .028, .05,
              xf=xf, coll=False)
    for sx in (-1, 1):
        B.add_tube(MATS["metal_white"],
                   [xf.p(sx * W/2, 0, .03), xf.p(sx * W/2, D * .55, .03),
                    xf.p(sx * W/2, D, .03)], radius=.025, sides=3)
    # malha de verdade: fios verticais/horizontais com caimento, sem leque
    nv, nh = 12, 6
    for i in range(nv + 1):
        xx = -W/2 + W * i / nv
        B.add_tube(MATS["metal_white"],
                   [xf.p(xx, 0, H),
                    xf.p(xx * .995, D * .54, H * .50 - .035),
                    xf.p(xx, D, .04)], radius=.010, sides=3)
    for j in range(1, nh + 1):
        zz = H * j / nh
        yy = D * (1.0 - zz / H)
        bulge = .055 * (1.0 - abs(zz / H - .5) * 1.4)
        B.add_tube(MATS["metal_white"],
                   [xf.p(-W/2, yy, zz),
                    xf.p(0, yy + bulge, zz - .015),
                    xf.p(W/2, yy, zz)], radius=.010, sides=3)
    # laterais da rede, para o gol não ser só uma cortina nas costas
    for sx in (-1, 1):
        x = sx * W/2
        B.add_tube(MATS["metal_white"],
                   [xf.p(x, 0, H), xf.p(x, D * .50, H * .52),
                    xf.p(x, D, .04)], radius=.010, sides=3)
        for k in range(1, 5):
            yy = D * k / 5.0
            zz = H * (1.0 - yy / D)
            B.add_tube(MATS["metal_white"],
                       [xf.p(x, yy, .04), xf.p(x, yy, zz)],
                       radius=.009, sides=3)
        for k in range(1, 3):
            zz = H * k / 3.0
            yy = D * (1.0 - zz / H)
            B.add_tube(MATS["metal_white"],
                       [xf.p(x, .0, zz), xf.p(x, yy, zz)],
                       radius=.009, sides=3)


def bench(x, y, z, yaw=0):
    xf = Xf(x, y, z, yaw)
    B.add_box(MATS["wood"], -.9, -.22, .42, .9, .22, .5, xf=xf, coll=True, tag="wood")
    B.add_box(MATS["wood"], -.9, .18, .5, .9, .22, .95, xf=xf, coll=False)
    for sx in (-.7, .7):
        B.add_box(MATS["metal_black"], sx - .04, -.18, 0, sx + .04, -.12, .42, xf=xf, coll=False)
        B.add_box(MATS["metal_black"], sx - .04, .12, 0, sx + .04, .18, .42, xf=xf, coll=False)


def sign(x, y, z, yaw, mat, w=2.4, h=.6):
    xf = Xf(x, y, z, yaw)
    B.add_quad(MATS[mat], [xf.p(-w/2, 0, 0), xf.p(w/2, 0, 0), xf.p(w/2, 0, h), xf.p(-w/2, 0, h)],
               [(0, 0), (1, 0), (1, 1), (0, 1)])
    # moldura atrás da lona (antes ficava na frente e escondia a placa)
    B.add_box(MATS["metal_gray"], -w/2 - .04, -.05, -.04, w/2 + .04, -.01, h + .04, xf=xf, coll=False)


# ------------------------------------------------------------------ fundo
def background_block(x, y, z, w, d, h, seed=0, mat=None, yaw=0, windows=True):
    """Casa de fundo LOD: corpo + laje + janelas em quad (≈25 tris).

    Para as encostas a 80–150 m, onde `background_house` (~100 tris) só
    aparecia como silhueta. Mantém cor, altura e telhado variados.
    """
    STATS["bg"] = STATS.get("bg", 0) + 1
    rnd = random.Random(seed)
    paints = ["plaster_white", "plaster_gray", "brick_red",
              "plaster_terracotta", "cinder_gray", "plaster_peach",
              "plaster_yellow", "plaster_pink", "plaster_teal",
              "plaster_blue", "plaster_green"]
    if mat is None or rnd.random() < .55:
        mat = rnd.choice(paints)
    xf = Xf(x, y, z, yaw)
    B.add_box(MATS[mat], -w/2, -d/2, 0, w/2, d/2, h, xf=xf,
              tile=MAT_TILE.get(mat, 3.0), coll=True, tag="plaster")
    # laje com parapeito fino: um quad escuro por cima e uma faixa clara
    B.add_quad(MATS["concrete"],
               [xf.p(-w/2-.05, -d/2-.05, h+.14),
                xf.p(w/2+.05, -d/2-.05, h+.14),
                xf.p(w/2+.05, d/2+.05, h+.14),
                xf.p(-w/2-.05, d/2+.05, h+.14)],
               [(0, 0), (1, 0), (1, 1), (0, 1)])
    # janelas: 1 por pavimento, na face -y (a que o mirante vê)
    if windows:
        floors = max(1, min(3, int(round(h / 2.8))))
        for f in range(floors):
            zz = f * (h / floors) + .80
            if zz + .8 > h - .1:
                continue
            ww = min(.72, w * .34)
            cx = rnd.uniform(-w/2 + ww, w/2 - ww)
            B.add_quad(MATS["window_atlas"],
                       [xf.p(cx - ww/2, -d/2 - .012, zz),
                        xf.p(cx + ww/2, -d/2 - .012, zz),
                        xf.p(cx + ww/2, -d/2 - .012, zz + .82),
                        xf.p(cx - ww/2, -d/2 - .012, zz + .82)],
                       [(.003, .503), (.497, .503), (.497, .997), (.003, .997)])
    # caixa d'água em 1/4 das casas (silhueta de favela)
    if rnd.random() < .26:
        B.add_cylinder(MATS[rnd.choice(["water_tank", "tank_black", "tank_white"])],
                       x + rnd.uniform(-w/3, w/3), y + rnd.uniform(-d/3, d/3),
                       h + .14, h + 1.30, rnd.uniform(.42, .56), seg=4, coll=False)


def background_house(x, y, z, w, d, h, seed=0, mat=None, yaw=0,
                     detail=True):
    """Casa de fundo barata, mas com fachada variada de verdade.

    20+ combinações: cor, altura, nº de janelas, varanda, escada externa,
    toldo, loja, telhado de laje/telha/zinco, tanque, barraco, varal, antena,
    ar-condicionado, grafite e manchas. Nada de fileira de caixas iguais.
    """
    STATS["bg"] = STATS.get("bg", 0) + 1
    rnd = random.Random(seed)
    # 70% terra/concreto, 30% cor: a favela real não é um condomínio pastel
    paints = ["plaster_white", "plaster_gray", "brick_red",
              "plaster_terracotta", "cinder_gray", "plaster_peach",
              "plaster_yellow", "plaster_pink", "plaster_teal",
              "plaster_blue", "plaster_green"]
    weights = [20, 14, 16, 12, 10, 8, 6, 5, 4, 3, 2]
    # 55% das casas ignoram a cor pedida: quebra a repetição das fileiras
    if mat is None or rnd.random() < .55:
        mat = rnd.choices(paints, weights=weights)[0]
    xf = Xf(x, y, z, yaw)
    # corpo (sem embasamento 3D: a faixa de umidade já vem na textura)
    B.add_box(MATS[mat], -w/2, -d/2, 0, w/2, d/2, h, xf=xf,
              tile=MAT_TILE.get(mat, 3.0), coll=True, tag="plaster")
    # ---- porta em decalque de atlas (folha + batentes + verga no mesmo quad)
    dx = rnd.uniform(-w/2 + .75, w/2 - .75)
    dmat = rnd.choice(["door_bg_1", "door_bg_2", "door_bg_3", "door_bg_4"])
    B.add_quad(MATS[dmat],
               [xf.p(dx - .55, -d/2 - .015, .02),
                xf.p(dx + .55, -d/2 - .015, .02),
                xf.p(dx + .55, -d/2 - .015, 2.16),
                xf.p(dx - .55, -d/2 - .015, 2.16)],
               [(0, 0), (1, 0), (1, 1), (0, 1)])
    if detail and rnd.random() < .34:
        aw = rnd.uniform(.75, 1.15)
        tarp = rnd.choice(["tarp_blue", "tarp_gray", "cloth_red",
                           "cloth_yellow", "roof_rust"])
        B.add_quad(MATS[tarp],
                   [xf.p(dx - .95, -d/2 - .02, 2.30),
                    xf.p(dx + .95, -d/2 - .02, 2.30),
                    xf.p(dx + .95, -d/2 - aw, 2.08),
                    xf.p(dx - .95, -d/2 - aw, 2.08)],
                   [(0, 0), (1, 0), (1, 1), (0, 1)])
        for ox in (-.88, .88):
            B.add_box(MATS["metal_gray"], dx + ox - .015, -d/2 - aw,
                      .0, dx + ox + .015, -d/2 - aw + .03, 2.08,
                      xf=xf, coll=False)
    # ---- reboco caído: tijolo exposto ao lado da porta (só nas casas próximas;
    # as de fundo ficam sem o remendo 3D para poupar triângulos)
    if detail and mat.startswith("plaster") and rnd.random() < .45:
        pw = rnd.uniform(.55, 1.15)
        ph = rnd.uniform(.38, .92)
        px = dx + (1.10 if dx < 0 else -1.10)
        px = max(-w/2 + .18 + pw/2, min(w/2 - .18 - pw/2, px))
        brick_patch_x(xf, -d/2, px - pw/2, px + pw/2,
                      .08, .08 + ph,
                      mat=rnd.choice(["brick_red", "brick_dark"]), out=-1,
                      lip_mat=mat)

    # ---- janelas com atlas (moldura/vidro/grade) e peitoril 3D
    def wq(cx, zz, ww, hh, kind):
        u0 = 0.0 if kind in (0, 2) else .5
        v0 = .5 if kind in (0, 1) else 0.0
        u0, v0 = u0 + .003, v0 + .003
        u1, v1 = u0 + .494, v0 + .494
        B.add_quad(MATS["window_atlas"],
                   [xf.p(cx - ww/2, -d/2 - .012, zz),
                    xf.p(cx + ww/2, -d/2 - .012, zz),
                    xf.p(cx + ww/2, -d/2 - .012, zz + hh),
                    xf.p(cx - ww/2, -d/2 - .012, zz + hh)],
                   [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
        # peitoril já vem pintado no atlas; não gasta caixa 3D
        if detail and rnd.random() < .22:
            B.add_quad(MATS[rnd.choice(["stain_dark", "stain_green"])],
                       [xf.p(cx - ww/2, -d/2 - .006, zz - .28),
                        xf.p(cx + ww/2, -d/2 - .006, zz - .28),
                        xf.p(cx + ww/2, -d/2 - .006, zz - .02),
                        xf.p(cx - ww/2, -d/2 - .006, zz - .02)],
                       [(0, 0), (1, 0), (1, 1), (0, 1)])

    floors = max(1, min(3, int(round(h / 2.8))))
    fh = h / floors
    for f in range(floors):
        zz = f * fh + .72
        if zz + .95 > h - .15:
            break
        nw = 1 if (not detail or w < 4.9) else 2
        for i in range(nw):
            cx = -w/2 + w * (i + .5) / nw
            if f == 0 and abs(cx - dx) < .95:
                # não põe janela em cima da porta
                cx = dx + (1.05 if dx < 0 else -1.05)
                if abs(cx) > w/2 - .45:
                    continue
            kind = 1 if rnd.random() < .46 else (
                2 if rnd.random() < .18 else (
                    3 if rnd.random() < .20 else 0))
            wq(cx, zz, rnd.uniform(.55, .78), rnd.uniform(.80, .98), kind)
    # ---- janelas laterais: o mirante enquadra as empenas de lado
    for side in (-1, 1):
        if rnd.random() < .55:
            wy = rnd.uniform(-d / 2 + .7, max(-d / 2 + .8, d / 2 - 1.25))
            wz = rnd.uniform(fh * .45, max(fh * .46, h - 1.2))
            ww, wh = rnd.uniform(.55, .78), rnd.uniform(.80, .95)
            x = side * (w / 2 + .012)
            pts = [xf.p(x, wy, wz), xf.p(x, wy + ww, wz),
                   xf.p(x, wy + ww, wz + wh), xf.p(x, wy, wz + wh)]
            if side < 0:
                pts = [pts[1], pts[0], pts[3], pts[2]]
            u0, v0 = .003, .503
            u1, v1 = u0 + .494, v0 + .494
            B.add_quad(MATS["window_atlas"], pts,
                       [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
            s0, s1 = sorted((side * (w / 2), side * (w / 2 + .13)))
            B.add_box(MATS["concrete_light"], s0, wy - .08, wz - .07,
                      s1, wy + ww + .08, wz, xf=xf, coll=False)
    # ---- varanda saliente
    if detail and floors > 1 and rnd.random() < .22:
        bw = min(w * .55, 2.5)
        bz = fh
        B.add_box(MATS["concrete_light"], -bw/2, -d/2 - .78, bz - .11,
                  bw/2, -d/2, bz, xf=xf, coll=False)
        for ox in (-bw/2 + .08, bw/2 - .08):
            B.add_box(MATS["metal_black"], ox - .025, -d/2 - .75, bz,
                      ox + .025, -d/2 - .70, bz + .92, xf=xf, coll=False)
        B.add_box(MATS["metal_black"], -bw/2, -d/2 - .77, bz + .90,
                  bw/2, -d/2 - .71, bz + .96, xf=xf, coll=False)
        B.add_box(MATS["metal_black"], -bw/2, -d/2 - .75, bz + .44,
                  bw/2, -d/2 - .71, bz + .48, xf=xf, coll=False)
    # ---- escada externa lateral (marco de favela)
    if detail and w > 4.6 and rnd.random() < .12:
        sx = w/2 + .28
        steps = 6
        for i in range(steps):
            B.add_box(MATS["concrete_light"], sx, -d/2 + .2 + i * .34,
                      .0, sx + .95, -d/2 + .54 + i * .34,
                      .30 + i * .30, xf=xf, coll=False)
        B.add_tube(MATS["metal_black"],
                   [xf.p(sx + .95, -d/2 + .1, 1.05),
                    xf.p(sx + .95, -d/2 + 1.1, 2.0),
                    xf.p(sx + .95, -d/2 + 2.2, 2.85)], radius=.022, sides=4)
    # ---- loja/bar em algumas casas de rua
    if detail and rnd.random() < .10:
        B.add_quad(MATS["glass_dark"],
                   [xf.p(-w/2 + .45, -d/2 - .014, .22),
                    xf.p(w/2 - .45, -d/2 - .014, .22),
                    xf.p(w/2 - .45, -d/2 - .014, 2.05),
                    xf.p(-w/2 + .45, -d/2 - .014, 2.05)],
                   [(0, 0), (1, 0), (1, 1), (0, 1)])
        sm = rnd.choice([m for m in ("sign_1", "sign_5", "sign_6", "sign_8",
                                     "sign_11", "sign_12") if m in MATS])
        B.add_quad(MATS[sm],
                   [xf.p(-w/2 + .55, -d/2 - .06, 2.12),
                    xf.p(w/2 - .55, -d/2 - .06, 2.12),
                    xf.p(w/2 - .55, -d/2 - .06, 2.58),
                    xf.p(-w/2 + .55, -d/2 - .06, 2.58)],
                   [(0, 0), (1, 0), (1, 1), (0, 1)])
    # ---- cobertura
    roof_kind = rnd.choices(["flat", "gable", "metal"],
                            weights=[.64, .14, .22])[0]
    rise = 0.0
    if roof_kind == "gable":
        roof = rnd.choice(["roof_tile", "roof_rust", "roof_red"])
        rise = min(1.25, w * .20)
        ov = .28
        B.add_quad(MATS[roof],
                   [xf.p(-w/2-ov, -d/2-ov, h), xf.p(w/2+ov, -d/2-ov, h),
                    xf.p(w/2+ov, 0, h+rise), xf.p(-w/2-ov, 0, h+rise)],
                   [(0, 0), (w/1.6, 0), (w/1.6, d/1.6), (0, d/1.6)])
        B.add_quad(MATS[roof],
                   [xf.p(w/2+ov, d/2+ov, h), xf.p(-w/2-ov, d/2+ov, h),
                    xf.p(-w/2-ov, 0, h+rise), xf.p(w/2+ov, 0, h+rise)],
                   [(0, 0), (w/1.6, 0), (w/1.6, d/1.6), (0, d/1.6)])
        B.add_tri(MATS[mat],
                  [xf.p(-w/2, d/2, h), xf.p(-w/2, -d/2, h),
                   xf.p(-w/2, 0, h+rise)],
                  [(0, 0), (d/1.6, 0), (d/3.2, rise/1.6)])
        B.add_tri(MATS[mat],
                  [xf.p(w/2, -d/2, h), xf.p(w/2, d/2, h),
                   xf.p(w/2, 0, h+rise)],
                  [(0, 0), (d/1.6, 0), (d/3.2, rise/1.6)])
        B.add_quad(MATS["roof_rust"],
                   [xf.p(-w/2-.1, -.05, h+rise+.05),
                    xf.p(w/2+.1, -.05, h+rise+.05),
                    xf.p(w/2+.1, .05, h+rise+.05),
                    xf.p(-w/2-.1, .05, h+rise+.05)],
                   [(0, 0), (1, 0), (1, 1), (0, 1)])
    elif roof_kind == "metal":
        # chapa ondulada inclinada, apoiada em quatro mourões
        B.add_quad(MATS[rnd.choice(["roof_rust", "roof_gray"])],
                   [xf.p(-w/2-.25, -d/2-.25, h+.02),
                    xf.p(w/2+.25, -d/2-.25, h+.02),
                    xf.p(w/2+.25, d/2+.25, h+.85),
                    xf.p(-w/2-.25, d/2+.25, h+.85)],
                   [(0, 0), (w/1.6, 0), (w/1.6, d/1.6), (0, d/1.6)])
        for sx in (-w/2, w/2):
            for sy in (-d/2, d/2):
                B.add_box(MATS["wood_dark"], sx-.04, sy-.04, h,
                          sx+.04, sy+.04, h+.82, xf=xf, coll=False)
    else:
        # LOD de fundo: laje e parapeito como quads (10 tris) em vez de
        # 5 caixas (60 tris). A silhueta e a borda continuam iguais.
        x0, x1 = -w/2 - .05, w/2 + .05
        y0, y1 = -d/2 - .05, d/2 + .05
        zt, zp = h + .12, h + .38
        B.add_quad(MATS["concrete"],
                   [xf.p(x0, y0, zt), xf.p(x1, y0, zt),
                    xf.p(x1, y1, zt), xf.p(x0, y1, zt)],
                   [(0, 0), (1, 0), (1, 1), (0, 1)])
        for pts in (
            [xf.p(x0, y0, zt), xf.p(x1, y0, zt),
             xf.p(x1, y0, zp), xf.p(x0, y0, zp)],
            [xf.p(x1, y1, zt), xf.p(x0, y1, zt),
             xf.p(x0, y1, zp), xf.p(x1, y1, zp)],
            [xf.p(x0, y1, zt), xf.p(x0, y0, zt),
             xf.p(x0, y0, zp), xf.p(x0, y1, zp)],
            [xf.p(x1, y0, zt), xf.p(x1, y1, zt),
             xf.p(x1, y1, zp), xf.p(x1, y0, zp)],
        ):
            B.add_quad(MATS["concrete_light"], pts,
                       [(0, 0), (1, 0), (1, 1), (0, 1)])
    # ---- tralha de laje
    roof_z = h + (rise if roof_kind == "gable" else .12)
    if roof_kind != "gable" and rnd.random() < (.74 if detail else .52):
        B.add_cylinder(MATS[rnd.choice(["water_tank", "water_tank",
                                        "tank_black", "tank_black",
                                        "tank_white"])],
                       x + rnd.uniform(-w/3, w/3),
                       y + rnd.uniform(-d/3, d/3),
                       h + .12, h + 1.42, rnd.uniform(.46, .60),
                       seg=6 if detail else 4, coll=False)
    if roof_kind == "flat" and rnd.random() < .30 and w > 4.8 and d > 4.2:
        sx = rnd.uniform(-w/2 + 1.1, w/2 - 1.1)
        sy = rnd.uniform(-d/2 + 1.0, d/2 - 1.0)
        B.add_box(MATS["cinder_gray"], sx - .9, sy - .8, h + .12,
                  sx + .9, sy + .8, h + 1.80, xf=xf, coll=False)
        B.add_quad(MATS["roof_rust"],
                   [xf.p(sx - 1.05, sy - .95, h + 2.05),
                    xf.p(sx + 1.05, sy - .95, h + 2.05),
                    xf.p(sx + 1.05, sy + .95, h + 1.85),
                    xf.p(sx - 1.05, sy + .95, h + 1.85)],
                   [(0, 0), (1, 0), (1, 1), (0, 1)])
    if detail and rnd.random() < .46:
        B.add_cylinder(MATS["metal_gray"], x + rnd.uniform(-w/3, w/3),
                       y + rnd.uniform(-d/3, d/3), roof_z, roof_z + 2.2,
                       .020, seg=3, coll=False)
    if detail and roof_kind == "flat" and rnd.random() < .16:
        cx = rnd.uniform(-w/3, w/3)
        cy = rnd.uniform(-d/3, d/3)
        for ox in (-1.2, 1.2):
            B.add_box(MATS["metal_gray"], cx+ox-.02, cy-.02, h+.12,
                      cx+ox+.02, cy+.02, h+1.25, xf=xf, coll=False)
        B.add_tube(MATS["metal_black"],
                   [xf.p(cx-1.2, cy, h+1.25), xf.p(cx, cy, h+1.20),
                    xf.p(cx+1.2, cy, h+1.25)], radius=.008, sides=3)
        for i in range(3):
            gx = cx - .8 + i * .8
            B.add_quad(MATS[rnd.choice(["cloth_yellow", "cloth_blue",
                                        "cloth_red"])],
                       [xf.p(gx-.18, cy, h+1.22), xf.p(gx+.18, cy, h+1.22),
                        xf.p(gx+.18, cy, h+.55), xf.p(gx-.18, cy, h+.55)],
                       [(0, 0), (1, 0), (1, 1), (0, 1)])
    if detail and rnd.random() < .10:
        az = rnd.choice([2.4, 4.8])
        if az + .5 < h:
            ax = rnd.uniform(-w/2 + .6, w/2 - .6)
            B.add_box(MATS["metal_white"], ax-.35, -d/2-.20, az,
                      ax+.35, -d/2-.02, az+.45, xf=xf, coll=False)
            B.add_box(MATS["metal_gray"], ax-.28, -d/2-.22, az-.04,
                      ax+.28, -d/2-.18, az+.02, xf=xf, coll=False)
    # ---- sujeira: umidade no pé e grafite
    for _ in range(2 if detail else 1):
        sw = rnd.uniform(.7, 1.8)
        sx = rnd.uniform(-w/2 + sw/2, w/2 - sw/2)
        B.add_quad(MATS[rnd.choice(["stain_dark", "stain_green"])],
                   [xf.p(sx - sw/2, -d/2 - .006, .02),
                    xf.p(sx + sw/2, -d/2 - .006, .02),
                    xf.p(sx + sw/2, -d/2 - .006, rnd.uniform(.45, 1.25)),
                    xf.p(sx - sw/2, -d/2 - .006, rnd.uniform(.35, 1.0))],
                   [(0, 0), (1, 0), (1, 1), (0, 1)])
    if detail and rnd.random() < .14:
        gm = "graffiti_%d" % rnd.randint(1, 4)
        if gm in MATS:
            gw = rnd.uniform(1.4, 2.6)
            gx = rnd.uniform(-w/2 + gw/2, w/2 - gw/2)
            B.add_quad(MATS[gm],
                       [xf.p(gx - gw/2, -d/2 - .008, .35),
                        xf.p(gx + gw/2, -d/2 - .008, .35),
                        xf.p(gx + gw/2, -d/2 - .008, 1.65),
                        xf.p(gx - gw/2, -d/2 - .008, 1.65)],
                       [(0, 0), (1, 0), (1, 1), (0, 1)])


def highrise(x, y, z, w, d, h, seed=0, facade=None):
    """Prédio alto com fachada de janelas em todas as faces, podium e rooftop."""
    rnd = random.Random(seed)
    mat = facade or rnd.choice(["concrete_light", "plaster_white", "plaster_gray",
                                "plaster_peach", "plaster_white"])
    B.add_box(MATS[mat], x - w/2, y - d/2, z, x + w/2, y + d/2, z + h,
              coll=False, tile=4.0)
    # pilastras de canto
    for sx in (-1, 1):
        for sy in (-1, 1):
            B.add_box(MATS["concrete_dark"], x + sx*w/2 - .14, y + sy*d/2 - .14,
                      z, x + sx*w/2 + .14, y + sy*d/2 + .14, z + h, coll=False)
    floors = max(3, int(h / 3.0))
    # janelas: frente/fundo em faixas, laterais em colunas
    for f in range(1, floors):
        zz = z + f * 3.0
        if zz + 1.5 > z + h:
            break
        ncol = max(2, int(w / 2.5))
        for i in range(ncol):
            cx = x - w/2 + w * (i + .5) / ncol
            ww = w / ncol * .58
            for (yy, off) in ((y - d/2, -.045), (y + d/2, .045)):
                B.add_box(MATS["glass_dark"], cx - ww/2, yy + off - .015,
                          zz, cx + ww/2, yy + off + .015, zz + 1.45, coll=False)
                B.add_box(MATS["concrete_light"], cx - ww/2 - .06, yy + off - .03,
                          zz - .10, cx + ww/2 + .06, yy + off + .03, zz, coll=False)
        ncol2 = max(2, int(d / 2.7))
        for i in range(ncol2):
            cy = y - d/2 + d * (i + .5) / ncol2
            ww = d / ncol2 * .55
            for (xx, off) in ((x - w/2, -.045), (x + w/2, .045)):
                B.add_box(MATS["glass_dark"], xx + off - .015, cy - ww/2,
                          zz, xx + off + .015, cy + ww/2, zz + 1.45, coll=False)
    # podium de 2 pavimentos com vitrines escuras
    B.add_box(MATS["concrete_dark"], x - w/2 - .10, y - d/2 - .10, z,
              x + w/2 + .10, y + d/2 + .10, z + .35, coll=False)
    for (yy, off) in ((y - d/2, -.11), (y + d/2, .11)):
        B.add_box(MATS["glass_dark"], x - w/2 + .4, yy + off - .02, z + .45,
                  x + w/2 - .4, yy + off + .02, z + 2.5, coll=False)
    for (xx, off) in ((x - w/2, -.11), (x + w/2, .11)):
        B.add_box(MATS["glass_dark"], xx + off - .02, y - d/2 + .5, z + .45,
                  xx + off + .02, y + d/2 - .5, z + 2.5, coll=False)
    # marquise de entrada
    B.add_box(MATS["concrete_light"], x - 2.2, y - d/2 - 1.6, z + 2.75,
              x + 2.2, y - d/2, z + 2.90, coll=False)
    for dx in (-1.8, 1.8):
        B.add_cylinder(MATS["metal_gray"], x + dx, y - d/2 - 1.3, z, z + 2.75,
                       .05, seg=6, coll=False)
    # varandas em alguns andares
    if rnd.random() < .65:
        for f in range(3, floors, 4):
            zz = z + f * 3.0
            B.add_box(MATS["concrete_light"], x - w*.36, y - d/2 - .95, zz,
                      x + w*.36, y - d/2, zz + .16, coll=False)
            n = max(3, int(w * .72 / .45))
            for i in range(n + 1):
                xx = x - w*.36 + w*.72 * i / n
                B.add_box(MATS["metal_gray"], xx - .015, y - d/2 - .95, zz + .16,
                          xx + .015, y - d/2 - .92, zz + 1.05, coll=False)
            B.add_box(MATS["metal_gray"], x - w*.36, y - d/2 - .96, zz + 1.02,
                      x + w*.36, y - d/2 - .92, zz + 1.07, coll=False)
    # rooftop: platibanda, casa de máquinas, caixas e antena
    B.add_box(MATS["concrete_dark"], x - w/2 - .20, y - d/2 - .20, z + h,
              x + w/2 + .20, y + d/2 + .20, z + h + .55, coll=False)
    B.add_box(MATS["concrete_light"], x - w*.22, y - d*.18, z + h + .55,
              x + w*.22, y + d*.18, z + h + 2.7, coll=False)
    for i in range(2):
        B.add_cylinder(MATS["tank_white" if i == 0 else "water_tank"],
                       x + rnd.uniform(-w*.3, w*.3), y + rnd.uniform(-d*.3, d*.3),
                       z + h + .55, z + h + 1.7, .55, seg=10, coll=False)
    B.add_cylinder(MATS["metal_gray"], x + w*.28, y + d*.22, z + h + .55,
                   z + h + 5.0, .05, seg=4, coll=False)
    for i in range(4):
        B.add_box(MATS["metal_gray"], x + w*.28 - .55, y + d*.22 - .02,
                  z + h + 1.1 + i * .75, x + w*.28 + .55, y + d*.22 + .02,
                  z + h + 1.13 + i * .75, coll=False)


def mountain(x, y, z, w, h, d, seed=0, mat="mountain"):
    rnd = random.Random(seed)
    # 65 segmentos horizontais + 4 anéis verticais: a J tinha 65x2 e a face
    # ainda quebrava em faixas verticais largas no aéreo (J-04).
    n = 65
    ridge_y = y + d * .45
    top = []
    for i in range(n):
        t = i / (n - 1)
        px = x - w/2 + w * t
        # crista arredondada, com picos suaves em vez de pirâmides
        ridge = (0.55 + 0.26 * math.sin(t * 5.3 + seed * .7)
                 + 0.13 * math.sin(t * 11.7 + seed * 1.9)
                 + 0.06 * math.sin(t * 23.1 + seed * 3.1))
        ridge = max(0.18, min(1.0, ridge))
        pz = z + h * (0.30 + 0.70 * ridge)
        top.append((px, ridge_y, pz))
    base_y = y + d

    def profile(px, y0, y1, z0, z1):
        out = []
        for fr in (0.0, 0.32, 0.60, 1.0):
            yy = y0 + (y1 - y0) * fr
            zz = z0 + (z1 - z0) * fr
            if 0 < fr < 1:
                yy += rnd.uniform(-1.1, 1.1)
                zz += rnd.uniform(-.7, .7)
            out.append((px, yy, zz))
        return out

    # face frontal (base -> cume), em 3 faixas com jitter
    front = [profile(top[i][0], y, ridge_y, z, top[i][2]) for i in range(n)]
    for i in range(n - 1):
        u0 = (top[i][0] - (x - w / 2)) / 22.0
        u1 = (top[i+1][0] - (x - w / 2)) / 22.0
        for k in range(3):
            B.add_quad(MATS[mat],
                       [front[i][k], front[i+1][k],
                        front[i+1][k+1], front[i][k+1]],
                       [(u0, k / 3), (u1, k / 3), (u1, (k+1) / 3), (u0, (k+1) / 3)])
    # vertente de trás (cume -> base recuada), também em 3 faixas
    back = [profile(top[i][0], base_y, ridge_y, z, top[i][2]) for i in range(n)]
    for i in range(n - 1):
        for k in range(2, -1, -1):
            B.add_quad(MATS[mat],
                       [back[i][k+1], back[i+1][k+1],
                        back[i+1][k], back[i][k]],
                       [(0, (k+1) / 3), (1, (k+1) / 3), (1, k / 3), (0, k / 3)])
    # base
    B.add_quad(MATS[mat], [(x - w/2, y, z), (x + w/2, y, z),
                            (x + w/2, base_y, z), (x - w/2, base_y, z)],
               [(0, 0), (1, 0), (1, 1), (0, 1)])
    # lados
    B.add_tri(MATS[mat], [(x - w/2, y, z), (x - w/2, base_y, z), top[0]],
              [(0, 0), (1, 0), (.5, 1)])
    B.add_tri(MATS[mat], [(x + w/2, base_y, z), (x + w/2, y, z), top[-1]],
              [(0, 0), (1, 0), (.5, 1)])


def mountain_side(x, y, z, w, h, d, seed=0, mat="mountain_far"):
    """Serra com a crista no eixo Y (face voltada para -X), para o mirante leste."""
    # 33 segmentos: a face leste é vista de perto pelo mirante e pelo aéreo;
    # com 17 o sombreado quebrava em faixas largas.
    n = 33
    ridge_x = x + d * .45
    top = []
    for i in range(n):
        t = i / (n - 1)
        py = y - w / 2 + w * t
        ridge = (0.55 + 0.26 * math.sin(t * 5.3 + seed * .7)
                 + 0.13 * math.sin(t * 11.7 + seed * 1.9)
                 + 0.06 * math.sin(t * 23.1 + seed * 3.1))
        ridge = max(0.18, min(1.0, ridge))
        pz = z + h * (0.30 + 0.70 * ridge)
        top.append((ridge_x, py, pz))
    base_x = x + d
    # face oeste (base em x, cume recuado)
    for i in range(n - 1):
        p0 = (x, top[i][1], z)
        p1 = (x, top[i + 1][1], z)
        p2 = top[i + 1]
        p3 = top[i]
        u0 = (top[i][1] - (y - w / 2)) / 26.0
        u1 = (top[i + 1][1] - (y - w / 2)) / 26.0
        B.add_quad(MATS[mat], [p1, p0, p3, p2],
                   [(u1, 0), (u0, 0), (u0, 2.4), (u1, 2.4)])
    # vertente leste
    for i in range(n - 1):
        B.add_quad(MATS[mat], [top[i], top[i + 1],
                               (base_x, top[i + 1][1], z),
                               (base_x, top[i][1], z)],
                   [(0, 2.4), (1, 2.4), (1, 0), (0, 0)])
    # base
    B.add_quad(MATS[mat], [(x, y - w / 2, z), (base_x, y - w / 2, z),
                            (base_x, y + w / 2, z), (x, y + w / 2, z)],
               [(0, 0), (1, 0), (1, 1), (0, 1)])
    # tampas laterais (norte/sul)
    B.add_tri(MATS[mat], [(x, y - w / 2, z), (base_x, y - w / 2, z), top[0]],
              [(0, 0), (1, 0), (.5, 1)])
    B.add_tri(MATS[mat], [(base_x, y + w / 2, z), (x, y + w / 2, z), top[-1]],
              [(0, 0), (1, 0), (.5, 1)])


def mountain_trees(x, y, z, w, h, d, n=54, seed=0, size=1.0):
    """Árvores na crista da serra para quebrar a silhueta lisa do morro.

    A face oeste é a que o mirante vê; as árvores ficam alguns metros abaixo
    da crista, seguindo o mesmo perfil de `mountain_side`. Sem colisão: são
    cenário, não parte do mapa jogável.
    """
    rnd = random.Random(seed * 977 + 13)
    ridge_x = x + d * .45
    for i in range(n):
        t = rnd.uniform(.03, .97)
        py = y - w / 2 + w * t
        ridge = (0.55 + 0.26 * math.sin(t * 5.3 + seed * .7)
                 + 0.13 * math.sin(t * 11.7 + seed * 1.9)
                 + 0.06 * math.sin(t * 23.1 + seed * 3.1))
        ridge = max(0.18, min(1.0, ridge))
        cz = z + h * (0.30 + 0.70 * ridge)
        # desce um pouco a encosta para a copa cobrir o tronco: antes as
        # árvores liam como eucalipto de haste comprida, não como mata
        f = rnd.uniform(.04, .48)
        px = ridge_x - (ridge_x - x) * f
        pz = cz * (1.0 - f) - .45
        mango(px, py, pz, h=rnd.uniform(3.1, 4.7) * size,
              size=rnd.uniform(1.75, 2.35) * size,
              seed=seed * 131 + 7000 + i, lod=1, coll=False)


def christ(x, y, z, scale=1.0, yaw=0.0):
    """Cristo Redentor simplificado, com corpo/braços/cabeça reconhecíveis.

    Antes era só uma cruz: o braço horizontal ficava na altura do peito e o
    corpo era um bloco. Agora tem pedestal, manto afunilado, tronco, braços
    abertos, mãos e cabeça, para ler como estátua a 180 m.
    """
    m = MATS["paint_white"]
    xf = Xf(x, y, z, yaw)
    # pedestal em dois degraus
    B.add_box(m, -1.55*scale, -1.55*scale, 0, 1.55*scale, 1.55*scale,
              .8*scale, xf=xf, coll=False)
    B.add_box(m, -1.0*scale, -1.0*scale, .8*scale, 1.0*scale, 1.0*scale,
              2.3*scale, xf=xf, coll=False)
    # manto (corpo afunilado), tronco e ombros
    B.add_cylinder(m, 0, 0, 2.3*scale, 11.6*scale, 1.28*scale, seg=10,
                   xf=xf, coll=False, r_top=.86*scale)
    B.add_cylinder(m, 0, 0, 11.6*scale, 16.4*scale, .88*scale, seg=10,
                   xf=xf, coll=False, r_top=1.02*scale)
    # braços abertos, com leve caimento nas mãos
    for side in (-1, 1):
        B.add_tube(m, [xf.p(0, 0, 16.15*scale),
                       xf.p(side * 4.4*scale, 0, 16.45*scale),
                       xf.p(side * 8.2*scale, 0, 15.95*scale)],
                   radius=.44*scale, sides=6)
        B.add_box(m, side*8.2*scale - .22*scale, -.28*scale, 15.75*scale,
                  side*8.2*scale + .22*scale, .28*scale, 16.18*scale,
                  xf=xf, coll=False)
    # pescoço, cabeça e coroa de espinhos (aro fino)
    B.add_cylinder(m, 0, 0, 16.4*scale, 17.2*scale, .34*scale, seg=8,
                   xf=xf, coll=False)
    B.add_cylinder(m, 0, 0, 17.2*scale, 19.5*scale, .72*scale, seg=10,
                   xf=xf, coll=False, r_top=.34*scale)
    B.add_cylinder(m, 0, 0, 18.9*scale, 19.05*scale, .76*scale, seg=10,
                   xf=xf, coll=False)


def awning(x, y, z, w, d, yaw, mat="cloth_red"):
    xf = Xf(x, y, z, yaw)
    B.add_quad(MATS[mat], [xf.p(-w/2, 0, 0), xf.p(w/2, 0, 0), xf.p(w/2, d, .5), xf.p(-w/2, d, .5)],
               [(0, 0), (1, 0), (1, 1), (0, 1)])
