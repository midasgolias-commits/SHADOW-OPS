"""QA do mapa favela: geometria, colliders, casas, escadas, portas, GLB e texturas.

Rodar dentro do Blender (checa a cena também):
  blender --background --factory-startup --python tools/favela/qa_blender.py -- \
      --blend renders/favela/favela_test.blend

Rodar só com Python (checa JSON/GLB):
  python tools/favela/qa_blender.py
"""
import argparse
import datetime
import json
import math
import os
import struct
import sys

try:
    import bpy
except ImportError:
    bpy = None

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(ROOT, "assets", "maps", "favela")

PASS, WARN, FAIL = [], [], []


def ok(msg):
    PASS.append(msg)


def warn(msg):
    WARN.append(msg)


def fail(msg):
    FAIL.append(msg)


def load_json(name):
    p = os.path.join(OUT, name)
    if not os.path.exists(p):
        fail(f"arquivo ausente: {p}")
        return None
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def world(lx, ly, hx, hy, yaw):
    c, s = math.cos(yaw), math.sin(yaw)
    return hx + lx * c - ly * s, hy + lx * s + ly * c


def to_blender(b):
    """Colliders saem em coordenadas de jogo (x, y=up, z=south).
    Converte para Blender (x, y=-south, z=up)."""
    return [b[0], -b[5], b[1], b[3], -b[2], b[4], b[6]]


def local_aabb(b, hx, hy, yaw):
    """AABB do collider no referencial local da casa (rotações de 90°)."""
    c, s = math.cos(-yaw), math.sin(-yaw)
    lx, ly = [], []
    for px, py in ((b[0], b[1]), (b[3], b[1]), (b[3], b[4]), (b[0], b[4])):
        dx, dy = px - hx, py - hy
        lx.append(dx * c - dy * s)
        ly.append(dx * s + dy * c)
    return [min(lx), min(ly), b[2], max(lx), max(ly), b[5]]


def overlap(b, box):
    ox = min(b[3], box[3]) - max(b[0], box[0])
    oy = min(b[4], box[4]) - max(b[1], box[1])
    oz = min(b[5], box[5]) - max(b[2], box[2])
    if ox <= 0.02 or oy <= 0.02 or oz <= 0.02:
        return 0.0
    return ox * oy * oz


def check_glb(path):
    if not os.path.exists(path):
        fail(f"GLB ausente: {path}")
        return
    size = os.path.getsize(path)
    if size > 60 * 1024 * 1024:
        fail(f"GLB {size/1048576:.1f} MB > 60 MB")
    else:
        ok(f"GLB {size/1048576:.1f} MB (limite 60 MB)")
    with open(path, "rb") as f:
        magic, ver, total = struct.unpack("<III", f.read(12))
        if magic != 0x46546C67:
            fail("GLB com magic inválido")
            return
        clen, ctype = struct.unpack("<II", f.read(8))
        data = f.read(clen)
    j = json.loads(data.decode("utf-8"))
    prims = 0
    tris = 0
    for m in j.get("meshes", []):
        for p in m.get("primitives", []):
            prims += 1
            if "indices" in p:
                tris += j["accessors"][p["indices"]].get("count", 0) // 3
            else:
                tris += j["accessors"][p["attributes"]["POSITION"]].get("count", 0) // 3
    mats = len(j.get("materials", []))
    nodes = len(j.get("nodes", []))
    if tris >= 320_000:
        fail(f"GLB {tris} triângulos >= 320k (meta do crítico)")
    else:
        ok(f"GLB {tris} triângulos (meta 320k, limite duro 350k)")
    if prims >= 110:
        fail(f"GLB {prims} draw calls >= 110 (meta do crítico)")
    else:
        ok(f"GLB {prims} draw calls (meta 110, limite duro 120)")
    ok(f"GLB {mats} materiais, {nodes} nós")


def check_houses(houses, boxes):
    if not houses:
        return
    if len(houses) < 15:
        fail(f"casas: {len(houses)} < 15")
    else:
        ok(f"casas: {len(houses)}")
    names = set()
    for h in houses:
        n = h.get("name", "?")
        if n in names:
            fail(f"casa duplicada: {n}")
        names.add(n)
        if not h.get("rooms"):
            fail(f"{n}: sem planta de cômodos")
        if h.get("doors", 0) < 1:
            fail(f"{n}: sem porta")
        if h.get("windows", 0) < 2:
            warn(f"{n}: só {h.get('windows', 0)} janelas")
        if h.get("columns", 0) < 4:
            fail(f"{n}: colunas insuficientes ({h.get('columns')})")
        if h.get("beams", 0) < 4:
            fail(f"{n}: cintas insuficientes ({h.get('beams')})")
        if h.get("lintels", 0) < 2:
            warn(f"{n}: poucas vergas ({h.get('lintels')})")
        if h.get("enterable"):
            rooms = set(h["rooms"])
            for r in ("sala", "cozinha", "banheiro"):
                if r not in rooms:
                    fail(f"{n}: casa enterável sem {r}")
        if "door_local" not in h:
            fail(f"{n}: door_local ausente (QA de porta não roda)")
            continue
        base = h.get("z", 0) + h.get("base", 0)
        for key, half in (("door_local", 0.50 if h.get("shop") else 0.36),
                          ("side_door_local", 0.36)):
            if key not in h:
                continue
            lx, ly = h[key]
            box = [lx - half, ly - 0.55, base + 0.18,
                   lx + half, ly + 0.55, base + 1.95]
            blockers = []
            for b in boxes:
                bl = local_aabb(b, h["x"], h["y"], h["yaw"])
                v = overlap(bl, box)
                if v > 0.02 and b[6] in ("brick", "concrete", "plaster"):
                    blockers.append((round(v, 3), b[6]))
            if blockers:
                fail(f"{n}: porta {key} bloqueada por {blockers[:3]}")
            else:
                ok(f"{n}: porta {key} livre")


def check_doors(houses, boxes):
    """Testa todas as portas (mundo): vão livre dos dois lados, folha e giro.

    Portas externas precisam de 2,0 m livres para fora; internas, 0,55 m.
    Portas de loja (vão largo) usam 1,2 m. O vão testado é 0,70 x 1,90 m,
    ligeiramente menor que a folha, para não encostar nos batentes.
    """
    total = 0
    bad = 0
    ext_total = 0
    ext_open = 0
    for h in houses:
        recs = h.get("door_records", [])
        if not recs:
            fail(f"{h['name']}: sem registro de portas para o QA")
            continue
        for di, d in enumerate(recs):
            total += 1
            wx, wy, wz = d["world"]
            nx, ny = d["normal"]
            half = min(.35, d["width"] / 2 - .06)
            depth = 2.0 if d["ext"] and d["width"] <= 1.3 else (
                1.2 if d["ext"] else .55)
            z0 = wz + .06
            z1 = wz + min(d["height"], 2.04) - .06
            if d["ext"]:
                ext_total += 1
                if d["open"] and not d["coll"]:
                    ext_open += 1
            blockers = []
            for side in (-1, 1):
                pts = []
                for off in (0.16, depth):
                    for tg in (-1, 1):
                        # normal (nx,ny); tangente (-ny,nx)
                        pts.append((wx + nx * side * off - ny * tg * half,
                                    wy + ny * side * off + nx * tg * half))
                bx0 = min(p[0] for p in pts); bx1 = max(p[0] for p in pts)
                by0 = min(p[1] for p in pts); by1 = max(p[1] for p in pts)
                for b in boxes:
                    if b[6] in ("wood", "floor"):
                        continue
                    if overlap((bx0, by0, z0, bx1, by1, z1), b) > .02:
                        blockers.append((round(z0, 2), b[6]))
                        break
            if blockers:
                bad += 1
                fail(f"{h['name']} porta {di}: vão bloqueado {blockers[:2]}")
    if bad == 0:
        ok(f"portas: {total}/{total} com vão livre "
           f"(externas 2,0 m; internas 0,55 m)")
    else:
        fail(f"portas: {bad}/{total} com vão bloqueado")
    if ext_total:
        ok(f"portas externas: {ext_open}/{ext_total} com folha aberta "
           f"para fora")



def check_stairs(stats, boxes):
    st = (stats or {}).get("stairs")
    if not st:
        fail("stats_test.json sem dados de escada")
        return
    steps, rise, run = st["steps"], st["rise"], st["run"]
    width = st.get("width", 3.2)
    for fl in st["flights"]:
        y0, z0 = fl[0], fl[1]
        xo = fl[2] if len(fl) > 2 else 0.0   # lance deslocado do eixo (R1): degraus em torno de xo
        x0, x1 = xo - width / 2, xo + width / 2
        sel = [b for b in boxes
               if b[0] <= x0 + 0.03 and b[3] >= x1 - 0.03
               and b[6] == "concrete"
               and b[1] >= y0 - 0.12 and b[1] < y0 + steps * run + 0.2
               and 0.1 < (b[4] - b[1]) < 0.55]
        sel.sort(key=lambda b: b[1])
        if len(sel) < steps:
            fail(f"escada y={y0}: {len(sel)} degraus < {steps}")
            continue
        sel = sel[:steps]
        bad_run = max(abs((b[4] - b[1]) - run) for b in sel)
        gaps = [sel[i + 1][5] - sel[i][5] for i in range(len(sel) - 1)]
        bad_rise = max(abs(g - rise) for g in gaps) if gaps else 0.0
        if bad_run > 0.02 or bad_rise > 0.02:
            fail(f"escada y={y0}: run/rise fora do padrão "
                 f"(run±{bad_run:.3f}, rise±{bad_rise:.3f})")
        elif max(gaps) > 0.45:
            fail(f"escada y={y0}: degrau {max(gaps):.3f} m > step-up 0.45")
        else:
            ok(f"escada y={y0}: {len(sel)} degraus, rise {rise:.3f}, "
               f"run {run:.3f}, maior gap {max(gaps):.3f}")


def check_scene():
    if bpy is None:
        return
    scene = bpy.context.scene
    deps = bpy.context.evaluated_depsgraph_get()
    tris = 0
    meshes = 0
    for ob in scene.objects:
        if ob.type != "MESH":
            continue
        meshes += 1
        ev = ob.evaluated_get(deps)
        me = ev.to_mesh()
        me.calc_loop_triangles()
        tris += len(me.loop_triangles)
        ev.to_mesh_clear()
    ok(f"cena: {meshes} meshes, {tris} triângulos")
    if tris >= 350_000:
        fail(f"cena com {tris} triângulos >= 350k")
    elif tris > 320_000:
        warn(f"cena com {tris} triângulos > 320k (meta de folga)")
    if not any(o.type == "CAMERA" for o in scene.objects):
        warn("cena sem câmera (build com FAVELA_NORENDER?)")
    if not any(o.type == "LIGHT" for o in scene.objects):
        fail("cena sem luz")
    missing = []
    for im in bpy.data.images:
        if im.source == "FILE" and im.filepath:
            p = bpy.path.abspath(im.filepath)
            if not os.path.exists(p):
                missing.append(os.path.basename(p))
    if missing:
        warn(f"imagens ausentes: {missing[:6]}")
    else:
        ok("todas as imagens existem")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--blend", default="")
    ap.add_argument("--glb", default=os.path.join(OUT, "favela_test.glb"))
    args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:]
                         if "--" in sys.argv else [])

    if bpy is not None and args.blend:
        bpy.ops.wm.open_mainfile(filepath=os.path.abspath(args.blend))

    coll = load_json("colliders_test.json")
    houses = load_json("houses_test.json")
    stats = load_json("stats_test.json")
    if not coll or not houses or not stats:
        report()
        raise SystemExit(1)

    boxes = [to_blender(b) for b in coll["boxes"]]
    bounds = coll.get("bounds", {})
    if len(boxes) < 500:
        fail(f"colliders: {len(boxes)} < 500")
    else:
        ok(f"colliders: {len(boxes)}")
    zero = [b for b in boxes if b[3] <= b[0] or b[4] <= b[1] or b[5] <= b[2]]
    if zero:
        fail(f"colliders degenerados: {len(zero)}")
    else:
        ok("colliders sem tamanho zero")
    if bounds:
        ok(f"bounds do mapa: {bounds}")

    s = stats.get("stats", {})
    if s.get("tris", 0) >= 350_000:
        fail(f"stats tris {s.get('tris')} >= 350k")
    else:
        ok(f"stats tris {s.get('tris')} (limite 350k)")
    if s.get("boxes", 0) < 1000:
        fail(f"stats boxes {s.get('boxes')} baixo demais")
    tiles = stats.get("material_tiles", {})
    for m in ("brick_red", "brick_dark"):
        t = tiles.get(m)
        if t is None:
            warn(f"tile de {m} não exportado")
        elif not (1.0 <= t <= 1.4):
            fail(f"tile de {m} = {t} m (esperado 1.0-1.4)")
        else:
            ok(f"tile de {m} = {t} m")

    check_houses(houses, boxes)
    check_doors(houses, boxes)
    check_stairs(stats, boxes)
    check_glb(args.glb)
    check_scene()
    report()
    raise SystemExit(1 if FAIL else 0)


def report():
    print("\n" + "=" * 70)
    print(f"QA FAVELA: {len(PASS)} PASS · {len(WARN)} WARN · {len(FAIL)} FAIL")
    print("=" * 70)
    for m in FAIL:
        print("[FAIL]", m)
    for m in WARN:
        print("[WARN]", m)
    for m in PASS:
        print("[PASS]", m)
    print("QA_RESULT", "FAIL" if FAIL else "PASS")
    try:
        qa = {
            "generated_at": datetime.datetime.now().isoformat(timespec="seconds"),
            "result": "FAIL" if FAIL else "PASS",
            "pass": PASS,
            "warn": WARN,
            "fail": FAIL,
        }
        path = os.path.join(OUT, "qa.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(qa, f, ensure_ascii=False, indent=2)
        print("qa:", path)
    except Exception as exc:
        print("aviso: não gravou qa.json:", exc)


if __name__ == "__main__":
    main()
