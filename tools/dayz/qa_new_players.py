"""Renderiza pranchas de QA dos novos personagens rigados."""
import bpy, os, sys, math
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TAG = "man"
for a in sys.argv:
    if a in ("man", "ray"):
        TAG = a

BLEND = os.path.join(ROOT, "assets", "characters", "game", f"player_{TAG}.blend")
OUT = os.path.join(ROOT, "renders", "players")
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.open_mainfile(filepath=BLEND)
scene = bpy.context.scene
rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
meshes = [o for o in bpy.data.objects if o.type == "MESH"]


def mat(name, rgb, rough=0.9, emit=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = (*rgb, 1)
        b.inputs["Emission Strength"].default_value = emit
    return m


bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 4, 0))
bpy.context.object.data.materials.append(mat("piso", (0.115, 0.12, 0.13)))
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 12, 4.5), rotation=(math.radians(90), 0, 0))
bpy.context.object.data.materials.append(mat("fundo", (0.045, 0.05, 0.062)))

world = bpy.data.worlds.new("W")
world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs["Color"].default_value = (0.03, 0.04, 0.055, 1)
bg.inputs["Strength"].default_value = 1.0
scene.world = world


def area(name, loc, power, size, color=(1, 1, 1), target=Vector((0, 0, 1.0))):
    d = bpy.data.lights.new(name, type="AREA")
    d.energy = power
    d.size = size
    d.color = color
    o = bpy.data.objects.new(name, d)
    bpy.context.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (target - o.location).to_track_quat("-Z", "Y").to_euler()


area("key", (-6, -8, 7), 1500, 6)
area("fill", (7, -6, 3.5), 500, 5, (0.85, 0.9, 1.0))
area("rim", (0.5, 5, 6), 1100, 4.5, (1.0, 0.95, 0.85))

cam_data = bpy.data.cameras.new("cam")
cam_data.type = "ORTHO"
cam = bpy.data.objects.new("cam", cam_data)
bpy.context.collection.objects.link(cam)
scene.camera = cam

scene.render.engine = "BLENDER_EEVEE_NEXT"
try:
    scene.eevee.taa_render_samples = 64
except Exception:
    pass
scene.render.image_settings.file_format = "PNG"
try:
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
except Exception:
    pass
scene.view_settings.exposure = 0.4


def bbox(objs):
    pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    return (Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))),
            Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts))))


def make_pose(act_name, frame, x):
    act = bpy.data.actions.get(act_name)
    bpy.ops.object.select_all(action="DESELECT")
    rig.select_set(True)
    for m in meshes:
        m.select_set(True)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.duplicate()
    sel = list(bpy.context.selected_objects)
    da = next(o for o in sel if o.type == "ARMATURE")
    dm = [o for o in sel if o.type == "MESH"]
    da.hide_render = False
    ad = da.animation_data or da.animation_data_create()
    ad.action = act
    try:
        if act and act.slots:
            ad.action_slot = act.slots[0]
    except Exception:
        pass
    scene.frame_set(int(frame))
    bpy.context.view_layer.update()
    baked = []
    for m in dm:
        m.hide_render = False
        m.data = m.data.copy()
        bpy.ops.object.select_all(action="DESELECT")
        m.select_set(True)
        bpy.context.view_layer.objects.active = m
        for mod in list(m.modifiers):
            if mod.type == "ARMATURE":
                try:
                    bpy.ops.object.modifier_apply(modifier=mod.name)
                except Exception as e:
                    print("apply", e)
        mw = m.matrix_world.copy()
        m.parent = None
        m.matrix_world = mw
        baked.append(m)
    bpy.data.objects.remove(da, do_unlink=True)
    bpy.ops.object.select_all(action="DESELECT")
    for m in baked:
        m.select_set(True)
    bpy.context.view_layer.objects.active = baked[0]
    if len(baked) > 1:
        bpy.ops.object.join()
    ob = bpy.context.object
    lo, hi = bbox([ob])
    ob.location.x += x - (lo.x + hi.x) / 2
    ob.location.y += -(lo.y + hi.y) / 2
    ob.location.z += -lo.z
    return ob


SHEETS = [
    ("man_anim_1.png", [("Idle", 30), ("Walk", 20), ("Run", 12), ("Sprint", 10)]),
    ("man_anim_2.png", [("Sneak", 15), ("CombatIdle", 26), ("FistFight", 13), ("HighKick", 13), ("KnockOut", 22)]),
]

for fname, poses in SHEETS:
    fname = fname if TAG == "man" else fname.replace("man", "ray")
    n = len(poses)
    spacing = 1.45
    x0 = -(n - 1) * spacing / 2
    for o in meshes:
        o.hide_render = True
    rig.hide_render = True
    created = []
    for i, (name, fr) in enumerate(poses):
        created.append(make_pose(name, fr, x0 + i * spacing))
    label_mat = mat("label", (0.95, 0.95, 0.9), 0.5, emit=2.0)
    for o in list(bpy.data.objects):
        if o.type == "FONT":
            bpy.data.objects.remove(o, do_unlink=True)
    for i, (name, fr) in enumerate(poses):
        bpy.ops.object.text_add(location=(x0 + i * spacing, 0.6, 2.15))
        o = bpy.context.object
        o.rotation_euler = (math.radians(90), 0, 0)
        o.data.body = name
        o.data.align_x = "CENTER"
        o.data.align_y = "CENTER"
        o.data.size = 0.15
        o.data.materials.append(label_mat)
    cam.location = (-0.5, -22, 2.6)
    cam.rotation_euler = (Vector((0, 0, 1.05)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam_data.ortho_scale = (n - 1) * spacing + 2.0
    scene.render.resolution_x = 2400
    scene.render.resolution_y = 1000
    scene.render.filepath = os.path.join(OUT, fname)
    bpy.ops.render.render(write_still=True)
    print("RENDER", scene.render.filepath)
    for o in created:
        if o.name in bpy.data.objects:
            bpy.data.objects.remove(o, do_unlink=True)

# closeup idle 3/4
for o in meshes:
    o.hide_render = False
rig.hide_render = False
act = bpy.data.actions.get("Idle")
ad = rig.animation_data or rig.animation_data_create()
ad.action = act
try:
    if act and act.slots:
        ad.action_slot = act.slots[0]
except Exception:
    pass
scene.frame_set(30)
cam_data.ortho_scale = 2.25
cam.location = (-4.6, -6.2, 1.6)
cam.rotation_euler = (Vector((0, 0, 0.95)) - cam.location).to_track_quat("-Z", "Y").to_euler()
scene.render.resolution_x = 800
scene.render.resolution_y = 1100
scene.render.filepath = os.path.join(OUT, ("man" if TAG == "man" else "ray") + "_idle_3q.png")
bpy.ops.render.render(write_still=True)
print("RENDER", scene.render.filepath)
print("FIM")
