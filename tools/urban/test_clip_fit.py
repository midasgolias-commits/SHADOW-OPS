import bpy, os
from mathutils import Vector

ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
bpy.ops.wm.read_factory_settings(use_empty=True)

def imp(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=path, use_anim=True,
                             automatic_bone_orientation=False, ignore_leaf_bones=False)
    bpy.context.view_layer.update()
    return [o for o in bpy.data.objects if o not in before]

bot_objs = imp(os.path.join(ROOT, 'assets', 'characters', 'bot.fbx'))
bot = next(o for o in bot_objs if o.type == 'ARMATURE')
clip_objs = imp(os.path.join(ROOT, 'assets', 'anims', 'with gun', 'Rifle Idle.fbx'))
clip = next(o for o in clip_objs if o.type == 'ARMATURE')
act = clip.animation_data.action
print('CLIP action', act.name, 'frames', act.frame_range[:])

def hands(arm, tag):
    bpy.context.view_layer.update()
    for n in ('mixamorig:LeftHand', 'mixamorig:RightHand', 'mixamorig:LeftForeArm'):
        pb = arm.pose.bones[n]
        h = arm.matrix_world @ pb.head
        t = arm.matrix_world @ pb.tail
        print(tag, n, 'head', tuple(round(v, 3) for v in h), 'tail', tuple(round(v, 3) for v in t))

# clip's own pose
clip.animation_data.action = act
for f in (1, 10, 20):
    bpy.context.scene.frame_set(f)
    hands(clip, f'CLIP f{f}')

# apply the same action to the bot
bot.animation_data_create()
bot.animation_data.action = act
for f in (1, 10, 20):
    bpy.context.scene.frame_set(f)
    hands(bot, f'BOT f{f}')

# reset bot to rest
bot.animation_data.action = None
bpy.context.view_layer.update()
hands(bot, 'BOTREST')
print('DONE')
