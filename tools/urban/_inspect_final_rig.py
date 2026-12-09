import bpy, os
ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
P = os.path.join(ROOT, "renders", "characters", "urban_black_guy", "urban_rigged_final.blend")
bpy.ops.wm.open_mainfile(filepath=P)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
me = next(o for o in bpy.data.objects if o.type == 'MESH')
print('ARM', arm.name, 'MESH', me.name, 'verts', len(me.data.vertices), 'groups', len(me.vertex_groups))
for n in ['mixamorig:LeftHand', 'mixamorig:LeftHandIndex1', 'mixamorig:LeftHandIndex2',
          'mixamorig:LeftHandIndex3', 'mixamorig:LeftHandIndex4', 'mixamorig:LeftHandMiddle1',
          'mixamorig:LeftHandRing1', 'mixamorig:LeftHandThumb1',
          'mixamorig:RightHand', 'mixamorig:RightHandIndex1']:
    b = arm.data.bones.get(n)
    if b:
        print('BONE', n, 'head', tuple(round(v, 2) for v in b.head_local),
              'tail', tuple(round(v, 2) for v in b.tail_local))
for g in me.vertex_groups:
    if 'Hand' not in g.name:
        continue
    idx = g.index
    vs = []
    for v in me.data.vertices:
        for ge in v.groups:
            if ge.group == idx and ge.weight > 0.05:
                vs.append(v)
                break
    if vs:
        mn = [min(v.co[i] for v in vs) for i in range(3)]
        mx = [max(v.co[i] for v in vs) for i in range(3)]
        print('GROUP', g.name, 'n', len(vs), 'bbox', [round(x, 2) for x in mn],
              [round(x, 2) for x in mx])
    else:
        print('GROUP', g.name, 'n 0')
print('DONE')
