"""Render de QA das mÃ£os fechadas do Urban (antes/depois sÃ£o blends diferentes)."""
import os
import bpy
from mathutils import Vector

ROOT = r"C:\Users\Coutinho\Documents\Projeto PadrÃ£o\SHADOW-OPS"
RENDERS = os.path.join(ROOT, "renders", "characters", "urban_black_guy")
BLEND = os.path.join(RENDERS, "urban_rigged_grip.blend")
OUT = os.path.join(RENDERS, "grip")
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.open_mainfile(filepath=BLEND)
sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE_NEXT'
sc.render.resolution_x = 700
sc.render.resolution_y = 700
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = 'PNG'
sc.view_settings.exposure = 0.3

# luzes simples
for name, loc, energy, size in [
    ('Key', (1.2, -1.8, 2.2), 500, 1.2),
    ('Fill', (-1.0, -0.8, 1.4), 220, 1.0),
    ('Rim', (0.3, 1.2, 2.0), 300, 1.0),
]:
    ld = bpy.data.lights.new(name, 'AREA')
    ld.energy = energy
    ld.shape = 'DISK'
    ld.size = size
    lo = bpy.data.objects.new(name, ld)
    sc.collection.objects.link(lo)
    lo.location = loc
    lo.rotation_euler = (Vector((0.45, -0.25, 1.05)) - lo.location).to_track_quat('-Z', 'Y').to_euler()

world = bpy.data.worlds.new('GripWorld') if not sc.world else sc.world
sc.world = world
world.use_nodes = True
world.node_tree.nodes['Background'].inputs['Color'].default_value = (0.08, 0.09, 0.1, 1)
world.node_tree.nodes['Background'].inputs['Strength'].default_value = 1.0

cam_data = bpy.data.cameras.new('GripCam')
cam_data.lens = 85
cam = bpy.data.objects.new('GripCam', cam_data)
sc.collection.objects.link(cam)
sc.camera = cam

SHOTS = [
    ('left_front', (0.95, -0.85, 1.10), (0.48, -0.27, 1.07)),
    ('left_side', (0.10, -0.55, 1.06), (0.48, -0.27, 1.07)),
    ('left_top', (0.55, -0.45, 1.45), (0.48, -0.27, 1.05)),
    ('right_front', (-0.95, -0.85, 1.10), (-0.48, -0.27, 1.07)),
    ('right_side', (-0.10, -0.55, 1.06), (-0.48, -0.27, 1.07)),
]
for name, loc, target in SHOTS:
    cam.location = loc
    cam.rotation_euler = (Vector(target) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(OUT, name + '.png')
    bpy.ops.render.render(write_still=True)
    print('RENDER', name)
print('DONE')

