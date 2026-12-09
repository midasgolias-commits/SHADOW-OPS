import bpy, os
ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, 'renders', 'characters', 'urban_black_guy', 'urban_rigged.blend'))
o = bpy.data.objects['urban']; me = o.data
gname = {g.index: g.name for g in o.vertex_groups}
vmat = {}
for p in me.polygons:
    for vi in p.vertices:
        vmat.setdefault(vi, set()).add(p.material_index)
pts = [
    ('L thigh outer', (0.18, 0.02, 0.72), 0),
    ('R thigh outer', (-0.18, 0.02, 0.72), 0),
    ('L thigh inner', (0.05, 0.02, 0.72), 0),
    ('R thigh inner', (-0.05, 0.02, 0.72), 0),
    ('seat center', (0.0, 0.12, 0.92), 0),
    ('seat L', (0.09, 0.10, 0.92), 0),
    ('seat R', (-0.09, 0.10, 0.92), 0),
    ('waist center back', (0.0, 0.13, 0.99), 0),
    ('waist L', (0.15, 0.0, 0.99), 0),
    ('crotch center', (0.0, 0.0, 0.84), 0),
    ('jeans seat center', (0.0, 0.14, 0.92), 5),
    ('jeans seat L', (0.09, 0.12, 0.92), 5),
    ('jeans waist center', (0.0, 0.14, 0.99), 5),
    ('jeans thigh L', (0.16, 0.02, 0.72), 5),
    ('belt center back', (0.0, 0.15, 1.01), 10),
    ('underwear center back', (0.0, 0.14, 1.03), 8),
]
for label, p, mat in pts:
    best = None
    for v in me.vertices:
        if mat not in vmat.get(v.index, ()): continue
        d = (v.co - __import__('mathutils').Vector(p)).length
        if best is None or d < best[0]:
            best = (d, v)
    if not best:
        print(label, 'not found'); continue
    d, v = best
    ws = sorted(((gname[g.group], round(g.weight, 3)) for g in v.groups if g.weight > 0.001), key=lambda t: -t[1])
    print(label, 'at', tuple(round(c, 3) for c in v.co), 'd', round(d, 3), ws)
print('DONE')
