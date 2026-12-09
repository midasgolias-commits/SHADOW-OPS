"""Inspeciona o modelo do Cristo (malhas, armadura, bbox)."""
import bpy, os
from mathutils import Vector

SRC = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS\assets\maps\favela\models\src\christ\christ.glb"
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
for o in bpy.data.objects:
    if o.type == 'MESH':
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        print('MESH', o.name, 'verts', len(o.data.vertices), 'polys', len(o.data.polygons),
              'mn', tuple(round(min(v[i] for v in bb), 2) for i in range(3)),
              'mx', tuple(round(max(v[i] for v in bb), 2) for i in range(3)),
              'groups', len(o.vertex_groups), 'mods', [m.type for m in o.modifiers])
    elif o.type == 'ARMATURE':
        print('ARM', o.name, 'bones', len(o.data.bones), [b.name for b in o.data.bones][:20])
    else:
        print('OBJ', o.type, o.name)
print('DONE')
