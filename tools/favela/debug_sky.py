import math
import os

import bpy

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
OUT = os.path.join(ROOT, "renders", "favela", "views_sky_debug")
os.makedirs(OUT, exist_ok=True)
TEX = os.path.join(ROOT, "assets", "maps", "favela", "tex", "sky_pano4_seamless.jpg")

bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, "renders", "favela", "favela_test.blend"))
scene = bpy.context.scene
for o in scene.objects:
    if o.type == "MESH":
        o.hide_render = True

world = scene.world
nt = world.node_tree
nt.nodes.clear()
env = nt.nodes.new("ShaderNodeTexEnvironment")
env.image = bpy.data.images.load(TEX, check_existing=True)
bg = nt.nodes.new("ShaderNodeBackground")
bg.inputs["Strength"].default_value = 1.0
out = nt.nodes.new("ShaderNodeOutputWorld")
nt.links.new(env.outputs["Color"], bg.inputs["Color"])
nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

cam_data = bpy.data.cameras.new("DebugCam")
cam_data.lens = 35
cam = bpy.data.objects.new("DebugCam", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam
scene.render.resolution_x = 640
scene.render.resolution_y = 360
scene.render.resolution_percentage = 100
try:
    scene.eevee.taa_render_samples = 8
except Exception:
    pass

for pitch in (0, 15, 30, 60):
    cam.location = (0, 0, 40)
    cam.rotation_euler = (math.radians(90 - pitch), 0, 0)
    scene.render.filepath = os.path.join(OUT, f"simple_{pitch}.png")
    bpy.ops.render.render(write_still=True)
    print("OK", pitch)
