import bpy, os
from mathutils import Vector
ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
P = os.path.join(ROOT, "renders", "characters", "urban_black_guy", "urban_rigged_final.blend")
bpy.ops.wm.open_mainfile(filepath=P)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
me = next(o for o in bpy.data.objects if o.type == 'MESH')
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
    print(side)
    for label, fn in [('y>24', lambda p: p.y > 24), ('y 20..24', lambda p: 20 < p.y <= 24), ('y 14..20', lambda p: 14 < p.y <= 20), ('y 8..14', lambda p: 8 < p.y <= 14)]:
        ps = [p for p in pts if fn(p)]
        if ps:
            print(' ', label, 'n', len(ps), 'x', round(min(p.x for p in ps), 2), round(max(p.x for p in ps), 2), 'avgX', round(sum(p.x for p in ps) / len(ps), 2), 'z', round(min(p.z for p in ps), 2), round(max(p.z for p in ps), 2))
print('DONE')
