"""Gera um zumbi jogavel: retarget das 10 animacoes do pxltiger para um rig Mixamo.
Uso: blender --background --python tools/dayz/build_target.py -- scream
     blender --background --python tools/dayz/build_target.py -- hazmat
"""
import bpy, os, sys, math, json
from mathutils import Vector, Matrix, Quaternion

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "tools", "dayz"))
import retarget_lib as R

TARGETS = {
    "scream": r"assets\zombies\sketchfab\scream_src\source\zombie_scream.fbx",
    "hazmat": r"assets\zombies\sketchfab\hazmat_src\source\ZombieCompleteAnimations.fbx",
}
ACTIONS = ["Idle", "Walk", "Walk1", "Run", "Attack", "FallingBack", "FallingForward",
           "Walk_InPlace", "Run_InPlace", "Walk1_InPlace"]
SHEETS = [
    ("anim_1.png", [("Idle", 32), ("Walk", 24), ("Walk1", 24), ("Run", 20), ("Attack", 12)]),
    ("anim_2.png", [("FallingBack", 30), ("FallingForward", 26), ("Walk_InPlace", 24), ("Run_InPlace", 18), ("Walk1_InPlace", 24)]),
]
SRC = os.path.join(ROOT, r"assets\zombies\sketchfab\pxltiger\scene.gltf")

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
TARGET = argv[0] if argv else "scream"
if TARGET not in TARGETS:
    raise SystemExit("alvo invalido: " + TARGET)
TGT = os.path.join(ROOT, TARGETS[TARGET])
OUTDIR = os.path.join(ROOT, "assets", "zombies", "game")
RENDERS = os.path.join(ROOT, "renders", "zombies", TARGET)
os.makedirs(OUTDIR, exist_ok=True)
os.makedirs(RENDERS, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 24

# ---------- import ----------
bpy.ops.import_scene.gltf(filepath=SRC)
src_arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
src_meshes = [o for o in bpy.data.objects if o.type == "MESH" and any(m.type == "ARMATURE" for m in o.modifiers)]
for o in [src_arm] + src_meshes:
    o.hide_render = True

bpy.ops.import_scene.fbx(filepath=TGT)
tgt_arm = next(o for o in bpy.data.objects if o.type == "ARMATURE" and o is not src_arm)
tgt_meshes = [o for o in bpy.data.objects if o.type == "MESH" and any(m.type == "ARMATURE" for m in o.modifiers) and o not in src_meshes]
print("ALVO", TARGET, "rig", tgt_arm.name, "malhas", [m.name for m in tgt_meshes])

# ---------- texturas do Hazmat (o FBX nao traz os caminhos) ----------
if TARGET == "hazmat":
    tex = os.path.join(ROOT, r"assets\zombies\sketchfab\hazmat_src\textures")

    def tex_img(fn, srgb):
        im = bpy.data.images.load(os.path.join(tex, fn), check_existing=True)
        im.colorspace_settings.name = "sRGB" if srgb else "Non-Color"
        return im

    def pbr(name, base, normal, rough, metal=None):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = tex_img(base, True); t.location = (-500, 300)
        nt.links.new(t.outputs["Color"], bsdf.inputs["Base Color"])
        tn = nt.nodes.new("ShaderNodeTexImage"); tn.image = tex_img(normal, False); tn.location = (-500, 0)
        nm = nt.nodes.new("ShaderNodeNormalMap"); nm.location = (-200, 0)
        nt.links.new(tn.outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
        tr = nt.nodes.new("ShaderNodeTexImage"); tr.image = tex_img(rough, False); tr.location = (-500, -300)
        nt.links.new(tr.outputs["Color"], bsdf.inputs["Roughness"])
        if metal:
            tm = nt.nodes.new("ShaderNodeTexImage"); tm.image = tex_img(metal, False); tm.location = (-500, -600)
            nt.links.new(tm.outputs["Color"], bsdf.inputs["Metallic"])
        bsdf.inputs["Metallic"].default_value = 0.1 if not metal else 1.0
        return m

    suit = pbr("HazMatSuit", "HazMatSuit_BaseMap.png", "HazMatSuit_Normal.png",
               "HazMatRoughness.png", "HazMatMetallic.png")
    head = pbr("ZombieHead", "ZombieHead_BaseMap.png", "HeadNorm.png", "ZombieHead_Roughness.png")
    for ob in tgt_meshes:
        mat = head if "head" in ob.name.lower() else suit
        ob.data.materials.clear()
        ob.data.materials.append(mat)
    print("MATERIAIS hazmat aplicados")

# remove actions antigas do alvo (Mixamo do upload)
for a in list(bpy.data.actions):
    if a.name.startswith("Armature|"):
        bpy.data.actions.remove(a)

# ---------- medidas ----------
def bbox(objs):
    pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    return (Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))),
            Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts))))

sh, th = R.rig_heights(src_meshes, tgt_meshes)
scale = th / sh
print(f"heights src={sh:.3f} tgt={th:.3f} scale={scale:.3f}")

pairs, missing = R.build_map(src_arm, tgt_arm)
print("MAP", len(pairs), "MISSING", missing)

# ---------- bake ----------
report = {}
for name in ACTIONS:
    src_act = bpy.data.actions.get(name)
    if not src_act:
        print("AUSENTE", name)
        continue
    rt, n, miss = R.bake_action(src_arm, tgt_arm, src_act, "RT_" + name, scale,
                                with_fingers=True, tgt_meshes=tgt_meshes)
    print("BAKED", name, "->", rt.name, "bones", n, "frames", tuple(round(x,1) for x in rt.frame_range))
    vals = []
    a, b = rt.frame_range
    for fr in (a, a + 0.25 * (b - a), a + 0.5 * (b - a), a + 0.75 * (b - a), b):
        vals.append((round(fr, 0),) + R.edge_stretch_stats(tgt_meshes, fr))
    report[name] = vals
    print("CHECK", name, vals)

# ---------- limpa fonte e renomeia ----------
for o in list(bpy.data.objects):
    if o is not tgt_arm and o not in tgt_meshes:
        bpy.data.objects.remove(o, do_unlink=True)
for a in list(bpy.data.actions):
    if not a.name.startswith("RT_"):
        bpy.data.actions.remove(a)
for a in list(bpy.data.actions):
    if a.name.startswith("RT_"):
        a.name = a.name[3:]
# confere nomes
print("ACOES FINAIS", sorted(a.name for a in bpy.data.actions if a.name in ACTIONS))
R.set_action(tgt_arm, bpy.data.actions.get("Idle"))

# ---------- export ----------
glb = os.path.join(OUTDIR, f"zombie_{TARGET}.glb")
bpy.ops.object.select_all(action="DESELECT")
tgt_arm.select_set(True)
for m in tgt_meshes:
    m.select_set(True)
bpy.context.view_layer.objects.active = tgt_arm
bpy.ops.export_scene.gltf(filepath=glb, use_selection=True, export_yup=True,
                          export_animations=True, export_animation_mode="ACTIONS",
                          export_nla_strips=False)
print("GLB", glb, os.path.getsize(glb))

blend = os.path.join(OUTDIR, f"zombie_{TARGET}.blend")
bpy.ops.wm.save_as_mainfile(filepath=blend)
print("BLEND", blend)

# ---------- cena de render ----------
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

GROUP_SCALE = 1.8 / th

def label(text, x, z=2.05):
    bpy.ops.object.text_add(location=(x, 0.55, z))
    o = bpy.context.object; o.rotation_euler = (math.radians(90), 0, 0)
    o.data.body = text; o.data.align_x = "CENTER"; o.data.align_y = "CENTER"
    o.data.size = 0.16; o.data.materials.append(label_mat)

def make_pose(act_name, frame, x):
    act = bpy.data.actions.get(act_name)
    bpy.ops.object.select_all(action="DESELECT")
    tgt_arm.select_set(True)
    for m in tgt_meshes: m.select_set(True)
    bpy.context.view_layer.objects.active = tgt_arm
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
        m.matrix_world = Matrix.Scale(GROUP_SCALE, 4) @ m.matrix_world
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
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
    label(f"{act_name} {int(frame)}", x)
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
print("FIM", TARGET)
