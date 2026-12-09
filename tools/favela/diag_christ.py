"""Diagnóstico do Cristo no blend: dimensões, escala e vértices dos braços."""
import bpy
from mathutils import Vector

BLEND = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS\renders\favela\favela_test.blend"
bpy.ops.wm.open_mainfile(filepath=BLEND)
o = bpy.data.objects['imported_christ']
print('DIM', tuple(round(v, 2) for v in o.dimensions), 'SCALE', tuple(round(v, 3) for v in o.scale),
      'ROT', tuple(round(v, 3) for v in o.rotation_euler))
print('MODS', [(m.name, m.type) for m in o.modifiers], 'MATS', [m.name if m else None for m in o.data.materials])
mw = o.matrix_world
xs = [mw @ v.co for v in o.data.vertices]
print('WORLD_BBOX', tuple(round(min(p[i] for p in xs), 1) for i in range(3)), tuple(round(max(p[i] for p in xs), 1) for i in range(3)))
for lim in (2, 5, 8, 10, 12):
    arm = [p for p in xs if abs(p.x - 181.0) > lim]
    if arm:
        print('ARM>', lim, 'n', len(arm), 'z', round(min(p.z for p in arm), 1), round(max(p.z for p in arm), 1),
              'x', round(min(p.x for p in arm), 1), round(max(p.x for p in arm), 1))
print('DONE')
