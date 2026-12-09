"""Renderiza a foto 360x560 do Urban Black Guy para a mochila, com fundo transparente.

Uso:
  blender --background --factory-startup --python tools/urban/menu_photo.py
"""
import bpy, os
from mathutils import Vector

ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
BLEND = os.path.join(ROOT, "renders", "characters", "urban_black_guy", "urban_rigged_final.blend")
OUT = os.path.join(ROOT, "renders", "characters", "urban_black_guy", "menu_urban.png")

bpy.ops.wm.open_mainfile(filepath=BLEND)
sc = bpy.context.scene
arm = bpy.data.objects['urban_rig']

# pose neutra (o blend pode ter ficado com a última pose de QA)
if arm.animation_data:
    arm.animation_data.action = None
for pb in arm.pose.bones:
    pb.location = (0, 0, 0)
    pb.rotation_quaternion = (1, 0, 0, 0)
    pb.rotation_euler = (0, 0, 0)
    pb.scale = (1, 1, 1)
bpy.context.view_layer.update()

for o in list(bpy.data.objects):
    if o.type in {'CAMERA', 'LIGHT'}:
        bpy.data.objects.remove(o, do_unlink=True)

sc.render.engine = 'BLENDER_EEVEE_NEXT'
sc.render.resolution_x = 700
sc.render.resolution_y = 1000
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_mode = 'RGBA'
sc.render.film_transparent = True
sc.eevee.taa_render_samples = 48
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Medium High Contrast'

world = sc.world or bpy.data.worlds.new('W')
sc.world = world
world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == 'BACKGROUND')
bg.inputs[0].default_value = (0.08, 0.09, 0.11, 1)
bg.inputs[1].default_value = 0.9

def area(name, loc, energy, color, size):
    d = bpy.data.lights.new(name, 'AREA')
    d.energy = energy; d.color = color; d.size = size
    o = bpy.data.objects.new(name, d); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector((0, 0, 1.1)) - o.location).to_track_quat('-Z', 'Y').to_euler()

# luz frontal 3/4 + preenchimento azul + recorte nas costas
area('urban_key', (2.8, -3.6, 2.6), 1100, (1.0, 0.95, 0.88), 3.0)
area('urban_fill', (-3.0, -2.4, 1.5), 520, (0.65, 0.78, 1.0), 3.5)
area('urban_rim', (-0.6, 3.4, 2.6), 780, (1.0, 0.84, 0.7), 2.6)
area('urban_top', (0.0, -0.4, 4.0), 300, (1.0, 0.97, 0.92), 2.0)

camd = bpy.data.cameras.new('urban_menu_cam')
cam = bpy.data.objects.new('urban_menu_cam', camd)
sc.collection.objects.link(cam); sc.camera = cam
camd.lens = 68
cam.location = (2.55, -3.65, 1.3)
cam.rotation_euler = (Vector((0, 0, 1.0)) - cam.location).to_track_quat('-Z', 'Y').to_euler()

sc.render.filepath = OUT
bpy.ops.render.render(write_still=True)
print('MENU', OUT)
