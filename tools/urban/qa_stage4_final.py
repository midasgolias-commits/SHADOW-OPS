"""QA renders of the rigged urban character with the real Mixamo clips (constraint retarget)."""
import bpy, os, math
from mathutils import Vector

ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
RENDERS = os.path.join(ROOT, "renders", "characters", "urban_black_guy")
ANIMS = os.path.join(ROOT, "assets", "anims")
bpy.ops.wm.open_mainfile(filepath=os.path.join(RENDERS, "urban_rigged_final.blend"))
sc = bpy.context.scene
arm = bpy.data.objects['urban_rig']
body = bpy.data.objects['urban']

CLIPS = {
    'idle': ('with gun', 'Rifle Idle', 10),
    'fire': ('with gun', 'idle Firing Rifle', 8),
    'reload': ('with gun', 'Reload idle', 24),
    'walk_f': ('with gun', 'Walk Forward', 14),
    'run_f': ('with gun', 'Run Forward', 9),
    'crouch_idle': ('crouch with rifle', 'Crouch Idle', 10),
    'crouch_fire': ('crouch with rifle', 'crouch Fire idle', 10),
    'pistol_idle': ('with pistol', 'pistol idle', 10),
    'death': ('with gun', 'Death animation', 35),
    'jump': ('with gun', 'Rifle Jump Idle', 12),
}

# ---- scene setup ----------------------------------------------------------
for o in list(bpy.data.objects):
    if o.type in {'CAMERA', 'LIGHT'}:
        bpy.data.objects.remove(o, do_unlink=True)
sc.render.engine = 'BLENDER_EEVEE_NEXT'
sc.render.resolution_x = 700
sc.render.resolution_y = 900
sc.eevee.taa_render_samples = 32
sc.view_settings.view_transform = 'AgX'
sc.render.film_transparent = False

world = sc.world or bpy.data.worlds.new('W')
sc.world = world
world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == 'BACKGROUND')
bg.inputs[0].default_value = (0.035, 0.04, 0.05, 1)
bg.inputs[1].default_value = 0.55

# floor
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
cam.location = (2.7, -3.7, 1.35)
cam.rotation_euler = (Vector((0, 0, 1.02)) - cam.location).to_track_quat('-Z', 'Y').to_euler()

# ---- helpers --------------------------------------------------------------
def import_fbx(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=path, use_anim=True, automatic_bone_orientation=False, ignore_leaf_bones=False)
    bpy.context.view_layer.update()
    return [o for o in bpy.data.objects if o not in before]

def set_action(a, act):
    if a.animation_data is None:
        a.animation_data_create()
    a.animation_data.action = act
    try:
        if act and act.slots:
            a.animation_data.action_slot = act.slots[0]
    except Exception:
        pass

def clear_constraints():
    for pb in arm.pose.bones:
        for c in list(pb.constraints):
            pb.constraints.remove(c)

def render(name):
    sc.render.filepath = os.path.join(RENDERS, name + '.png')
    bpy.ops.render.render(write_still=True)
    print('RENDER', name)

# ---- render each clip -----------------------------------------------------
for cid, (folder, fname, frame) in CLIPS.items():
    path = os.path.join(ANIMS, folder, fname + '.fbx')
    if not os.path.exists(path):
        print('MISSING', path); continue
    objs = import_fbx(path)
    src = next((o for o in objs if o.type == 'ARMATURE'), None)
    if not src:
        print('NO ARM', cid); continue
    act = src.animation_data.action if src.animation_data else None
    if act is None:
        act = next((a for a in bpy.data.actions if a.fcurves), None)
    set_action(src, act)
    f = min(max(frame, int(act.frame_range[0])), int(act.frame_range[1]))
    sc.frame_set(f)
    bpy.context.view_layer.update()
    clear_constraints()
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
    render('qa6_' + cid)
    clear_constraints()
    for o in objs:
        bpy.data.objects.remove(o, do_unlink=True)
    try:
        if act:
            bpy.data.actions.remove(act, do_unlink=True)
    except Exception:
        pass
    bpy.context.view_layer.update()

sc.frame_set(0)
bpy.context.view_layer.update()
clear_constraints()
print('DONE')
