import bpy, os
from mathutils import Vector

ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, 'renders', 'characters', 'urban_black_guy', 'urban_stage3.blend'))
before = set(bpy.data.objects)
bpy.ops.import_scene.fbx(filepath=os.path.join(ROOT, 'assets', 'characters', 'bot.fbx'), use_anim=False,
                         automatic_bone_orientation=False, ignore_leaf_bones=False)
bpy.context.view_layer.update()
bot = next(o for o in bpy.data.objects if o not in before and o.type == 'ARMATURE')
body = bpy.data.objects['GEO-body_male_realistic']
hand = bot.data.bones['mixamorig:LeftHand']
M = (bot.matrix_world @ hand.matrix_local).inverted()
pts = [M @ v.co for v in body.data.vertices]
pts = [p for p in pts if -8 < p.x < 10 and 8 < p.y < 28 and -3 < p.z < 12]
print('PTS', len(pts))
bands = {'index': (-3.2, 0.0), 'middle': (0.0, 3.0), 'ring': (3.0, 6.2), 'pinky': (6.2, 9.0), 'thumb': (-7.0, -3.2)}
for name, (a, b) in bands.items():
    ps = [p for p in pts if a <= p.x < b]
    if not ps:
        continue
    tip = max(ps, key=lambda p: p.y)
    print(name, 'n', len(ps), 'tip', tuple(round(v, 2) for v in tip))
    # slice near root y 13..16
    sl = [p for p in ps if 13 <= p.y <= 16]
    if sl:
        cx = sum(p.x for p in sl) / len(sl); cy = sum(p.y for p in sl) / len(sl); cz = sum(p.z for p in sl) / len(sl)
        print('   root13-16', round(cx, 2), round(cy, 2), round(cz, 2), 'n', len(sl),
              'x', round(min(p.x for p in sl), 2), round(max(p.x for p in sl), 2),
              'z', round(min(p.z for p in sl), 2), round(max(p.z for p in sl), 2))
    sl2 = [p for p in ps if 9 <= p.y <= 12]
    if sl2:
        cx = sum(p.x for p in sl2) / len(sl2); cy = sum(p.y for p in sl2) / len(sl2); cz = sum(p.z for p in sl2) / len(sl2)
        print('   root9-12', round(cx, 2), round(cy, 2), round(cz, 2), 'n', len(sl2))
print('DONE')
