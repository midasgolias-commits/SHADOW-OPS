import bpy, os
from mathutils import Vector

ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=os.path.join(ROOT, 'assets', 'characters', 'bot.fbx'),
                         use_anim=False, automatic_bone_orientation=False, ignore_leaf_bones=False)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
meshes = [o for o in bpy.data.objects if o.type == 'MESH']
print('ARM', arm.name, 'loc', tuple(round(v, 4) for v in arm.location),
      'rot', tuple(round(v, 4) for v in arm.rotation_euler),
      'scale', tuple(round(v, 4) for v in arm.scale))
print('BONES', len(arm.data.bones))
for b in arm.data.bones:
    print('BONE', b.name, 'parent', b.parent.name if b.parent else None,
          'head', tuple(round(v, 4) for v in b.head_local),
          'tail', tuple(round(v, 4) for v in b.tail_local))
for m in meshes:
    print('MESH', m.name, 'verts', len(m.data.vertices), 'parent', m.parent.name if m.parent else None,
          'matrix', [round(v, 4) for row in m.matrix_world for v in row])
    bb = [m.matrix_world @ Vector(c) for c in m.bound_box]
    print('  world bbox', tuple(round(min(v[i] for v in bb), 4) for i in range(3)),
          tuple(round(max(v[i] for v in bb), 4) for i in range(3)))
    print('  vgroups', [g.name for g in m.vertex_groups])
