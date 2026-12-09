import bpy, os
from mathutils import Vector

ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, 'renders', 'characters', 'urban_black_guy', 'urban_stage3.blend'))
body = bpy.data.objects['GEO-body_male_realistic']
ring = Vector((0.489, -0.344, 1.022))
# nearest body vertices to ring
near = sorted(((v.index, (v.co - ring).length, tuple(round(c, 4) for c in v.co)) for v in body.data.vertices), key=lambda t: t[1])[:12]
print('NEAR RING')
for t in near:
    print(' ', t)
# left hand region extents: x>0.38, y<-0.15, z<1.25
vs = [v.co for v in body.data.vertices if v.co.x > 0.38 and v.co.y < -0.12 and v.co.z < 1.25]
print('LEFT HAND n', len(vs))
print(' x', round(min(v.x for v in vs), 4), round(max(v.x for v in vs), 4))
print(' y', round(min(v.y for v in vs), 4), round(max(v.y for v in vs), 4))
print(' z', round(min(v.z for v in vs), 4), round(max(v.z for v in vs), 4))
# vertices below z 1.02 in that region
low = [v for v in vs if v.z < 1.03]
print('LOW n', len(low), 'min z', round(min(v.z for v in low), 4) if low else None)
for v in sorted(low, key=lambda v: v.z)[:10]:
    print('  low', tuple(round(c, 4) for c in v))
# bot mesh hand extent
before = set(bpy.data.objects)
bpy.ops.import_scene.fbx(filepath=os.path.join(ROOT, 'assets', 'characters', 'bot.fbx'), use_anim=False,
                         automatic_bone_orientation=False, ignore_leaf_bones=False)
bpy.context.view_layer.update()
guard = bpy.data.objects.get('guard')
if guard:
    vs2 = [guard.matrix_world @ v.co for v in guard.data.vertices if (guard.matrix_world @ v.co).x > 0.35 and (guard.matrix_world @ v.co).z < 1.25]
    print('BOT GUARD hand n', len(vs2))
    if vs2:
        print(' x', round(min(v.x for v in vs2), 4), round(max(v.x for v in vs2), 4))
        print(' y', round(min(v.y for v in vs2), 4), round(max(v.y for v in vs2), 4))
        print(' z', round(min(v.z for v in vs2), 4), round(max(v.z for v in vs2), 4))
print('DONE')
