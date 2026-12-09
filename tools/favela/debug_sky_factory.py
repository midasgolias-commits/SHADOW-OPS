import math
import os

import bpy

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
OUT = os.path.join(ROOT, "renders", "favela", "views_sky_debug")
TEX = os.path.join(ROOT, "assets", "maps", "favela", "tex", "sky_pano4_seamless.jpg")

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
world = bpy.data.worlds.new("W")
scene.world = world
world.use_nodes = True
nt = world.node_tree
nt.nodes.clear()
env = nt.nodes.new("ShaderNodeTexEnvironment")
env.image = bpy.data.images.load(TEX)
bg = nt.nodes.new("ShaderNodeBackground")
bg.inputs["Strength"].default_value = 1.0
out = nt.nodes.new("ShaderNodeOutputWorld")
nt.links.new(env.outputs["Color"], bg.inputs["Color"])
nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

cam_data = bpy.data.cameras.new("C")
cam_data.lens = 35
cam = bpy.data.objects.new("C", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam
cam.location = (0, 0, 2)
scene.render.engine = "BLENDER_EEVEE_NEXT"
scene.render.resolution_x = 640
scene.render.resolution_y = 360
scene.render.film_transparent = False
scene.eevee.taa_render_samples = 8
for pitch in (0, 5, 10, 15, 20, 30, 45):
    cam.rotation_euler = (math.radians(90 + pitch), 0, 0)
    scene.render.filepath = os.path.join(OUT, f"real_{pitch}.png")
    bpy.ops.render.render(write_still=True)
    print("OK", pitch)
