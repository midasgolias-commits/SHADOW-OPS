import bpy, os
from mathutils import Vector
ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
SRC = os.path.join(ROOT, "renders", "characters", "military", "source_fbx", "Anim_Idle_MIL_R5.fbx")
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=SRC, use_anim=False, automatic_bone_orientation=False)
arm = next(o for o in bpy.context.scene.objects if o.type == 'ARMATURE')
print('ARM matrix_world', [tuple(round(v,4) for v in row) for row in arm.matrix_world])
print('ARM scale', tuple(arm.scale), 'loc', tuple(arm.location))
for o in bpy.context.scene.objects:
    if o.type == 'MESH':
        print('MESH', o.name, 'scale', tuple(round(v,4) for v in o.scale), 'loc', tuple(round(v,4) for v in o.location),
              'parent', o.parent.name if o.parent else None, 'parent_type', o.parent_type,
              'matrix_world scale', tuple(round(v,4) for v in o.matrix_world.to_scale()))
        print('   local bbox', [tuple(round(v,1) for v in c) for c in o.bound_box][:2], '...')
print('BONE hips head/tail', tuple(round(v,3) for v in arm.data.bones['mixamorig:Hips'].head_local), tuple(round(v,3) for v in arm.data.bones['mixamorig:Hips'].tail_local))
print('BONE head head/tail', tuple(round(v,3) for v in arm.data.bones['mixamorig:Head'].head_local), tuple(round(v,3) for v in arm.data.bones['mixamorig:Head'].tail_local))
print('BONE toe head/tail', tuple(round(v,3) for v in arm.data.bones['mixamorig:LeftToeBase'].head_local), tuple(round(v,3) for v in arm.data.bones['mixamorig:LeftToeBase'].tail_local))
print('BONE matrix hips', [tuple(round(v,4) for v in row) for row in arm.data.bones['mixamorig:Hips'].matrix_local])
