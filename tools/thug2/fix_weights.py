import bpy, os, math
from mathutils import Vector, Quaternion
ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, "renders", "characters", "thug2", "thug2_rigged.blend"))
mesh = bpy.data.objects['Thug2']; arm = bpy.data.objects['Armature']
# limpa modificador/parent/grupos
for m in list(mesh.modifiers):
    if m.type == 'ARMATURE':
        mesh.modifiers.remove(m)
mw = mesh.matrix_world.copy()
mesh.parent = None
mesh.matrix_world = mw
mesh.vertex_groups.clear()

# limpa malha
bpy.context.view_layer.objects.active = mesh
bpy.ops.object.select_all(action='DESELECT'); mesh.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.remove_doubles(threshold=0.0005)
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.object.mode_set(mode='OBJECT')
print('verts apos merge', len(mesh.data.vertices), 'polys', len(mesh.data.polygons))
bpy.ops.object.shade_smooth()

# pesos automáticos
bpy.ops.object.select_all(action='DESELECT')
mesh.select_set(True); arm.select_set(True)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
bpy.context.view_layer.update()
none = sum(1 for v in mesh.data.vertices if sum(g.weight for g in v.groups) <= 1e-6)
print('AUTO sem peso', none, 'de', len(mesh.data.vertices))
if none > len(mesh.data.vertices) * .5:
    # limpa e tenta envelopes
    for m in list(mesh.modifiers):
        if m.type == 'ARMATURE':
            mesh.modifiers.remove(m)
    mesh.parent = None
    mesh.vertex_groups.clear()
    bpy.ops.object.select_all(action='DESELECT')
    mesh.select_set(True); arm.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.parent_set(type='ARMATURE_ENVELOPE')
    bpy.context.view_layer.update()
    none = sum(1 for v in mesh.data.vertices if sum(g.weight for g in v.groups) <= 1e-6)
    print('ENVELOPE sem peso', none, 'de', len(mesh.data.vertices))

# posa extremo
arm.animation_data_create(); arm.animation_data.action = None
pb = arm.pose.bones.get('mixamorig:LeftArm'); pb.rotation_mode = 'QUATERNION'
pb.rotation_quaternion = Quaternion((0, 0, 1), math.radians(80))
pb2 = arm.pose.bones.get('mixamorig:LeftForeArm'); pb2.rotation_mode = 'QUATERNION'
pb2.rotation_quaternion = Quaternion((0, 0, 1), math.radians(60))
hips = arm.pose.bones.get('mixamorig:Hips'); hips.location = (0, 20, 0)
bpy.context.view_layer.update()

# render
camd = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', camd)
bpy.context.scene.collection.objects.link(cam); bpy.context.scene.camera = cam; camd.lens = 60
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
w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[1].default_value = 1.0
d = bpy.data.lights.new('k', 'AREA'); d.energy = 500; d.size = 4
lo = bpy.data.objects.new('k', d); sc.collection.objects.link(lo); lo.location = (2.5, -3.5, 2)
lo.rotation_euler = (Vector((0, 0, 1)) - lo.location).to_track_quat('-Z', 'Y').to_euler()
sc.render.filepath = os.path.join(ROOT, 'renders', 'characters', 'thug2', 'qa_rig', 'test_pose2.png')
bpy.ops.render.render(write_still=True)
print('RENDER', sc.render.filepath)
# salva se ficou bom
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, 'renders', 'characters', 'thug2', 'thug2_rigged2.blend'))
print('SALVO')
