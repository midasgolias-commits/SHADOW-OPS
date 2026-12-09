"""Teste de retarget: pxltiger Idle -> Scream (Mixamo). Renderiza 4 poses."""
import bpy, os, sys, math
from mathutils import Vector, Matrix

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "tools", "dayz"))
import retarget_lib as R

SRC = os.path.join(ROOT, r"assets\zombies\sketchfab\pxltiger\scene.gltf")
TGT = os.path.join(ROOT, r"assets\zombies\sketchfab\scream_src\source\zombie_scream.fbx")
OUT = os.path.join(ROOT, "renders", "zombies", "retarget")
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 24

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

# ---------- import ----------
bpy.ops.import_scene.gltf(filepath=SRC)
src_arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
src_meshes = [o for o in bpy.data.objects if o.type == "MESH" and any(m.type == "ARMATURE" for m in o.modifiers)]
for o in [src_arm] + src_meshes: o.hide_render = True

bpy.ops.import_scene.fbx(filepath=TGT)
tgt_arm = next(o for o in bpy.data.objects if o.type == "ARMATURE" and o not in (src_arm,))
tgt_meshes = [o for o in bpy.data.objects if o.type == "MESH" and any(m.type == "ARMATURE" for m in o.modifiers) and o not in src_meshes]
print("SRC", src_arm.name, len(src_meshes), "TGT", tgt_arm.name, [m.name for m in tgt_meshes])

sh, th = R.rig_heights(src_meshes, tgt_meshes)
scale = th / sh
print(f"heights src={sh:.3f} tgt={th:.3f} scale={scale:.3f}")
print("SRC BONES", [b.name for b in src_arm.data.bones])
print("TGT BONES", [b.name for b in tgt_arm.data.bones])

pairs, missing = R.build_map(src_arm, tgt_arm)
print("MAP", len(pairs), [(s.name, t.name) for s, t in pairs])
print("MISSING", missing)

idle = next(a for a in bpy.data.actions if a.name == "Idle")
act, n, miss = R.bake_action(src_arm, tgt_arm, idle, "Idle_RT", scale, with_fingers=True, tgt_meshes=tgt_meshes)
print("BAKED", act.name, "bones", n, "missing", miss, "frames", tuple(act.frame_range))

# ---------- estatisticas ----------
for f in (0, 8, 16, 32, 48, 64):
    print("STRETCH", f, R.edge_stretch_stats(tgt_meshes, f))

# ---------- render 4 poses ----------
def bbox(objs):
    pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    return (Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))),
            Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts))))

def label(text, x, z=2.05):
    bpy.ops.object.text_add(location=(x, 0.55, z))
    o = bpy.context.object; o.rotation_euler = (math.radians(90), 0, 0)
    o.data.body = text; o.data.align_x = "CENTER"; o.data.align_y = "CENTER"
    o.data.size = 0.17; o.data.materials.append(label_mat)

def bake_pose(act, frame, x):
    bpy.ops.object.select_all(action="DESELECT")
    tgt_arm.select_set(True)
    for m in tgt_meshes: m.select_set(True)
    bpy.context.view_layer.objects.active = tgt_arm
    bpy.ops.object.duplicate()
    sel = list(bpy.context.selected_objects)
    da = next(o for o in sel if o.type == "ARMATURE")
    dm = [o for o in sel if o.type == "MESH"]
    da.hide_render = False; 
    ad = da.animation_data or da.animation_data_create()
    ad.action = act
    try:
        if act and act.slots: ad.action_slot = act.slots[0]
    except Exception: pass
    if act is None:
        R.reset_pose(da)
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
        # altura para 1.8
        lo, hi = bbox([m]); s = 1.8 / (hi.z - lo.z) if (hi.z - lo.z) > 0.1 else 1.0
        m.scale = (m.scale.x * s, m.scale.y * s, m.scale.z * s)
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
    label(str(frame), x)
    return ob

poses = [
    (None, 0, "REST"),
    (act, 8, "IDLE 8"),
    (act, 32, "IDLE 32"),
    (act, 56, "IDLE 56"),
]
created = []
spacing = 1.6
x0 = -(len(poses) - 1) * spacing / 2
for i, (a, f, lab) in enumerate(poses):
    # rotulo customizado: recria depois
    ob = bake_pose(a, f, x0 + i * spacing)
    created.append(ob)
# troca os rotulos pelos nomes bonitos
for o in list(bpy.data.objects):
    if o.type == "FONT": bpy.data.objects.remove(o, do_unlink=True)
for i, (_, _, lab) in enumerate(poses):
    label(lab, x0 + i * spacing)

cam_data.ortho_scale = (len(poses) - 1) * spacing + 2.3
scene.render.filepath = os.path.join(OUT, "teste_scream_idle.png")
bpy.ops.render.render(write_still=True)
print("RENDER", scene.render.filepath)
print("FIM")
