"""Inspeciona o GLB montado do sobrevivente e renderiza 3 vistas."""
import bpy, os, math
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
GLB = os.path.join(ROOT, r"assets\characters\survivor_female\glb\survivor.glb")
OUT = os.path.join(ROOT, "renders", "player")
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=GLB)

meshes = [o for o in bpy.data.objects if o.type == "MESH"]
arms = [o for o in bpy.data.objects if o.type == "ARMATURE"]
print("MESHES", len(meshes), [(m.name, len(m.data.vertices), len(m.data.polygons)) for m in meshes])
print("ARMS", [(a.name, len(a.data.bones)) for a in arms])
for a in arms:
    print("BONES", sorted(b.name for b in a.data.bones))
print("ACTIONS", [(a.name, tuple(round(x, 1) for x in a.frame_range), len(a.fcurves)) for a in bpy.data.actions])
print("MATS", [m.name for m in bpy.data.materials])
for img in bpy.data.images:
    print("IMG", img.name, tuple(img.size), "packed", bool(img.packed_file))

dg = bpy.context.evaluated_depsgraph_get()
pts = []
for o in meshes:
    oe = o.evaluated_get(dg)
    me = oe.to_mesh()
    pts += [oe.matrix_world @ v.co for v in me.vertices]
    oe.to_mesh_clear()
lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
print("BBOX", tuple(round(x, 3) for x in lo), tuple(round(x, 3) for x in hi), "dims", tuple(round(x, 3) for x in (hi - lo)))

# ---- cena ----
def mat(name, rgb, rough=0.9):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough
    return m

bpy.ops.mesh.primitive_plane_add(size=60)
bpy.context.object.data.materials.append(mat("piso", (0.11, 0.115, 0.125)))
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 10, 5.5), rotation=(math.radians(90), 0, 0))
bpy.context.object.data.materials.append(mat("fundo", (0.05, 0.06, 0.075)))

world = bpy.data.worlds.new("W"); world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs["Color"].default_value = (0.04, 0.05, 0.065, 1)
bg.inputs["Strength"].default_value = 1.0
scene.world = world

def area(name, loc, power, size, color=(1, 1, 1), target=Vector((0, 0, 1.0))):
    d = bpy.data.lights.new(name, type="AREA"); d.energy = power; d.size = size; d.color = color
    o = bpy.data.objects.new(name, d); bpy.context.collection.objects.link(o); o.location = loc
    o.rotation_euler = (target - o.location).to_track_quat("-Z", "Y").to_euler()

area("key", (-4.5, -6.5, 6.0), 900, 5)
area("fill", (5.5, -4.5, 3.2), 320, 4.5, (0.85, 0.9, 1.0))
area("rim", (0.5, 4.2, 5.2), 700, 3.5, (1.0, 0.95, 0.85))

cam_data = bpy.data.cameras.new("cam"); cam_data.type = "ORTHO"
cam = bpy.data.objects.new("cam", cam_data); bpy.context.collection.objects.link(cam); scene.camera = cam
h = hi.z - lo.z
center = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, (lo.z + hi.z) / 2))
cam_data.ortho_scale = h * 1.2
scene.render.engine = "BLENDER_EEVEE_NEXT"
scene.render.resolution_x = 820
scene.render.resolution_y = 1150
scene.render.image_settings.file_format = "PNG"
try:
    scene.view_settings.view_transform = "AgX"; scene.view_settings.look = "AgX - Medium High Contrast"
except Exception: pass
scene.view_settings.exposure = 0.45

for name, pos in (("frente", (0, -10, center.z)), ("lado", (10, 0, center.z)), ("tres_quartos", (-7.2, -7.2, center.z + 0.2))):
    cam.location = pos
    cam.rotation_euler = (center - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = os.path.join(OUT, f"glb_{name}.png")
    bpy.ops.render.render(write_still=True)
    print("RENDER", scene.render.filepath)
print("FIM")
