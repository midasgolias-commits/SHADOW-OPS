"""Inspeciona os zumbis baixados: rig, ossos, malhas, animacoes e dimensoes."""
import bpy, os, sys, json
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FILES = {
    "pxltiger_base": r"assets\zombies\sketchfab\pxltiger_src\source\Zombie_unzipped\Zombie1.FBX",
    "pxltiger_gltf": r"assets\zombies\sketchfab\pxltiger\scene.gltf",
    "scream": r"assets\zombies\sketchfab\scream_src\source\zombie_scream.fbx",
    "grim": r"assets\zombies\sketchfab\grim_src\source\Zombie Static.fbx",
    "hazmat": r"assets\zombies\sketchfab\hazmat_src\source\ZombieCompleteAnimations.fbx",
}

def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def bbox(objs):
    pts = []
    for o in objs:
        if o.type != "MESH":
            continue
        for c in o.bound_box:
            pts.append(o.matrix_world @ Vector(c))
    if not pts:
        return None
    return (Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))),
            Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts))))

def report(key, rel):
    path = os.path.join(ROOT, rel)
    print("\n" + "=" * 70)
    print(f"FILE {key}: {rel}")
    if not os.path.exists(path):
        print("  AUSENTE")
        return
    clear()
    if path.lower().endswith((".gltf", ".glb")):
        bpy.ops.import_scene.gltf(filepath=path)
    else:
        bpy.ops.import_scene.fbx(filepath=path)
    arms = [o for o in bpy.data.objects if o.type == "ARMATURE"]
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    print("objetos:", len(bpy.data.objects), "armaduras:", [a.name for a in arms], "malhas:", [(m.name, len(m.data.vertices)) for m in meshes])
    for a in arms:
        print(f"  ARM {a.name}: ossos={len(a.data.bones)} escala={tuple(round(x,3) for x in a.matrix_world.to_scale())}")
        print("    bones:", [b.name for b in a.data.bones][:45])
        if a.animation_data and a.animation_data.action:
            print("    action atual:", a.animation_data.action.name)
    for m in meshes:
        dims = tuple(round(x, 3) for x in m.dimensions)
        print(f"  MESH {m.name}: verts={len(m.data.vertices)} dims={dims} mats={[ms.name for ms in m.data.materials]}")
    acts = sorted(bpy.data.actions, key=lambda x: x.name)
    for act in acts:
        print(f"  ACTION {act.name}: frames={tuple(round(x,1) for x in act.frame_range)} fcurves={len(act.fcurves)}")
    bb = bbox(meshes)
    if bb:
        print(f"  BBOX rest: {tuple(round(x,3) for x in bb[0])} .. {tuple(round(x,3) for x in bb[1])}  alt={round(bb[1].z-bb[0].z,3)}")

for k, v in FILES.items():
    report(k, v)
print("\nFIM")
