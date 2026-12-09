"""Prepara o FBX de upload do Mixamo: malha unica, sem rig, centrada e com texturas embutidas.

Uso: blender --background --python tools\\dayz\\prep_mixamo.py -- man
     blender --background --python tools\\dayz\\prep_mixamo.py -- ray
"""
import bpy, os, sys
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TAG = "man"
LITE = False
for a in sys.argv:
    if a in ("man", "ray"):
        TAG = a
    if a == "lite":
        LITE = True

SRC = os.path.join(ROOT, "assets", "characters", "game", f"player_{TAG}.blend")
OUT = os.path.join(ROOT, "assets", "characters", "mixamo")
os.makedirs(OUT, exist_ok=True)
DST = os.path.join(OUT, f"{TAG}_upload{'_lite' if LITE else ''}.fbx")

bpy.ops.wm.open_mainfile(filepath=SRC)
print("### PREP", TAG, "lite" if LITE else "")

# tira o rig e os pesos: o Mixamo vai criar o esqueleto dele
for o in bpy.data.objects:
    if o.type != "MESH":
        continue
    o.parent = None
    for m in list(o.modifiers):
        if m.type == "ARMATURE":
            o.modifiers.remove(m)
    o.vertex_groups.clear()

for o in list(bpy.data.objects):
    if o.type != "MESH":
        bpy.data.objects.remove(o, do_unlink=True)

meshes = [o for o in bpy.data.objects if o.type == "MESH"]
for o in meshes:
    while len(o.data.uv_layers) > 1:
        o.data.uv_layers.remove(o.data.uv_layers[-1])
    if len(o.data.uv_layers) == 0:
        o.data.uv_layers.new(name="UVMap")

# junta tudo numa malha so (o Mixamo espera um personagem unico)
bpy.ops.object.select_all(action="DESELECT")
for o in meshes:
    o.select_set(True)
bpy.context.view_layer.objects.active = meshes[0]
bpy.ops.object.join()
ob = bpy.context.object
ob.name = "Character"
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

if LITE:
    before = len(ob.data.polygons)
    mod = ob.modifiers.new("Dec", "DECIMATE")
    mod.ratio = 0.5
    mod.use_collapse_triangulate = True
    bpy.ops.object.modifier_apply(modifier=mod.name)
    print("LITE", before, "->", len(ob.data.polygons))

# centro no eixo X/Y e pes no chao (z=0)
bpy.context.view_layer.update()
pts = [ob.matrix_world @ v.co for v in ob.data.vertices]
lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
ob.location.x -= (lo.x + hi.x) / 2
ob.location.y -= (lo.y + hi.y) / 2
ob.location.z -= lo.z
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
bpy.context.view_layer.update()
pts = [ob.matrix_world @ v.co for v in ob.data.vertices]
print("ALTURA", round(max(p.z for p in pts) - min(p.z for p in pts), 3),
      "verts", len(ob.data.vertices), "tris", len(ob.data.polygons))
print("MATERIAIS", [m.name for m in ob.data.materials if m])

bpy.ops.object.select_all(action="DESELECT")
ob.select_set(True)
bpy.context.view_layer.objects.active = ob
bpy.ops.export_scene.fbx(
    filepath=DST, use_selection=True, object_types={"MESH"},
    embed_textures=True, path_mode="COPY",
    add_leaf_bones=False, bake_anim=False, apply_scale_options="FBX_SCALE_NONE",
)
print("FBX", DST, os.path.getsize(DST), "bytes")
print("FIM")
