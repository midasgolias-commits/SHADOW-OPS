"""Retarget de teste: aplica um clipe Mixamo no rig CC do soldado com constraints em espaço de mundo,
assa (bake) a pose e renderiza. Se o resultado ficar natural, o mesmo processo vale para todos os clipes.

Uso:
  blender --background --factory-startup --python tools/retarget_soldier_test.py -- <clipe.fbx> <saida_prefixo>
"""
import bpy
import os
import sys
import math
from mathutils import Vector

ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
SOLDIER = os.path.join(ROOT, "assets", "characters", "src", "tactical_soldier_02", "Tactical_Soldier_02.fbx")
OUT = os.path.join(ROOT, "renders", "characters")
os.makedirs(OUT, exist_ok=True)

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
    sc.render.image_settings.file_format = 'PNG'
    sc.eevee.taa_render_samples = 16
    sc.view_settings.view_transform = 'AgX'
    if sc.world is None:
        sc.world = bpy.data.worlds.new('World')
    sc.world.use_nodes = True
    bg = sc.world.node_tree.nodes.get('Background')
    bg.inputs[0].default_value = (0.035, 0.038, 0.045, 1)
    bg.inputs[1].default_value = 0.6

    bpy.ops.mesh.primitive_plane_add(size=12, location=(0, 0, 0))
    gm = bpy.data.materials.new('chao')
    gm.use_nodes = True
    gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.12, 0.12, 0.13, 1)
    gm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.9
    bpy.context.object.data.materials.append(gm)

    bpy.ops.object.light_add(type='SUN', location=(0, 0, 6))
    sun = bpy.context.object
    sun.data.energy = 4.0
    sun.rotation_euler = (math.radians(55), 0, math.radians(-35))
    bpy.ops.object.light_add(type='AREA', location=(-3, -3, 3))
    fill = bpy.context.object
    fill.data.energy = 300
    fill.data.size = 4
    look_at(fill, (0, 0, 1.0))

    bpy.ops.object.camera_add(location=(0, -4.2, 1.0))
    cam = bpy.context.object
    cam.data.lens = 60
    look_at(cam, (0, 0, 0.95))
    sc.camera = cam
    return cam


def import_fbx(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=path, use_anim=True, automatic_bone_orientation=False, ignore_leaf_bones=False)
    bpy.context.view_layer.update()
    return [o for o in bpy.data.objects if o not in before]


def rename_bones(arm):
    for old, new in RENAME.items():
        b = arm.data.bones.get(old)
        if b:
            b.name = new


def render(name, cam, pos, target=(0, 0, 0.95)):
    cam.location = pos
    look_at(cam, target)
    bpy.context.scene.render.filepath = os.path.join(OUT, name + '.png')
    bpy.context.view_layer.update()
    bpy.ops.render.render(write_still=True)
    print('RENDER', name)


def main():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    clip_path = argv[0] if argv else os.path.join(ROOT, 'assets', 'anims', 'with gun', 'Rifle Idle.fbx')
    prefix = argv[1] if len(argv) > 1 else 'retarget_idle'

    bpy.ops.wm.read_factory_settings(use_empty=True)
    cam = setup_scene()

    soldier_objs = import_fbx(SOLDIER)
    soldier = next(o for o in soldier_objs if o.type == 'ARMATURE')
    rename_bones(soldier)

    clip_objs = import_fbx(clip_path)
    source = next(o for o in clip_objs if o.type == 'ARMATURE')
    act = source.animation_data.action if source.animation_data else bpy.data.actions[0]
    start, end = int(act.frame_range[0]), int(act.frame_range[1])
    print('CLIP', act.name, act.frame_range, 'ossos fonte', len(source.data.bones))

    # constraints de rotação (e posição do quadril) em espaço de mundo
    targets = []
    for pb in soldier.pose.bones:
        src = source.pose.bones.get(pb.name)
        if not src:
            continue
        c = pb.constraints.new('COPY_ROTATION')
        c.target = source
        c.subtarget = pb.name
        c.target_space = 'WORLD'
        c.owner_space = 'WORLD'
        if pb.name == 'mixamorig:Hips':
            cl = pb.constraints.new('COPY_LOCATION')
            cl.target = source
            cl.subtarget = pb.name
            cl.target_space = 'WORLD'
            cl.owner_space = 'WORLD'
        targets.append(pb.name)
    print('ossos retargetados:', len(targets))

    # render com constraints (antes do bake), num quadro do meio
    bpy.context.scene.frame_set((start + end) // 2)
    bpy.context.view_layer.update()
    render(prefix + '_constraints_front', cam, (0, -4.2, 1.0))
    render(prefix + '_constraints_3q', cam, (3.0, -3.4, 1.35))

    # bake visual -> action própria
    bpy.context.view_layer.objects.active = soldier
    soldier.select_set(True)
    bpy.ops.object.mode_set(mode='POSE')
    bpy.ops.pose.select_all(action='DESELECT')
    for name in targets:
        soldier.pose.bones[name].bone.select = True
    bpy.context.scene.frame_start = start
    bpy.context.scene.frame_end = end
    bpy.ops.nla.bake(frame_start=start, frame_end=end, step=1, only_selected=True,
                     visual_keying=True, clear_constraints=True, clear_parents=False,
                     use_current_action=False, bake_types={'POSE'})
    bpy.ops.object.mode_set(mode='OBJECT')
    baked = soldier.animation_data.action
    baked.name = prefix
    print('BAKED', baked.name, 'fcurves', len(baked.fcurves), 'range', baked.frame_range)

    # mostra valores do quadril em alguns quadros (eixos locais)
    for f in (start, (start + end) // 2, end):
        bpy.context.scene.frame_set(f)
        bpy.context.view_layer.update()
        h = soldier.pose.bones.get('mixamorig:Hips')
        if h:
            print('HIP', f, [round(v, 4) for v in h.location], 'world', [round(v, 4) for v in h.head])

    bpy.context.scene.frame_set((start + end) // 2)
    bpy.context.view_layer.update()
    render(prefix + '_baked_front', cam, (0, -4.2, 1.0))
    render(prefix + '_baked_3q', cam, (3.0, -3.4, 1.35))
    print('OK')


main()
