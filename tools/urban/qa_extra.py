"""Extra QA renders: rest pose front/back and rifle idle from behind."""
import bpy, os
from mathutils import Vector

ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
RENDERS = os.path.join(ROOT, "renders", "characters", "urban_black_guy")
ANIMS = os.path.join(ROOT, "assets", "anims")
bpy.ops.wm.open_mainfile(filepath=os.path.join(RENDERS, "urban_rigged_final.blend"))
sc = bpy.context.scene
arm = bpy.data.objects['urban_rig']

for o in list(bpy.data.objects):
    if o.type in {'CAMERA', 'LIGHT'}:
        bpy.data.objects.remove(o, do_unlink=True)
sc.render.engine = 'BLENDER_EEVEE_NEXT'
sc.render.resolution_x = 700
sc.render.resolution_y = 900
sc.eevee.taa_render_samples = 32
sc.view_settings.view_transform = 'AgX'

world = sc.world or bpy.data.worlds.new('W')
sc.world = world
world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == 'BACKGROUND')
bg.inputs[0].default_value = (0.035, 0.04, 0.05, 1)
bg.inputs[1].default_value = 0.55

bpy.ops.mesh.primitive_plane_add(size=8, location=(0, 0, 0))
floor = bpy.context.object
fm = bpy.data.materials.new('qa_floor')
fm.use_nodes = True
fp = next(n for n in fm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
fp.inputs['Base Color'].default_value = (0.055, 0.06, 0.07, 1)
fp.inputs['Roughness'].default_value = 0.85
floor.data.materials.append(fm)

def area(name, loc, energy, color, size):
    d = bpy.data.lights.new(name, 'AREA')
    d.energy = energy; d.color = color; d.size = size
    o = bpy.data.objects.new(name, d); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector((0, 0, 1.0)) - o.location).to_track_quat('-Z', 'Y').to_euler()
area('key', (2.6, -3.4, 2.3), 900, (1, 0.95, 0.9), 3.0)
area('fill', (-3.2, -2.2, 1.2), 420, (0.65, 0.78, 1.0), 3.5)
area('rim', (-0.5, 3.2, 2.4), 650, (1, 0.86, 0.72), 2.5)

camd = bpy.data.cameras.new('qa_cam')
cam = bpy.data.objects.new('qa_cam', camd)
sc.collection.objects.link(cam); sc.camera = cam
camd.lens = 62

def look(loc, target=(0, 0, 1.02)):
    cam.location = loc
    cam.rotation_euler = (Vector(target) - cam.location).to_track_quat('-Z', 'Y').to_euler()

def render(name):
    sc.render.filepath = os.path.join(RENDERS, name + '.png')
    bpy.ops.render.render(write_still=True)
    print('RENDER', name)

# rest pose
look((2.7, -3.7, 1.35)); render('qa6_rest_front')
look((-2.7, 3.7, 1.35)); render('qa6_rest_back')

# rifle idle from behind
path = os.path.join(ANIMS, 'with gun', 'Rifle Idle.fbx')
before = set(bpy.data.objects)
bpy.ops.import_scene.fbx(filepath=path, use_anim=True, automatic_bone_orientation=False, ignore_leaf_bones=False)
objs = [o for o in bpy.data.objects if o not in before]
src = next(o for o in objs if o.type == 'ARMATURE')
act = src.animation_data.action if src.animation_data else None
sc.frame_set(10)
bpy.context.view_layer.update()
for pb in arm.pose.bones:
    if not src.pose.bones.get(pb.name):
        continue
    c = pb.constraints.new('COPY_ROTATION')
    c.target = src; c.subtarget = pb.name
    c.target_space = 'WORLD'; c.owner_space = 'WORLD'
    if pb.name == 'mixamorig:Hips':
        cl = pb.constraints.new('COPY_LOCATION')
        cl.target = src; cl.subtarget = pb.name
        cl.target_space = 'WORLD'; cl.owner_space = 'WORLD'
bpy.context.view_layer.update()
look((-2.7, 3.7, 1.35)); render('qa6_idle_back')
print('DONE')
