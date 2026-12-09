"""Monta o Grim (sem rig): esqueleto sob medida + pesos + as 10 animacoes do pxltiger.
Roda: blender --background --python tools/dayz/build_grim.py
"""
import bpy, os, sys, math, json
from mathutils import Vector, Matrix, Quaternion

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "tools", "dayz"))
import retarget_lib as R

SRC = os.path.join(ROOT, r"assets\zombies\sketchfab\pxltiger\scene.gltf")
GRIM = os.path.join(ROOT, r"assets\zombies\sketchfab\grim_src\source\Zombie Static.fbx")
TEX = os.path.join(ROOT, r"assets\zombies\sketchfab\grim_src\textures")
OUTDIR = os.path.join(ROOT, "assets", "zombies", "game")
RENDERS = os.path.join(ROOT, "renders", "zombies", "grim")
os.makedirs(OUTDIR, exist_ok=True)
os.makedirs(RENDERS, exist_ok=True)

ACTIONS = ["Idle", "Walk", "Walk1", "Run", "Attack", "FallingBack", "FallingForward",
           "Walk_InPlace", "Run_InPlace", "Walk1_InPlace"]
SHEETS = [
    ("anim_1.png", [("Idle", 32), ("Walk", 24), ("Walk1", 24), ("Run", 20), ("Attack", 12)]),
    ("anim_2.png", [("FallingBack", 30), ("FallingForward", 26), ("Walk_InPlace", 24), ("Run_InPlace", 18), ("Walk1_InPlace", 24)]),
]

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 24

# ---------- malha ----------
bpy.ops.import_scene.fbx(filepath=GRIM)
meshes = [o for o in bpy.data.objects if o.type == "MESH"]
bpy.ops.object.select_all(action="DESELECT")
for o in meshes:
    o.select_set(True)
bpy.context.view_layer.objects.active = meshes[0]
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
if len(meshes) > 1:
    bpy.ops.object.join()
grim = bpy.context.object
grim.name = "GrimBody"

pts = [grim.matrix_world @ Vector(c) for c in grim.bound_box]
lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
s = 1.8 / (hi.z - lo.z)
grim.scale = (s, s, s)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
lo, hi = lo * s, hi * s
grim.location = (-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z)
bpy.ops.object.transform_apply(location=True, rotation=False, scale=True)
print("GRIM dims", tuple(round(x, 3) for x in grim.dimensions), "verts", len(grim.data.vertices))

# ---------- texturas ----------
TEXMAP = {
    "tors": ("@Diffuse_1.png", "@Normal_OpenGl.png"),
    "head_": ("@Diffuse_3.png", "@Normal_OpenGl_3.png"),
    "hands": ("@Diffuse.png", None),
    "pants": ("@Diffuse_2.png", "@Normal_OpenGl_2.png"),
    "boots": ("@Diffuse_0.png", "@Normal_OpenGl_0.png"),
}
for mat in bpy.data.materials:
    cfg = TEXMAP.get(mat.name)
    if not cfg or not mat.use_nodes:
        continue
    nt = mat.node_tree
    base_fn, norm_fn = cfg
    imgs = [n for n in nt.nodes if n.type == "TEX_IMAGE"]
    bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if not bsdf:
        continue
    if imgs:
        img = bpy.data.images.load(os.path.join(TEX, base_fn), check_existing=True)
        img.colorspace_settings.name = "sRGB"
        imgs[0].image = img
        imgs[0].location = (-420, 260)
    if norm_fn:
        nimg = bpy.data.images.load(os.path.join(TEX, norm_fn), check_existing=True)
        nimg.colorspace_settings.name = "Non-Color"
        tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = nimg; tex.location = (-420, 0)
        nm = nt.nodes.new("ShaderNodeNormalMap"); nm.location = (-160, 0)
        nt.links.new(tex.outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])

# ---------- esqueleto sob medida (dentro da pose do Grim) ----------
B = {
    "Hips":         ((0.00, 0.15, 0.96), (0.00, 0.13, 1.06), None),
    "Spine":        ((0.00, 0.13, 1.06), (0.00, 0.09, 1.17), "Hips"),
    "Spine1":       ((0.00, 0.09, 1.17), (0.00, 0.05, 1.28), "Spine"),
    "Spine2":       ((0.00, 0.05, 1.28), (0.00, 0.00, 1.40), "Spine1"),
    "Neck":         ((0.00, 0.00, 1.40), (0.00, -0.03, 1.49), "Spine2"),
    "Head":         ((0.00, -0.03, 1.49), (0.00, -0.05, 1.74), "Neck"),
    "LeftShoulder": ((0.02, 0.03, 1.42), (0.17, 0.04, 1.45), "Spine2"),
    "LeftArm":      ((0.17, 0.04, 1.45), (0.20, -0.17, 1.47), "LeftShoulder"),
    "LeftForeArm":  ((0.20, -0.17, 1.47), (0.11, -0.43, 1.51), "LeftArm"),
    "LeftHand":     ((0.11, -0.43, 1.51), (0.09, -0.60, 1.51), "LeftForeArm"),
    "RightShoulder": ((-0.02, 0.03, 1.42), (-0.17, 0.04, 1.44), "Spine2"),
    "RightArm":     ((-0.17, 0.04, 1.44), (-0.20, -0.08, 1.41), "RightShoulder"),
    "RightForeArm": ((-0.20, -0.08, 1.41), (-0.11, -0.27, 1.40), "RightArm"),
    "RightHand":    ((-0.11, -0.27, 1.40), (-0.10, -0.45, 1.40), "RightForeArm"),
    "LeftUpLeg":    ((0.10, 0.15, 0.96), (0.17, -0.02, 0.55), "Hips"),
    "LeftLeg":      ((0.17, -0.02, 0.55), (0.25, -0.14, 0.22), "LeftUpLeg"),
    "LeftFoot":     ((0.25, -0.14, 0.22), (0.26, -0.29, 0.09), "LeftLeg"),
    "LeftToeBase":  ((0.26, -0.29, 0.09), (0.27, -0.43, 0.04), "LeftFoot"),
    "RightUpLeg":   ((-0.10, 0.18, 0.96), (-0.20, 0.33, 0.53), "Hips"),
    "RightLeg":     ((-0.20, 0.33, 0.53), (-0.26, 0.50, 0.22), "RightUpLeg"),
    "RightFoot":    ((-0.26, 0.50, 0.22), (-0.27, 0.36, 0.08), "RightLeg"),
    "RightToeBase": ((-0.27, 0.36, 0.08), (-0.27, 0.30, 0.04), "RightFoot"),
}

adata = bpy.data.armatures.new("GrimRig")
arm = bpy.data.objects.new("GrimRig", adata)
bpy.context.collection.objects.link(arm)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode="EDIT")
for name, (h, t, parent) in B.items():
    b = adata.edit_bones.new(name)
    b.head = h
    b.tail = t
    if parent:
        b.parent = adata.edit_bones[parent]
        b.use_connect = False
bpy.ops.object.mode_set(mode="OBJECT")
print("OSSOS", len(adata.bones))

# ---------- pesos ----------
bpy.ops.object.select_all(action="DESELECT")
grim.select_set(True)
arm.select_set(True)
bpy.context.view_layer.objects.active = arm
try:
    bpy.ops.object.parent_set(type="ARMATURE_AUTO")
    print("PESOS automaticos OK")
except Exception as e:
    print("PESOS automaticos FALHARAM", e)
    bpy.ops.object.parent_set(type="ARMATURE_ENVELOPE")
    print("PESOS envelope")

# ---------- fonte pxltiger ----------
bpy.ops.import_scene.gltf(filepath=SRC)
src_arm = next(o for o in bpy.data.objects if o.type == "ARMATURE" and o is not arm)
src_meshes = [o for o in bpy.data.objects if o.type == "MESH" and any(m.type == "ARMATURE" for m in o.modifiers) and o.name != grim.name]
for o in [src_arm] + src_meshes:
    o.hide_render = True

sh, th = R.rig_heights(src_meshes, [grim])
scale = th / sh
print(f"heights src={sh:.3f} grim={th:.3f} scale={scale:.3f}")
pairs, missing = R.build_map(src_arm, arm, with_fingers=False)
print("MAP", len(pairs), "MISSING", missing)

report = {}
for name in ACTIONS:
    src_act = bpy.data.actions.get(name)
    if not src_act:
        print("AUSENTE", name)
        continue
    rt, n, miss = R.bake_action(src_arm, arm, src_act, "RT_" + name, scale,
                                with_fingers=False, tgt_meshes=[grim])
    print("BAKED", name, "bones", n, "frames", tuple(round(x, 1) for x in rt.frame_range))
    vals = []
    a, b = rt.frame_range
    for fr in (a, a + 0.25 * (b - a), a + 0.5 * (b - a), a + 0.75 * (b - a), b):
        vals.append((round(fr, 0),) + R.edge_stretch_stats([grim], fr))
    report[name] = vals
    print("CHECK", name, vals)

# ---------- limpeza ----------
for o in list(bpy.data.objects):
    if o is not arm and o is not grim:
        bpy.data.objects.remove(o, do_unlink=True)
for a in list(bpy.data.actions):
    if not a.name.startswith("RT_"):
        bpy.data.actions.remove(a)
for a in list(bpy.data.actions):
    if a.name.startswith("RT_"):
        a.name = a.name[3:]
print("ACOES", sorted(a.name for a in bpy.data.actions))
R.set_action(arm, bpy.data.actions.get("Idle"))

# ---------- export ----------
glb = os.path.join(OUTDIR, "zombie_grim.glb")
bpy.ops.object.select_all(action="DESELECT")
arm.select_set(True); grim.select_set(True)
bpy.context.view_layer.objects.active = arm
bpy.ops.export_scene.gltf(filepath=glb, use_selection=True, export_yup=True,
                          export_animations=True, export_animation_mode="ACTIONS",
                          export_nla_strips=False)
print("GLB", glb, os.path.getsize(glb))
blend = os.path.join(OUTDIR, "zombie_grim.blend")
bpy.ops.wm.save_as_mainfile(filepath=blend)
print("BLEND", blend)

# ---------- cena ----------
def mat(name, rgb, rough=0.9, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = (*rgb, 1); b.inputs["Emission Strength"].default_value = emit
    return m

floor_mat = mat("piso", (0.12, 0.125, 0.135), 0.95)
back_mat = mat("fundo", (0.05, 0.06, 0.075), 0.9)
label_mat = mat("label", (0.95, 0.95, 0.9), 0.5, emit=2.2)
bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 4, 0)); bpy.context.object.data.materials.append(floor_mat)
bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 9, 4.5), rotation=(math.radians(90), 0, 0)); bpy.context.object.data.materials.append(back_mat)
world = bpy.data.worlds.new("W"); world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs["Color"].default_value = (0.03, 0.04, 0.055, 1); bg.inputs["Strength"].default_value = 1.0
scene.world = world

def area(name, loc, power, size, color=(1, 1, 1), target=Vector((0, 0, 1.0))):
    d = bpy.data.lights.new(name, type="AREA"); d.energy = power; d.size = size; d.color = color
    o = bpy.data.objects.new(name, d); bpy.context.collection.objects.link(o); o.location = loc
    o.rotation_euler = (target - o.location).to_track_quat("-Z", "Y").to_euler()
area("key", (-5, -7, 6.5), 1200, 6)
area("fill", (6, -5, 3.2), 420, 5, (0.85, 0.9, 1.0))
area("rim", (0.5, 4.5, 5.5), 900, 4, (1.0, 0.95, 0.85))

cam_data = bpy.data.cameras.new("cam"); cam_data.type = "ORTHO"
cam = bpy.data.objects.new("cam", cam_data); bpy.context.collection.objects.link(cam); scene.camera = cam
cam.location = (-2.2, -20, 2.7); cam.rotation_euler = (Vector((0, 0, 1.0)) - cam.location).to_track_quat("-Z", "Y").to_euler()

scene.render.engine = "BLENDER_EEVEE_NEXT"
try: scene.eevee.taa_render_samples = 48
except Exception: pass
scene.render.resolution_x = 2560; scene.render.resolution_y = 1080
scene.render.image_settings.file_format = "PNG"
try:
    scene.view_settings.view_transform = "AgX"; scene.view_settings.look = "AgX - Medium High Contrast"
except Exception: pass
scene.view_settings.exposure = 0.35

def bbox(objs):
    pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    return (Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))),
            Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts))))

def label(text, x, z=2.05):
    bpy.ops.object.text_add(location=(x, 0.55, z))
    o = bpy.context.object; o.rotation_euler = (math.radians(90), 0, 0)
    o.data.body = text; o.data.align_x = "CENTER"; o.data.align_y = "CENTER"
    o.data.size = 0.16; o.data.materials.append(label_mat)

def make_pose(act_name, frame, x):
    act = bpy.data.actions.get(act_name)
    bpy.ops.object.select_all(action="DESELECT")
    arm.select_set(True); grim.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.duplicate()
    sel = list(bpy.context.selected_objects)
    da = next(o for o in sel if o.type == "ARMATURE")
    dm = [o for o in sel if o.type == "MESH"]
    da.hide_render = False
    ad = da.animation_data or da.animation_data_create()
    ad.action = act
    try:
        if act and act.slots: ad.action_slot = act.slots[0]
    except Exception: pass
    scene.frame_set(int(frame)); bpy.context.view_layer.update()
    baked = []
    for m in dm:
        m.hide_render = False
        m.data = m.data.copy()
        bpy.ops.object.select_all(action="DESELECT"); m.select_set(True); bpy.context.view_layer.objects.active = m
        for mod in list(m.modifiers):
            if mod.type == "ARMATURE":
                try: bpy.ops.object.modifier_apply(modifier=mod.name)
                except Exception as e: print("apply", e)
        mw = m.matrix_world.copy(); m.parent = None; m.matrix_world = mw
        baked.append(m)
    bpy.data.objects.remove(da, do_unlink=True)
    bpy.ops.object.select_all(action="DESELECT")
    for m in baked: m.select_set(True)
    bpy.context.view_layer.objects.active = baked[0]
    if len(baked) > 1: bpy.ops.object.join()
    ob = bpy.context.object
    lo, hi = bbox([ob])
    ob.location.x += x - (lo.x + hi.x) / 2
    ob.location.y += -(lo.y + hi.y) / 2
    ob.location.z += -lo.z
    return ob

for fname, poses in SHEETS:
    n = len(poses); spacing = 1.55; x0 = -(n - 1) * spacing / 2
    created = []
    for i, (name, fr) in enumerate(poses):
        created.append(make_pose(name, fr, x0 + i * spacing))
    for o in list(bpy.data.objects):
        if o.type == "FONT": bpy.data.objects.remove(o, do_unlink=True)
    for i, (name, fr) in enumerate(poses):
        label(name, x0 + i * spacing)
    cam_data.ortho_scale = (n - 1) * spacing + 2.2
    scene.render.filepath = os.path.join(RENDERS, fname)
    bpy.ops.render.render(write_still=True)
    print("RENDER", scene.render.filepath)
    for o in created:
        if o.name in bpy.data.objects: bpy.data.objects.remove(o, do_unlink=True)

with open(os.path.join(RENDERS, "qa.json"), "w", encoding="utf-8") as f:
    json.dump(report, f, indent=2)
print("FIM")
