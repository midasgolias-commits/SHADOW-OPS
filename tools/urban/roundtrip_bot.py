import bpy, os, json, struct
ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
OUT = os.path.join(ROOT, 'renders', 'characters', 'urban_black_guy', 'bot_roundtrip.glb')
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=os.path.join(ROOT, 'assets', 'characters', 'bot.fbx'),
                         use_anim=False, automatic_bone_orientation=False, ignore_leaf_bones=False)
bpy.context.view_layer.update()
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
mesh = next(o for o in bpy.data.objects if o.type == 'MESH')
print('ARM', tuple(round(v, 4) for v in arm.rotation_euler), tuple(round(v, 4) for v in arm.scale))
for o in bpy.data.objects:
    if o not in (arm, mesh):
        bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.object.select_all(action='DESELECT')
arm.select_set(True); mesh.select_set(True); bpy.context.view_layer.objects.active = arm
bpy.ops.export_scene.gltf(
    filepath=OUT, export_format='GLB', use_selection=True, export_apply=False,
    export_yup=True, export_skins=True, export_morph=False, export_animations=False,
    export_materials='EXPORT', export_image_format='WEBP', export_image_quality=82,
    export_cameras=False, export_lights=False,
)
print('GLB', os.path.getsize(OUT))
d = open(OUT, 'rb').read(); cl = struct.unpack_from('<I', d, 12)[0]
js = json.loads(d[20:20+cl].decode('utf-8'))
for i in js['scenes'][0]['nodes']:
    n = js['nodes'][i]; print('ROOT', i, n.get('name'), 'T', n.get('translation'), 'R', n.get('rotation'), 'S', n.get('scale'), 'mesh', n.get('mesh'), 'skin', n.get('skin'), 'children', n.get('children'))
for i, n in enumerate(js['nodes']):
    if n.get('name', '').endswith('Hips') or n.get('name', '').endswith('LeftArm'):
        print('BONE', i, n.get('name'), n.get('translation'), n.get('rotation'), n.get('scale'))
print('DONE')
