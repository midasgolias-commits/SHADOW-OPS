import bpy, os
from collections import defaultdict
from mathutils import Vector
ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, "renders", "characters", "thug2", "thug2_rigged2.blend"))
mesh = bpy.data.objects['Thug2']; arm = bpy.data.objects['Armature']
me = mesh.data
print('verts', len(me.vertices), 'polys', len(me.polygons), 'mats', [m.name for m in me.materials])

# componentes conectados
adj = defaultdict(set)
for e in me.edges:
    a, b = e.vertices
    adj[a].add(b); adj[b].add(a)
seen = set(); comps = []
for v in range(len(me.vertices)):
    if v in seen:
        continue
    stack = [v]; comp = []
    seen.add(v)
    while stack:
        x = stack.pop(); comp.append(x)
        for y in adj[x]:
            if y not in seen:
                seen.add(y); stack.append(y)
    comps.append(comp)

# material de cada face por vertice
vmat = {}
for p in me.polygons:
    mn = me.materials[p.material_index].name if me.materials else '?'
    for vi in p.vertices:
        vmat.setdefault(vi, mn)

none_v = [v.index for v in me.vertices if sum(g.weight for g in v.groups) <= 1e-6]
print('componentes', len(comps), 'sem peso', len(none_v))
for i, comp in enumerate(sorted(comps, key=len, reverse=True)):
    mins = Vector((1e9, 1e9, 1e9)); maxs = Vector((-1e9, -1e9, -1e9))
    for vi in comp:
        co = mesh.matrix_world @ me.vertices[vi].co
        for k in range(3):
            mins[k] = min(mins[k], co[k]); maxs[k] = max(maxs[k], co[k])
    nn = sum(1 for vi in comp if vi in set(none_v))
    mats = {vmat.get(vi, '?') for vi in comp}
    print(f'comp {i} verts {len(comp)} sempeso {nn} mats {sorted(mats)} bbox',
          tuple(round(v, 2) for v in mins), tuple(round(v, 2) for v in maxs))
    if nn:
        # nomes dos grupos vizinhos mais comuns
        cnt = defaultdict(float)
        for vi in comp:
            for g in me.vertices[vi].groups:
                cnt[mesh.vertex_groups[g.group].name] += g.weight
        print('   grupos', sorted(cnt.items(), key=lambda kv: -kv[1])[:6])
