"""Lista objetos do blend perto do Cristo e seus estados de render."""
import bpy
from mathutils import Vector

BLEND = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS\renders\favela\favela_test.blend"
bpy.ops.wm.open_mainfile(filepath=BLEND)
for o in bpy.data.objects:
    if o.type not in ('MESH', 'EMPTY'):
        continue
    try:
        c = o.matrix_world.translation
    except Exception:
        continue
    if c.x > 120 or 'christ' in o.name.lower():
        print('OBJ', o.name, o.type, 'loc', tuple(round(v, 1) for v in c),
              'hide_render', o.hide_render, 'hide_view', o.hide_viewport,
              'verts', len(o.data.vertices) if o.type == 'MESH' else '-',
              'parent', o.parent.name if o.parent else None,
              'stone', o.get('stone'))
