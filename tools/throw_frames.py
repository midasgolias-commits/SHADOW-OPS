"""Mapa do arremesso: segue o quadril e mostra quadros do Grenade_Throw_3 + posição da mão direita."""
import bpy, os, math
from mathutils import Vector

ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
SRC = os.path.join(ROOT, "renders", "anim", "throw")
OUT = os.path.join(SRC, "frames3")
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.fps = 30
bpy.ops.import_scene.fbx(filepath=os.path.join(SRC, "Y_Bot.fbx"), use_anim=False,
                         automatic_bone_orientation=False, ignore_leaf_bones=False)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')

bpy.ops.import_scene.fbx(filepath=os.path.join(SRC, "Grenade_Throw_3.fbx"), use_anim=True,
                         automatic_bone_orientation=False, ignore_leaf_bones=False)
src = next(o for o in bpy.data.objects if o.type == 'ARMATURE' and o is not arm)
act = src.animation_data.action
f0, f1 = int(act.frame_range[0]), int(act.frame_range[1])
if arm.animation_data is None:
    arm.animation_data_create()
arm.animation_data.action = act
try:
    if act.slots:
        arm.animation_data.action_slot = act.slots[0]
except Exception:
    pass

# chão e luzes
bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, 0))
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

bpy.ops.object.camera_add(location=(2.7, -4.2, 1.6))
cam = bpy.context.object; cam.data.lens = 55
sc.camera = cam
sc.render.engine = 'BLENDER_EEVEE_NEXT'
sc.render.resolution_x = 640; sc.render.resolution_y = 640
sc.eevee.taa_render_samples = 10
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Medium High Contrast'
sc.world = bpy.data.worlds.new('W'); sc.world.use_nodes = True
sc.world.node_tree.nodes['Background'].inputs[0].default_value = (.05, .055, .065, 1)
sc.world.node_tree.nodes['Background'].inputs[1].default_value = .6

hips = arm.pose.bones['mixamorig:Hips']
hand = arm.pose.bones.get('mixamorig:RightHand')
prev = None
samples = []
for f in range(f0, f1 + 1):
    sc.frame_set(f); bpy.context.view_layer.update()
    hw = arm.matrix_world @ hand.matrix.translation
    v = 0 if prev is None else (hw - prev).length * 30
    prev = hw
    samples.append((f, round(hw.x, 2), round(hw.y, 2), round(hw.z, 2), round(v, 2)))

# imprime a mão direita a cada 2 quadros, marcando picos de velocidade
peak = max(s[4] for s in samples)
print("PICO velocidade mao", peak)
for s in samples[::2]:
    mark = " <<<" if s[4] > peak * .55 else ""
    print("HAND", *s, mark)

for i in range(14):
    f = int(round(f0 + (f1 - f0) * i / 13))
    sc.frame_set(f); bpy.context.view_layer.update()
    hw = arm.matrix_world @ hips.matrix.translation
    cam.location = hw + Vector((2.7, -4.2, 1.15))
    cam.rotation_euler = (hw + Vector((0, 0, .15)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(OUT, f"f{f:03d}.png")
    bpy.ops.render.render(write_still=True)
    print("FRAME", f)
print("OK")
