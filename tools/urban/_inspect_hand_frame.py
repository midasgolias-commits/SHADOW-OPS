import bpy, os
from mathutils import Vector
ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
P = os.path.join(ROOT, "renders", "characters", "urban_black_guy", "urban_rigged_final.blend")
bpy.ops.wm.open_mainfile(filepath=P)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
me = next(o for o in bpy.data.objects if o.type == 'MESH')
print('ARM MW', [round(x, 4) for row in arm.matrix_world for x in row])
print('MESH MW', [round(x, 4) for row in me.matrix_world for x in row])
for side in ('Left', 'Right'):
    bone = arm.data.bones['mixamorig:' + side + 'Hand']
    Binv = bone.matrix_local.inverted()
    g = me.vertex_groups['mixamorig:' + side + 'Hand']
    pts = []
    for v in me.data.vertices:
        for ge in v.groups:
            if ge.group == g.index and ge.weight > 0.5:
                p = arm.matrix_world.inverted() @ (me.matrix_world @ v.co)
                pts.append(Binv @ p)
                break
    mn = [min(p[i] for p in pts) for i in range(3)]
    mx = [max(p[i] for p in pts) for i in range(3)]
    c = sum(pts, Vector()) / len(pts)
    print(side, 'n', len(pts), 'bone-local bbox', [round(x, 3) for x in mn], [round(x, 3) for x in mx], 'centroid', [round(x, 3) for x in c])
    # spread along axes
    for i in range(3):
        print('  axis', 'XYZ'[i], 'min', round(mn[i], 3), 'max', round(mx[i], 3), 'span', round(mx[i] - mn[i], 3))
print('DONE')
