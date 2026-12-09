import bpy, os, json, struct
from mathutils import Vector, Matrix

ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
RENDERS = os.path.join(ROOT, "renders", "characters", "urban_black_guy")
OUT = os.path.join(RENDERS, "test_rig.glb")
bpy.ops.wm.open_mainfile(filepath=os.path.join(RENDERS, "urban_rig_test.blend"))
arm = bpy.data.objects['urban_rig']
body = bpy.data.objects['GEO-body_male_realistic']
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
# unparent mesh, keep world
mw = body2.matrix_world.copy()
body2.parent = None
body2.matrix_world = mw
for m in body2.modifiers:
    if m.type == 'ARMATURE':
        m.object = arm2
# mesh: meters -> cm, apply the scale into the vertices
body2.scale = (100, 100, 100)
bpy.context.view_layer.update()
bpy.ops.object.select_all(action='DESELECT')
body2.select_set(True); bpy.context.view_layer.objects.active = body2
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
# armature: bone data is already in cm; remove the 0.01 object scale (keep rotation +90)
arm2.scale = (1, 1, 1)
bpy.context.view_layer.update()
# parent mesh under the armature, with an identity world matrix
body2.parent = arm2
body2.matrix_parent_inverse = arm2.matrix_world.inverted()
body2.matrix_world = Matrix.Identity(4)
bpy.context.view_layer.update()
print('ARM', tuple(arm2.scale), 'rot', tuple(round(v, 3) for v in arm2.rotation_euler))
print('BODY world', [round(v, 3) for row in body2.matrix_world for v in row])
bb = [body2.matrix_world @ Vector(c) for c in body2.bound_box]
print('BODY bbox', tuple(round(min(v[i] for v in bb), 1) for i in range(3)), tuple(round(max(v[i] for v in bb), 1) for i in range(3)))
for o in bpy.data.objects:
    if o not in (arm2, body2):
        o.hide_set(True); o.hide_viewport = True
bpy.ops.object.select_all(action='DESELECT')
arm2.select_set(True); body2.select_set(True); bpy.context.view_layer.objects.active = arm2
bpy.ops.export_scene.gltf(
    filepath=OUT, export_format='GLB', use_selection=True, export_apply=False,
    export_yup=True, export_skins=True, export_morph=False, export_animations=False,
    export_materials='EXPORT', export_image_format='WEBP', export_image_quality=82,
    export_cameras=False, export_lights=False,
)
print('GLB', os.path.getsize(OUT))
d = open(OUT, 'rb').read(); cl = struct.unpack_from('<I', d, 12)[0]
js = json.loads(d[20:20+cl].decode('utf-8'))
print('skins', len(js.get('skins', [])), 'meshes', len(js.get('meshes', [])), 'nodes', len(js.get('nodes', [])))
for i in js['scenes'][0]['nodes']:
    n = js['nodes'][i]; print('ROOT', i, n.get('name'), 'T', n.get('translation'), 'R', n.get('rotation'), 'S', n.get('scale'), 'mesh', n.get('mesh'), 'skin', n.get('skin'), 'children', n.get('children'))
for i, n in enumerate(js['nodes']):
    if n.get('name', '').endswith('Hips') or n.get('name', '').endswith('LeftArm'):
        print('BONE', i, n.get('name'), n.get('translation'), n.get('rotation'), n.get('scale'))
print('DONE')
