"""Inspeciona o estágio do Urban Black Guy: objetos, malhas, armadura, pesos e materiais."""
import bpy, os
ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
P = os.path.join(ROOT, "renders", "characters", "urban_black_guy", "urban_stage2.blend")
bpy.ops.wm.open_mainfile(filepath=P)
for o in bpy.data.objects:
    print('OBJ', o.type, o.name, 'parent', o.parent.name if o.parent else None,
          'loc', tuple(round(v, 3) for v in o.location), 'scale', tuple(round(v, 3) for v in o.scale),
          'dims', tuple(round(v, 3) for v in o.dimensions))
    if o.type == 'MESH':
        me = o.data
        mods = [(m.type, getattr(m, 'object', None).name if getattr(m, 'object', None) else None) for m in o.modifiers]
        print('   verts', len(me.vertices), 'polys', len(me.polygons), 'mats', [m.name for m in me.materials], 'mods', mods)
        print('   vgroups', len(o.vertex_groups), [g.name for g in o.vertex_groups][:12])
        nw = sum(1 for v in me.vertices if sum(g.weight for g in v.groups) <= 1e-6)
        print('   sem peso', nw)
    if o.type == 'ARMATURE':
        print('   bones', len(o.data.bones), [b.name for b in o.data.bones][:8])
        if o.animation_data:
            print('   action', o.animation_data.action.name if o.animation_data.action else None)
print('ACOES', [a.name for a in bpy.data.actions])
print('MATERIAIS', [m.name for m in bpy.data.materials])
