"""Gera src/world/FavelaData.js (K) ou FavelaDataV2.js (V2).

Uso:
  python tools/favela/export_game.py          # mapa K (favela_test.glb)
  python tools/favela/export_game.py --v2     # V2 de conferência (favela_v2.glb)
  python tools/favela/export_game.py --v2 --install
        # aceite: grava FavelaData.js e copia favela_v2.glb -> favela.glb

O arquivo gerado é dado puro do jogo: colliders, bounds, spawns, sites e zonas.
O `favelaFloorAt` é analítico (rua/terraços/beco/praça) para a navegação 2,5D.
"""
import argparse
import json
import math
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
MAP = os.path.join(ROOT, "assets", "maps", "favela")

# ---------------------------------------------------------------- mapa K
K_GLB = os.path.join(MAP, "favela_test.glb")
K_COLL = os.path.join(MAP, "colliders_test.json")
K_BOUNDS = {"minX": -100, "maxX": 100, "minZ": -70, "maxZ": 85}
# 5 atacantes (Polícia) na rua de trás, 5 defensores (Bandido) na praça aberta
K_ATT = [(-18, 34), (-9, 34), (0, 34), (9, 34), (18, 34)]
K_ATT_LOOK = [(30.0, 34.0), (30.0, 34.0), (0.0, 10.0),
              (-30.0, 34.0), (-30.0, 34.0)]
K_DEF = [(-12, -21.0), (-8, -18.5), (-4, -18.5), (0, -18.5), (4, -17.4)]
K_DM = [(-22, 16), (-10, 16), (0, 16), (10, 16), (26, 16),
        (-12, -21.0), (-4, -18.5), (4, -17.4), (-30, 34), (30, 34)]

# ---------------------------------------------------------------- mapa V2
V2_GLB = os.path.join(MAP, "favela_v2.glb")
V2_COLL = os.path.join(MAP, "colliders_v2.json")
V2_BOUNDS = {"minX": -52, "maxX": 46, "minZ": -44, "maxZ": 44}
# 5 atacantes no pátio atrás da fileira sul. Os muros em x=±16,2 dividem o
# pátio: os spawns ficam no miolo (|x|<=4) e olham para o portão, não para a
# parede dos fundos das casas.
V2_ATT = [(-3.2, 37.4), (-1.6, 36.6), (0.0, 36.3), (1.6, 36.6), (3.2, 37.4)]
V2_ATT_LOOK = [(-0.8, 33.2), (-0.4, 33.0), (0.0, 33.0), (0.4, 33.0), (0.8, 33.2)]
# 5 defensores atrás da fonte, no norte da praça; olham para a rua/ataque.
V2_DEF = [(-12, -22.0), (-8, -22.5), (-4.5, -22.5),
          (0.5, -22.5), (6.8, -22.3)]
V2_DEF_LOOK = [(-6, 5), (-4, 5), (-2, 5), (2, 5), (6, 5)]
# pontos neutros (online/aleatório): rua, pátio e praça
V2_DM = [(-30, 21, 0.0), (30, 21, 0.0), (0, 28, 0.1),
         (-11, 36.2, 0.1), (11, 36.2, 0.1),
         (-14, -22, 8.94), (9.0, -22.5, 8.94), (-13.5, -11.5, 8.94),
         (14.0, -12.0, 8.94), (20.0, -21.0, 8.94)]
V2_SITES = [
    # largo em frente à loja_siteA: encostado na calçada norte, entre o carro
    # estacionado a oeste e a escada A a leste. y = piso visível da calçada
    # (o colisor da plataforma fica 6 cm abaixo; o decal precisa do piso real).
    {"id": "A", "x": 4.7, "z": 16.1, "y": 0.14, "w": 4.4, "d": 1.8},
    # praça, a leste da fonte (a bacia é redonda mas o collider é quadrado)
    {"id": "B", "x": 6.2, "z": -17.3, "y": 9.0, "w": 4.5, "d": 3.6},
]
V2_ZONES = [
    {"team": "att", "x0": -16, "z0": 33.8, "x1": 16, "z1": 40},
    {"team": "def", "x0": -16, "z0": -24, "x1": 16, "z1": -14},
]

K_FLOOR = [
    "  if (z < -70 || (z < -28.2 && Math.abs(x) < 37)) return NaN;",
    "  if (Math.abs(x) <= 1.8 && z <= 11.5 && z >= -28) {",
    "    if (z > 9.1) return (11.5 - z) / 2.4 * 1.5;",
    "    if (z > 7.6) return 1.5;",
    "    if (z > 5.2) return 1.5 + (7.6 - z) / 2.4 * 1.5;",
    "    if (z > -1.0) return 3;",
    "    if (z > -3.4) return 3 + (-1.0 - z) / 2.4 * 1.5;",
    "    if (z > -4.9) return 4.5;",
    "    if (z > -7.3) return 4.5 + (-4.9 - z) / 2.4 * 1.5;",
    "    if (z > -12.0) return 6;",
    "    if (z > -14.4) return 6 + (-12.0 - z) / 2.4 * 1.5;",
    "    if (z > -15.9) return 7.5;",
    "    if (z > -18.3) return 7.5 + (-15.9 - z) / 2.4 * 1.5;",
    "    return 9;",
    "  }",
    "  if (x >= -30 && x <= 30) {",
    "    if (z >= 12) return 0;",
    "    if (z >= 0) return 3;",
    "    if (z >= -12) return 6;",
    "    if (z >= -28) return 9;",
    "  }",
    "  return 0;",
]

# V2: 3 patamares de 3 m (rua 0, beco1 3, beco2 6, praça 9). As lajes das
# casas viram o piso do beco de cima; só os vãos de laje sobem de nível.
V2_FLOOR = [
    "  if (x < -52 || x > 46 || z < -44 || z > 44) return NaN;",
    "  const core = Math.abs(x) <= 32;",
    "  const a = x >= 7.6 && x <= 10.2;",
    "  const b1 = x >= -23.7 && x <= -21.5;",
    "  const b2 = x >= -19.3 && x <= -17.1;",
    "  const b3 = x >= -14.9 && x <= -12.7;",
    "  const laje0 = core && ((x >= -18 && x <= -13) || (x >= 18 && x <= 23));",
    "  const laje1 = core && x >= 11 && x <= 17;",
    "  const laje2 = core && ((x >= -22 && x <= -17) ||",
    "                         (x >= -4 && x <= 2) || (x >= 12 && x <= 18));",
    "  // pátio dos atacantes, passagem central, rua e calçadas",
    "  if (z >= 33.8) return Math.abs(x) <= 34 ? .1 : NaN;",
    "  if (z >= 25.8) return (x >= -4.4 && x <= 4.4) ? .1 : NaN;",
    "  if (z >= 24.0) return .1;",
    "  if (z >= 17.0) return 0;",
    "  if (z >= 15.2) return .1;",
    "  if (!core) return NaN;",
    "  // fileira 0 (casas na rua) e lance A/B1 de 0 a 3 m",
    "  if (z >= 10.6) {",
    "    if (a || b1) return (15.2 - z) / 4.6 * 3;",
    "    if (laje0) return 3;",
    "    return 0;",
    "  }",
    "  // beco 1",
    "  if (z >= 7.6) return 3;",
    "  // fileira 1: casas no nível 3; laje vira piso 6",
    "  if (z >= 3.0) {",
    "    if (a || b2) return 3 + (7.6 - z) / 4.6 * 3;",
    "    if (laje1) return 6;",
    "    return 3;",
    "  }",
    "  if (z >= 1.6) {",
    "    if (a || b2 || laje1) return 6;",
    "    return 3;",
    "  }",
    "  // beco 2",
    "  if (z >= -1.4) return 6;",
    "  // fileira 2: casas no nível 6; laje vira piso 9",
    "  if (z >= -8.0) {",
    "    if (a || b3) return z <= -6.0 ? 9 : 6 + (-1.4 - z) / 4.6 * 3;",
    "    if (laje2) return 9;",
    "    return 6;",
    "  }",
    "  // praça e mirante",
    "  if (z >= -24 && x >= -24 && x <= 22) return 9;",
    "  if (z >= -24 && z <= -18 && x >= 22 && x <= 32) return 9;",
    "  return NaN;",
]


def yaw_to(x, z, tx, tz):
    return math.atan2(-(tx - x), -(tz - z))


def clear(boxes, x, z, y, r=1.0, h=1.8):
    for b in boxes:
        if b[4] <= y + .06 or b[1] > y + h:
            continue
        dx = max(b[0] - x, 0, x - b[3])
        dz = max(b[2] - z, 0, z - b[5])
        if dx * dx + dz * dz < r * r:
            return b
    return None


def floor_at(boxes, x, z):
    tops = [b[4] for b in boxes
            if b[0] - .01 <= x <= b[3] + .01 and b[2] - .01 <= z <= b[5] + .01
            and b[4] <= 10.5]
    return max(tops) if tops else 0.0


def spawn_list(points, y, look=None):
    out = []
    for i, (x, z) in enumerate(points):
        tx, tz = look[i] if look else (0, 0)
        out.append({"x": x, "y": y, "z": z,
                    "yaw": round(yaw_to(x, z, tx, tz), 4)})
    return out


def validate(boxes, spawns, sites, verbose=True):
    bad = 0
    for s in spawns:
        b = clear(boxes, s["x"], s["z"], s["y"], 1.0)
        top = floor_at(boxes, s["x"], s["z"])
        if b:
            if verbose:
                print("AVISO spawn bloqueado", s, b)
            bad += 1
        elif abs(top - s["y"]) > .35:
            if verbose:
                print("AVISO spawn fora do piso", s, "topo", top)
            bad += 1
    for s in sites:
        b = clear(boxes, s["x"], s["z"], s["y"], 1.0)
        top = floor_at(boxes, s["x"], s["z"])
        if b:
            if verbose:
                print("AVISO site bloqueado", s["id"], s, b)
            bad += 1
        elif abs(top - s["y"]) > .35:
            if verbose:
                print("AVISO site fora do piso", s["id"], s, "topo", top)
            bad += 1
    return bad


def write_js(out, boxes, bounds, name, nav_seed, sites, zones,
             att, dfn, dm, floor_lines, glb_rel):
    js = []
    js.append("/** GERADO por tools/favela/export_game.py — não editar à mão. */")
    js.append("")
    js.append("export const FAVELA = {")
    js.append("  name: '%s'," % name)
    js.append("  glb: '%s'," % glb_rel)
    js.append("  bounds: " + json.dumps(bounds) + ",")
    js.append("  navCell: 0.75,")
    js.append("  navSeed: " + json.dumps(nav_seed) + ",")
    js.append("  sites: " + json.dumps(sites, ensure_ascii=False) + ",")
    js.append("  zones: " + json.dumps(zones, ensure_ascii=False) + ",")
    js.append("  spawns: " + json.dumps(
        {"attackers": att, "defenders": dfn, "dm": dm},
        ensure_ascii=False) + ",")
    js.append("  boxes: [")
    for i in range(0, len(boxes), 4):
        chunk = boxes[i:i + 4]
        js.append("    " + ",".join(json.dumps(b, separators=(",", ":"))
                                    for b in chunk) + ",")
    js.append("  ]")
    js.append("};")
    js.append("")
    js.append("/** Altura do piso andável (rua/terraços/beco/praça). Morro = NaN. */")
    js.append("export function favelaFloorAt(x, z) {")
    js.extend(floor_lines)
    js.append("}")
    js.append("")

    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(js))
    return len(boxes)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--v2", action="store_true", help="usa os arquivos da V2")
    ap.add_argument("--install", action="store_true",
                    help="grava FavelaData.js e copia o GLB para favela.glb")
    args = ap.parse_args()

    if args.v2:
        coll = V2_COLL
        glb = V2_GLB
        bounds = V2_BOUNDS
        sites = V2_SITES
        zones = V2_ZONES
        att = spawn_list([(x, z) for x, z in V2_ATT], .1, V2_ATT_LOOK)
        dfn = spawn_list([(x, z) for x, z in V2_DEF], 8.94, V2_DEF_LOOK)
        dm = [{"x": x, "y": y, "z": z} for x, z, y in V2_DM]
        floor_lines = V2_FLOOR
        nav_seed = {"x": 0, "z": 37}
        if args.install:
            out = os.path.join(ROOT, "src", "world", "FavelaData.js")
            dst_glb = os.path.join(ROOT, "assets", "maps", "favela.glb")
            glb_rel = "assets/maps/favela.glb"
        else:
            out = os.path.join(ROOT, "src", "world", "FavelaDataV2.js")
            dst_glb = None
            glb_rel = "assets/maps/favela/favela_v2.glb"
    else:
        coll = K_COLL
        glb = K_GLB
        bounds = K_BOUNDS
        sites = [
            {"id": "A", "x": 1.0, "z": 27.0, "y": 0.14, "w": 4.0, "d": 3.0},
            {"id": "B", "x": -4.0, "z": -18.0, "y": 9.01, "w": 5.0, "d": 3.5},
        ]
        zones = [
            {"team": "att", "x0": -30, "z0": 30, "x1": 30, "z1": 38},
            {"team": "def", "x0": -30, "z0": -22, "x1": 30, "z1": -14},
        ]
        att = spawn_list(K_ATT, 0, K_ATT_LOOK)
        dfn = spawn_list([(x, z) for x, z in K_DEF], 8.94, [(0, 34)] * 5)
        dm = []
        for x, z in K_DM:
            y = 8.94 if z < -20 else 0
            dm.append({"x": x, "y": y, "z": z})
        floor_lines = K_FLOOR
        nav_seed = {"x": 0, "z": 34}
        out = os.path.join(ROOT, "src", "world", "FavelaData.js")
        dst_glb = os.path.join(ROOT, "assets", "maps", "favela.glb")
        glb_rel = "assets/maps/favela.glb"

    with open(coll, encoding="utf-8") as f:
        data = json.load(f)
    boxes = data["boxes"]

    bad = validate(boxes, att + dfn, sites, verbose=True)
    # DM é opcional; não bloqueia a exportação, mas avisa
    for d in dm:
        b = clear(boxes, d["x"], d["z"], d["y"], .7)
        if b:
            print("AVISO dm bloqueado", d, b)
            bad += 1

    n = write_js(out, boxes, bounds, "FAVELA", nav_seed, sites, zones,
                 att, dfn, dm, floor_lines, glb_rel)
    print("ok", out, n, "boxes;", "avisos", bad)
    if args.v2 and not args.install:
        print("V2 de conferência; o jogo continua no K.")
    if dst_glb and os.path.exists(glb):
        shutil.copyfile(glb, dst_glb)
        print("glb", dst_glb, os.path.getsize(dst_glb) // 1024, "KB")
    elif args.v2:
        print("glb v2:", glb, os.path.getsize(glb) // 1024, "KB")


if __name__ == "__main__":
    main()
