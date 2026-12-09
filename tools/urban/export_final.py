"""Export the final urban character: single skinned mesh, 57 bones, cm units, WebP textures.

The Blender glTF exporter puts the armature's +90 X rotation on the root node and
compensates it in the Hips node, which breaks external Mixamo clips. We export with the
standard rig setup and then run tools/urban/patch_glb_root.py to move that rotation to
the mesh node and restore the FBX Hips convention.
"""
import bpy, os
from mathutils import Matrix, Vector

ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
RENDERS = os.path.join(ROOT, "renders", "characters", "urban_black_guy")
OUT = os.path.join(RENDERS, "urban_raw.glb")
bpy.ops.wm.open_mainfile(filepath=os.path.join(RENDERS, "urban_rigged_final.blend"))
arm = bpy.data.objects['urban_rig']
body = bpy.data.objects['urban']
for pb in arm.pose.bones:
    pb.rotation_mode = 'QUATERNION'
    pb.rotation_quaternion = (1, 0, 0, 0)
    pb.location = (0, 0, 0)
    pb.scale = (1, 1, 1)
bpy.context.view_layer.update()

bpy.ops.object.select_all(action='DESELECT')
arm.select_set(True); body.select_set(True)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.duplicate(linked=False)
arm2 = bpy.context.active_object
body2 = next(o for o in bpy.context.selected_objects if o.type == 'MESH')
arm2.name = 'urban_rig'
body2.name = 'urban'
body2.data.name = 'urban'
mw = body2.matrix_world.copy()
body2.parent = None
body2.matrix_world = mw
for m in body2.modifiers:
    if m.type == 'ARMATURE':
        m.object = arm2
body2.scale = (100, 100, 100)
bpy.context.view_layer.update()
bpy.ops.object.select_all(action='DESELECT')
body2.select_set(True); bpy.context.view_layer.objects.active = body2
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
arm2.scale = (1, 1, 1)
bpy.context.view_layer.update()
body2.parent = arm2
body2.matrix_parent_inverse = arm2.matrix_world.inverted()
body2.matrix_world = Matrix.Identity(4)
bpy.context.view_layer.update()

bb = [body2.matrix_world @ Vector(c) for c in body2.bound_box]
print('BBOX', tuple(round(min(v[i] for v in bb), 1) for i in range(3)), tuple(round(max(v[i] for v in bb), 1) for i in range(3)))
print('TRIS', sum(len(p.vertices) - 2 for p in body2.data.polygons), 'VERTS', len(body2.data.vertices))
print('BONES', len(arm2.data.bones), 'GROUPS', len(body2.vertex_groups))
for o in bpy.data.objects:
    if o not in (arm2, body2):
        o.hide_set(True); o.hide_viewport = True
bpy.ops.object.select_all(action='DESELECT')
arm2.select_set(True); body2.select_set(True); bpy.context.view_layer.objects.active = arm2
bpy.ops.export_scene.gltf(
    filepath=OUT, export_format='GLB', use_selection=True, export_apply=False,
    export_yup=True, export_skins=True, export_morph=False, export_animations=False,
    export_materials='EXPORT', export_image_format='WEBP', export_image_quality=82,
    export_cameras=False, export_lights=False, export_attributes=False,
)
print('RAW', os.path.getsize(OUT))
print('DONE')
