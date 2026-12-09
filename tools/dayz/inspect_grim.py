"""Inspeciona e renderiza o Grim (3 vistas) para planejar o rig."""
import bpy, os, math
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, r"assets\zombies\sketchfab\grim_src\source\Zombie Static.fbx")
OUT = os.path.join(ROOT, "renders", "zombies", "grim")
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

bpy.ops.import_scene.fbx(filepath=SRC)
objs = [o for o in bpy.data.objects if o.type == "MESH"]
print("OBJETOS", len(objs))
for o in objs:
    print(" ", o.name, "verts", len(o.data.vertices), "mat", [m.name if m else None for m in o.data.materials],
          "parent", o.parent.name if o.parent else None, "scale", tuple(round(x, 4) for x in o.scale),
          "dims", tuple(round(x, 4) for x in o.dimensions))
for o in bpy.data.objects:
    if o.type != "MESH":
        print(" OUTRO", o.type, o.name, "scale", tuple(round(x,4) for x in o.scale))

# aplica transformacoes e une
bpy.ops.object.select_all(action="DESELECT")
for o in objs:
    o.select_set(True)
bpy.context.view_layer.objects.active = objs[0]
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
if len(objs) > 1:
    bpy.ops.object.join()
ob = bpy.context.object
print("UNIDO", ob.name, "verts", len(ob.data.vertices), "mat slots", [m.name for m in ob.data.materials])

pts = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
print("BBOX", tuple(round(x, 3) for x in lo), tuple(round(x, 3) for x in hi), "dims", tuple(round(x, 3) for x in (hi - lo)))
s = 1.8 / (hi.z - lo.z)
ob.scale = (s, s, s)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
lo, hi = lo * s, hi * s
ob.location.x -= (lo.x + hi.x) / 2
ob.location.y -= (lo.y + hi.y) / 2
ob.location.z -= lo.z
print("ESCALA", round(s, 4), "dims finais", tuple(round(x, 3) for x in (hi - lo)))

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
scene.render.engine = "BLENDER_EEVEE_NEXT"
try: scene.eevee.taa_render_samples = 32
except Exception: pass
scene.render.resolution_x = 900; scene.render.resolution_y = 1100
scene.render.image_settings.file_format = "PNG"
try:
    scene.view_settings.view_transform = "AgX"; scene.view_settings.look = "AgX - Medium High Contrast"
except Exception: pass
scene.view_settings.exposure = 0.35

# 3 vistas
def bbox(objs):
    pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    return (Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))),
            Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts))))

lo, hi = bbox([ob])
center = (lo + hi) / 2
cam_data.ortho_scale = 2.2

for name, ang in (("frente", 0), ("lado", 90), ("costas", 180)):
    a = math.radians(ang)
    cam.location = (center.x + math.sin(a) * 8, center.y - math.cos(a) * 8, center.z)
    cam.rotation_euler = (center - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = os.path.join(OUT, f"grim_{name}.png")
    bpy.ops.render.render(write_still=True)
    print("RENDER", scene.render.filepath)
print("FIM")
