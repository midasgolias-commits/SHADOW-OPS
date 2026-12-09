"""Acha qual malha contém a geometria do Cristo no blend."""
import bpy
from mathutils import Vector

BLEND = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS\renders\favela\favela_test.blend"
bpy.ops.wm.open_mainfile(filepath=BLEND)
for o in bpy.data.objects:
    if o.type != 'MESH':
        continue
    mw = o.matrix_world
    # amostra de bbox transformada
    bb = [mw @ Vector(c) for c in o.bound_box]
    mn = Vector((min(v.x for v in bb), min(v.y for v in bb), min(v.z for v in bb)))
    mx = Vector((max(v.x for v in bb), max(v.y for v in bb), max(v.z for v in bb)))
    if mx.x > 160 and mn.x < 200 and mx.z > 30 and mn.z < 60:
        mats = [m.name if m else None for m in o.data.materials]
        print('HIT', o.name, 'verts', len(o.data.vertices), 'bbox', tuple(round(v, 1) for v in mn), tuple(round(v, 1) for v in mx), 'mats', mats[:6])
print('DONE')
