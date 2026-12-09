"""Pranchas do zumbi realista pxltiger: 10 animacoes, 2 folhas de 5 poses.
Roda: blender.exe --background --python tools/dayz/preview_pxltiger.py
"""
import bpy, os, math
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "renders", "zombies", "pxltiger")
os.makedirs(OUT, exist_ok=True)
GLTF = os.path.join(ROOT, r"assets\zombies\sketchfab\pxltiger\scene.gltf")

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

def mat(name, rgb, rough=0.9, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = (*rgb, 1)
        b.inputs["Emission Strength"].default_value = emit
    return m

floor_mat = mat("piso", (0.12, 0.125, 0.135), 0.95)
back_mat = mat("fundo", (0.05, 0.06, 0.075), 0.9)
label_mat = mat("label", (0.95, 0.95, 0.9), 0.5, emit=2.2)

bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 4, 0))
bpy.context.object.data.materials.append(floor_mat)
bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 9, 4.5), rotation=(math.radians(90), 0, 0))
bpy.context.object.data.materials.append(back_mat)

world = bpy.data.worlds.new("W"); world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs["Color"].default_value = (0.03, 0.04, 0.055, 1)
bg.inputs["Strength"].default_value = 1.0
scene.world = world

def area(name, loc, power, size, color=(1, 1, 1), target=Vector((0, 0, 1.0))):
    d = bpy.data.lights.new(name, type="AREA"); d.energy = power; d.size = size; d.color = color
    o = bpy.data.objects.new(name, d); bpy.context.collection.objects.link(o); o.location = loc
    o.rotation_euler = (target - o.location).to_track_quat("-Z", "Y").to_euler()

area("key", (-5, -7, 6.5), 1200, 6)
area("fill", (6, -5, 3.2), 420, 5, (0.85, 0.9, 1.0))
area("rim", (0.5, 4.5, 5.5), 900, 4, (1.0, 0.95, 0.85))

cam_data = bpy.data.cameras.new("cam"); cam_data.type = "ORTHO"
cam = bpy.data.objects.new("cam", cam_data); bpy.context.collection.objects.link(cam)
scene.camera = cam
cam.location = (-2.6, -21.5, 2.9)
target = Vector((0, 0, 1.0))
cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()

scene.render.engine = "BLENDER_EEVEE_NEXT"
try: scene.eevee.taa_render_samples = 48
except Exception: pass
scene.render.resolution_x = 2560; scene.render.resolution_y = 1080
scene.render.image_settings.file_format = "PNG"
try:
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
except Exception: pass
scene.view_settings.exposure = 0.35

# ---------- import ----------
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=GLTF)
imported = [o for o in bpy.data.objects if o not in before]
arm = next(o for o in imported if o.type == "ARMATURE")
meshes = [o for o in imported if o.type == "MESH" and any(m.type == "ARMATURE" for m in o.modifiers)]
for o in imported:
    o.hide_render = True
print("armadura", arm.name, "malhas", len(meshes))

def bbox(objs):
    pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    return (Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))),
            Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts))))

lo, hi = bbox(meshes)
h = hi.z - lo.z
scale = 1.8 / h
print(f"altura rest {h:.2f} -> escala {scale:.3f}")

def action(name):
    a = next((x for x in bpy.data.actions if x.name == name), None)
    if not a:
        print("SEM ACTION", name, [x.name for x in bpy.data.actions])
    return a

def make_label(text, x, z=2.02):
    bpy.ops.object.text_add(location=(x, 0.55, z))
    o = bpy.context.object
    o.rotation_euler = (math.radians(90), 0, 0)
    o.data.body = text; o.data.align_x = "CENTER"; o.data.align_y = "CENTER"
    o.data.size = 0.16; o.data.materials.append(label_mat)

def bake(name, frame, x):
    act = action(name)
    if not act:
        return []
    bpy.ops.object.select_all(action="DESELECT")
    arm.select_set(True)
    for m in meshes: m.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.duplicate()
    sel = list(bpy.context.selected_objects)
    da = next(o for o in sel if o.type == "ARMATURE")
    dm = [o for o in sel if o.type == "MESH"]
    da.hide_render = False
    for m in dm:
        m.hide_render = False
    ad = da.animation_data or da.animation_data_create()
    try: ad.use_nla = False
    except Exception: pass
    for t in ad.nla_tracks: t.mute = True
    ad.action = act
    try:
        if act.slots: ad.action_slot = act.slots[0]
    except Exception: pass
    scene.frame_set(int(frame))
    bpy.context.view_layer.update()
    baked = []
    for m in dm:
        m.data = m.data.copy()
        bpy.ops.object.select_all(action="DESELECT")
        m.select_set(True); bpy.context.view_layer.objects.active = m
        for mod in list(m.modifiers):
            if mod.type == "ARMATURE":
                try: bpy.ops.object.modifier_apply(modifier=mod.name)
                except Exception as e: print("apply", e)
        mw = m.matrix_world.copy(); m.parent = None; m.matrix_world = mw
        m.scale = (m.scale.x * scale, m.scale.y * scale, m.scale.z * scale)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        baked.append(m)
    bpy.data.objects.remove(da, do_unlink=True)
    # junta as partes para facilitar
    bpy.ops.object.select_all(action="DESELECT")
    for m in baked: m.select_set(True)
    bpy.context.view_layer.objects.active = baked[0]
    if len(baked) > 1:
        bpy.ops.object.join()
    ob = bpy.context.object
    lo, hi = bbox([ob])
    ob.location.x += x - (lo.x + hi.x) / 2
    ob.location.y += -(lo.y + hi.y) / 2
    ob.location.z += -lo.z
    make_label(name, x)
    return [ob]

SHEETS = [
    ("prancha_pxltiger_1.png", [("Idle", 32), ("Walk", 24), ("Walk1", 24), ("Run", 20), ("Attack", 12)]),
    ("prancha_pxltiger_2.png", [("FallingBack", 30), ("FallingForward", 26), ("Walk_InPlace", 24), ("Run_InPlace", 18), ("Walk1_InPlace", 24)]),
]

for fname, poses in SHEETS:
    n = len(poses); spacing = 1.55; x0 = -(n - 1) * spacing / 2
    created = []
    for i, (name, frame) in enumerate(poses):
        objs = bake(name, frame, x0 + i * spacing)
        created += objs
    cam_data.ortho_scale = (n - 1) * spacing + 2.2
    scene.render.filepath = os.path.join(OUT, fname)
    bpy.ops.render.render(write_still=True)
    print("RENDER", scene.render.filepath)
    for o in created:
        if o.name in bpy.data.objects: bpy.data.objects.remove(o, do_unlink=True)
    # labels
    for o in list(bpy.data.objects):
        if o.type == "FONT":
            bpy.data.objects.remove(o, do_unlink=True)

print("FIM")
