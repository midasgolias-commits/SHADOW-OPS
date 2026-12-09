"""Detalhe do sobrevivente: bbox por objeto, escalas, grupos de vertices e imagens."""
import bpy, os
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SURV = os.path.join(ROOT, r"assets\characters\survivor_female\extracted\source\Apocalypse Female Geared.fbx")

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=SURV)
bpy.context.scene.frame_set(0)
bpy.context.view_layer.update()

print("=== OBJETOS ===")
for o in sorted(bpy.data.objects, key=lambda x: x.name):
    if o.type != "MESH":
        print("NAO_MESH", o.type, o.name, "parent", o.parent.name if o.parent else None)
        continue
    pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
    lo = [min(p[i] for p in pts) for i in range(3)]
    hi = [max(p[i] for p in pts) for i in range(3)]
    mods = [(m.type, getattr(m, "object", None).name if getattr(m, "object", None) else None) for m in o.modifiers]
    print("OBJ", o.name,
          "| lo", [round(x, 2) for x in lo], "hi", [round(x, 2) for x in hi],
          "| scale", tuple(round(x, 3) for x in o.scale),
          "| vgroups", len(o.vertex_groups), "| mods", mods,
          "| parent", o.parent.name if o.parent else None,
          "| mat", [s.material.name if s.material else None for s in o.material_slots])

print("=== ARMATURE ===")
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
print("ARM", arm.name, "scale", tuple(round(x, 3) for x in arm.scale), "loc", tuple(round(x, 3) for x in arm.location))
for b in arm.data.bones:
    if b.parent is None or b.name.endswith("Hips"):
        print("RAIZ", b.name, "head", tuple(round(x, 2) for x in b.head_local), "tail", tuple(round(x, 2) for x in b.tail_local))

print("=== IMAGENS ===")
for img in bpy.data.images:
    print("IMG", img.name, img.size[:], "packed", bool(img.packed_file), "path", (img.filepath or "")[-60:])

print("=== TEXTURAS NA PASTA ===")
tdir = os.path.join(ROOT, r"assets\characters\survivor_female\extracted\textures")
for f in sorted(os.listdir(tdir)):
    print("TEX", f, round(os.path.getsize(os.path.join(tdir, f)) / 1048576, 2), "MB")
print("FIM")
