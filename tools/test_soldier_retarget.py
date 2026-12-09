"""Teste visual: soldado em repouso e com um clipe Mixamo (idle) aplicado por renomeação de ossos.

Não é o pipeline final; serve para medir o quanto as rotações Mixamo encaixam no rig CC_Base.
Salva renders em renders/characters/.
"""
import bpy
import os
import math
from mathutils import Vector

ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
SOLDIER = os.path.join(ROOT, "assets", "characters", "src", "tactical_soldier_02", "Tactical_Soldier_02.fbx")
IZZY = os.path.join(ROOT, "assets", "characters", "izzy.fbx")
IDLE = os.path.join(ROOT, "assets", "anims", "with gun", "Rifle Idle.fbx")
OUT = os.path.join(ROOT, "renders", "characters")
os.makedirs(OUT, exist_ok=True)


def look_at(obj, target):
    d = Vector(target) - obj.location
    obj.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()


def setup_scene():
    sc = bpy.context.scene
    try:
        sc.render.engine = 'BLENDER_EEVEE_NEXT'
    except TypeError:
        sc.render.engine = 'BLENDER_EEVEE'
    sc.render.resolution_x = 720
    sc.render.resolution_y = 1080
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = False
    sc.render.image_settings.file_format = 'PNG'
    sc.eevee.taa_render_samples = 16
    sc.view_settings.view_transform = 'AgX'
    if sc.world is None:
        sc.world = bpy.data.worlds.new('World')
    sc.world.use_nodes = True
    bg = sc.world.node_tree.nodes.get('Background')
    bg.inputs[0].default_value = (0.035, 0.038, 0.045, 1)
    bg.inputs[1].default_value = 0.6

    # chão
    bpy.ops.mesh.primitive_plane_add(size=12, location=(0, 0, 0))
    ground = bpy.context.object
    gm = bpy.data.materials.new('chao')
    gm.use_nodes = True
    gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.12, 0.12, 0.13, 1)
    gm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.9
    ground.data.materials.append(gm)

    # luzes
    bpy.ops.object.light_add(type='SUN', location=(0, 0, 6))
    sun = bpy.context.object
    sun.data.energy = 4.0
    sun.rotation_euler = (math.radians(55), 0, math.radians(-35))
    bpy.ops.object.light_add(type='AREA', location=(-3, -3, 3))
    fill = bpy.context.object
    fill.data.energy = 300
    fill.data.size = 4
    look_at(fill, (0, 0, 1.0))

    # câmera
    bpy.ops.object.camera_add(location=(0, -4.2, 1.0))
    cam = bpy.context.object
    cam.data.lens = 60
    look_at(cam, (0, 0, 0.95))
    sc.camera = cam
    return cam


def render(name, cam, pos, target=(0, 0, 0.95)):
    cam.location = pos
    look_at(cam, target)
    bpy.context.scene.render.filepath = os.path.join(OUT, name + '.png')
    bpy.context.view_layer.update()
    bpy.ops.render.render(write_still=True)
    print('RENDER', name)


def import_fbx(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=path, use_anim=True, automatic_bone_orientation=False, ignore_leaf_bones=False)
    bpy.context.view_layer.update()
    return [o for o in bpy.data.objects if o not in before]


RENAME = {
    'CC_Base_Hip': 'mixamorig:Hips',
    'CC_Base_Waist': 'mixamorig:Spine',
    'CC_Base_Spine01': 'mixamorig:Spine1',
    'CC_Base_Spine02': 'mixamorig:Spine2',
    'CC_Base_NeckTwist01': 'mixamorig:Neck',
    'CC_Base_Head': 'mixamorig:Head',
    'CC_Base_L_Clavicle': 'mixamorig:LeftShoulder',
    'CC_Base_L_Upperarm': 'mixamorig:LeftArm',
    'CC_Base_L_Forearm': 'mixamorig:LeftForeArm',
    'CC_Base_L_Hand': 'mixamorig:LeftHand',
    'CC_Base_R_Clavicle': 'mixamorig:RightShoulder',
    'CC_Base_R_Upperarm': 'mixamorig:RightArm',
    'CC_Base_R_Forearm': 'mixamorig:RightForeArm',
    'CC_Base_R_Hand': 'mixamorig:RightHand',
    'CC_Base_L_Thigh': 'mixamorig:LeftUpLeg',
    'CC_Base_L_Calf': 'mixamorig:LeftLeg',
    'CC_Base_L_Foot': 'mixamorig:LeftFoot',
    'CC_Base_L_ToeBase': 'mixamorig:LeftToeBase',
    'CC_Base_R_Thigh': 'mixamorig:RightUpLeg',
    'CC_Base_R_Calf': 'mixamorig:RightLeg',
    'CC_Base_R_Foot': 'mixamorig:RightFoot',
    'CC_Base_R_ToeBase': 'mixamorig:RightToeBase',
}
for side, pre in (('L', 'Left'), ('R', 'Right')):
    for cc, mx in (('Thumb', 'Thumb'), ('Index', 'Index'), ('Mid', 'Middle'), ('Ring', 'Ring'), ('Pinky', 'Pinky')):
        for i in (1, 2, 3):
            RENAME[f'CC_Base_{side}_{cc}{i}'] = f'mixamorig:{pre}Hand{mx}{i}'


def rename_bones(arm):
    for old, new in RENAME.items():
        b = arm.data.bones.get(old)
        if b:
            b.name = new


def apply_action(arm, act, drop_hips_location=True):
    arm.animation_data_create()
    new = bpy.data.actions.new(act.name + '_soldier_test')
    for fc in act.fcurves:
        if drop_hips_location and fc.data_path.endswith('"].location') and '"mixamorig:Hips"' in fc.data_path:
            continue
        nfc = new.fcurves.new(fc.data_path, index=fc.array_index, action_group=fc.group.name if fc.group else '')
        nfc.keyframe_points.add(len(fc.keyframe_points))
        for kp, src in zip(nfc.keyframe_points, fc.keyframe_points):
            kp.co = src.co
            kp.interpolation = src.interpolation
    arm.animation_data.action = new
    try:
        arm.animation_data.action_slot = new.slots[0]
    except Exception:
        pass
    return new


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    cam = setup_scene()

    soldier_objs = import_fbx(SOLDIER)
    soldier = next(o for o in soldier_objs if o.type == 'ARMATURE')
    render('soldier_rest_front', cam, (0, -4.2, 1.0))
    render('soldier_rest_3q', cam, (3.0, -3.4, 1.35))

    rename_bones(soldier)

    clip_objs = import_fbx(IDLE)
    clip_arm = next(o for o in clip_objs if o.type == 'ARMATURE')
    act = clip_arm.animation_data.action if clip_arm.animation_data else bpy.data.actions[0]
    apply_action(soldier, act, drop_hips_location=True)
    bpy.context.scene.frame_set(10)
    bpy.context.view_layer.update()
    render('soldier_idle_front', cam, (0, -4.2, 1.0))
    render('soldier_idle_3q', cam, (3.0, -3.4, 1.35))

    # comparação: Izzy com o mesmo clipe
    soldier.hide_render = True
    for o in soldier_objs:
        if o.type == 'MESH':
            o.hide_render = True
    izzy_objs = import_fbx(IZZY)
    izzy = next(o for o in izzy_objs if o.type == 'ARMATURE')
    apply_action(izzy, act, drop_hips_location=False)
    bpy.context.scene.frame_set(10)
    bpy.context.view_layer.update()
    render('izzy_idle_front', cam, (0, -4.2, 1.0))
    print('OK')


main()
