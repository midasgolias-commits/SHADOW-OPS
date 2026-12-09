"""Prepara o asset baixado do Cristo Redentor para o mapa.

- Importa o OBJ high-poly (186.966 faces) baixado da Creazilla.
- Decima para ~24k triângulos (silhueta limpa de perto, orçamento controlado).
- Normaliza: base no chão (z=0), centro em X/Y, altura de 30 m (estátua real).
- Material de pedra-sabão clara, rugoso.
- Exporta `christ.glb` para o pipeline de `models.py`.

Variáveis:
  CHRIST_SRC   caminho do OBJ (default: high-poly)
  CHRIST_TRIS  alvo de triângulos (default: 24000)

O asset original e a licença ficam em `models/src/christ/`.
"""
import math
import os

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
SRC = os.path.join(ROOT, "assets", "maps", "favela", "models", "src", "christ")
OBJ = os.environ.get("CHRIST_SRC") or os.path.join(SRC, "Christ the Redeemer.obj")
OUT = os.path.join(SRC, "christ.glb")
HEIGHT = 30.0
TARGET_TRIS = int(os.environ.get("CHRIST_TRIS", "24000"))

for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob, do_unlink=True)

bpy.ops.wm.obj_import(filepath=OBJ)
meshes = [o for o in bpy.context.selected_objects if o.type == "MESH"]
assert meshes, "OBJ sem mesh"
for o in meshes:
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
bpy.ops.object.select_all(action="DESELECT")
for o in meshes:
    o.select_set(True)
bpy.context.view_layer.objects.active = meshes[0]
if len(meshes) > 1:
    bpy.ops.object.join()
obj = bpy.context.view_layer.objects.active
obj.name = "christ_source"

mn = Vector((1e9, 1e9, 1e9))
mx = Vector((-1e9, -1e9, -1e9))
for v in obj.data.vertices:
    w = obj.matrix_world @ v.co
    mn.x = min(mn.x, w.x); mn.y = min(mn.y, w.y); mn.z = min(mn.z, w.z)
    mx.x = max(mx.x, w.x); mx.y = max(mx.y, w.y); mx.z = max(mx.z, w.z)
size = mx - mn
print("origem bbox", tuple(round(x, 3) for x in size))

tris_before = sum(max(0, len(p.vertices) - 2) for p in obj.data.polygons)
print("tris antes", tris_before)
if tris_before > TARGET_TRIS:
    mod = obj.modifiers.new("dec", "DECIMATE")
    mod.decimate_type = "COLLAPSE"
    mod.ratio = TARGET_TRIS / tris_before
    mod.use_collapse_triangulate = True
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=mod.name)
tris_after = sum(max(0, len(p.vertices) - 2) for p in obj.data.polygons)
print("tris depois", tris_after)

# recalcula o bbox depois da decimação
mn = Vector((1e9, 1e9, 1e9))
mx = Vector((-1e9, -1e9, -1e9))
for v in obj.data.vertices:
    w = obj.matrix_world @ v.co
    mn.x = min(mn.x, w.x); mn.y = min(mn.y, w.y); mn.z = min(mn.z, w.z)
    mx.x = max(mx.x, w.x); mx.y = max(mx.y, w.y); mx.z = max(mx.z, w.z)

s = HEIGHT / (mx.z - mn.z)
obj.scale = (s, s, s)
bpy.ops.object.transform_apply(scale=True)

mn = Vector((1e9, 1e9, 1e9))
mx = Vector((-1e9, -1e9, -1e9))
for v in obj.data.vertices:
    w = obj.matrix_world @ v.co
    mn.x = min(mn.x, w.x); mn.y = min(mn.y, w.y); mn.z = min(mn.z, w.z)
    mx.x = max(mx.x, w.x); mx.y = max(mx.y, w.y); mx.z = max(mx.z, w.z)
cx, cy = (mn.x + mx.x) / 2, (mn.y + mx.y) / 2
for v in obj.data.vertices:
    v.co.x -= cx
    v.co.y -= cy
    v.co.z -= mn.z
obj.data.update()

mat = bpy.data.materials.new("soapstone")
mat.use_nodes = True
bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
bsdf.inputs["Base Color"].default_value = (0.78, 0.76, 0.71, 1.0)
bsdf.inputs["Roughness"].default_value = 0.84
bsdf.inputs["Metallic"].default_value = 0.0
obj.data.materials.clear()
obj.data.materials.append(mat)
for p in obj.data.polygons:
    p.material_index = 0

for p in obj.data.polygons:
    p.use_smooth = True
try:
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(32))
except Exception as e:
    print("shade_smooth_by_angle indisponivel:", e)

bpy.ops.object.select_all(action="DESELECT")
obj.select_set(True)
bpy.context.view_layer.objects.active = obj
bpy.ops.export_scene.gltf(
    filepath=OUT, export_format="GLB", use_selection=True,
    export_apply=True, export_yup=True)
print("exportado", OUT)
print("tris", tris_after,
      "dims", tuple(round(x, 2) for x in (mx.x - mn.x, mx.y - mn.y, mx.z - mn.z)))
