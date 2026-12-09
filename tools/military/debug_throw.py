"""Diagnóstico do throw no Military: renderiza a ação com e sem NLA, e imprime ângulos dos braços."""
import bpy, os
from mathutils import Vector

ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
BLEND = os.path.join(ROOT, "renders", "characters", "military", "military_baked.blend")
OUT = os.path.join(ROOT, "renders", "characters", "military", "qa_baked", "throw_debug")
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.open_mainfile(filepath=BLEND)
arm = bpy.data.objects['Armature']
act = bpy.data.actions['throw']
sc = bpy.context.scene
sc.frame_start = 50; sc.frame_end = 72
print('NLA', [(t.name, t.mute, len(t.strips)) for t in (arm.animation_data.nla_tracks if arm.animation_data else [])][:10])
print('acao', act.name, 'range', tuple(act.frame_range), 'slots', [(s.handle, s.name_display) for s in act.slots])
print('slot atual', arm.animation_data.action_slot if arm.animation_data else None)

# câmera/luzes
camd = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', camd)
sc.collection.objects.link(cam); sc.camera = cam; camd.lens = 55
cam.location = Vector((2.8, -3.6, 1.55))
cam.rotation_euler = (Vector((0, 0, 1.05)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
bpy.ops.mesh.primitive_plane_add(size=8, location=(0, 0, 0))
fl = bpy.context.object
fm = bpy.data.materials.new('f'); fm.use_nodes = True
next(n for n in fm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (.16, .17, .19, 1)
fl.data.materials.append(fm)
sc.render.engine = 'BLENDER_EEVEE_NEXT'
sc.render.resolution_x = 520; sc.render.resolution_y = 720
sc.eevee.taa_render_samples = 10
sc.view_settings.view_transform = 'AgX'
sc.world = bpy.data.worlds.new('W'); sc.world.use_nodes = True
sc.world.node_tree.nodes['Background'].inputs[1].default_value = .6
def area(loc, e, c, s):
    bpy.ops.object.light_add(type='AREA', location=loc)
    o = bpy.context.object; o.data.energy = e; o.data.color = c; o.data.size = s
    o.rotation_euler = (Vector((0, 0, 1.1)) - o.location).to_track_quat('-Z', 'Y').to_euler()
area((2.5, -3.5, 3), 650, (1, .95, .9), 3.2)
area((-3, -2, 1.8), 260, (.7, .8, 1), 4)
area((0, 3.5, 3), 500, (1, .9, .8), 3)

ra = arm.pose.bones.get('mixamorig:RightArm')
rh = arm.pose.bones.get('mixamorig:RightHand')
lh = arm.pose.bones.get('mixamorig:LeftHand')

def render(tag, frames):
    for f in frames:
        sc.frame_set(f); bpy.context.view_layer.update()
        rhw = arm.matrix_world @ rh.matrix.translation
        lhw = arm.matrix_world @ lh.matrix.translation
        print('POSE', tag, f, 'maoD', tuple(round(v, 2) for v in rhw), 'maoE', tuple(round(v, 2) for v in lhw))
        sc.render.filepath = os.path.join(OUT, f"{tag}_{f}.png")
        bpy.ops.render.render(write_still=True)

# 1) como está (com NLA)
arm.animation_data.action = act
try:
    if act.slots:
        arm.animation_data.action_slot = act.slots[0]
except Exception as e:
    print('slot erro', e)
render('com_nla', [50, 55, 60, 64, 68])

# 2) sem NLA (desmuta? na verdade remove a influência)
for t in arm.animation_data.nla_tracks:
    t.mute = True
arm.animation_data.action = None
arm.animation_data.action = act
try:
    if act.slots:
        arm.animation_data.action_slot = act.slots[0]
except Exception as e:
    print('slot erro2', e)
render('sem_nla', [50, 55, 60, 64, 68])

# 3) sem NLA e sem action: pose de repouso
arm.animation_data.action = None
render('repouso', [50])
print('OK')
