import bpy
import os
import sys
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import core

core.init_materials()
# limpa a cena
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)

# plano vertical com a textura da folha
mesh = bpy.data.meshes.new("leafplane")
verts = [(-1.6, 0, -1.6), (1.6, 0, -1.6), (1.6, 0, 1.6), (-1.6, 0, 1.6)]
faces = [(0, 1, 2, 3)]
mesh.from_pydata(verts, [], faces)
mesh.update()
uv = mesh.uv_layers.new(name="UVMap")
for i, co in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
    uv.data[i].uv = co
obj = bpy.data.objects.new("leafplane", mesh)
bpy.context.scene.collection.objects.link(obj)
obj.data.materials.append(core.MATS["leaf_palm"])

# luz e câmera
sd = bpy.data.lights.new("sun", "SUN")
sd.energy = 5
so = bpy.data.objects.new("sun", sd)
bpy.context.scene.collection.objects.link(so)
so.rotation_euler = (0.9, 0.0, -0.8)

cd = bpy.data.cameras.new("cam")
cd.lens = 50
cam = bpy.data.objects.new("cam", cd)
bpy.context.scene.collection.objects.link(cam)
cam.location = (0, -8, 0)
d = Vector((0, 0, 0)) - cam.location
cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
bpy.context.scene.camera = cam

sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE_NEXT"
sc.render.resolution_x = 512
sc.render.resolution_y = 512
sc.render.film_transparent = False
sc.world.use_nodes = True
bg = next(n for n in sc.world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = (0.05, 0.05, 0.08, 1)
bg.inputs[1].default_value = 1.0

# render original
sc.render.filepath = os.path.join(core.RENDERS, "leaf_test_orig.png")
bpy.ops.render.render(write_still=True)

# render com specular zero
bsdf = next(n for n in core.MATS["leaf_palm"].node_tree.nodes if n.type == "BSDF_PRINCIPLED")
bsdf.inputs["Specular IOR Level"].default_value = 0.0
sc.render.filepath = os.path.join(core.RENDERS, "leaf_test_nospec.png")
bpy.ops.render.render(write_still=True)

# render com alpha threshold baixo
core.MATS["leaf_palm"].alpha_threshold = 0.05
sc.render.filepath = os.path.join(core.RENDERS, "leaf_test_alpha.png")
bpy.ops.render.render(write_still=True)
print("ok leaf")
