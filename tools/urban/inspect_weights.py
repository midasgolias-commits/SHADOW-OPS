import bpy, os
from collections import defaultdict
ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, 'renders', 'characters', 'urban_black_guy', 'urban_rigged.blend'))
o = bpy.data.objects['urban']
me = o.data
gname = {g.index: g.name for g in o.vertex_groups}
matname = {i: m.name for i, m in enumerate(me.materials)}
# collect vertices per material
vmat = {}
for p in me.polygons:
    for vi in p.vertices:
        vmat.setdefault(vi, set()).add(p.material_index)
def region(mat, pred, label):
    acc = defaultdict(float); n = 0
    for v in me.vertices:
        if mat not in vmat.get(v.index, ()): continue
        if not pred(v.co): continue
        n += 1
        for g in v.groups:
            acc[gname[g.group]] += g.weight
    tot = sum(acc.values()) or 1
    top = sorted(acc.items(), key=lambda kv: -kv[1])[:8]
    print(label, 'n', n, [(k, round(v / tot, 3)) for k, v in top])
region(5, lambda c: c.z > 0.96, 'JEANS waist z>0.96')
region(5, lambda c: 0.86 < c.z <= 0.96 and c.y > 0.04, 'JEANS seat back')
region(5, lambda c: 0.86 < c.z <= 0.96 and c.y <= 0.04, 'JEANS seat front')
region(5, lambda c: 0.55 < c.z <= 0.86, 'JEANS thighs')
region(10, lambda c: True, 'LEATHER belt all')
region(8, lambda c: True, 'UNDERWEAR all')
region(9, lambda c: True, 'ELASTIC band all')
region(0, lambda c: 0.86 < c.z <= 0.96 and c.y > 0.04, 'BODY buttocks')
region(0, lambda c: 0.55 < c.z <= 0.86, 'BODY thighs')
print('DONE')
