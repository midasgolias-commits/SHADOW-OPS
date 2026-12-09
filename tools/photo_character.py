"""Renderiza a foto de menu de um personagem (360x560, fundo transparente).

Uso:
  blender --background --factory-startup --python tools/photo_character.py -- <blend> <saida.png> [acao] [quadro] [alturaFoco]

Mesma luz/câmera da foto do soldado, para as fotos ficarem consistentes no menu.
"""
import bpy, os, sys
from mathutils import Vector

a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
BLEND, OUT = os.path.abspath(a[0]), os.path.abspath(a[1])
ACTION = a[2] if len(a) > 2 else 'idle'
FRAME = int(a[3]) if len(a) > 3 else 10
FOCUS = float(a[4]) if len(a) > 4 else 0.95

bpy.ops.wm.open_mainfile(filepath=BLEND)
sc = bpy.context.scene
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')

act = bpy.data.actions.get(ACTION) or next((x for x in bpy.data.actions if x.name.startswith(ACTION)), None)
if act:
    if arm.animation_data is None:
        arm.animation_data_create()
    arm.animation_data.action = act
    try:
        if act.slots:
            arm.animation_data.action_slot = act.slots[0]
    except Exception:
        pass
    print('acao', act.name)
sc.frame_set(FRAME)
bpy.context.view_layer.update()

try:
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
except TypeError:
    sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x = 360
sc.render.resolution_y = 560
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_mode = 'RGBA'
sc.render.film_transparent = True
sc.eevee.taa_render_samples = 48
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Medium High Contrast'

if sc.world is None:
    sc.world = bpy.data.worlds.new('World')
sc.world.use_nodes = True
bg = sc.world.node_tree.nodes.get('Background')
bg.inputs[0].default_value = (0.05, 0.055, 0.065, 1)
bg.inputs[1].default_value = 0.7

bpy.ops.object.light_add(type='AREA', location=(2.6, -3.2, 3.3))
key = bpy.context.object
key.data.energy = 650; key.data.size = 3.0; key.data.color = (1.0, 0.96, 0.9)
key.rotation_euler = (Vector((0, 0, 1.05)) - key.location).to_track_quat('-Z', 'Y').to_euler()
bpy.ops.object.light_add(type='AREA', location=(-3.2, -2.0, 1.8))
fill = bpy.context.object
fill.data.energy = 230; fill.data.size = 4.0; fill.data.color = (0.72, 0.82, 1.0)
fill.rotation_euler = (Vector((0, 0, 1.0)) - fill.location).to_track_quat('-Z', 'Y').to_euler()
bpy.ops.object.light_add(type='AREA', location=(-1.0, 3.2, 3.0))
rim = bpy.context.object
rim.data.energy = 500; rim.data.size = 2.0; rim.data.color = (1.0, 0.93, 0.82)
rim.rotation_euler = (Vector((0, 0, 1.35)) - rim.location).to_track_quat('-Z', 'Y').to_euler()

bpy.ops.object.camera_add(location=(2.35, -3.45, 1.32))
cam = bpy.context.object
cam.data.lens = 50
cam.rotation_euler = (Vector((0, 0, FOCUS)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
sc.camera = cam

os.makedirs(os.path.dirname(OUT), exist_ok=True)
sc.render.filepath = OUT
bpy.ops.render.render(write_still=True)
print('FOTO', OUT, os.path.getsize(OUT), 'bytes')
