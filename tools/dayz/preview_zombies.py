"""
Prancha de apresentacao dos zumbis CC0 (assets/zombies/*.glb).
Roda no Blender headless:
  blender.exe --background --python tools/dayz/preview_zombies.py
Gera renders/zombies/prancha_zumbi_a.png e prancha_zumbi_b.png
"""
import bpy, os, math, sys
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "renders", "zombies")
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

# ---------- materiais de cena ----------
def mat_solid(name, rgb, rough=0.9, emit=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (*rgb, 1)
    bsdf.inputs["Roughness"].default_value = rough
    if emit > 0:
        bsdf.inputs["Emission Color"].default_value = (*rgb, 1)
        bsdf.inputs["Emission Strength"].default_value = emit
    return m

floor_mat = mat_solid("piso", (0.13, 0.135, 0.14), 0.95)
back_mat = mat_solid("fundo", (0.055, 0.065, 0.08), 0.9)
label_mat = mat_solid("label", (0.95, 0.95, 0.9), 0.5, emit=2.2)

# ---------- cena ----------
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 5, 0))
floor = bpy.context.object
floor.data.materials.append(floor_mat)

bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 11, 4.5), rotation=(math.radians(90), 0, 0))
back = bpy.context.object
back.data.materials.append(back_mat)

world = bpy.data.worlds.new("W")
world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs["Color"].default_value = (0.035, 0.045, 0.06, 1)
bg.inputs["Strength"].default_value = 1.0
scene.world = world

# ---------- luzes ----------
def area(name, loc, power, size, color=(1, 1, 1), target=Vector((0, 0, 1.0))):
    data = bpy.data.lights.new(name, type="AREA")
    data.energy = power
    data.size = size
    data.color = color
    ob = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(ob)
    ob.location = loc
    d = target - ob.location
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return ob

area("key", (-5.0, -7.0, 6.5), 900, 6.0)
area("fill", (6.0, -5.0, 3.2), 320, 5.0, (0.85, 0.9, 1.0))
area("rim", (0.5, 4.5, 5.5), 700, 4.0, (1.0, 0.95, 0.85))

# ---------- camera ----------
cam_data = bpy.data.cameras.new("cam")
cam_data.type = "ORTHO"
cam = bpy.data.objects.new("cam", cam_data)
bpy.context.collection.objects.link(cam)
scene.camera = cam
cam.location = (-2.6, -21.5, 2.6)
target = Vector((0, 0, 1.05))
cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()

# ---------- render ----------
try:
    scene.render.engine = "BLENDER_EEVEE_NEXT"
except TypeError:
    scene.render.engine = "BLENDER_EEVEE"
try:
    scene.eevee.taa_render_samples = 48
except Exception:
    pass
try:
    scene.eevee.use_gtao = True
except Exception:
    pass
scene.render.resolution_x = 2560
scene.render.resolution_y = 1080
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.film_transparent = False
try:
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
except Exception:
    pass
scene.view_settings.exposure = 0.35

# ---------- import ----------
def import_asset(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    arm = next(o for o in new if o.type == "ARMATURE")
    meshes = [o for o in new if o.type == "MESH"]
    acts = list(bpy.data.actions)
    return new, arm, meshes, acts

def bbox(objs):
    pts = []
    for o in objs:
        for c in o.bound_box:
            pts.append(o.matrix_world @ Vector(c))
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return lo, hi

def make_label(text, x, z=2.06):
    bpy.ops.object.text_add(location=(x, 0.55, z))
    ob = bpy.context.object
    ob.rotation_euler = (math.radians(90), 0, 0)
    ob.data.body = text
    ob.data.align_x = "CENTER"
    ob.data.align_y = "CENTER"
    ob.data.size = 0.17
    ob.data.materials.append(label_mat)
    return ob

def action_by_suffix(acts, suffix):
    cand = [a for a in acts if a.name.split("|")[-1] == suffix]
    cand.sort(key=lambda a: len(a.name))
    return cand[0] if cand else None

def bake_pose(arm, meshes, act, frame, scale):
    bpy.ops.object.select_all(action="DESELECT")
    arm.select_set(True)
    for m in meshes:
        m.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.duplicate()
    sel = list(bpy.context.selected_objects)
    dup_arm = next(o for o in sel if o.type == "ARMATURE")
    dup_meshes = [o for o in sel if o.type == "MESH"]

    ad = dup_arm.animation_data or dup_arm.animation_data_create()
    try:
        ad.use_nla = False
    except Exception:
        pass
    for t in ad.nla_tracks:
        t.mute = True
    ad.action = act
    try:
        if act.slots:
            ad.action_slot = act.slots[0]
    except Exception:
        pass
    scene.frame_set(int(frame))
    bpy.context.view_layer.update()

    baked = []
    for m in dup_meshes:
        m.data = m.data.copy()
        bpy.ops.object.select_all(action="DESELECT")
        m.select_set(True)
        bpy.context.view_layer.objects.active = m
        for mod in list(m.modifiers):
            if mod.type == "ARMATURE":
                try:
                    bpy.ops.object.modifier_apply(modifier=mod.name)
                except Exception as e:
                    print("apply falhou:", e)
        mw = m.matrix_world.copy()
        m.parent = None
        m.matrix_world = mw
        m.scale = (m.scale.x * scale, m.scale.y * scale, m.scale.z * scale)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        baked.append(m)

    bpy.data.objects.remove(dup_arm, do_unlink=True)
    return baked

def place(objs, x):
    lo, hi = bbox(objs)
    dx = x - (lo.x + hi.x) / 2
    dy = -(lo.y + hi.y) / 2
    dz = -lo.z
    for o in objs:
        o.location.x += dx
        o.location.y += dy
        o.location.z += dz

# ---------- fichas ----------
SHEETS = [
    {
        "glb": "assets/zombies/zombie_a.glb",
        "out": "prancha_zumbi_a.png",
        "poses": [
            ("Idle", "PARADO", 0.5),
            ("Walk", "ANDANDO", 0.30),
            ("Run", "CORRENDO", 0.30),
            ("Attack", "ATACANDO", 0.62),
            ("Death", "MORTO", -1),
        ],
    },
    {
        "glb": "assets/zombies/zombie_b.glb",
        "out": "prancha_zumbi_b.png",
        "poses": [
            ("Idle", "PARADO", 0.5),
            ("Walk", "ANDANDO", 0.30),
            ("Run", "CORRENDO", 0.30),
            ("Run_Attack", "ATAQUE", 0.55),
            ("Crawl", "RASTEJA", 0.5),
            ("Death", "MORTO", -1),
        ],
    },
]

for sheet in SHEETS:
    path = os.path.join(ROOT, sheet["glb"])
    objs, arm, meshes, acts = import_asset(path)
    lo, hi = bbox(meshes)
    h = hi.z - lo.z
    scale = 1.8 / h if h > 0.1 else 1.0
    print(f"[{os.path.basename(path)}] altura rest {h:.2f} m -> escala {scale:.3f}")

    spacing = 1.6
    n = len(sheet["poses"])
    x0 = -(n - 1) * spacing / 2
    created = []
    for i, (act_name, label, frac) in enumerate(sheet["poses"]):
        act = action_by_suffix(acts, act_name)
        if not act:
            print("SEM ACTION:", act_name, [a.name for a in acts])
            continue
        fr = act.frame_range
        frame = (fr[1] - 1) if frac < 0 else (fr[0] + frac * (fr[1] - fr[0]))
        baked = bake_pose(arm, meshes, act, frame, scale)
        x = x0 + i * spacing
        place(baked, x)
        created.extend(baked)
        created.append(make_label(label, x))
        print(f"  pose {act_name} frame {frame:.1f} ok")

    # remove origem
    for o in objs:
        if o.name in bpy.data.objects:
            bpy.data.objects.remove(o, do_unlink=True)

    width = (n - 1) * spacing + 2.3
    cam_data.ortho_scale = width
    scene.render.filepath = os.path.join(OUT, sheet["out"])
    bpy.ops.render.render(write_still=True)
    print("RENDER:", scene.render.filepath)

    # limpa a prancha para a proxima
    for o in created:
        if o.name in bpy.data.objects:
            bpy.data.objects.remove(o, do_unlink=True)
    for a in bpy.data.actions:
        if a.name.startswith("EnemyArmature") or a.name.startswith("CharacterArmature"):
            bpy.data.actions.remove(a)

print("FIM")
