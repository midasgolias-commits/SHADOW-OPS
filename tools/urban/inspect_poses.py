import bpy, os, math
from mathutils import Vector
ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
OUT = os.path.join(ROOT, "renders", "characters", "urban_black_guy")

def setup_scene(tag):
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.render.resolution_x = 640; sc.render.resolution_y = 900
    sc.eevee.taa_render_samples = 16
    sc.view_settings.view_transform = 'AgX'
    sc.world = bpy.data.worlds.new('W'); sc.world.use_nodes = True
    bg = sc.world.node_tree.nodes['Background']; bg.inputs[0].default_value = (0.05, 0.05, 0.06, 1); bg.inputs[1].default_value = 0.5
    bpy.ops.mesh.primitive_plane_add(size=20)
    bpy.ops.object.light_add(type='SUN', location=(0, 0, 6)); sun = bpy.context.object
    sun.data.energy = 4; sun.rotation_euler = (math.radians(55), 0, math.radians(-30))
    bpy.ops.object.light_add(type='AREA', location=(-3, -3, 2)); fl = bpy.context.object
    fl.data.energy = 300; fl.data.size = 4
    fl.rotation_euler = (Vector((0, 0, 1)) - fl.location).to_track_quat('-Z', 'Y').to_euler()
    bpy.ops.object.camera_add(location=(0, -4.5, 1.0)); cam = bpy.context.object; cam.data.lens = 70
    cam.rotation_euler = (Vector((0, 0, 0.95)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = cam
    for name, loc in [('front', (0, -4.5, 1.0)), ('side', (4.5, 0, 1.0))]:
        cam.location = loc
        cam.rotation_euler = (Vector((0, 0, 0.95)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = os.path.join(OUT, f'{tag}_{name}.png')
        bpy.ops.render.render(write_still=True)

for fbx, tag in [('bot.fbx', 'botpose'), ('izzy.fbx', 'izzypose')]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=os.path.join(ROOT, 'assets', 'characters', fbx), use_anim=False)
    arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
    print('ARM', fbx, 'rot', tuple(round(v, 3) for v in arm.rotation_euler), 'scale', tuple(round(v, 3) for v in arm.scale), 'bones', len(arm.data.bones))
    for b in arm.data.bones:
        n = b.name.split(':')[-1]
        if n in ('Hips','Spine','Spine1','Spine2','Neck','Head','LeftArm','LeftForeArm','LeftHand','RightArm','RightForeArm','RightHand','LeftUpLeg','LeftLeg','LeftFoot','LeftToeBase','LeftHandMiddle1','LeftHandRing1'):
            h = arm.matrix_world @ b.head_local
            print('B', n, tuple(round(v, 3) for v in h))
    for o in bpy.data.objects:
        if o.type == 'MESH':
            o.hide_render = False
            if not o.data.materials:
                m = bpy.data.materials.new('m'); m.use_nodes = True
                p = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
                p.inputs['Base Color'].default_value = (0.25, 0.13, 0.08, 1)
                o.data.materials.append(m)
    # hide the guard mesh for bot to see rig? render mesh anyway
    setup_scene(tag)
print('DONE')
