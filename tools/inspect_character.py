"""Inspeciona o rig do soldado e compara com o da Izzy (para saber se as animações Mixamo servem).

Uso:
  blender --background --factory-startup --python tools/inspect_character.py -- <soldier.fbx> <izzy.fbx> <saida.json>

Saída: JSON com objetos, armaduras (ossos, hierarquia, posições), malhas (tris, materiais,
grupos de vértices), ações e imagens (tamanho, caminho, packed).
"""
import bpy
import json
import sys


def clean():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def import_fbx(path):
    bpy.ops.import_scene.fbx(
        filepath=path,
        use_anim=True,
        automatic_bone_orientation=False,
        ignore_leaf_bones=False,
    )
    bpy.context.view_layer.update()


def collect(label):
    out = {"label": label, "objects": [], "armatures": [], "meshes": [], "actions": [], "images": []}
    for o in bpy.data.objects:
        out["objects"].append({
            "name": o.name, "type": o.type,
            "parent": o.parent.name if o.parent else None,
            "loc": [round(v, 4) for v in o.location],
            "rot": [round(v, 4) for v in o.rotation_euler],
            "scale": [round(v, 4) for v in o.scale],
            "dims": [round(v, 4) for v in o.dimensions],
        })
        if o.type == 'ARMATURE':
            bones = []
            for b in o.data.bones:
                bones.append({
                    "name": b.name,
                    "parent": b.parent.name if b.parent else None,
                    "head": [round(v, 4) for v in b.head_local],
                    "tail": [round(v, 4) for v in b.tail_local],
                })
            out["armatures"].append({
                "name": o.name, "bones": bones, "count": len(bones),
                "scale": [round(v, 4) for v in o.scale],
                "rot": [round(v, 4) for v in o.rotation_euler],
            })
        if o.type == 'MESH':
            o.data.calc_loop_triangles()
            mats = []
            for m in o.data.materials:
                if not m:
                    continue
                imgs = []
                if m.use_nodes:
                    for n in m.node_tree.nodes:
                        if n.type == 'TEX_IMAGE' and n.image:
                            imgs.append({"img": n.image.name, "size": list(n.image.size), "file": n.image.filepath})
                mats.append({"name": m.name, "images": imgs})
            out["meshes"].append({
                "name": o.name, "verts": len(o.data.vertices),
                "polys": len(o.data.polygons), "tris": len(o.data.loop_triangles),
                "materials": mats, "vgroups": len(o.vertex_groups),
                "mods": [m.type for m in o.modifiers],
                "parent": o.parent.name if o.parent else None,
                "dims": [round(v, 4) for v in o.dimensions],
            })
    for a in bpy.data.actions:
        out["actions"].append({
            "name": a.name,
            "range": [round(v, 3) for v in a.frame_range],
            "fcurves": len(a.fcurves),
        })
    for img in bpy.data.images:
        if img.name == 'Render Result':
            continue
        out["images"].append({
            "name": img.name, "size": list(img.size), "file": img.filepath,
            "packed": bool(img.packed_file), "source": img.source,
        })
    return out


def summarize(d):
    arm = d["armatures"][0] if d["armatures"] else None
    print("\n===", d["label"], "===")
    if arm:
        print("armadura:", arm["name"], "| ossos:", arm["count"],
              "| escala:", arm["scale"], "| rot:", arm["rot"])
        print("primeiros 40 ossos:", ", ".join(b["name"] for b in arm["bones"][:40]))
    else:
        print("SEM ARMATURE")
    for m in d["meshes"]:
        print("malha:", m["name"], "| verts:", m["verts"], "| tris:", m["tris"],
              "| vgroups:", m["vgroups"], "| mods:", m["mods"], "| dims:", m["dims"])
        for mt in m["materials"]:
            print("   mat:", mt["name"], "| imgs:", [(i["img"], i["size"]) for i in mt["images"]])
    print("ações:", [(a["name"], a["range"]) for a in d["actions"]][:20])
    print("imagens:", [(i["name"], i["size"], i["packed"]) for i in d["images"]][:20])


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    soldier = argv[0]
    izzy = argv[1]
    out_path = argv[2]

    clean()
    import_fbx(soldier)
    s = collect("soldier")

    clean()
    import_fbx(izzy)
    i = collect("izzy")

    with open(out_path, "w", encoding="utf-8") as f:
        json.dump({"soldier": s, "izzy": i}, f, indent=1)

    summarize(s)
    summarize(i)
    print("\nJSON:", out_path)


main()
