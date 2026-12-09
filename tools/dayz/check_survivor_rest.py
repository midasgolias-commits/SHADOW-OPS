"""Render do sobrevivente na pose de repouso (sem acao) + bbox por objeto avaliado."""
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

def find_tex(name):
    base = os.path.basename(name)
    for c in (base, base.rsplit(".", 1)[0] + ".png", base.rsplit(".", 1)[0] + ".jpeg"):
        p = os.path.join(TEX, c)
        if os.path.exists(p):
            return p
    return None

for img in bpy.data.images:
    if img.name in ("Render Result", "Viewer Node"):
        continue
    p = find_tex(img.filepath or img.name)
    if p:
        img.filepath = p
        img.reload()

arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
if arm.animation_data:
    arm.animation_data.action = None
scene.frame_set(1)
bpy.context.view_layer.update()

dg = bpy.context.evaluated_depsgraph_get()
print("=== BBOX POR OBJETO (pose repouso) ===")
allo = []
for o in sorted((x for x in bpy.data.objects if x.type == "MESH"), key=lambda x: x.name):
    oe = o.evaluated_get(dg)
    me = oe.to_mesh()
    if not me.vertices:
        oe.to_mesh_clear(); continue
    pts = [oe.matrix_world @ v.co for v in me.vertices]
    lo = [min(p[i] for p in pts) for i in range(3)]
    hi = [max(p[i] for p in pts) for i in range(3)]
    allo += pts
    oe.to_mesh_clear()
    print("EV", o.name, "lo", [round(x, 2) for x in lo], "hi", [round(x, 2) for x in hi])
lo = Vector((min(p.x for p in allo), min(p.y for p in allo), min(p.z for p in allo)))
hi = Vector((max(p.x for p in allo), max(p.y for p in allo), max(p.z for p in allo)))
print("BBOX TOTAL", tuple(round(x, 2) for x in lo), tuple(round(x, 2) for x in hi))

# ---- cena ----
def mat(name, rgb, rough=0.9):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough
    return m

bpy.ops.mesh.primitive_plane_add(size=40)
bpy.context.object.data.materials.append(mat("piso", (0.11, 0.115, 0.125)))
bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 8, 4.5), rotation=(math.radians(90), 0, 0))
bpy.context.object.data.materials.append(mat("fundo", (0.05, 0.06, 0.075)))

world = bpy.data.worlds.new("W"); world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs["Color"].default_value = (0.04, 0.05, 0.065, 1)
bg.inputs["Strength"].default_value = 1.0
scene.world = world

def area(name, loc, power, size, color=(1, 1, 1), target=Vector((0, 0, 2.1))):
    d = bpy.data.lights.new(name, type="AREA"); d.energy = power; d.size = size; d.color = color
    o = bpy.data.objects.new(name, d); bpy.context.collection.objects.link(o); o.location = loc
    o.rotation_euler = (target - o.location).to_track_quat("-Z", "Y").to_euler()

area("key", (-6, -9, 10), 2600, 8)
area("fill", (7, -6, 5), 900, 6, (0.85, 0.9, 1.0))
area("rim", (0.5, 6, 8), 1800, 5, (1.0, 0.95, 0.85))

cam_data = bpy.data.cameras.new("cam"); cam_data.type = "ORTHO"
cam = bpy.data.objects.new("cam", cam_data); bpy.context.collection.objects.link(cam); scene.camera = cam

h = hi.z - lo.z
center = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, (lo.z + hi.z) / 2))
scene.render.engine = "BLENDER_EEVEE_NEXT"
scene.render.resolution_x = 800
scene.render.resolution_y = 1100
scene.render.image_settings.file_format = "PNG"
try:
    scene.view_settings.view_transform = "AgX"; scene.view_settings.look = "AgX - Medium High Contrast"
except Exception: pass
scene.view_settings.exposure = 0.5

for name, dirv in (("frente", (0, -1)), ("lado", (1, 0)), ("costas", (0, 1))):
    cam_data.ortho_scale = h * 1.12
    cam.location = (center.x + dirv[0] * 12, center.y + dirv[1] * 12, center.z)
    cam.rotation_euler = (center - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = os.path.join(OUT, f"repouso_{name}.png")
    bpy.ops.render.render(write_still=True)
    print("RENDER", scene.render.filepath)
print("FIM")
