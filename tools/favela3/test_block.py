import bpy
import sys
import math
import os
from mathutils import Vector

ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
sys.path.insert(0, os.path.join(ROOT, "tools", "favela3"))
import favela_lib as L

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
L.build_materials()
b = L.Builder()

# chão e rua
L.terrace(b, -14, -16, 14, 16, 0.0, depth=2.0, top_mat="dirt")
L.slab_street(b, -14, -3.2, 14, 3.2, 0.03, "asphalt", curb=True)

# casa norte (frente para a rua)
L.house(b, -9, 4.2, -1.6, 12.5, 0.0, floors=2,
        wall_mats=("brick_red", "brick_red"), front="south",
        balcony=True, tank=True, ac=True, awning="tarp_blue", sign_mat="sign_1",
        door_mat="metal_door_green", bars=True, dish=True)
# casa sul
L.house(b, 1.0, 4.2, 8.5, 13.0, 0.0, floors=3,
        wall_mats=("plaster_white", "plaster_blue", "brick_dark"), front="south",
        tank=True, roof="flat", ac=True, bars=True)
# casa oeste
L.house(b, -13.5, -1.5, -7.0, 2.8, 0.0, floors=2,
        wall_mats=("plaster_yellow", "brick_red"), front="east",
        tank=True, bars=True, roof="shed")

# vegetação e poste
L.palm(b, 11.0, 8.0, 0.0, 9.0, seed=3)
L.palm(b, -11.5, 10.5, 0.0, 7.0, seed=7)
L.tree(b, 10.5, 14.0, 0.0, 6.0, 3.8, seed=2)
L.banana(b, -10.0, -12.0, 0.0, 2.2, seed=4)
L.bush(b, -6.0, -14.0, 0.0, 1.1, seed=5)
L.pole(b, 2.0, -3.6, 0.0, 9.0)
L.pole(b, 2.0, 3.8, 0.0, 8.0)
L.wire(b, (2.0, -3.6, 8.7), (2.0, 3.8, 7.7), 0.8)
L.wire(b, (-8.5, 4.2, 6.2), (2.0, -3.6, 8.5), 1.0)
L.wire(b, (8.0, 4.2, 9.0), (2.0, -3.6, 8.5), 1.1)

objs = b.finish()
print("objetos", len(objs), "coll", len(b.coll), "tris", sum(len(o.data.polygons) for o in objs))

# luz e céu
world = bpy.data.worlds.new("W"); sc.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs[0].default_value = (0.35, 0.52, 0.78, 1)
bg.inputs[1].default_value = 1.2

sun_data = bpy.data.lights.new("Sun", "SUN")
sun_data.energy = 4.0
sun_data.angle = math.radians(1.2)
sun = bpy.data.objects.new("Sun", sun_data)
sc.collection.objects.link(sun)
sun.rotation_euler = (math.radians(52), 0, math.radians(135))

# câmera rua
cam_data = bpy.data.cameras.new("Cam")
cam_data.lens = 26
cam = bpy.data.objects.new("Cam", cam_data)
sc.collection.objects.link(cam)
sc.camera = cam
cam.location = (0.5, -10.5, 1.7)
d = Vector((0.0, 6.0, 3.0)) - Vector(cam.location)
cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()

sc.render.engine = "BLENDER_EEVEE_NEXT"
sc.eevee.taa_render_samples = 48
sc.render.resolution_x = 1000
sc.render.resolution_y = 640
sc.render.resolution_percentage = 100
sc.view_settings.look = "AgX - Medium High Contrast"
sc.render.filepath = os.path.join(ROOT, "renders", "favela3", "test_block.png")
os.makedirs(os.path.dirname(sc.render.filepath), exist_ok=True)
bpy.ops.render.render(write_still=True)
print("RENDER OK", sc.render.filepath)

# câmera aérea
cam.location = (18, -20, 22)
d = Vector((-2, 6, 4)) - Vector(cam.location)
cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
sc.render.filepath = os.path.join(ROOT, "renders", "favela3", "test_block_aerea.png")
bpy.ops.render.render(write_still=True)
print("RENDER AEREO OK")
