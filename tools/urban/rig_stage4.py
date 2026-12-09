"""Stage 4: skin the urban character to the bot (Mixamo) skeleton, add the missing
Middle/Ring fingers, fit the outfit, join to a single skinned mesh and save the rigged blend.

The skeleton keeps bot.fbx's 41 bones and adds 16 finger bones (57 total, same as izzy).
Weights: automatic for the body, transferred from the body for the clothes, rigid for
metal/chain/eyes.
"""
import bpy, os, math
from mathutils import Vector

ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
RENDERS = os.path.join(ROOT, "renders", "characters", "urban_black_guy")
BLEND_IN = os.path.join(RENDERS, "urban_stage3.blend")
BLEND_OUT = os.path.join(RENDERS, "urban_rigged.blend")

bpy.ops.wm.open_mainfile(filepath=BLEND_IN)
sc = bpy.context.scene
body = bpy.data.objects['GEO-body_male_realistic']

# remove the bake mask (not needed in the game asset)
for name in ('hairmask',):
    a = body.data.color_attributes.get(name)
    if a:
        body.data.color_attributes.remove(a)
jeans = bpy.data.objects.get('jeans')
if jeans:
    a = jeans.data.color_attributes.get('hairmask')
    if a:
        jeans.data.color_attributes.remove(a)

# hide the floor and anything not part of the character
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o.name == 'Plane':
        bpy.data.objects.remove(o, do_unlink=True)

# ---- import the skeleton --------------------------------------------------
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
print('IMPORTED', len(arm.data.bones), 'bones')

# ---- fingers --------------------------------------------------------------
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
    hand.tail = hand.head + (hand.tail - hand.head).normalized() * 0.15
    hz = (hand.matrix.to_3x3() @ Vector((0, 0, 1))).normalized()
    for finger, (root, tip) in FINGERS.items():
        root = Vector((root[0] * sx, root[1], root[2]))
        tip = Vector((tip[0] * sx, tip[1], tip[2]))
        d = tip - root
        L = d.length
        d.normalize()
        names = ['mixamorig:' + side + 'Hand' + finger + str(i) for i in range(1, 5)]
        bones = []
        for i, name in enumerate(names):
            b = ebs.get(name)
            if b is None:
                b = ebs.new(name)
            bones.append(b)
        for i, b in enumerate(bones):
            b.parent = hand if i == 0 else bones[i - 1]
            b.use_connect = False
        cum = 0.0
        for i, b in enumerate(bones):
            h = root + d * (L * cum)
            cum += SEG[i]
            t = root + d * (L * cum)
            b.head = h
            b.tail = t
            b.align_roll(hz)
bpy.ops.object.mode_set(mode='OBJECT')
print('BONES after fingers', len(arm.data.bones))

# ---- automatic weights on the body ---------------------------------------
bpy.ops.object.select_all(action='DESELECT')
body.select_set(True); arm.select_set(True)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
print('BODY groups', len(body.vertex_groups))
unw = sum(1 for v in body.data.vertices if not v.groups or sum(g.weight for g in v.groups) < 1e-4)
print('BODY unweighted', unw)

# ---- helpers --------------------------------------------------------------
def tri_count(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)

def decimate(o, ratio):
    bpy.ops.object.select_all(action='DESELECT')
    o.select_set(True); bpy.context.view_layer.objects.active = o
    m = o.modifiers.new('dec', 'DECIMATE')
    m.decimate_type = 'COLLAPSE'
    m.ratio = ratio
    bpy.ops.object.modifier_apply(modifier=m.name)
    print('DEC', o.name, 'ratio', ratio, 'tris', tri_count(o))

def vgroup_all(o, bone):
    g = o.vertex_groups.get(bone) or o.vertex_groups.new(name=bone)
    g.add(list(range(len(o.data.vertices))), 1.0, 'REPLACE')

def transfer(src, dst):
    bpy.ops.object.select_all(action='DESELECT')
    src.select_set(True); dst.select_set(True)
    bpy.context.view_layer.objects.active = src
    bpy.ops.object.data_transfer(data_type='VGROUP_WEIGHTS', use_create=True,
                                 vert_mapping='POLYINTERP_NEAREST', layers_select_src='ALL',
                                 layers_select_dst='NAME', mix_mode='REPLACE')
    print('TRANSFER', dst.name, 'groups', len(dst.vertex_groups), 'tris', tri_count(dst))

def seg_dist(p, a, b):
    ab = b - a
    t = max(0.0, min(1.0, (p - a).dot(ab) / ab.length_squared))
    return (p - (a + ab * t)).length

# ---- decimate the heavy flat pieces --------------------------------------
for name, ratio in [('belt', 0.45), ('underwear', 0.30), ('underwear_band', 0.40),
                    ('brow_-1', 0.65), ('brow_1', 0.65), ('buckle_frame', 0.50),
                    ('GEO-body_male_realistic.eye.L', 0.55), ('GEO-body_male_realistic.eye.R', 0.55),
                    ('iris', 0.55), ('iris.001', 0.55), ('pupil', 0.55), ('pupil.001', 0.55)]:
    o = bpy.data.objects.get(name)
    if o:
        decimate(o, ratio)
for i in range(38):
    o = bpy.data.objects.get('chain%d' % i)
    if o:
        decimate(o, 0.38)

# ---- weights --------------------------------------------------------------
# clothes that follow the body surface
for name in ('jeans', 'pocket1', 'pocket-1', 'backpocket1', 'backpocket-1', 'fly', 'fly_bar',
             'coin', 'jeans_button', 'belt', 'beltloop0', 'beltloop1', 'beltloop2', 'beltloop3',
             'beltloop4', 'beltloop5', 'underwear', 'underwear_band', 'shoe1', 'shoe-1',
             'sole1', 'sole-1'):
    o = bpy.data.objects.get(name)
    if o:
        transfer(body, o)

# rigid: eyes, brows -> Head
for name in ('GEO-body_male_realistic.eye.L', 'GEO-body_male_realistic.eye.R',
             'iris', 'iris.001', 'pupil', 'pupil.001', 'brow_-1', 'brow_1'):
    o = bpy.data.objects.get(name)
    if o:
        vgroup_all(o, 'mixamorig:Head')

# rigid: buckle -> Hips
for name in ('buckle_frame', 'buckle_plate', 'buckle_prong'):
    o = bpy.data.objects.get(name)
    if o:
        vgroup_all(o, 'mixamorig:Hips')

# chain links -> nearest chest bone (each link stays rigid)
chest = ['mixamorig:Spine1', 'mixamorig:Spine2', 'mixamorig:Neck']
segs = {}
for b in chest:
    bb = arm.data.bones[b]
    segs[b] = (arm.matrix_world @ bb.head_local, arm.matrix_world @ bb.tail_local)
for i in range(38):
    o = bpy.data.objects.get('chain%d' % i)
    if not o:
        continue
    c = sum((o.matrix_world @ v.co for v in o.data.vertices), Vector()) / len(o.data.vertices)
    best = min(segs, key=lambda b: seg_dist(c, *segs[b]))
    vgroup_all(o, best)
print('CHAIN assigned')

# ring -> nearest ring-finger bone
ring = bpy.data.objects.get('ring')
if ring:
    c = sum((ring.matrix_world @ v.co for v in ring.data.vertices), Vector()) / len(ring.data.vertices)
    segs = {}
    for b in ('mixamorig:LeftHandRing1', 'mixamorig:LeftHandRing2', 'mixamorig:LeftHandRing3', 'mixamorig:LeftHandRing4'):
        bb = arm.data.bones[b]
        segs[b] = (arm.matrix_world @ bb.head_local, arm.matrix_world @ bb.tail_local)
    best = min(segs, key=lambda b: seg_dist(c, *segs[b]))
    vgroup_all(ring, best)
    print('RING', best, tuple(round(v, 3) for v in c))

# ---- armature modifiers + join -------------------------------------------
mesh_objs = [o for o in bpy.data.objects if o.type == 'MESH']
for o in mesh_objs:
    if not any(m.type == 'ARMATURE' for m in o.modifiers):
        m = o.modifiers.new('Armature', 'ARMATURE')
        m.object = arm
    elif o != body:
        for m in o.modifiers:
            if m.type == 'ARMATURE':
                m.object = arm
bpy.ops.object.select_all(action='DESELECT')
for o in mesh_objs:
    o.select_set(True)
bpy.context.view_layer.objects.active = body
bpy.ops.object.join()
joined = bpy.context.active_object
joined.name = 'urban'
print('JOINED', joined.name, 'verts', len(joined.data.vertices), 'tris', tri_count(joined),
      'mats', len(joined.data.materials), 'groups', len(joined.vertex_groups), 'mods', [(m.name, m.type) for m in joined.modifiers])
print('COLOR ATTRS', [c.name for c in joined.data.color_attributes])

# make sure the joined mesh is parented to the armature
if joined.parent != arm:
    mw = joined.matrix_world.copy()
    joined.parent = arm
    joined.matrix_parent_inverse = arm.matrix_world.inverted()
    joined.matrix_world = mw

# name the material slots nicely and report
print('MATERIALS', [m.name for m in joined.data.materials])
print('GROUPS', sorted(g.name for g in joined.vertex_groups))
# check all vertices weighted
unw = sum(1 for v in joined.data.vertices if not v.groups or sum(g.weight for g in v.groups) < 1e-4)
print('UNWEIGHTED', unw)

bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
print('SAVED', BLEND_OUT)
print('DONE')
