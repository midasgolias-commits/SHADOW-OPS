import math
import os

import bpy
from mathutils import Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
OUT = os.path.join(ROOT, "renders", "favela", "views_sky_debug")
TEX = os.path.join(ROOT, "assets", "maps", "favela", "tex", "sky_pano4_seamless.jpg")

scene = bpy.context.scene
cd = bpy.data.cameras.new("IsoMirante")
cd.lens = 30
cd.clip_end = 600
cam = bpy.data.objects.new("IsoMirante", cd)
scene.collection.objects.link(cam)
scene.camera = cam
cam.location = (28.9, 26.7, 10.95)
d = Vector((110.0, 14.0, 13.0)) - cam.location
cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
scene.render.resolution_x = 640
scene.render.resolution_y = 360
scene.eevee.taa_render_samples = 8
scene.view_settings.exposure = 1.05

orig = scene.world


def shot(name):
    scene.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("OK", name)


shot("m_full_curworld")

simple = bpy.data.worlds.new("SimpleSky")
simple.use_nodes = True
nt = simple.node_tree
nt.nodes.clear()
env = nt.nodes.new("ShaderNodeTexEnvironment")
env.image = bpy.data.images.load(TEX)
bg = nt.nodes.new("ShaderNodeBackground")
bg.inputs["Strength"].default_value = 0.8
out = nt.nodes.new("ShaderNodeOutputWorld")
nt.links.new(env.outputs["Color"], bg.inputs["Color"])
nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
scene.world = simple
shot("m_full_simpleworld")

scene.world = orig
for o in bpy.data.objects:
    if o.type == "MESH":
        o.hide_render = True
shot("m_nomesh_curworld")

scene.world = simple
shot("m_nomesh_simpleworld")

# com o mundo original, mas sem o mix (pano puro) e sem saturação
for o in bpy.data.objects:
    if o.type == "MESH":
        o.hide_render = False
scene.world = orig
nt2 = orig.node_tree
gmix = next(n for n in nt2.nodes if n.type == "MIX_RGB" and n.blend_type == "MIX")
gmix.inputs["Fac"].default_value = 0.0
shot("m_full_pano_only")
