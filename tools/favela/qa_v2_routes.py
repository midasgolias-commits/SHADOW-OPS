"""QA de rotas da FAVELA V2 (2,5D) em cima de colliders_v2.json.

Não substitui o QA no jogo: simula um capsule de 0,32 m subindo degraus de
até 0,45 m e recusando paredes. Serve para pegar Beco sem saída, degrau
quebrado e spawn bloqueado antes de exportar.

Uso: python tools/favela/qa_v2_routes.py
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
MAP = os.path.join(ROOT, "assets", "maps", "favela")
COLL = os.path.join(MAP, "colliders_v2.json")
HOUSES = os.path.join(MAP, "houses_v2.json")

PASS, WARN, FAIL = [], [], []


def ok(msg):
    PASS.append(msg)


def warn(msg):
    WARN.append(msg)


def fail(msg):
    FAIL.append(msg)


def load():
    with open(COLL, encoding="utf-8") as f:
        boxes = json.load(f)["boxes"]
    houses = []
    if os.path.exists(HOUSES):
        with open(HOUSES, encoding="utf-8") as f:
            houses = json.load(f)
    return boxes, houses


def hit2d(b, x, z, r):
    dx = max(b[0] - x, 0.0, x - b[3])
    dz = max(b[2] - z, 0.0, z - b[5])
    return dx * dx + dz * dz <= r * r


def floors(boxes, x, z, y, r=.32, step=.45):
    tops = []
    for b in boxes:
        if b[4] < y - .75 or b[4] > y + step:
            continue
        if hit2d(b, x, z, r):
            tops.append(b[4])
    return max(tops) if tops else None


def blockers(boxes, x, z, y, r=.32, step=.45):
    out = []
    for b in boxes:
        if b[4] <= y + step + .02:      # piso/degrau
            continue
        if b[1] >= y + 1.72:            # começa acima da cabeça
            continue
        if hit2d(b, x, z, r):
            out.append((b, b[6]))
    return out


def walk(boxes, name, pts, y0=0.14, r=.32, step=.45):
    y = y0
    last = None
    for i in range(len(pts) - 1):
        (xa, za), (xb, zb) = pts[i], pts[i + 1]
        dist = math.hypot(xb - xa, zb - za)
        n = max(1, int(math.ceil(dist / .18)))
        for k in range(n + 1):
            t = k / n
            x = xa + (xb - xa) * t
            z = za + (zb - za) * t
            top = floors(boxes, x, z, y, r, step)
            if top is None:
                fail(f"{name}: sem piso em ({x:.2f},{z:.2f}) y={y:.2f}")
                return None
            bl = blockers(boxes, x, z, y, r, step)
            if bl:
                b = bl[0][0]
                fail(f"{name}: parede em ({x:.2f},{z:.2f}) y={y:.2f} "
                     f"bloco={b[:6]} tag={b[6]}")
                return None
            y = top
        last = (xb, zb, y)
    ok(f"{name}: chegou a ({last[0]:.2f},{last[1]:.2f}) y={last[2]:.2f}")
    return y


def check_house_doors(boxes, houses):
    """Entrada principal (frente local -Y) livre e piso interno presente."""
    if len(houses) < 15:
        fail(f"casas entráveis: {len(houses)} < 15")
    else:
        ok(f"casas entráveis: {len(houses)}")
    names = set()
    for h in houses:
        n = h.get("name", "?")
        if n in names:
            fail(f"casa duplicada: {n}")
        names.add(n)
        if not h.get("enterable"):
            continue
        x, yb, z = h["x"], h["y"], h["z"]
        w, d = h["w"], h["d"]
        yaw = h.get("yaw", 0)
        base = z + h.get("base", 0.15)
        # ponto 0,9 m dentro da frente (0,4 m em loja, por causa do balcão)
        c, s = math.cos(yaw), math.sin(yaw)
        inside = 0.4 if h.get("shop") else 0.9
        for dist, label in ((inside, "dentro"), (-0.55, "fora")):
            lx, ly = 0.0, -d / 2 + dist
            wx = x + lx * c - ly * s
            wy = yb + lx * s + ly * c
            gx, gz = wx, -wy
            top = floors(boxes, gx, gz, base + .08, .30, .5)
            if top is None:
                fail(f"{n}: piso {label} da porta ausente")
                continue
            bl = blockers(boxes, gx, gz, top, .30, .5)
            if bl:
                b = bl[0][0]
                fail(f"{n}: porta {label} bloqueada por {b[:6]} tag={b[6]}")
            else:
                ok(f"{n}: porta {label} livre")
        # teto: 2 m acima do piso interno (não usado)


def check_sites(boxes, sites):
    for s in sites:
        x, z, yy = s["x"], s["z"], s["y"]
        top = floors(boxes, x, z, yy + .05, 1.0, .6)
        if top is None or abs(top - yy) > .35:
            fail(f"site {s['id']}: sem piso plano em y={yy} (top={top})")
            continue
        # raio de 1,0 m: o site pode encostar na parede dos fundos (é uma
        # zona de captura, não uma praça); o export usa o mesmo raio
        bl = blockers(boxes, x, z, yy, 1.0, .3)
        if bl:
            fail(f"site {s['id']}: bloqueado por {bl[0][0][:6]}")
        else:
            ok(f"site {s['id']}: área livre ({x},{z}) y={top}")


def main():
    boxes, houses = load()
    ok(f"colliders: {len(boxes)}")
    if len(boxes) < 500:
        fail(f"poucos colliders: {len(boxes)}")

    # rotas principais (coordenadas do jogo: x leste, z sul)
    route_a = [
        (0.0, 36.0), (0.0, 30.0), (0.0, 25.2), (0.0, 21.0),
        (2.5, 20.5), (2.5, 17.2), (4.7, 16.4),
        (6.9, 16.2), (8.9, 16.0), (8.9, 15.4),
        (8.9, 10.6), (8.9, 7.6), (8.9, 3.0), (8.9, 1.6),
        (8.9, -1.4), (8.9, -6.0), (8.9, -8.0),
        (8.0, -12.0), (6.2, -15.5), (6.2, -17.3),
    ]
    route_b = [
        (0.0, 24.0), (0.0, 21.5), (0.0, 20.0), (-4.0, 19.8),
        (-4.0, 17.4), (-6.0, 16.7), (-8.0, 16.7), (-12.0, 16.7),
        (-16.0, 16.7), (-20.0, 16.7), (-22.6, 15.8),
        (-22.6, 15.4), (-22.6, 10.6), (-18.2, 9.2), (-18.2, 7.6),
        (-18.2, 3.0), (-18.2, 0.8), (-14.6, 0.5),
        (-13.8, -1.2), (-13.8, -6.0), (-13.8, -8.0),
        (-13.8, -10.5), (-13.0, -11.6), (-8.0, -11.6),
        (-2.0, -11.6), (3.0, -12.0), (5.0, -14.0),
        (6.2, -16.0), (6.2, -17.3),
    ]
    # rota curta: spawn do defensor no sul da praça -> site B -> mirante
    route_def = [(2.0, -21.8), (3.6, -21.8), (4.0, -20.4),
                 (5.0, -19.2), (6.2, -18.4), (6.2, -17.3),
                 (8.0, -19.0), (12.0, -19.4), (16.0, -19.2),
                 (20.0, -19.6), (24.0, -20.4)]
    # rota do spawn de ataque até o site A e a porta da loja
    route_site_a = [(0.0, 34.0), (0.0, 27.0), (0.0, 24.0),
                    (2.5, 20.5), (2.5, 17.2), (4.7, 16.4),
                    (6.5, 16.2)]

    walk(boxes, "rota A (rua -> beco1 -> beco2 -> praca)", route_a)
    walk(boxes, "rota B (flanco em zigue-zague)", route_b)
    walk(boxes, "rota defensor -> site B -> mirante", route_def, y0=9.0)
    walk(boxes, "rota spawn -> site A", route_site_a)

    check_sites(boxes, [
        {"id": "A", "x": 4.7, "z": 16.4, "y": 0.14},
        {"id": "B", "x": 6.2, "z": -17.3, "y": 9.0},
    ])
    check_house_doors(boxes, houses)

    print("=" * 72)
    print(f"QA V2 ROTAS: {len(PASS)} PASS · {len(WARN)} WARN · {len(FAIL)} FAIL")
    for m in FAIL:
        print("[FAIL]", m)
    for m in WARN:
        print("[WARN]", m)
    for m in PASS:
        print("[PASS]", m)
    print("QA_RESULT", "FAIL" if FAIL else "PASS")
    raise SystemExit(1 if FAIL else 0)


if __name__ == "__main__":
    main()
