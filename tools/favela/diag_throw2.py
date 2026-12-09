"""Inspeciona a ação throw importada do GLB (slots, camadas, NLA)."""
import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS\assets\characters\soldier.glb")
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
act = bpy.data.actions['throw']
print('ACT', act.name, 'fcurves', len(act.fcurves), 'slots', [(s.identifier, s.name_display) for s in act.slots])
print('LAYERS', len(act.layers))
for l in act.layers:
    for st in l.strips:
        print('STRIP', st.type, len(st.channelbags) if hasattr(st, 'channelbags') else '-')
        for cb in getattr(st, 'channelbags', []):
            print('CB', cb.slot_handle, len(cb.fcurves))
print('ANIMDATA', arm.animation_data, 'action', arm.animation_data.action if arm.animation_data else None)
if arm.animation_data:
    print('NLA', [(t.name, [(s.name, s.action.name if s.action else None, s.frame_start, s.frame_end) for s in t.strips]) for t in arm.animation_data.nla_tracks])
print('SCENE', bpy.context.scene.frame_start, bpy.context.scene.frame_end)
print('DONE')
