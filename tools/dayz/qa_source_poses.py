"""Renderiza o manequim UE4 (fonte) nas mesmas poses para comparar o retarget."""
import bpy, os, math
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ANIM = os.path.join(ROOT, r"assets\anims\third_person\extracted\source\TPAnimations.fbx")
OUT = os.path.join(ROOT, "renders", "player")
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
bpy.ops.import_scene.fbx(filepath=ANIM)
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
mesh = next(o for o in bpy.data.objects if o.type == "MESH")

gray = bpy.data.materials.new("gray"); gray.use_nodes = True
b = next(n for n in gray.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
b.inputs["Base Color"].default_value = (0.45, 0.45, 0.48, 1)
b.inputs["Roughness"].default_value = 0.8
mesh.data.materials.clear()
mesh.data.materials.append(gray)

acts = {a.name.rsplit("|", 1)[-1]: a for a in bpy.data.actions}
POSES = [("Idle", 30), ("Walk", 20), ("Run", 12), ("Sprint", 10), ("CombatIdle", 26)]
SRC = {"Idle": "Idle", "Walk": "Walk", "Run": "Run", "Sprint": "Sprint", "CombatIdle": "Combat_Idle"}

# chao e luz
def mat(name, rgb, rough=0.9):
    m = bpy.data.materials.new(name); m.use_nodes = True
    n = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    n.inputs["Base Color"].default_value = (*rgb, 1); n.inputs["Roughness"].default_value = rough
    return m
bpy.ops.mesh.primitive_plane_add(size=40)
bpy.context.object.data.materials.append(mat("piso", (0.11, 0.115, 0.125)))
bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 8, 4.5), rotation=(math.radians(90), 0, 0))
bpy.context.object.data.materials.append(mat("fundo", (0.05, 0.06, 0.075)))
world = bpy.data.worlds.new("W"); world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs["Color"].default_value = (0.035, 0.045, 0.06, 1); bg.inputs["Strength"].default_value = 1.0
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
cam_data.ortho_scale = 2.1
scene.render.engine = "BLENDER_EEVEE_NEXT"
scene.render.resolution_x = 520
scene.render.resolution_y = 900
scene.render.image_settings.file_format = "PNG"
try:
    scene.view_settings.view_transform = "AgX"; scene.view_settings.look = "AgX - Medium High Contrast"
except Exception: pass
scene.view_settings.exposure = 0.4

for name, fr in POSES:
    act = acts.get(SRC[name])
    ad = arm.animation_data or arm.animation_data_create()
    ad.action = act
    try:
        if act and act.slots: ad.action_slot = act.slots[0]
    except Exception: pass
    scene.frame_set(fr)
    bpy.context.view_layer.update()
    cam.location = (-1.5, -8, 1.05)
    cam.rotation_euler = (Vector((0, 0, 0.95)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = os.path.join(OUT, f"src_{name}.png")
    bpy.ops.render.render(write_still=True)
    print("RENDER", scene.render.filepath)
print("FIM")
