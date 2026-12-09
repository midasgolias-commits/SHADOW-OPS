"""Verifica se a pose T monta o sobrevivente e renderiza 3 vistas para conferir."""
import bpy, os, math
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SURV = os.path.join(ROOT, r"assets\characters\survivor_female\extracted\source\Apocalypse Female Geared.fbx")
TEX = os.path.join(ROOT, r"assets\characters\survivor_female\extracted\textures")
OUT = os.path.join(ROOT, "renders", "player")
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
bpy.ops.import_scene.fbx(filepath=SURV)

# ---- religa texturas por nome base ----
def find_tex(name):
    base = os.path.basename(name)
    cands = [base, base.rsplit(".", 1)[0] + ".png", base.rsplit(".", 1)[0] + ".jpeg"]
    for c in cands:
        p = os.path.join(TEX, c)
        if os.path.exists(p):
            return p
    stem = os.path.splitext(base)[0].lower()
    for f in os.listdir(TEX):
        if stem.split(".")[0] in f.lower():
            return os.path.join(TEX, f)
    return None

for img in bpy.data.images:
    if img.name in ("Render Result", "Viewer Node"):
        continue
    p = find_tex(img.filepath or img.name)
    if p:
        img.filepath = p
        img.reload()
        print("TEX OK", img.name, "->", os.path.basename(p))
    else:
        print("TEX FALTA", img.name)

arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
tpose = next((a for a in bpy.data.actions if "T-Pose" in a.name or "T_Pose" in a.name), None)
print("TPOSE", tpose.name if tpose else None)
ad = arm.animation_data or arm.animation_data_create()
if tpose:
    ad.action = tpose
    try:
        if tpose.slots:
            ad.action_slot = tpose.slots[0]
    except Exception:
        pass
scene.frame_set(2)
bpy.context.view_layer.update()

# ---- bbox avaliado ----
dg = bpy.context.evaluated_depsgraph_get()
pts = []
for o in bpy.data.objects:
    if o.type != "MESH":
        continue
    oe = o.evaluated_get(dg)
    me = oe.to_mesh()
    for v in me.vertices:
        pts.append(oe.matrix_world @ v.co)
    oe.to_mesh_clear()
lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
print("BBOX AVALIADO lo", tuple(round(x, 3) for x in lo), "hi", tuple(round(x, 3) for x in hi), "dims", tuple(round(x, 3) for x in (hi - lo)))

# ---- cena de render ----
def mat(name, rgb, rough=0.9, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = (*rgb, 1)
        b.inputs["Emission Strength"].default_value = emit
    return m

floor_mat = mat("piso", (0.11, 0.115, 0.125), 0.95)
back_mat = mat("fundo", (0.05, 0.06, 0.075), 0.9)
bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, 0))
bpy.context.object.data.materials.append(floor_mat)
bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 8, 4.5), rotation=(math.radians(90), 0, 0))
bpy.context.object.data.materials.append(back_mat)

world = bpy.data.worlds.new("W"); world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs["Color"].default_value = (0.035, 0.045, 0.06, 1)
bg.inputs["Strength"].default_value = 1.0
scene.world = world

def area(name, loc, power, size, color=(1, 1, 1), target=Vector((0, 0, 1.1))):
    d = bpy.data.lights.new(name, type="AREA"); d.energy = power; d.size = size; d.color = color
    o = bpy.data.objects.new(name, d); bpy.context.collection.objects.link(o); o.location = loc
    o.rotation_euler = (target - o.location).to_track_quat("-Z", "Y").to_euler()

area("key", (-5, -7, 6.5), 1300, 6)
area("fill", (6, -5, 3.2), 450, 5, (0.85, 0.9, 1.0))
area("rim", (0.5, 4.5, 5.5), 950, 4, (1.0, 0.95, 0.85))

cam_data = bpy.data.cameras.new("cam"); cam_data.type = "ORTHO"
cam = bpy.data.objects.new("cam", cam_data)
bpy.context.collection.objects.link(cam); scene.camera = cam
height = max(hi.z - lo.z, 1.0)
cam_data.ortho_scale = height * 1.35
center = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, (lo.z + hi.z) / 2))

scene.render.engine = "BLENDER_EEVEE_NEXT"
try: scene.eevee.taa_render_samples = 48
except Exception: pass
scene.render.resolution_x = 900
scene.render.resolution_y = 1200
scene.render.image_settings.file_format = "PNG"
try:
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
except Exception: pass
scene.view_settings.exposure = 0.4

views = {
    "frente": (0, -9, center.z),
    "lado": (9, 0, center.z),
    "tres_quartos": (-6.4, -6.4, center.z + 0.3),
}
for name, pos in views.items():
    cam.location = pos
    cam.rotation_euler = (center - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = os.path.join(OUT, f"check_{name}.png")
    bpy.ops.render.render(write_still=True)
    print("RENDER", scene.render.filepath)
print("FIM")
