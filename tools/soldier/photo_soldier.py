"""Renderiza a foto do soldado para o menu/Customizar (assets/ui/chars/soldier.png).

Usa o blend já assado (renders/characters/soldier_baked.blend): pose idle, corpo inteiro,
fundo transparente, mesma proporção das fotos da Izzy e do bot (360x560).

Uso:
  blender --background --factory-startup --python tools/soldier/photo_soldier.py
"""
import bpy
import math
import os
from mathutils import Vector

ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
BLEND = os.path.join(ROOT, "renders", "characters", "soldier_baked.blend")
OUT = os.path.join(ROOT, "assets", "ui", "chars", "soldier.png")


def main():
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    sc = bpy.context.scene
    arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')

    # pose do menu: idle, num quadro em que a respiração está neutra
    act = bpy.data.actions.get('idle') or next(a for a in bpy.data.actions if a.fcurves)
    if arm.animation_data is None:
        arm.animation_data_create()
    arm.animation_data.action = act
    try:
        if act.slots:
            arm.animation_data.action_slot = act.slots[0]
    except Exception:
        pass
    sc.frame_set(10)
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

    # luz principal frontal (3/4), preenchimento frio e contraluz
    bpy.ops.object.light_add(type='AREA', location=(2.6, -3.2, 3.3))
    key = bpy.context.object
    key.data.energy = 650
    key.data.size = 3.0
    key.data.color = (1.0, 0.96, 0.9)
    d = Vector((0, 0, 1.05)) - key.location
    key.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

    bpy.ops.object.light_add(type='AREA', location=(-3.2, -2.0, 1.8))
    fill = bpy.context.object
    fill.data.energy = 230
    fill.data.size = 4.0
    fill.data.color = (0.72, 0.82, 1.0)
    d = Vector((0, 0, 1.0)) - fill.location
    fill.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

    bpy.ops.object.light_add(type='AREA', location=(-1.0, 3.2, 3.0))
    rim = bpy.context.object
    rim.data.energy = 500
    rim.data.size = 2.0
    rim.data.color = (1.0, 0.93, 0.82)
    d = Vector((0, 0, 1.35)) - rim.location
    rim.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

    bpy.ops.object.camera_add(location=(2.35, -3.45, 1.32))
    cam = bpy.context.object
    cam.data.lens = 50
    d = Vector((0, 0, 0.95)) - cam.location
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    sc.camera = cam

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    sc.render.filepath = OUT
    bpy.ops.render.render(write_still=True)
    print('FOTO', OUT, os.path.getsize(OUT), 'bytes')


main()
