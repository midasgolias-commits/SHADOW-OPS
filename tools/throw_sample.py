"""Amostra o arremesso de granada do FBX Mixamo: posição das mãos por quadro."""
import bpy
from mathutils import Vector

FBX = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS\assets\anims\with gun\Grenade Throw.fbx"
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=FBX)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
print('ARM', arm.name, 'BONES', len(arm.data.bones), 'ACTION', arm.animation_data.action.name if arm.animation_data and arm.animation_data.action else None)
act = arm.animation_data.action
print('FRANGE', tuple(act.frame_range))
bpy.context.scene.frame_start = int(act.frame_range[0]); bpy.context.scene.frame_end = int(act.frame_range[1])

def wp(name):
    b = arm.pose.bones.get(name)
    return arm.matrix_world @ b.head if b else None

names = arm.pose.bones.keys()
print('HAS', [n for n in names if 'Hand' in n and ('Right' in n or 'Left' in n)][:8])
for f in range(int(act.frame_range[0]), int(act.frame_range[1]) + 1, 2):
    bpy.context.scene.frame_set(f)
    r = wp('mixamorig:RightHand'); l = wp('mixamorig:LeftHand'); h = wp('mixamorig:Head'); hip = wp('mixamorig:Hips')
    if not (r and l and h and hip):
        print('MISSING'); break
    print('F', f, 'R', tuple(round(v, 2) for v in r), 'L', tuple(round(v, 2) for v in l),
          'dHeadR', round((r - h).length, 2), 'dHipR', round((r - hip).length, 2),
          'dHeadL', round((l - h).length, 2))
