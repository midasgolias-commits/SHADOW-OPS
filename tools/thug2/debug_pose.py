import bpy, os
from mathutils import Quaternion
ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, "renders", "characters", "thug2", "thug2_rigged.blend"))
mesh = bpy.data.objects.get('Thug2')
arm = bpy.data.objects.get('Armature')
mod = next((m for m in mesh.modifiers if m.type == 'ARMATURE'), None)
print('mesh', mesh.name, 'parent', mesh.parent.name if mesh.parent else None, 'parent_type', mesh.parent_type,
      'mod', mod.name if mod else None, 'show_render', mod.show_render if mod else None, 'object', mod.object.name if mod else None)
print('arm posepos', arm.data.pose_position, 'scale', tuple(arm.scale))
# estatística de pesos
gi = {g.index: g.name for g in mesh.vertex_groups}
counts = {}
none = 0
for v in mesh.data.vertices:
    tot = sum(g.weight for g in v.groups)
    if tot <= 1e-6:
        none += 1
    for g in v.groups:
        counts[gi[g.group]] = counts.get(gi[g.group], 0) + 1
print('vertices sem peso', none, 'de', len(mesh.data.vertices))
for n in sorted(counts, key=lambda k: -counts[k]):
    print('grupo', n, 'verts', counts[n])
# testa deformação: gira o braço esquerdo 90° e o quadril sobe
arm.animation_data_create()
arm.animation_data.action = None
import math
pb = arm.pose.bones.get('mixamorig:LeftArm')
pb.rotation_mode = 'QUATERNION'
pb.rotation_quaternion = Quaternion((0, 0, 1), math.radians(80))
hips = arm.pose.bones.get('mixamorig:Hips')
hips.location = (0, 20, 0)
bpy.context.view_layer.update()
# bbox deformada
deps = bpy.context.evaluated_depsgraph_get()
ev = mesh.evaluated_get(deps); me = ev.to_mesh(); mw = ev.matrix_world
zs = [(mw @ v.co).z for v in me.vertices]
xs = [(mw @ v.co).x for v in me.vertices]
print('bbox deformada z', round(min(zs), 3), round(max(zs), 3), 'x', round(min(xs), 3), round(max(xs), 3))
ev.to_mesh_clear()

# render
camd = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', camd)
bpy.context.scene.collection.objects.link(cam); bpy.context.scene.camera = cam; camd.lens = 60
from mathutils import Vector
cam.location = Vector((2.6, -3.6, 1.6))
cam.rotation_euler = (Vector((0, 0, 1.0)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE_NEXT'
sc.render.resolution_x = 640; sc.render.resolution_y = 900; sc.eevee.taa_render_samples = 16
sc.view_settings.view_transform = 'AgX'
bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 0, 0))
fl = bpy.context.object
fm = bpy.data.materials.new('f'); fm.use_nodes = True
fb = next(n for n in fm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); fb.inputs['Base Color'].default_value = (.2, .2, .2, 1)
fl.data.materials.append(fm)
# luz
w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[1].default_value = 1.0
d = bpy.data.lights.new('k', 'AREA'); d.energy = 500; d.size = 4
lo = bpy.data.objects.new('k', d); sc.collection.objects.link(lo); lo.location = (2.5, -3.5, 2)
lo.rotation_euler = (Vector((0, 0, 1)) - lo.location).to_track_quat('-Z', 'Y').to_euler()
sc.render.filepath = os.path.join(ROOT, 'renders', 'characters', 'thug2', 'qa_rig', 'test_pose.png')
bpy.ops.render.render(write_still=True)
print('RENDER', sc.render.filepath)
