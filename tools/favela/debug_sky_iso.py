import math
import os

import bpy

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
OUT = os.path.join(ROOT, "renders", "favela", "views_sky_debug")

scene = bpy.context.scene
# remove tudo que não é câmera/luz: só o world deve aparecer
for o in list(bpy.data.objects):
    if o.type not in ("CAMERA", "LIGHT"):
        bpy.data.objects.remove(o, do_unlink=True)

cd = bpy.data.cameras.new("IsoCam")
cd.lens = 35
cam = bpy.data.objects.new("IsoCam", cd)
scene.collection.objects.link(cam)
scene.camera = cam
cam.location = (0, 0, 2)
cam.rotation_euler = (math.radians(100), 0, 0)
scene.render.engine = "BLENDER_EEVEE_NEXT"
scene.render.resolution_x = 640
scene.render.resolution_y = 360
scene.eevee.taa_render_samples = 8

nt = scene.world.node_tree
nodes = nt.nodes
env = next(n for n in nodes if n.type == "TEX_ENVIRONMENT")
gmix = next(n for n in nodes if n.type == "MIX_RGB" and n.blend_type == "MIX")
mp = next(n for n in nodes if n.type == "MAPPING")
tc = next(n for n in nodes if n.type == "TEX_COORD")

print("ENV", env.image.filepath, tuple(env.image.size), env.image.colorspace_settings.name,
      "projection", env.projection)


def shot(name):
    scene.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("OK", name)


shot("iso_world_default")
gmix.inputs["Fac"].default_value = 0.0
shot("iso_pano_pure")
gmix.inputs["Fac"].default_value = 0.22

# sem o Mapping: Generated direto no environment
for l in list(env.inputs["Vector"].links):
    nt.links.remove(l)
nt.links.new(tc.outputs["Generated"], env.inputs["Vector"])
shot("iso_nomap")

# cor forçada e recarregamento do arquivo
env.image.colorspace_settings.name = "sRGB"
env.image.reload()
shot("iso_reload")

# direção constante no eixo +X (deve mostrar uma faixa específica do pano)
for l in list(env.inputs["Vector"].links):
    nt.links.remove(l)
comb = nodes.new("ShaderNodeCombineXYZ")
comb.inputs[0].default_value = 1.0
comb.inputs[1].default_value = 0.0
comb.inputs[2].default_value = 0.0
nt.links.new(comb.outputs["Vector"], env.inputs["Vector"])
shot("iso_dirx")

# direção +Y (outro lado do pano)
comb.inputs[0].default_value = 0.0
comb.inputs[1].default_value = 1.0
shot("iso_diry")
