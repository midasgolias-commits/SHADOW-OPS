"""Arquitetura do mapa FAVELA: casas entráveis, escadas, muros, lajes e telhados."""
import math
import random
from core import B, MATS, MAT_TILE, Xf, add_coll, STATS

# paletas de fachada (material da frente, lateral, fundo)
PAINTS = ["plaster_teal", "plaster_green", "plaster_yellow", "plaster_pink",
          "plaster_blue", "plaster_white", "plaster_peach", "plaster_terracotta",
          "plaster_gray"]
SIDES = ["brick_red", "brick_dark", "plaster_gray", "plaster_white", "cinder_gray", "cinder_green"]


def pick_style(rnd):
    front = rnd.choice(PAINTS)
    side = rnd.choice(SIDES)
    # 30%: frente de tijolo
    if rnd.random() < 0.28:
        front = rnd.choice(["brick_red", "brick_dark"])
    # 20%: andar de cima diferente
    upper = front if rnd.random() < 0.55 else rnd.choice(PAINTS + ["brick_red"])
    return {"front": front, "upper": upper, "side": side, "back": rnd.choice(SIDES)}


# ------------------------------------------------------------------ paredes
def wall_x(x0, x1, y, z0, z1, t, openings, mat, xf, tag="concrete"):
    """Parede ao longo de X, com vãos (cx, largura, z0, z1)."""
    segs = []
    cur = x0
    for (cx, w, oz0, oz1) in sorted(openings, key=lambda o: o[0]):
        a, b = cx - w / 2, cx + w / 2
        a = max(x0, a); b = min(x1, b)
        if a > cur + 0.01:
            segs.append((cur, a, z0, z1))
        if oz0 > z0 + 0.01:
            segs.append((a, b, z0, oz0))
        if oz1 < z1 - 0.01:
            segs.append((a, b, oz1, z1))
        cur = max(cur, b)
    if cur < x1 - 0.01:
        segs.append((cur, x1, z0, z1))
    for (a, b, za, zb) in segs:
        B.add_box(MATS[mat], a, y - t / 2, za, b, y + t / 2, zb,
                  xf=xf, tag=tag, tile=MAT_TILE.get(mat, 3.0))


def wall_y(y0, y1, x, z0, z1, t, openings, mat, xf, tag="concrete"):
    segs = []
    cur = y0
    for (cy, w, oz0, oz1) in sorted(openings, key=lambda o: o[0]):
        a, b = cy - w / 2, cy + w / 2
        a = max(y0, a); b = min(y1, b)
        if a > cur + 0.01:
            segs.append((cur, a, z0, z1))
        if oz0 > z0 + 0.01:
            segs.append((a, b, z0, oz0))
        if oz1 < z1 - 0.01:
            segs.append((a, b, oz1, z1))
        cur = max(cur, b)
    if cur < y1 - 0.01:
        segs.append((cur, y1, z0, z1))
    for (a, b, za, zb) in segs:
        B.add_box(MATS[mat], x - t / 2, a, za, x + t / 2, b, zb,
                  xf=xf, tag=tag, tile=MAT_TILE.get(mat, 3.0))


# ------------------------------------------------------------------ janelas/portas
def window(xf, axis, wall_coord, center, width, z0, z1, outward=1,
           bars=True, shutter=False, frame_mat="paint_white", glass="glass_dark"):
    """Janela: vidro escuro, caixilho e grade. axis='x' (parede em X) ou 'y'."""
    t = 0.045
    off = outward * 0.025
    if axis == "x":
        y = wall_coord + off
        B.add_box(MATS[glass], center - width / 2, y - t / 2, z0, center + width / 2, y + t / 2, z1,
                  xf=xf, coll=False)
        # caixilho
        fw = 0.07
        B.add_box(MATS[frame_mat], center - width / 2 - fw, y - .04, z0 - fw,
                  center + width / 2 + fw, y + .04, z0, xf=xf, coll=False)
        B.add_box(MATS[frame_mat], center - width / 2 - fw, y - .04, z1,
                  center + width / 2 + fw, y + .04, z1 + fw, xf=xf, coll=False)
        B.add_box(MATS[frame_mat], center - width / 2 - fw, y - .04, z0,
                  center - width / 2, y + .04, z1, xf=xf, coll=False)
        B.add_box(MATS[frame_mat], center + width / 2, y - .04, z0,
                  center + width / 2 + fw, y + .04, z1, xf=xf, coll=False)
        # peitoril
        B.add_box(MATS["concrete_light"], center - width / 2 - .12, wall_coord - outward * .10, z0 - .09,
                  center + width / 2 + .12, wall_coord + outward * .10, z0, xf=xf, coll=False)
        if bars:
            n = max(2, int(width / 0.22))
            for i in range(1, n):
                bx = center - width / 2 + width * i / n
                B.add_box(MATS["metal_black"], bx - .012, y - .05, z0, bx + .012, y + .05, z1,
                          xf=xf, coll=False)
            B.add_box(MATS["metal_black"], center - width / 2, y - .05, (z0 + z1) / 2 - .012,
                      center + width / 2, y + .05, (z0 + z1) / 2 + .012, xf=xf, coll=False)
        if shutter:
            B.add_box(MATS["roof_gray"], center - width / 2, y - .03, z0 + (z1 - z0) * .45,
                      center + width / 2, y + .03, z1, xf=xf, coll=False)
    else:
        x = wall_coord + off
        B.add_box(MATS[glass], x - t / 2, center - width / 2, z0, x + t / 2, center + width / 2, z1,
                  xf=xf, coll=False)
        fw = 0.07
        B.add_box(MATS[frame_mat], x - .04, center - width / 2 - fw, z0 - fw,
                  x + .04, center + width / 2 + fw, z0, xf=xf, coll=False)
        B.add_box(MATS[frame_mat], x - .04, center - width / 2 - fw, z1,
                  x + .04, center + width / 2 + fw, z1 + fw, xf=xf, coll=False)
        B.add_box(MATS[frame_mat], x - .04, center - width / 2 - fw, z0,
                  x + .04, center - width / 2, z1, xf=xf, coll=False)
        B.add_box(MATS[frame_mat], x - .04, center + width / 2, z0,
                  x + .04, center + width / 2 + fw, z1, xf=xf, coll=False)
        B.add_box(MATS["concrete_light"], wall_coord - outward * .10, center - width / 2 - .12, z0 - .09,
                  wall_coord + outward * .10, center + width / 2 + .12, z0, xf=xf, coll=False)
        if bars:
            n = max(2, int(width / 0.22))
            for i in range(1, n):
                by = center - width / 2 + width * i / n
                B.add_box(MATS["metal_black"], x - .05, by - .012, z0, x + .05, by + .012, z1,
                          xf=xf, coll=False)
            B.add_box(MATS["metal_black"], x - .05, center - width / 2, (z0 + z1) / 2 - .012,
                      x + .05, center + width / 2, (z0 + z1) / 2 + .012, xf=xf, coll=False)


def door(xf, axis, wall_coord, center, width, z0, height=2.1, outward=1,
         mat="metal_door_blue", open_angle=0.0, enterable=True):
    """Porta com batente e folha. open_angle em radianos (0=fechada)."""
    z1 = z0 + height
    fw = 0.07
    if axis == "x":
        y = wall_coord
        # batente
        B.add_box(MATS["wood_dark"], center - width / 2 - fw, y - .06, z0,
                  center - width / 2, y + .06, z1 + fw, xf=xf, coll=False)
        B.add_box(MATS["wood_dark"], center + width / 2, y - .06, z0,
                  center + width / 2 + fw, y + .06, z1 + fw, xf=xf, coll=False)
        B.add_box(MATS["wood_dark"], center - width / 2 - fw, y - .06, z1,
                  center + width / 2 + fw, y + .06, z1 + fw, xf=xf, coll=False)
        # folha
        lw = width - .06
        leaf = xf.compose(Xf(center - lw / 2, y, z0, open_angle))
        B.add_box(MATS[mat], 0, -.028, 0, lw, .028, height - .03,
                  xf=leaf, coll=not enterable, tag="wood")
        # maçaneta
        if abs(open_angle) < .1:
            B.add_box(MATS["chrome"], lw - .12, -.045, 1.0, lw - .07, -.028, 1.12, xf=leaf, coll=False)
        else:
            B.add_box(MATS["chrome"], lw - .12, .028, 1.0, lw - .07, .045, 1.12, xf=leaf, coll=False)
    else:
        x = wall_coord
        B.add_box(MATS["wood_dark"], x - .06, center - width / 2 - fw, z0,
                  x + .06, center - width / 2, z1 + fw, xf=xf, coll=False)
        B.add_box(MATS["wood_dark"], x - .06, center + width / 2, z0,
                  x + .06, center + width / 2 + fw, z1 + fw, xf=xf, coll=False)
        B.add_box(MATS["wood_dark"], x - .06, center - width / 2 - fw, z1,
                  x + .06, center + width / 2 + fw, z1 + fw, xf=xf, coll=False)
        lw = width - .06
        leaf = xf.compose(Xf(x, center - lw / 2, z0, open_angle + math.pi / 2))
        B.add_box(MATS[mat], 0, -.028, 0, lw, .028, height - .03,
                  xf=leaf, coll=not enterable, tag="wood")
        if abs(open_angle) < .1:
            B.add_box(MATS["chrome"], lw - .12, -.045, 1.0, lw - .07, -.028, 1.12, xf=leaf, coll=False)


# ------------------------------------------------------------------ escadas
def stairs(x, y, z, width, steps, rise, run, axis="y", xf=None, rail=True,
           side_walls=False, mat="concrete"):
    """Escada maciça. axis='y': sobe para +Y; axis='x': sobe para +X."""
    B = _B()
    for i in range(steps):
        z0 = z + i * rise
        z1 = z + (i + 1) * rise
        if axis == "y":
            B.add_box(MATS[mat], x - width / 2, y + i * run, z0,
                      x + width / 2, y + (i + 1) * run, z1,
                      xf=xf, tile=MAT_TILE.get(mat, 3.0), tag="concrete")
        else:
            B.add_box(MATS[mat], x + i * run, y - width / 2, z0,
                      x + (i + 1) * run, y + width / 2, z1,
                      xf=xf, tile=MAT_TILE.get(mat, 3.0), tag="concrete")
    if side_walls:
        for i in range(steps):
            z0 = z + i * rise
            z1 = z + (i + 1) * rise + 0.85
            if axis == "y":
                B.add_box(MATS[mat], x - width / 2 - .16, y + i * run, z0,
                          x - width / 2, y + (i + 1) * run, z1, xf=xf, coll=False)
                B.add_box(MATS[mat], x + width / 2, y + i * run, z0,
                          x + width / 2 + .16, y + (i + 1) * run, z1, xf=xf, coll=False)
            else:
                B.add_box(MATS[mat], x + i * run, y - width / 2 - .16, z0,
                          x + (i + 1) * run, y - width / 2, z1, xf=xf, coll=False)
                B.add_box(MATS[mat], x + i * run, y + width / 2, z0,
                          x + (i + 1) * run, y + width / 2 + .16, z1, xf=xf, coll=False)
    if rail:
        # corrimão de cano, um lado
        pts = []
        for i in range(steps + 1):
            if axis == "y":
                pts.append((x + width / 2 - .08, y + i * run, z + i * rise + 1.0))
            else:
                pts.append((x + i * run, y + width / 2 - .08, z + i * rise + 1.0))
        B.add_tube(MATS["metal_gray"], pts, radius=.022, sides=4, xf=xf)
        # postes
        for i in range(0, steps + 1, max(1, steps // 4)):
            if axis == "y":
                px, py = x + width / 2 - .08, y + i * run
            else:
                px, py = x + i * run, y + width / 2 - .08
            B.add_cylinder(MATS["metal_gray"], px, py, z + i * rise, z + i * rise + 1.0,
                           .018, seg=6, coll=False)


def _B():
    from core import B as batch
    return batch


# ------------------------------------------------------------------ telhados
def roof_flat(xf, w, d, z, mat="concrete", parapet=0.7, style=None, rnd=None):
    B.add_box(MATS[mat], -w / 2 - .06, -d / 2 - .06, z, w / 2 + .06, d / 2 + .06, z + .14,
              xf=xf, tile=MAT_TILE.get(mat, 3.0), tag="concrete")
    pmat = (style or {}).get("front", "plaster_white")
    t = .12
    # parapeito
    B.add_box(MATS[pmat], -w / 2 - .06, -d / 2 - .06, z + .14, w / 2 + .06, -d / 2 + .06, z + .14 + parapet,
              xf=xf, tile=MAT_TILE.get(pmat, 3.0), coll=False)
    B.add_box(MATS[pmat], -w / 2 - .06, d / 2 - .06, z + .14, w / 2 + .06, d / 2 + .06, z + .14 + parapet,
              xf=xf, tile=MAT_TILE.get(pmat, 3.0), coll=False)
    B.add_box(MATS[pmat], -w / 2 - .06, -d / 2 - .06, z + .14, -w / 2 + .06, d / 2 + .06, z + .14 + parapet,
              xf=xf, tile=MAT_TILE.get(pmat, 3.0), coll=False)
    B.add_box(MATS[pmat], w / 2 - .06, -d / 2 - .06, z + .14, w / 2 + .06, d / 2 + .06, z + .14 + parapet,
              xf=xf, tile=MAT_TILE.get(pmat, 3.0), coll=False)
    # capeamento
    for a in ((-w/2-.08, -d/2-.08, w/2+.08, -d/2+.02),
              (-w/2-.08, d/2-.02, w/2+.08, d/2+.08),
              (-w/2-.08, -d/2-.08, -w/2+.02, d/2+.08),
              (w/2-.02, -d/2-.08, w/2+.08, d/2+.08)):
        B.add_box(MATS["concrete_light"], a[0], a[1], z + .14 + parapet, a[2], a[3], z + .18 + parapet,
                  xf=xf, coll=False)


def roof_gable(xf, w, d, z, mat="roof_rust", ridge_h=1.25, style=None):
    """Telhado de duas águas; cumeeira ao longo de X se w>=d."""
    along_x = w >= d
    if along_x:
        # duas águas voltadas para ±Y
        hw, hd = w / 2 + .35, d / 2 + .35
        ridge = z + ridge_h
        # sul
        B.add_quad(MATS[mat], [(-hw, -hd, z), (hw, -hd, z), (hw, 0, ridge), (-hw, 0, ridge)],
                   [(0, 0), (w / 2.4, 0), (w / 2.4, d / 2.4), (0, d / 2.4)])
        # norte (ordem invertida)
        B.add_quad(MATS[mat], [(hw, hd, z), (-hw, hd, z), (-hw, 0, ridge), (hw, 0, ridge)],
                   [(0, 0), (w / 2.4, 0), (w / 2.4, d / 2.4), (0, d / 2.4)])
        # empenas
        pmat = (style or {}).get("side", "plaster_white")
        B.add_tri(MATS[pmat], [(-w/2, -d/2, z), (-w/2, d/2, z), (-w/2, 0, ridge)],
                  [(0, 0), (d / 3, 0), (d / 6, ridge_h / 3)])
        B.add_tri(MATS[pmat], [(w/2, d/2, z), (w/2, -d/2, z), (w/2, 0, ridge)],
                  [(0, 0), (d / 3, 0), (d / 6, ridge_h / 3)])
        B.add_box(MATS["metal_gray"], -hw, -.08, ridge - .05, hw, .08, ridge + .07, xf=xf, coll=False)
    else:
        hw, hd = w / 2 + .35, d / 2 + .35
        ridge = z + ridge_h
        B.add_quad(MATS[mat], [(-hw, hd, z), (-hw, -hd, z), (0, -hd, ridge), (0, hd, ridge)],
                   [(0, 0), (d / 2.4, 0), (d / 2.4, w / 2.4), (0, w / 2.4)])
        B.add_quad(MATS[mat], [(hw, -hd, z), (hw, hd, z), (0, hd, ridge), (0, -hd, ridge)],
                   [(0, 0), (d / 2.4, 0), (d / 2.4, w / 2.4), (0, w / 2.4)])
        pmat = (style or {}).get("side", "plaster_white")
        B.add_tri(MATS[pmat], [(w/2, -d/2, z), (-w/2, -d/2, z), (0, -d/2, ridge)],
                  [(0, 0), (w / 3, 0), (w / 6, ridge_h / 3)])
        B.add_tri(MATS[pmat], [(-w/2, d/2, z), (w/2, d/2, z), (0, d/2, ridge)],
                  [(0, 0), (w / 3, 0), (w / 6, ridge_h / 3)])
        B.add_box(MATS["metal_gray"], -.08, -hd, ridge - .05, .08, hd, ridge + .07, xf=xf, coll=False)
    # todas as peças precisam do xf: refazemos usando um grupo local
    # (as quads acima foram adicionadas em coords locais sem xf; corrigir abaixo)


def roof_gable_xf(xf, w, d, z, mat="roof_rust", ridge_h=1.25, style=None):
    """Telhado de duas águas já transformado por xf (versão correta)."""
    along_x = w >= d
    pmat = (style or {}).get("side", "plaster_white")
    if along_x:
        hw, hd = w / 2 + .35, d / 2 + .35
        ridge = z + ridge_h
        B.add_quad(MATS[mat], [xf.p(-hw, -hd, z), xf.p(hw, -hd, z), xf.p(hw, 0, ridge), xf.p(-hw, 0, ridge)],
                   [(0, 0), (w / 2.4, 0), (w / 2.4, d / 2.4), (0, d / 2.4)])
        B.add_quad(MATS[mat], [xf.p(hw, hd, z), xf.p(-hw, hd, z), xf.p(-hw, 0, ridge), xf.p(hw, 0, ridge)],
                   [(0, 0), (w / 2.4, 0), (w / 2.4, d / 2.4), (0, d / 2.4)])
        B.add_tri(MATS[pmat], [xf.p(-w/2, -d/2, z), xf.p(-w/2, d/2, z), xf.p(-w/2, 0, ridge)],
                  [(0, 0), (d / 3, 0), (d / 6, ridge_h / 3)])
        B.add_tri(MATS[pmat], [xf.p(w/2, d/2, z), xf.p(w/2, -d/2, z), xf.p(w/2, 0, ridge)],
                  [(0, 0), (d / 3, 0), (d / 6, ridge_h / 3)])
        B.add_box(MATS["metal_gray"], -hw, -.08, ridge - .05, hw, .08, ridge + .07, xf=xf, coll=False)
    else:
        hw, hd = w / 2 + .35, d / 2 + .35
        ridge = z + ridge_h
        B.add_quad(MATS[mat], [xf.p(-hw, hd, z), xf.p(-hw, -hd, z), xf.p(0, -hd, ridge), xf.p(0, hd, ridge)],
                   [(0, 0), (d / 2.4, 0), (d / 2.4, w / 2.4), (0, w / 2.4)])
        B.add_quad(MATS[mat], [xf.p(hw, -hd, z), xf.p(hw, hd, z), xf.p(0, hd, ridge), xf.p(0, -hd, ridge)],
                   [(0, 0), (d / 2.4, 0), (d / 2.4, w / 2.4), (0, w / 2.4)])
        B.add_tri(MATS[pmat], [xf.p(w/2, -d/2, z), xf.p(-w/2, -d/2, z), xf.p(0, -d/2, ridge)],
                  [(0, 0), (w / 3, 0), (w / 6, ridge_h / 3)])
        B.add_tri(MATS[pmat], [xf.p(-w/2, d/2, z), xf.p(w/2, d/2, z), xf.p(0, d/2, ridge)],
                  [(0, 0), (w / 3, 0), (w / 6, ridge_h / 3)])
        B.add_box(MATS["metal_gray"], -.08, -hd, ridge - .05, .08, hd, ridge + .07, xf=xf, coll=False)


# ------------------------------------------------------------------ casa
def house(x, y, z, w, d, floors, yaw=0, seed=0, enterable=False, shop=False,
          roof="flat", style=None, side_window=True, balcony=False, detail=True):
    rnd = random.Random(seed)
    style = style or pick_style(rnd)
    xf = Xf(x, y, z, yaw)
    fh = 2.72 + rnd.uniform(-.06, .08)
    t = .17
    STATS["houses"] += 1

    # fundação / embasamento
    B.add_box(MATS["concrete_dark"], -w/2 - .08, -d/2 - .08, -1.4, w/2 + .08, d/2 + .08, .10,
              xf=xf, tag="concrete")

    # escada interna (define o vão da laje)
    stair_w = 0.95
    stair_run = 0.24
    stair_steps = max(2, int(math.ceil(fh / 0.19)))
    stair_len = stair_steps * stair_run
    sx0 = -w / 2 + .10
    sx1 = sx0 + stair_w
    sy0 = -d / 2 + 0.85
    sy1 = sy0 + stair_len
    has_stair = enterable and floors > 1

    for f in range(floors):
        fz = f * fh
        # piso
        if f == 0:
            B.add_box(MATS["interior_floor"], -w/2 + .02, -d/2 + .02, 0.0, w/2 - .02, d/2 - .02, .12,
                      xf=xf, tile=MAT_TILE["interior_floor"], coll=False)
        else:
            if has_stair:
                # laje com vão para a escada
                B.add_box(MATS["concrete"], -w/2, -d/2, fz - .14, sx0, d/2, fz, xf=xf, tag="concrete")
                B.add_box(MATS["concrete"], sx1, -d/2, fz - .14, w/2, d/2, fz, xf=xf, tag="concrete")
                B.add_box(MATS["concrete"], sx0, -d/2, fz - .14, sx1, sy0, fz, xf=xf, tag="concrete")
                B.add_box(MATS["concrete"], sx0, sy1, fz - .14, sx1, d/2, fz, xf=xf, tag="concrete")
                B.add_box(MATS["interior_floor"], -w/2 + .02, -d/2 + .02, fz, w/2 - .02, d/2 - .02, fz + .02,
                          xf=xf, coll=False)
            else:
                B.add_box(MATS["concrete"], -w/2, -d/2, fz - .14, w/2, d/2, fz, xf=xf, tag="concrete")
                B.add_box(MATS["interior_floor"], -w/2 + .02, -d/2 + .02, fz, w/2 - .02, d/2 - .02, fz + .02,
                          xf=xf, coll=False)

        # materiais do andar
        fm = style["front"] if f == 0 else style["upper"]
        bm = style["back"]
        sm = style["side"]

        # aberturas da frente (z absoluto)
        front_open = []
        door_cx = -w * 0.20 if w >= 4.4 else 0.0
        if f == 0:
            if shop:
                front_open.append((0.0, min(2.6, w * .55), fz + 0.10, fz + 2.45))
            else:
                front_open.append((door_cx, 1.0, fz + 0.0, fz + 2.10))
                if w >= 4.6:
                    front_open.append((w * 0.27, .85, fz + 1.02, fz + 2.05))
                elif w >= 3.6:
                    front_open.append((w * 0.27, .7, fz + 1.02, fz + 2.05))
        else:
            front_open.append((-w * .24, .85, fz + .98, fz + 2.02))
            if w >= 4.2:
                front_open.append((w * .24, .85, fz + .98, fz + 2.02))
        wall_x(-w/2, w/2, -d/2, fz, fz + fh, t, front_open, fm, xf, tag="brick")

        # fundo
        back_open = []
        if d >= 7 and (w >= 4.2):
            back_open.append((w * .22, .75, fz + .98, fz + 2.0))
        if f == 0 and enterable:
            back_open.append((-w * .24, .75, fz + 1.05, fz + 2.0))
        wall_x(-w/2, w/2, d/2, fz, fz + fh, t, back_open, bm, xf, tag="brick")

        # laterais (uma ou duas com janela)
        side_open_l = []
        side_open_r = []
        if side_window and f > 0:
            side_open_l.append((0, .75, fz + .98, fz + 2.0))
        if side_window and f == 0 and not enterable:
            side_open_l.append((d * .18, .7, fz + 1.05, fz + 2.0))
        wall_y(-d/2, d/2, -w/2, fz, fz + fh, t, side_open_l, sm, xf, tag="brick")
        wall_y(-d/2, d/2, w/2, fz, fz + fh, t, side_open_r, sm, xf, tag="brick")

        # janelas e porta
        if f == 0:
            if shop:
                # vão aberto da loja + porta de enrolar recolhida
                sw = min(2.6, w * .55)
                B.add_box(MATS["roof_gray"], -sw/2, -d/2 - .06, fz + 2.45,
                          sw/2, -d/2 + .02, fz + 2.75, xf=xf, coll=False)
                B.add_box(MATS["metal_gray"], -sw/2, -d/2 - .08, fz + 2.42,
                          sw/2, -d/2 - .04, fz + 2.48, xf=xf, coll=False)
            else:
                door(xf, "x", -d/2, door_cx, 1.0, fz + 0.0, 2.1, outward=1,
                     mat=rnd.choice(["metal_door_blue", "metal_door_green", "wood_dark"]),
                     open_angle=(rnd.uniform(1.1, 1.7) if enterable else 0.0),
                     enterable=enterable)
                if w >= 4.6:
                    window(xf, "x", -d/2, w * .27, .85, fz + 1.02, fz + 2.05, outward=1,
                           bars=rnd.random() < .7, shutter=rnd.random() < .25)
                elif w >= 3.6:
                    window(xf, "x", -d/2, w * .27, .7, fz + 1.02, fz + 2.05, outward=1,
                           bars=rnd.random() < .7)
        else:
            window(xf, "x", -d/2, -w * .24, .85, fz + 1.0, fz + 2.02, outward=1,
                   bars=rnd.random() < .65, shutter=rnd.random() < .2)
            if w >= 4.2:
                window(xf, "x", -d/2, w * .24, .85, fz + 1.0, fz + 2.02, outward=1,
                       bars=rnd.random() < .65, shutter=rnd.random() < .2)
        for (cx, ww, oz0, oz1) in back_open:
            window(xf, "x", d/2, cx, ww, oz0, oz1, outward=-1,
                   bars=rnd.random() < .5, shutter=False)
        for (cy, ww, oz0, oz1) in side_open_l:
            window(xf, "y", -w/2, cy, ww, oz0, oz1, outward=-1,
                   bars=rnd.random() < .5, shutter=False)
        for (cy, ww, oz0, oz1) in side_open_r:
            window(xf, "y", w/2, cy, ww, oz0, oz1, outward=1,
                   bars=rnd.random() < .5, shutter=False)

        # divisória interna + móveis
        if enterable and f == 0:
            # divisória no fundo (deixa a sala na frente)
            if d >= 7.0:
                div_y = d * 0.18
                wall_x(-w/2 + .05, w/2 - .05, div_y, fz, fz + fh - .1, .10,
                       [(-w * .22, .9, 0.0, 2.05)], "plaster_gray", xf)
                # cozinha atrás
                kitchen(xf, w, d, div_y + .1, fz, rnd)
            living(xf, w, d, fz, rnd)
            ceiling_lamp(xf, 0, -d * .1, fz + fh - .12)
        if enterable and f > 0:
            bedroom(xf, w, d, fz, rnd)
            ceiling_lamp(xf, 0, 0, fz + fh - .12)

        # varanda / laje pequena
        if balcony and f == floors - 1:
            B.add_box(MATS["concrete"], -w/2, -d/2 - 1.1, fz - .10, w/2, -d/2, fz,
                      xf=xf, tag="concrete")
            B.add_box(MATS["metal_black"], -w/2, -d/2 - 1.12, fz, w/2, -d/2 - 1.05, fz + .95,
                      xf=xf, coll=False)

    # escada interna
    if has_stair:
        stairs(sx0 + stair_w / 2, sy0, 0, stair_w, stair_steps, fh / stair_steps, stair_run,
               axis="y", xf=xf, rail=True)
        # guarda-corpo do vão no andar de cima
        B.add_box(MATS["metal_black"], sx0, sy0 - .03, fh, sx1, sy0, fh + .95, xf=xf, coll=False)
        B.add_box(MATS["metal_black"], sx1 - .03, sy0, fh, sx1, sy1, fh + .95, xf=xf, coll=False)

    top = floors * fh
    # platibanda / telhado
    if roof == "gable":
        roof_gable_xf(xf, w, d, top + .05, mat=rnd.choice(["roof_rust", "roof_red", "roof_tile", "roof_gray"]),
                      ridge_h=rnd.uniform(1.0, 1.5), style=style)
    else:
        roof_flat(xf, w, d, top, mat="concrete", parapet=rnd.uniform(.55, .85), style=style)
        # barracão em cima de algumas lajes
        if detail and rnd.random() < .22 and w >= 4.0 and d >= 6.0:
            bw, bd = min(2.2, w * .5), min(2.0, d * .3)
            bx = rnd.uniform(-w/2 + bw/2 + .2, w/2 - bw/2 - .2)
            by = rnd.uniform(-d/2 + bd/2 + .2, d/2 - bd/2 - .2)
            B.add_box(MATS[style["side"]], bx - bw/2, by - bd/2, top + .14, bx + bw/2, by + bd/2, top + 2.0,
                      xf=xf, tile=MAT_TILE.get(style["side"], 3.0), tag="concrete")
            B.add_box(MATS["roof_rust"], bx - bw/2 - .15, by - bd/2 - .15, top + 2.0,
                      bx + bw/2 + .15, by + bd/2 + .15, top + 2.12, xf=xf, coll=False)
        if detail:
            rooftop(xf, w, d, top + .14, rnd, style)

    # detalhes de fachada
    if detail:
        facade_details(xf, w, d, fh, floors, style, rnd, shop)
        if shop:
            storefront(xf, w, d, 0)
            shop_details(xf, w, d, 0, rnd)
    return xf


# ------------------------------------------------------------------ interiores
def living(xf, w, d, z, rnd):
    # sala no lado direito (a porta fica à esquerda, corredor livre)
    sx = w * 0.18
    # sofá (encostado na frente, virado para o fundo)
    B.add_box(MATS["cloth_red"], sx - .8, -d * .22, z + .12, sx + .8, -d * .22 + .55, z + .55, xf=xf, coll=True, tag="wood")
    B.add_box(MATS["cloth_red"], sx - .8, -d * .22 - .12, z + .55, sx + .8, -d * .22 + .55, z + 1.0, xf=xf, coll=False)
    # TV na parede do fundo da sala
    B.add_box(MATS["wood_dark"], sx - .55, d * .02, z + .12, sx + .55, d * .02 + .12, z + .55, xf=xf, coll=True, tag="wood")
    B.add_box(MATS["metal_black"], sx - .55, d * .02 + .12, z + .6, sx + .55, d * .02 + .18, z + 1.05, xf=xf, coll=False)
    B.add_box(MATS["glass_dark"], sx - .49, d * .02 + .18, z + .66, sx + .49, d * .02 + .20, z + 1.0, xf=xf, coll=False)
    # mesa de centro
    B.add_box(MATS["wood"], sx - .5, -d * .12, z + .55, sx + .5, -d * .12 + .8, z + .62, xf=xf, coll=True, tag="wood")
    for dx in (-.4, .4):
        for dy in (0, .7):
            B.add_box(MATS["wood_dark"], sx + dx - .03, -d * .12 + dy, z + .12, sx + dx + .03, -d * .12 + dy + .06, z + .55, xf=xf, coll=False)
    # geladeira e fogão na parede do fundo
    B.add_box(MATS["paint_white"], -w * .38, d * .08, z + .12, -w * .38 + .6, d * .08 + .6, z + 1.75, xf=xf, coll=True, tag="metal")
    B.add_box(MATS["metal_gray"], w * .30, d * .08, z + .12, w * .30 + .55, d * .08 + .55, z + .92, xf=xf, coll=True, tag="metal")
    B.add_box(MATS["metal_black"], w * .30, d * .08 + .02, z + .92, w * .30 + .55, d * .08 + .55, z + .96, xf=xf, coll=False)
    # tapete
    B.add_box(MATS["cloth_yellow"], sx - 1.0, -d * .20, z + .121, sx + 1.0, -d * .02, z + .126, xf=xf, coll=False)


def kitchen(xf, w, d, y0, z, rnd):
    # pia
    B.add_box(MATS["concrete_light"], -w * .35, d * .34, z + .12, -w * .35 + 1.1, d * .34 + .55, z + .90, xf=xf, coll=True, tag="concrete")
    B.add_box(MATS["metal_gray"], -w * .35 + .08, d * .34 + .08, z + .90, -w * .35 + 1.02, d * .34 + .47, z + .96, xf=xf, coll=False)
    # mesa pequena
    B.add_box(MATS["wood"], w * .15, d * .30, z + .72, w * .15 + .8, d * .30 + .6, z + .78, xf=xf, coll=True, tag="wood")
    # prateleira
    B.add_box(MATS["wood_dark"], -w * .4, d * .40, z + 1.4, w * .4, d * .40 + .25, z + 1.45, xf=xf, coll=False)


def bedroom(xf, w, d, z, rnd):
    # cama no lado direito, longe do vão da escada (oeste)
    bx = w * 0.16
    B.add_box(MATS["wood_dark"], bx - .7, d * .02, z + .12, bx + .7, d * .02 + 1.9, z + .45, xf=xf, coll=True, tag="wood")
    B.add_box(MATS["cloth_white"], bx - .66, d * .02 + .05, z + .45, bx + .66, d * .02 + 1.85, z + .62, xf=xf, coll=False)
    B.add_box(MATS["cloth_white"], bx - .66, d * .02 + 1.45, z + .62, bx + .66, d * .02 + 1.85, z + .72, xf=xf, coll=False)
    # guarda-roupa na parede leste
    B.add_box(MATS["wood"], w * .34, -d * .10, z + .12, w * .34 + .55, -d * .10 + 1.1, z + 2.0, xf=xf, coll=True, tag="wood")
    # criado-mudo
    B.add_box(MATS["wood_dark"], bx + .8, d * .02 + .1, z + .12, bx + 1.1, d * .02 + .5, z + .55, xf=xf, coll=True, tag="wood")


def ceiling_lamp(xf, x, y, z):
    B.add_box(MATS["metal_black"], x - .01, y - .01, z, x + .01, y + .01, z + .25, xf=xf, coll=False)
    B.add_cylinder(MATS["lamp"], x, y, z - .08, z, .12, seg=8, xf=xf, coll=False)


# ------------------------------------------------------------------ detalhes
def facade_details(xf, w, d, fh, floors, style, rnd, shop):
    # ar-condicionado
    if rnd.random() < .55:
        fy = -d/2 - .18
        fx = rnd.choice([-w * .3, w * .3])
        fz = fh * rnd.randint(0, max(0, floors - 1)) + 1.6
        B.add_box(MATS["metal_white"], fx - .38, fy - .16, fz, fx + .38, fy + .16, fz + .5, xf=xf, coll=False)
        B.add_box(MATS["metal_gray"], fx - .34, fy - .18, fz + .06, fx + .34, fy - .15, fz + .44, xf=xf, coll=False)
        B.add_box(MATS["metal_gray"], fx - .02, fy - .19, fz + .02, fx + .02, fy - .15, fz + .48, xf=xf, coll=False)
    # canos na fachada
    if rnd.random() < .45:
        px = rnd.choice([-w/2 + .12, w/2 - .12])
        B.add_cylinder(MATS["metal_gray"], px, -d/2 - .10, 0, fh * floors - .2, .035, seg=6, xf=xf, coll=False)
    # medidor
    if rnd.random() < .35:
        B.add_box(MATS["metal_gray"], w * .38, -d/2 - .12, 1.4, w * .38 + .22, -d/2 - .02, 1.7, xf=xf, coll=False)
    # toldo sobre a porta
    if rnd.random() < .45:
        B.add_box(MATS["roof_gray"], -w * .35, -d/2 - .55, 2.45, w * .35, -d/2, 2.5, xf=xf, coll=False)
    # vasos na janela / sacada
    if rnd.random() < .35:
        px = rnd.choice([-w * .24, w * .24])
        B.add_cylinder(MATS["paint_orange"], px, -d/2 - .18, 2.05, 2.3, .13, seg=8, xf=xf, coll=False)
        leaf_card(xf, px, -d/2 - .18, 2.28, .7, rnd)


def leaf_card(xf, x, y, z, size, rnd):
    # cartão de folhagem em cruz
    for ang in (0, math.pi / 2):
        c, s = math.cos(ang), math.sin(ang)
        pts = [(x - size/2*c, y - size/2*s, z), (x + size/2*c, y + size/2*s, z),
               (x + size/2*c, y + size/2*s, z + size), (x - size/2*c, y - size/2*s, z + size)]
        # não aplicamos xf em cartões locais: usar coordenadas locais e xf
        B.add_quad(MATS["leaf_broad"] if "leaf_broad" in MATS else MATS["foliage"],
                   [xf.p(*p) for p in pts], [(0, 0), (1, 0), (1, 1), (0, 1)])


# ------------------------------------------------------------------ telhado: caixas, pratos, roupas
def water_tank(xf, x, y, z, rnd):
    mat = rnd.choice(["water_tank", "tank_black", "tank_white"])
    B.add_box(MATS["concrete_light"], x - .5, y - .5, z, x + .5, y + .5, z + .12, xf=xf, coll=True, tag="concrete")
    B.add_cylinder(MATS[mat], x, y, z + .12, z + 1.35, .48, seg=14, xf=xf, coll=True, tag="metal")
    B.add_cylinder(MATS["metal_gray"], x, y, z + 1.35, z + 1.42, .50, seg=14, xf=xf, coll=False)
    B.add_cylinder(MATS["metal_gray"], x, y, z + 1.42, z + 1.55, .06, seg=6, xf=xf, coll=False)
    # cano
    B.add_cylinder(MATS["metal_gray"], x + .3, y + .3, z, z + .8, .025, seg=6, xf=xf, coll=False)


def sat_dish(xf, x, y, z, rnd):
    B.add_cylinder(MATS["metal_gray"], x, y, z, z + .8, .04, seg=6, xf=xf, coll=False)
    B.add_cylinder(MATS["metal_white"], x, y, z + .8, z + .95, .06, seg=10, xf=xf, coll=False,
                   r_top=.42)
    B.add_cylinder(MATS["metal_gray"], x, y, z + .95, z + 1.05, .02, seg=4, xf=xf, coll=False)


def antenna(xf, x, y, z, rnd):
    B.add_cylinder(MATS["metal_gray"], x, y, z, z + 2.2, .018, seg=4, xf=xf, coll=False)
    for i in range(3):
        B.add_box(MATS["metal_gray"], x - .35, y - .01, z + .8 + i * .45,
                  x + .35, y + .01, z + .82 + i * .45, xf=xf, coll=False)


def clothesline(xf, x0, y0, x1, y1, z, rnd):
    B.add_cylinder(MATS["metal_gray"], x0, y0, z, z + 1.7, .025, seg=4, xf=xf, coll=False)
    B.add_cylinder(MATS["metal_gray"], x1, y1, z, z + 1.7, .025, seg=4, xf=xf, coll=False)
    B.add_tube(MATS["metal_black"], [xf.p(x0, y0, z + 1.65), xf.p((x0+x1)/2, (y0+y1)/2, z + 1.5),
                                     xf.p(x1, y1, z + 1.65)], radius=.008, sides=3)
    n = rnd.randint(2, 4)
    for i in range(n):
        t = (i + 1) / (n + 1)
        cx = x0 + (x1 - x0) * t
        cy = y0 + (y1 - y0) * t
        cz = z + 1.58 - .12 * math.sin(math.pi * t)
        cw = rnd.uniform(.3, .55); ch = rnd.uniform(.4, .75)
        mat = rnd.choice(["cloth_red", "cloth_blue", "cloth_yellow"])
        B.add_box(MATS[mat], cx - cw/2, cy - .01, cz - ch, cx + cw/2, cy + .01, cz, xf=xf, coll=False)


def rooftop(xf, w, d, z, rnd, style):
    # caixa d'água
    if rnd.random() < .72:
        tx = rnd.choice([-w/2 + .8, w/2 - .8])
        ty = rnd.choice([-d/2 + .8, d/2 - .8])
        water_tank(xf, tx, ty, z, rnd)
    # prato / antena
    if rnd.random() < .45:
        sat_dish(xf, rnd.uniform(-w/2 + .5, w/2 - .5), rnd.uniform(-d/2 + .5, d/2 - .5), z, rnd)
    if rnd.random() < .35:
        antenna(xf, rnd.uniform(-w/2 + .4, w/2 - .4), rnd.uniform(-d/2 + .4, d/2 - .4), z, rnd)
    # varal
    if rnd.random() < .45 and w >= 3.8:
        clothesline(xf, -w/2 + .5, rnd.uniform(-d/2 + .6, d/2 - .6),
                    w/2 - .5, rnd.uniform(-d/2 + .6, d/2 - .6), z, rnd)
    # plantas
    for _ in range(rnd.randint(0, 3)):
        px = rnd.uniform(-w/2 + .4, w/2 - .4)
        py = rnd.uniform(-d/2 + .4, d/2 - .4)
        B.add_cylinder(MATS["paint_orange"], px, py, z, z + .3, .16, seg=8, xf=xf, coll=False)
        leaf_card(xf, px, py, z + .28, rnd.uniform(.5, .9), rnd)
    # vara de roupa / caixa
    if rnd.random() < .3:
        B.add_box(MATS["wood"], rnd.uniform(-w/2 + .3, w/2 - .9), rnd.uniform(-d/2 + .3, d/2 - .7),
                  z, rnd.uniform(-w/2 + .9, w/2 - .3), rnd.uniform(-d/2 + .7, d/2 - .3), z + .45,
                  xf=xf, coll=False)


def shop_details(xf, w, d, z, rnd):
    # toldo listrado
    mat = "cloth_red" if rnd.random() < .5 else "cloth_yellow"
    B.add_box(MATS[mat], -w/2 - .1, -d/2 - 1.3, z + 2.55, w/2 + .1, -d/2, z + 2.62, xf=xf, coll=False)
    for i in range(6):
        t = i / 5
        B.add_box(MATS["metal_gray"], -w/2 + t * w, -d/2 - 1.3, z + 2.5,
                  -w/2 + t * w + .03, -d/2, z + 2.56, xf=xf, coll=False)
    # placa
    B.add_box(MATS["paint_white"], -w * .35, -d/2 - .10, z + 2.72, w * .35, -d/2 - .02, z + 3.15,
              xf=xf, coll=False)
    # banco e mesa na calçada
    B.add_box(MATS["paint_white"], w * .25, -d/2 - 1.0, z + .45, w * .25 + .45, -d/2 - .55, z + .5,
              xf=xf, coll=False)
    B.add_box(MATS["paint_white"], w * .25, -d/2 - 1.0, z, w * .25 + .05, -d/2 - .95, z + .45,
              xf=xf, coll=False)


def storefront(xf, w, d, z, sign_mat=None):
    """Vão de loja com balcão e prateleiras (para casas shop)."""
    # balcão
    B.add_box(MATS["wood"], -w * .3, -d/2 + .35, z + .12, w * .3, -d/2 + .95, z + 1.0,
              xf=xf, coll=True, tag="wood")
    # prateleiras no fundo
    for i in range(3):
        B.add_box(MATS["wood_dark"], -w * .38, d * .18, z + .9 + i * .45,
                  w * .38, d * .18 + .3, z + .95 + i * .45, xf=xf, coll=False)
    # mercadorias
    rnd = random.Random(7)
    for i in range(12):
        px = rnd.uniform(-w * .35, w * .3)
        py = d * .18 + rnd.uniform(.02, .22)
        pz = z + .95 + rnd.choice([0, .45, .9])
        c = rnd.choice(["paint_red", "paint_yellow", "paint_green", "paint_blue", "paint_orange"])
        B.add_box(MATS[c], px, py, pz, px + .18, py + .16, pz + .22, xf=xf, coll=False)
