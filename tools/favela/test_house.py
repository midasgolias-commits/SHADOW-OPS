"""Teste isolado de uma casa (roda dentro do Blender)."""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy
from mathutils import Vector
import core
import housegen

core.reset()
core.init_materials()

# plataforma de teste
core.platform(-8, -8, 8, 8, 0, top_mat="paver_gray", base_mat="concrete", base_th=0.6)
# calçada em volta
core.B.add_box(core.MATS["sidewalk"], -8, -8, 0, 8, -6.5, 0.12, coll=True)
core.B.add_box(core.MATS["sidewalk"], -8, 6.5, 0, 8, 8, 0.12, coll=True)

housegen.build_house(0, 0, 0.0, 5.2, 10.0, floors=2, yaw=0, seed=7,
                     enterable=True, shop=False, roof="flat", name="teste")

core.B.flush()
print("casas:", len(housegen.HOUSES), housegen.HOUSES[-1])
print("stats:", core.STATS, "colliders:", len(core.COLL), "mats:", len(core.MATS))

# ---------------------------------------------------------------- luz/camera
scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE_NEXT"
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.resolution_percentage = 100
try:
    scene.eevee.taa_render_samples = 48
except Exception:
    pass
try:
    scene.eevee.use_raytracing = True
except Exception:
    pass
try:
    scene.view_settings.look = "AgX - Medium High Contrast"
except Exception:
    pass
scene.view_settings.exposure = 0.35

world = bpy.data.worlds.new("W")
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs[0].default_value = (0.48, 0.62, 0.80, 1)
bg.inputs[1].default_value = 0.9
scene.world = world

sun_data = bpy.data.lights.new("Sun", "SUN")
sun_data.energy = 4.2
sun_data.angle = math.radians(3.0)
sun_data.color = (1.0, 0.82, 0.62)
sun = bpy.data.objects.new("Sun", sun_data)
scene.collection.objects.link(sun)
sun.rotation_euler = (math.radians(58), 0, math.radians(38))

# chão de terra ao redor
core.B.add_box(core.MATS["dirt"], -40, -40, -1.2, 40, 40, -0.05, coll=False)
core.B.flush()

cam_data = bpy.data.cameras.new("Cam")
cam_data.lens = 35
cam = bpy.data.objects.new("Cam", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam
cam.location = (9.5, -13.5, 7.0)
target = Vector((0.0, 0.0, 2.4))
d = target - cam.location
cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

out = os.path.join(core.RENDERS, "test_house.png")
os.makedirs(core.RENDERS, exist_ok=True)
scene.render.filepath = out
bpy.ops.render.render(write_still=True)
print("render:", out)

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(core.RENDERS, "test_house.blend"))
