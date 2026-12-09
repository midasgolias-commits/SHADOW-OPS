import bpy, os, math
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
pts = []
for v in body.data.vertices:
    p = M @ v.co
    if -8 < p.x < 10 and 10 < p.y < 27 and -4 < p.z < 9:
        pts.append((p, v.index))
print('PTS', len(pts))
# union-find clusters by distance
n = len(pts)
par = list(range(n))
def find(a):
    while par[a] != a:
        par[a] = par[par[a]]; a = par[a]
    return a
def uni(a, b):
    a, b = find(a), find(b)
    if a != b: par[b] = a
R = 1.35
for i in range(n):
    for j in range(i + 1, n):
        if (pts[i][0] - pts[j][0]).length < R:
            uni(i, j)
from collections import defaultdict
groups = defaultdict(list)
for i in range(n):
    groups[find(i)].append(i)
print('CLUSTERS', len(groups))
for k, ids in sorted(groups.items(), key=lambda kv: -len(kv[1])):
    ps = [pts[i][0] for i in ids]
    if len(ps) < 6:
        continue
    cx = sum(p.x for p in ps) / len(ps); cy = sum(p.y for p in ps) / len(ps); cz = sum(p.z for p in ps) / len(ps)
    print('CL', len(ps), 'centroid', round(cx, 1), round(cy, 1), round(cz, 1),
          'x', round(min(p.x for p in ps), 1), round(max(p.x for p in ps), 1),
          'y', round(min(p.y for p in ps), 1), round(max(p.y for p in ps), 1),
          'z', round(min(p.z for p in ps), 1), round(max(p.z for p in ps), 1))
    # farthest points along y
    lo = min(ps, key=lambda p: p.y); hi = max(ps, key=lambda p: p.y)
    print('   ymin', tuple(round(v, 1) for v in lo), 'ymax', tuple(round(v, 1) for v in hi))
print('DONE')
