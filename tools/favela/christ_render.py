"""Renderiza o Cristo fonte de 4 lados."""
import bpy, os
from mathutils import Vector

SRC = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS\assets\maps\favela\models\src\christ\christ.glb"
OUT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS\renders\favela\christ_qa"
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
obj = next(o for o in bpy.data.objects if o.type == 'MESH')
scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE_NEXT'
scene.render.resolution_x = 600
scene.render.resolution_y = 800
scene.world = bpy.data.worlds.new('W'); scene.world.use_nodes = True
scene.world.node_tree.nodes['Background'].inputs[0].default_value = (.55, .65, .8, 1)
sd = bpy.data.lights.new('Sun', 'SUN'); sd.energy = 4
so = bpy.data.objects.new('Sun', sd); scene.collection.objects.link(so)
so.rotation_euler = (.9, .2, .7)
cd = bpy.data.cameras.new('Cam'); cd.lens = 60
cam = bpy.data.objects.new('Cam', cd); scene.collection.objects.link(cam); scene.camera = cam
ctr = Vector((0, 0, 16))
for name, off in {'px': (60, 0, 18), 'nx': (-60, 0, 18), 'py': (0, 60, 18), 'ny': (0, -60, 18)}.items():
    loc = ctr + Vector(off)
    cam.location = loc
    cam.rotation_euler = (ctr - loc).to_track_quat('-Z', 'Y').to_euler()
    scene.render.filepath = os.path.join(OUT, name + '.png')
    bpy.ops.render.render(write_still=True)
print('DONE')
