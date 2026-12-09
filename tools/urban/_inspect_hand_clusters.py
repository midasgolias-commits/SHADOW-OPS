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
    for label, fn in [
        ('thumb x<-2', lambda p: p.x < -2),
        ('indexish -2..0', lambda p: -2 <= p.x < 0),
        ('middle 0..2', lambda p: 0 <= p.x < 2),
        ('ring 2..4', lambda p: 2 <= p.x < 4),
        ('pinky x>4', lambda p: p.x >= 4),
    ]:
        ps = [p for p in pts if fn(p) and p.y > 8]
        if ps:
            print(' ', label, 'n', len(ps), 'avg', [round(sum(p[i] for p in ps) / len(ps), 2) for i in range(3)])
    # knuckle band
    for y0, y1 in [(0, 5), (5, 10), (10, 14), (14, 18), (18, 24), (24, 31)]:
        ps = [p for p in pts if y0 <= p.y < y1]
        if ps:
            print('  y', y0, y1, 'n', len(ps), 'avgZ', round(sum(p.z for p in ps) / len(ps), 2), 'minZ', round(min(p.z for p in ps), 2), 'maxZ', round(max(p.z for p in ps), 2))
print('DONE')
