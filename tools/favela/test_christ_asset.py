"""Testa o asset do Cristo Redentor: escala, eixo, frente e silhueta.

Uso:
  $env:CHRIST_OBJ="...\\Christ the Redeemer-bl.obj"
  blender --background --factory-startup --python tools/favela/test_christ_asset.py

Gera 4 vistas ortográficas em renders/favela/christ_test/ e imprime o bbox.
"""
import math
import os

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.environ.get("CHRIST_OUT") or os.path.join(ROOT, "renders", "favela", "christ_test")
OBJ = os.environ.get("CHRIST_OBJ") or os.path.join(
    ROOT, "assets", "maps", "favela", "models", "src", "christ",
    "Christ the Redeemer-bl.obj")
os.makedirs(OUT, exist_ok=True)

# limpa a cena
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob, do_unlink=True)

if OBJ.lower().endswith((".glb", ".gltf")):
    bpy.ops.import_scene.gltf(filepath=OBJ)
else:
    bpy.ops.wm.obj_import(filepath=OBJ)
meshes = [o for o in bpy.context.selected_objects if o.type == "MESH"]
if not meshes:
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
assert meshes, "arquivo sem mesh"
for o in meshes:
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

mn = Vector((1e9, 1e9, 1e9))
mx = Vector((-1e9, -1e9, -1e9))
for o in meshes:
    for v in o.data.vertices:
        w = o.matrix_world @ v.co
        mn.x = min(mn.x, w.x); mn.y = min(mn.y, w.y); mn.z = min(mn.z, w.z)
        mx.x = max(mx.x, w.x); mx.y = max(mx.y, w.y); mx.z = max(mx.z, w.z)
size = mx - mn
print("BBOX min", tuple(round(x, 3) for x in mn),
      "max", tuple(round(x, 3) for x in mx),
      "size", tuple(round(x, 3) for x in size))

# normaliza: base no chão, centro em X/Y, altura de 30 m (estátua real)
scale = 30.0 / size.z
for o in meshes:
    o.scale = (scale, scale, scale)
    o.location = (-(mn.x + mx.x) / 2 * scale, -(mn.y + mx.y) / 2 * scale, -mn.z * scale)
bpy.context.view_layer.objects.active = meshes[0]
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

# fundo claro e luz neutra
world = bpy.data.worlds.new("W")
bpy.context.scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.72, 0.76, 0.82, 1)
world.node_tree.nodes["Background"].inputs[1].default_value = 1.0

sun = bpy.data.lights.new("Sun", "SUN")
sun.energy = 3.2
sun.angle = math.radians(8)
so = bpy.data.objects.new("Sun", sun)
bpy.context.scene.collection.objects.link(so)
so.rotation_euler = (math.radians(55), 0, math.radians(-35))

cam_data = bpy.data.cameras.new("Cam")
cam_data.type = "ORTHO"
cam_data.ortho_scale = 34
cam = bpy.data.objects.new("Cam", cam_data)
bpy.context.scene.collection.objects.link(cam)
bpy.context.scene.camera = cam
scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE_NEXT"
scene.render.resolution_x = 700
scene.render.resolution_y = 700
scene.render.film_transparent = False
scene.view_settings.view_transform = "AgX"

# frente = -Y (câmera olha para +Y); as outras vistas giram em torno de Z
for name, (cx, cy, cz) in {
    "front": (0, -70, 15),
    "back": (0, 70, 15),
    "left": (-70, 0, 15),
    "right": (70, 0, 15),
    "iso": (-45, -55, 32),
}.items():
    cam.location = (cx, cy, cz)
    direction = Vector((0, 0, 14)) - cam.location
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    if name == "iso":
        cam_data.type = "PERSP"
        cam_data.lens = 55
    else:
        cam_data.type = "ORTHO"
        cam_data.ortho_scale = 34
    scene.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("saved", scene.render.filepath)
