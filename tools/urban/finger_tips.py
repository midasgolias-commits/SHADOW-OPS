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
pts = [p for p in pts if p.length > 18 and p.length < 32 and -9 < p.x < 11]
print('FAR PTS', len(pts))
for p in sorted(pts, key=lambda p: -p.length)[:20]:
    print(' ', tuple(round(v, 2) for v in p), 'd', round(p.length, 2))
# cluster far points by distance 1.8
n = len(pts); par = list(range(n))
def find(a):
    while par[a] != a:
        par[a] = par[par[a]]; a = par[a]
    return a
def uni(a, b):
    a, b = find(a), find(b)
    if a != b: par[b] = a
for i in range(n):
    for j in range(i + 1, n):
        if (pts[i] - pts[j]).length < 1.8:
            uni(i, j)
from collections import defaultdict
g = defaultdict(list)
for i in range(n): g[find(i)].append(i)
print('CLUSTERS')
for k, ids in sorted(g.items(), key=lambda kv: -max(pts[i].length for i in kv[1])):
    ps = [pts[i] for i in ids]
    far = max(ps, key=lambda p: p.length)
    cx = sum(p.x for p in ps)/len(ps); cy = sum(p.y for p in ps)/len(ps); cz = sum(p.z for p in ps)/len(ps)
    print(' n', len(ps), 'centroid', tuple(round(v,2) for v in (cx,cy,cz)), 'far', tuple(round(v,2) for v in far), 'd', round(far.length,2),
          'x', round(min(p.x for p in ps),1), round(max(p.x for p in ps),1), 'y', round(min(p.y for p in ps),1), round(max(p.y for p in ps),1))
print('DONE')
