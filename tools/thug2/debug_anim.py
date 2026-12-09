import bpy, os
ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
BOT = os.path.join(ROOT, "assets", "characters", "bot.fbx")
CLIP = os.path.join(ROOT, "assets", "anims", "with gun", "Rifle Idle.fbx")

def imp(path, anim=False):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=path, use_anim=anim, automatic_bone_orientation=False, ignore_leaf_bones=False)
    bpy.context.view_layer.update()
    return [o for o in bpy.data.objects if o not in before]

bpy.ops.wm.read_factory_settings(use_empty=True)
objs = imp(BOT)
arm = next(o for o in objs if o.type == 'ARMATURE')
print('arm', arm.name, 'pose_position', arm.data.pose_position, 'animdata', arm.animation_data)
clip_objs = imp(CLIP, True)
src = next(o for o in clip_objs if o.type == 'ARMATURE')
act = src.animation_data.action
print('src act', act.name, 'range', tuple(act.frame_range), 'fcurves', len(act.fcurves), 'slots', [(s.handle, s.name_display) for s in act.slots])
print('src action_slot', src.animation_data.action_slot, src.animation_data.action_slot_handle)
if arm.animation_data is None:
    arm.animation_data_create()
arm.animation_data.action = act
print('assigned action', arm.animation_data.action.name, 'slot before', arm.animation_data.action_slot)
try:
    arm.animation_data.action_slot = act.slots[0]
    print('slot set ok', arm.animation_data.action_slot, arm.animation_data.action_slot_handle)
except Exception as e:
    print('slot erro', repr(e))

for f in (1, 20, 60, 120):
    bpy.context.scene.frame_set(f)
    bpy.context.view_layer.update()
    pb = arm.pose.bones.get('mixamorig:LeftArm')
    hips = arm.pose.bones.get('mixamorig:Hips')
    print('frame', f, 'leftarm matrix', [round(v, 4) for v in pb.matrix.to_quaternion()],
          'hips loc', tuple(round(v, 3) for v in hips.location), 'hips world', tuple(round(v, 3) for v in hips.matrix.translation))
    # procura a fcurve do braço esquerdo
    paths = [fc.data_path for fc in act.fcurves if 'LeftArm' in fc.data_path][:3]
    print('  fc leftarm', paths)

print('action users', act.users, 'fake', act.use_fake_user)
# avalia diretamente as fcurves
import mathutils
for fc in act.fcurves:
    if 'LeftArm"' in fc.data_path and fc.array_index == 0 and 'rotation' in fc.data_path:
        print('curve', fc.data_path, 'idx', fc.array_index, 'keys', len(fc.keyframe_points), 'eval 1/60', fc.evaluate(1), fc.evaluate(60))
        break
