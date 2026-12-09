"""Inspeciona o personagem sobrevivente e o pacote de animacoes third person."""
import bpy, os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SURV = os.path.join(ROOT, r"assets\characters\survivor_female\extracted\source\Apocalypse Female Geared.fbx")
ANIM = os.path.join(ROOT, r"assets\anims\third_person\extracted\source\TPAnimations.fbx")


def dump(label, path):
    print("=" * 20, label, "=" * 20)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=path)
    bpy.context.scene.frame_set(0)
    arms = [o for o in bpy.data.objects if o.type == "ARMATURE"]
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    print("ARMATURES", [(a.name, len(a.data.bones)) for a in arms])
    for a in arms:
        print("BONES", a.name, sorted(b.name for b in a.data.bones))
    print("MESHES", [(m.name, len(m.data.vertices), len(m.data.polygons),
                     tuple(round(x, 2) for x in m.dimensions),
                     [ms.material.name if ms.material else None for ms in m.material_slots]) for m in meshes])
    print("MATS", [m.name for m in bpy.data.materials])
    for m in bpy.data.materials:
        if m.use_nodes:
            imgs = [(n.image.name if n.image else None) for n in m.node_tree.nodes if n.type == "TEX_IMAGE"]
            if imgs:
                print("MAT_IMG", m.name, imgs)
    print("ACTIONS", [(a.name, tuple(round(x, 1) for x in a.frame_range), len(a.fcurves)) for a in bpy.data.actions])
    for m in meshes:
        pts = [m.matrix_world @ v.co for v in m.data.vertices[:1]]
    if meshes:
        import mathutils
        pts = [m.matrix_world @ mathutils.Vector(c) for m in meshes for c in m.bound_box]
        lo = [min(p[i] for p in pts) for i in range(3)]
        hi = [max(p[i] for p in pts) for i in range(3)]
        print("BBOX lo", [round(x, 3) for x in lo], "hi", [round(x, 3) for x in hi])
    print("FIM", label)


dump("SURVIVOR", SURV)
dump("ANIMS", ANIM)
