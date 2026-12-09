"""Stage 4 rig test: add the missing Middle/Ring fingers to the bot skeleton, skin the body
with automatic weights, and render rest + a stress pose. No export yet."""
import bpy, os, math
from mathutils import Vector, Matrix

ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
RENDERS = os.path.join(ROOT, "renders", "characters", "urban_black_guy")

bpy.ops.wm.open_mainfile(filepath=os.path.join(RENDERS, "urban_stage3.blend"))
body = bpy.data.objects['GEO-body_male_realistic']

# hide everything except the body for this test
for o in bpy.context.scene.objects:
    if o.type == 'MESH' and o != body:
        o.hide_render = True
        o.hide_viewport = True

# import bot skeleton
before = set(bpy.data.objects)
bpy.ops.import_scene.fbx(filepath=os.path.join(ROOT, 'assets', 'characters', 'bot.fbx'),
                         use_anim=False, automatic_bone_orientation=False, ignore_leaf_bones=False)
bpy.context.view_layer.update()
new = [o for o in bpy.data.objects if o not in before]
arm = next(o for o in new if o.type == 'ARMATURE')
for o in new:
    if o.type == 'MESH':
        bpy.data.objects.remove(o, do_unlink=True)
arm.name = 'urban_rig'
arm.data.name = 'urban_rig'

# ---- add/repair fingers ---------------------------------------------------
FINGERS = {
    'Index':  ((-1.5, 14.5, 5.0), (0.0, 25.0, 7.0)),
    'Middle': ((1.5, 14.5, 5.5), (3.5, 28.0, 8.0)),
    'Ring':   ((4.5, 14.0, 6.5), (6.0, 27.5, 9.5)),
    'Thumb':  ((-4.0, 9.0, 5.5), (-5.5, 22.0, 5.0)),
}
SEG = (0.40, 0.28, 0.18, 0.14)

bpy.context.view_layer.objects.active = arm
arm.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
ebs = arm.data.edit_bones
for side in ('Left', 'Right'):
    sx = 1.0 if side == 'Left' else -1.0
    hand = ebs['mixamorig:' + side + 'Hand']
    # extend the hand bone to the knuckles (same direction, only length changes)
    hand.tail = hand.head + (hand.tail - hand.head).normalized() * 0.15
    hz = (hand.matrix.to_3x3() @ Vector((0, 0, 1))).normalized()
    for finger, (root, tip) in FINGERS.items():
        root = Vector((root[0] * sx, root[1], root[2]))
        tip = Vector((tip[0] * sx, tip[1], tip[2]))
        d = tip - root
        L = d.length
        d.normalize()
        names = ['mixamorig:' + side + 'Hand' + finger + str(i) for i in range(1, 5)]
        # existing chain (Index/Thumb) or create new (Middle/Ring)
        bones = []
        for i, name in enumerate(names):
            b = ebs.get(name)
            if b is None:
                b = ebs.new(name)
                b.parent = hand if i == 0 else bones[-1]
                b.use_connect = False
            bones.append(b)
        # make sure parenting is right
        for i, b in enumerate(bones):
            b.parent = hand if i == 0 else bones[i - 1]
            b.use_connect = False
        # lay out the segments
        cum = 0.0
        for i, b in enumerate(bones):
            h = root + d * (L * cum)
            cum += SEG[i]
            t = root + d * (L * cum)
            b.head = h
            b.tail = t
            b.align_roll(hz)
bpy.ops.object.mode_set(mode='OBJECT')
print('BONES', len(arm.data.bones))

# ---- automatic weights ----------------------------------------------------
bpy.ops.object.select_all(action='DESELECT')
body.select_set(True)
arm.select_set(True)
bpy.context.view_layer.objects.active = arm
try:
    bpy.ops.object.parent_set(type='ARMATURE_AUTO')
    print('AUTO WEIGHTS OK')
except Exception as e:
    print('AUTO WEIGHTS FAILED', e)
print('VGROUPS', len(body.vertex_groups))
# count unweighted verts
unw = 0
for v in body.data.vertices:
    if not v.groups or sum(g.weight for g in v.groups) < 1e-4:
        unw += 1
print('UNWEIGHTED', unw)

# ---- render setup ---------------------------------------------------------
sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE_NEXT'
sc.render.resolution_x = 700
sc.render.resolution_y = 900
sc.eevee.taa_render_samples = 24
for o in sc.objects:
    if o.type in {'CAMERA', 'LIGHT'}:
        pass
cam = sc.camera
if cam is None:
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    sc.collection.objects.link(cam); sc.camera = cam
cam.location = (2.6, -3.6, 1.25)
cam.data.lens = 65
cam.rotation_euler = (Vector((0, 0, 1.0)) - cam.location).to_track_quat('-Z', 'Y').to_euler()

def render(name):
    sc.render.filepath = os.path.join(RENDERS, name + '.png')
    bpy.ops.render.render(write_still=True)
    print('RENDER', name)

bpy.context.view_layer.update()
render('wip4_rig_rest')

# ---- stress pose ----------------------------------------------------------
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='POSE')
for pb in arm.pose.bones:
    pb.rotation_mode = 'XYZ'
def rot(name, x=0, y=0, z=0):
    pb = arm.pose.bones.get(name)
    if pb:
        pb.rotation_euler = (math.radians(x), math.radians(y), math.radians(z))
def curl(side, deg):
    for finger in ('Index', 'Middle', 'Ring', 'Thumb'):
        for i in range(1, 5):
            rot(f'mixamorig:{side}Hand{finger}{i}', x=deg * (1.0 if i == 1 else 0.8))
rot('mixamorig:LeftArm', x=-35, z=20)
rot('mixamorig:LeftForeArm', x=75)
rot('mixamorig:LeftHand', z=20)
rot('mixamorig:RightArm', x=-20, z=-30)
rot('mixamorig:RightForeArm', x=55)
rot('mixamorig:LeftUpLeg', x=25)
rot('mixamorig:LeftLeg', x=-55)
rot('mixamorig:RightUpLeg', x=-10)
rot('mixamorig:RightLeg', x=-15)
rot('mixamorig:Spine1', z=10)
curl('Left', 45)
curl('Right', 35)
bpy.context.view_layer.update()
render('wip4_rig_pose')
bpy.ops.object.mode_set(mode='OBJECT')

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(RENDERS, 'urban_rig_test.blend'))
print('DONE')
