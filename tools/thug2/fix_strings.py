"""Prende os fios soltos da bermuda no quadril (evita peças flutuando nas animações)."""
import bpy, os
from collections import defaultdict
from mathutils import Vector
ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
P = os.path.join(ROOT, "renders", "characters", "thug2", "thug2_rigged_v2.blend")
bpy.ops.wm.open_mainfile(filepath=P)
mesh = bpy.data.objects['Thug2']; me = mesh.data
adj = defaultdict(set)
for e in me.edges:
    a, b = e.vertices; adj[a].add(b); adj[b].add(a)
seen = set(); comps = []
for v in range(len(me.vertices)):
    if v in seen: continue
    st = [v]; comp = []; seen.add(v)
    while st:
        x = st.pop(); comp.append(x)
        for y in adj[x]:
            if y not in seen:
                seen.add(y); st.append(y)
    comps.append(comp)
vg = {g.name: g for g in mesh.vertex_groups}
hips = vg.get('mixamorig:Hips')
fixed = 0
for comp in comps:
    if len(comp) >= 150:
        continue
    pts = [mesh.matrix_world @ me.vertices[vi].co for vi in comp]
    zmin = min(p.z for p in pts); zmax = max(p.z for p in pts)
    c = sum(pts, Vector()) / len(pts)
    if zmin > .6 and zmax < 1.2:
        hips.add(comp, 1.0, 'REPLACE')
        fixed += len(comp)
        print('fio', len(comp), 'z', round(zmin, 2), '-', round(zmax, 2), 'x', round(c.x, 2))
print('vertices presos no quadril', fixed)
none = sum(1 for v in me.vertices if sum(g.weight for g in v.groups) <= 1e-6)
print('sem peso', none)
bpy.ops.wm.save_as_mainfile(filepath=P)
print('SALVO')
