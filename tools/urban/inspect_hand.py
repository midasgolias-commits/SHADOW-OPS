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
# world -> hand local
M = (bot.matrix_world @ hand.matrix_local).inverted()
pts = []
for v in body.data.vertices:
    p = M @ v.co
    if -6 < p.x < 8 and -2 < p.y < 18 and -6 < p.z < 6:
        pts.append((p.x, p.y, p.z, v.index))
print('PTS', len(pts))
for y0 in range(-1, 17, 1):
    sl = [p for p in pts if y0 <= p[1] < y0 + 1]
    if not sl:
        continue
    xs = sorted(p[0] for p in sl)
    # cluster x with gap > 1.2 cm
    cl = []
    for x in xs:
        if not cl or x - cl[-1][-1] > 1.2:
            cl.append([x])
        else:
            cl[-1].append(x)
    zs = [p[2] for p in sl]
    print('Y', y0, 'n', len(sl), 'xclusters', [(round(c[0], 1), round(c[-1], 1), len(c)) for c in cl],
          'z', round(min(zs), 1), round(max(zs), 1))
# print the extremes of the hand region
print('RING world', (0.489, -0.344, 1.022))
ring = M @ Vector((0.489, -0.344, 1.022))
print('RING handlocal', tuple(round(v, 2) for v in ring))
print('DONE')
