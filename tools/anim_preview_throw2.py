"""Prévia dos clipes de arremesso no manequim Y_Bot (mesmo esqueleto dos FBX Mixamo do dataset)."""
import bpy, os
from mathutils import Vector

ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
SRC = os.path.join(ROOT, "renders", "anim", "throw")
OUT = os.path.join(SRC, "preview_bot")
os.makedirs(OUT, exist_ok=True)
CLIPS = ["Grenade_Throw_3", "Throw_Object", "Throw"]

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = 30
bpy.ops.import_scene.fbx(filepath=os.path.join(SRC, "Y_Bot.fbx"), use_anim=False,
                         automatic_bone_orientation=False, ignore_leaf_bones=False)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
print("BASE", arm.name, "bones", len(arm.data.bones), "scale", tuple(round(v, 4) for v in arm.scale),
      "dims", tuple(round(v, 3) for v in arm.dimensions))

bpy.ops.mesh.primitive_plane_add(size=20, location=(0, 0, 0))
fl = bpy.context.object
fm = bpy.data.materials.new('f'); fm.use_nodes = True
next(n for n in fm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (.16, .17, .19, 1)
fl.data.materials.append(fm)

def area(loc, e, c, s):
    bpy.ops.object.light_add(type='AREA', location=loc)
    o = bpy.context.object; o.data.energy = e; o.data.color = c; o.data.size = s
    o.rotation_euler = (Vector((0, 0, 1.2)) - o.location).to_track_quat('-Z', 'Y').to_euler()
area((2.5, -3.5, 3.2), 700, (1, .95, .9), 3.5)
area((-3, -2, 1.8), 300, (.7, .8, 1), 4)
area((0, 3.5, 3), 550, (1, .9, .8), 3)

# câmera de frente 3/4 (o boneco olha para -Y)
bpy.ops.object.camera_add(location=(2.7, -4.2, 1.6))
cam = bpy.context.object; cam.data.lens = 55
cam.rotation_euler = (Vector((0, 0, 1.0)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
sc.camera = cam

sc.render.engine = 'BLENDER_EEVEE_NEXT'
sc.render.resolution_x = 520; sc.render.resolution_y = 700
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = 'PNG'
sc.eevee.taa_render_samples = 12
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Medium High Contrast'
sc.world = bpy.data.worlds.new('W'); sc.world.use_nodes = True
sc.world.node_tree.nodes['Background'].inputs[0].default_value = (.05, .055, .065, 1)
sc.world.node_tree.nodes['Background'].inputs[1].default_value = .6

for name in CLIPS:
    path = os.path.join(SRC, name + ".fbx")
    if not os.path.exists(path):
        print("FALTA", name); continue
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=path, use_anim=True, automatic_bone_orientation=False, ignore_leaf_bones=False)
    src = next(o for o in (set(bpy.data.objects) - before) if o.type == 'ARMATURE')
    act = src.animation_data.action
    f0, f1 = int(act.frame_range[0]), int(act.frame_range[1])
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
    for f in range(f0, f1 + 1):
        sc.frame_set(f); bpy.context.view_layer.update()
        w = arm.matrix_world @ hips.matrix.translation if hips else Vector()
        xs.append(w.x); ys.append(w.y); zs.append(w.z)
    print("CLIP", name, "seg", round((f1 - f0) / 30, 2), "frames", f0, f1,
          "hips x", round(min(xs), 2), round(max(xs), 2), "y", round(min(ys), 2), round(max(ys), 2),
          "z", round(min(zs), 2), round(max(zs), 2))
    for i in range(8):
        f = int(round(f0 + (f1 - f0) * i / 7))
        sc.frame_set(f); bpy.context.view_layer.update()
        sc.render.filepath = os.path.join(OUT, f"{name}_{i}.png")
        bpy.ops.render.render(write_still=True)
        print("FRAME", name, i, f)
    arm.animation_data.action = None
    for o in set(bpy.data.objects) - before:
        bpy.data.objects.remove(o, do_unlink=True)
    try:
        bpy.data.actions.remove(act, do_unlink=True)
    except Exception:
        pass
    bpy.context.view_layer.update()

print("OK")
