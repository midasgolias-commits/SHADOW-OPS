"""Prévia dos clipes de arremesso de granada (Mixamo) no corpo da Izzy.

Renderiza 5 quadros de cada clipe em 3/4 frontal e imprime duração/deslocamento do quadril.
Uso: blender --background --factory-startup --python tools/anim_preview_throw.py
Saída: renders/anim/throw/preview/<clipe>_<n>.png
"""
import bpy, os, math
from mathutils import Vector

ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
IZZY = os.path.join(ROOT, "assets", "characters", "izzy.fbx")
SRC = os.path.join(ROOT, "renders", "anim", "throw")
OUT = os.path.join(SRC, "preview")
CLIPS = ["Grenade_Throw", "Grenade_Throw_2", "Grenade_Throw_3"]
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

# base: Izzy com malha
bpy.ops.import_scene.fbx(filepath=IZZY, use_anim=False, automatic_bone_orientation=False, ignore_leaf_bones=False)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
arm.location = (0, 0, 0)
print("BASE", arm.name, "bones", len(arm.data.bones))

# chão
bpy.ops.mesh.primitive_plane_add(size=14, location=(0, 0, 0))
floor = bpy.context.object
mat = bpy.data.materials.new("floor"); mat.diffuse_color = (.12, .13, .14, 1)
floor.data.materials.append(mat)

# luzes (mesmo esquema das fotos de menu)
def area(loc, energy, size, color):
    bpy.ops.object.light_add(type='AREA', location=loc)
    o = bpy.context.object
    o.data.energy = energy; o.data.size = size; o.data.color = color
    o.rotation_euler = (Vector((0, 0, 1.05)) - o.location).to_track_quat('-Z', 'Y').to_euler()
area((2.6, -3.2, 3.3), 650, 3.0, (1.0, .96, .9))
area((-3.2, -2.0, 1.8), 230, 4.0, (.72, .82, 1.0))
area((-1.0, 3.2, 3.0), 500, 2.0, (1.0, .93, .82))

bpy.ops.object.camera_add(location=(2.9, -3.6, 1.55))
cam = bpy.context.object
cam.data.lens = 50
cam.rotation_euler = (Vector((0, 0, 1.0)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
sc.camera = cam

try:
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
except TypeError:
    sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x = 640; sc.render.resolution_y = 640
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = 'PNG'
sc.render.film_transparent = False
sc.eevee.taa_render_samples = 16
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Medium High Contrast'
if sc.world is None:
    sc.world = bpy.data.worlds.new('World')
sc.world.use_nodes = True
bg = sc.world.node_tree.nodes.get('Background')
bg.inputs[0].default_value = (.04, .045, .055, 1)
bg.inputs[1].default_value = .5

for name in CLIPS:
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=os.path.join(SRC, name + ".fbx"), use_anim=True,
                             automatic_bone_orientation=False, ignore_leaf_bones=False)
    src = next(o for o in (set(bpy.data.objects) - before) if o.type == 'ARMATURE')
    act = src.animation_data.action
    f0, f1 = act.frame_range
    if arm.animation_data is None:
        arm.animation_data_create()
    arm.animation_data.action = act
    try:
        if act.slots:
            arm.animation_data.action_slot = act.slots[0]
    except Exception as e:
        print("slot", e)

    hips = arm.pose.bones.get('mixamorig:Hips')
    xs, ys, zs = [], [], []
    for f in range(int(f0), int(f1) + 1, 2):
        sc.frame_set(f); bpy.context.view_layer.update()
        w = hips.matrix.translation if hips else Vector()
        xs.append(w.x); ys.append(w.y); zs.append(w.z)
    print("CLIP", name, "action", act.name, "range", int(f0), int(f1), "seg",
          round((f1 - f0) / sc.render.fps, 3), "hips dx", round(max(xs) - min(xs), 3),
          "dy", round(max(ys) - min(ys), 3), "dz", round(max(zs) - min(zs), 3))

    for i in range(5):
        f = int(round(f0 + (f1 - f0) * i / 4))
        sc.frame_set(f); bpy.context.view_layer.update()
        sc.render.filepath = os.path.join(OUT, f"{name}_{i}.png")
        bpy.ops.render.render(write_still=True)
        print("FRAME", name, i, f, sc.render.filepath)

print("OK")
