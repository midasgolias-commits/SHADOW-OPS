import bpy, os
from mathutils import Vector, Matrix

ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, 'renders', 'characters', 'urban_black_guy', 'urban_stage3.blend'))

print('=== SCENE OBJECTS ===')
for o in bpy.data.objects:
    if o.type == 'MESH':
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        print('OBJ', o.name, 'v', len(o.data.vertices), 'tris', sum(len(p.vertices) - 2 for p in o.data.polygons),
              'mats', [m.name if m else None for m in o.data.materials],
              'vgroups', len(o.vertex_groups), 'mods', [(m.name, m.type) for m in o.modifiers],
              'bbox', tuple(round(min(v[i] for v in bb), 3) for i in range(3)),
              tuple(round(max(v[i] for v in bb), 3) for i in range(3)))

def imp(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=path, use_anim=False, automatic_bone_orientation=False, ignore_leaf_bones=False)
    bpy.context.view_layer.update()
    return [o for o in bpy.data.objects if o not in before]

def dump_hand(tag, arm):
    print('===', tag, '===')
    for n in ('LeftHand', 'LeftHandMiddle1', 'LeftHandMiddle2', 'LeftHandMiddle3', 'LeftHandMiddle4',
              'LeftHandRing1', 'LeftHandRing2', 'LeftHandRing3', 'LeftHandRing4',
              'LeftHandIndex1', 'LeftHandThumb1', 'RightHand'):
        b = arm.data.bones.get('mixamorig:' + n)
        if not b:
            print(' missing', n); continue
        # matrix relative to the hand bone
        hb = arm.data.bones['mixamorig:LeftHand']
        rel = hb.matrix_local.inverted() @ b.matrix_local
        print('BONE', n, 'head', tuple(round(v, 3) for v in b.head_local), 'tail', tuple(round(v, 3) for v in b.tail_local),
              'len', round(b.length, 3), 'relhead', tuple(round(v, 3) for v in rel.translation),
              'relq', tuple(round(v, 3) for v in rel.to_quaternion()))

bot_objs = imp(os.path.join(ROOT, 'assets', 'characters', 'bot.fbx'))
bot = next(o for o in bot_objs if o.type == 'ARMATURE')
for o in bot_objs:
    if o.type == 'MESH':
        print('BOTMESH', o.name, len(o.data.vertices), 'vgroups', len(o.vertex_groups))
dump_hand('BOT', bot)

izzy_objs = imp(os.path.join(ROOT, 'assets', 'characters', 'izzy.fbx'))
izzy = next(o for o in izzy_objs if o.type == 'ARMATURE')
dump_hand('IZZY', izzy)

# body hand geometry
body = bpy.data.objects.get('body')
if body:
    print('BODY', body.name, 'loc', tuple(body.location), 'rot', tuple(body.rotation_euler), 'scale', tuple(body.scale))
    for side, sx in (('L', 1), ('R', -1)):
        vs = [v.co for v in body.data.vertices if v.co.x * sx > 0.38 and v.co.z < 1.25]
        if vs:
            print('HANDVERTS', side, len(vs),
                  'x', round(min(v.x for v in vs), 3), round(max(v.x for v in vs), 3),
                  'y', round(min(v.y for v in vs), 3), round(max(v.y for v in vs), 3),
                  'z', round(min(v.z for v in vs), 3), round(max(v.z for v in vs), 3))
    # list vertices near the left hand bone, sorted by distance, to see finger clusters
    hb = bot.data.bones['mixamorig:LeftHand']
    hw = bot.matrix_world @ hb.head_local
    print('BOT hand world', tuple(round(v, 3) for v in hw))
    near = sorted(((v.index, (v.co - hw).length, tuple(round(c, 3) for c in v.co)) for v in body.data.vertices if (v.co - hw).length < 0.12), key=lambda t: t[1])
    print('NEAR HAND', len(near))
    for t in near[:40]:
        print('  ', t)
print('DONE')
