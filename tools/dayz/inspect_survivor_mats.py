"""Materiais, objetos e imagens do GLB do sobrevivente."""
import bpy, os
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
GLB = os.path.join(ROOT, r"assets\characters\survivor_female\glb\survivor.glb")

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)
bpy.context.view_layer.update()

for m in bpy.data.materials:
    print("MAT", m.name, "blend", m.blend_method if hasattr(m, "blend_method") else "-")
    if not m.use_nodes:
        continue
    for n in m.node_tree.nodes:
        if n.type == "BSDF_PRINCIPLED":
            bc = n.inputs["Base Color"]
            print("  BSDF base", tuple(round(x, 3) for x in bc.default_value) if not bc.is_linked else "LIGADO",
                  "metal", round(n.inputs["Metallic"].default_value, 3),
                  "rough", round(n.inputs["Roughness"].default_value, 3),
                  "alpha", round(n.inputs["Alpha"].default_value, 3))
        if n.type == "TEX_IMAGE":
            print("  TEX", n.name, "->", n.image.name if n.image else None,
                  tuple(n.image.size) if n.image else None, "colorspace", n.image.colorspace_settings.name if n.image else "-")
        if n.type == "NORMAL_MAP":
            print("  NORMALMAP", n.name)
        if n.type == "MIX_RGB" or n.type == "MIX":
            print("  MIX", n.name, n.blend_type)

print("=== OBJETOS ===")
dg = bpy.context.evaluated_depsgraph_get()
for o in sorted((x for x in bpy.data.objects if x.type == "MESH"), key=lambda x: x.name):
    me = o.data
    mats = [s.material.name if s.material else None for s in o.material_slots]
    print("OBJ", o.name, "verts", len(me.vertices), "mats", mats,
          "vgroups", [g.name for g in o.vertex_groups][:6], "... total", len(o.vertex_groups))

print("=== IMAGENS ===")
for img in bpy.data.images:
    if img.size[0] == 0:
        continue
    px = list(img.pixels[:12])
    print("IMG", img.name, tuple(img.size), "primeiros", [round(x, 3) for x in px])
print("FIM")
