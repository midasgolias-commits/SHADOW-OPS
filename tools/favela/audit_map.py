"""Gera audit.json do mapa favela (contagens, bounds, colisão e orçamento).

Uso:
  python tools/favela/audit_map.py

Lê assets/maps/favela/{colliders_test,houses_test,stats_test}.json e
favela_test.glb; escreve assets/maps/favela/audit.json.
"""
import datetime
import json
import os
import struct
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(ROOT, "assets", "maps", "favela")


def load(name):
    with open(os.path.join(OUT, name), encoding="utf-8") as f:
        return json.load(f)


def glb_stats(path):
    if not os.path.exists(path):
        return {"file": os.path.basename(path), "missing": True}
    size = os.path.getsize(path)
    with open(path, "rb") as f:
        magic, ver, total = struct.unpack("<III", f.read(12))
        clen, ctype = struct.unpack("<II", f.read(8))
        data = f.read(clen)
    j = json.loads(data.decode("utf-8"))
    prims = tris = 0
    for m in j.get("meshes", []):
        for p in m.get("primitives", []):
            prims += 1
            if "indices" in p:
                tris += j["accessors"][p["indices"]].get("count", 0) // 3
            else:
                tris += j["accessors"][p["attributes"]["POSITION"]].get("count", 0) // 3
    return {
        "file": os.path.basename(path),
        "size_mb": round(size / 1048576, 1),
        "triangles": tris,
        "draw_calls": prims,
        "materials": len(j.get("materials", [])),
        "nodes": len(j.get("nodes", [])),
        "magic_ok": magic == 0x46546C67,
    }


def main():
    coll = load("colliders_test.json")
    houses = load("houses_test.json")
    stats = load("stats_test.json")
    boxes = coll["boxes"]
    s = stats.get("stats", {})
    glb = glb_stats(os.path.join(OUT, "favela_test.glb"))

    tags = Counter(b[6] for b in boxes)
    enterable = [h for h in houses if h.get("enterable")]
    shops = [h for h in houses if h.get("shop")]
    rooms = Counter()
    for h in houses:
        for r in h.get("rooms", []):
            rooms[r] += 1

    tex_dir = os.path.join(OUT, "tex")
    tex_files = []
    if os.path.isdir(tex_dir):
        tex_files = sorted(f for f in os.listdir(tex_dir)
                           if f.lower().endswith((".png", ".jpg", ".jpeg", ".hdr")))

    audit = {
        "generated_at": datetime.datetime.now().isoformat(timespec="seconds"),
        "map": "favela_test",
        "stage": "mapa completo — quarteirão 200 x 155 m (beco, praça, mirante e morro)",
        "bounds": coll.get("bounds", {}),
        "counts": {
            "houses": len(houses),
            "enterable": len(enterable),
            "shops": len(shops),
            "rooms_total": sum(len(h.get("rooms", [])) for h in houses),
            "rooms_by_type": dict(rooms),
            # H-20: mesma fonte do QA (door_records), não o contador declarado.
            # O contador "doors" marcava 68 e o QA media 70 vãos reais.
            "doors": sum(len(h.get("door_records", [])) for h in houses),
            "doors_declared": sum(h.get("doors", 0) for h in houses),
            "windows": sum(h.get("windows", 0) for h in houses),
            "colliders": len(boxes),
            "collider_tags": dict(tags),
            "boxes": s.get("boxes"),
            "boxes_tris": s.get("tris"),
            "props": s.get("props"),
            "background_houses": s.get("bg"),
        },
        "glb": glb,
        "budget": {
            "size_mb_limit": 60,
            "triangles_limit": 350000,
            "draw_calls_limit": 120,
            "size_ok": glb.get("size_mb", 0) <= 60,
            "triangles_ok": glb.get("triangles", 0) <= 350000,
            "draw_calls_ok": glb.get("draw_calls", 0) <= 120,
        },
        "textures": {
            "folder": "assets/maps/favela/tex",
            "file_count": len(tex_files),
            "files": tex_files,
        },
        "stair": stats.get("stairs", {}),
        "houses": [
            {
                "name": h.get("name"),
                "floors": h.get("floors"),
                "enterable": h.get("enterable"),
                "shop": h.get("shop"),
                "rooms": h.get("rooms", []),
                "doors": h.get("doors"),
                "windows": h.get("windows"),
                "columns": h.get("columns"),
                "beams": h.get("beams"),
                "lintels": h.get("lintels"),
            }
            for h in houses
        ],
        "notes": [
            "QA detalhado de portas/escadas/GLB: tools/favela/qa_blender.py",
            "Renders: renders/favela/views/*.png",
        ],
    }
    path = os.path.join(OUT, "audit.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(audit, f, ensure_ascii=False, indent=2)
    print("audit:", path)
    print(json.dumps({k: audit[k] for k in ("bounds", "counts", "glb", "budget")},
                     ensure_ascii=False, indent=2)[:1800])


if __name__ == "__main__":
    main()
