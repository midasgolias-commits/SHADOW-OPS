import bpy, os
from mathutils import Vector
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TGT_BLEND = os.path.join(ROOT, "qa", "accurig", "man_accurig_build.blend")
bpy.ops.wm.open_mainfile(filepath=TGT_BLEND)
tgt = next(o for o in bpy.data.objects if o.type == "ARMATURE")
meshes = [o for o in bpy.data.objects if o.type == "MESH"]
print("MESHES", [(m.name, m.parent.name if m.parent else None, len(m.data.vertices), [md.type for md in m.modifiers], m.hide_render) for m in meshes])
mesh = next(o for o in meshes if o.parent == tgt)
print("MESH", mesh.name, "vgroups", len(mesh.vertex_groups), "armature mod", [(m.type, m.object.name if getattr(m,'object',None) else None) for m in mesh.modifiers])
print("POSEBASIS before", [round(v,3) for v in tgt.pose.bones["mixamorig:LeftArm"].rotation_quaternion])
dg = bpy.context.evaluated_depsgraph_get()
ev = mesh.evaluated_get(dg)
bb = [ev.matrix_world @ Vector(c) for c in ev.bound_box]
mn = Vector((min(v.x for v in bb), min(v.y for v in bb), min(v.z for v in bb)))
mx = Vector((max(v.x for v in bb), max(v.y for v in bb), max(v.z for v in bb)))
print("BBOX before", [round(v,3) for v in mn], [round(v,3) for v in mx])
if tgt.animation_data:
    tgt.animation_data.action = None
for pb in tgt.pose.bones:
    pb.location = (0,0,0); pb.rotation_mode="QUATERNION"; pb.rotation_quaternion=(1,0,0,0); pb.scale=(1,1,1)
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
ev = mesh.evaluated_get(dg)
bb = [ev.matrix_world @ Vector(c) for c in ev.bound_box]
mn = Vector((min(v.x for v in bb), min(v.y for v in bb), min(v.z for v in bb)))
mx = Vector((max(v.x for v in bb), max(v.y for v in bb), max(v.z for v in bb)))
print("BBOX after", [round(v,3) for v in mn], [round(v,3) for v in mx])
print("POSEBASIS after", [round(v,3) for v in tgt.pose.bones["mixamorig:LeftArm"].rotation_quaternion])
# render novo arquivo
scene = bpy.context.scene
scene.render.engine = "BLENDER_WORKBENCH"
scene.display.shading.light = "STUDIO"; scene.display.shading.color_type = "TEXTURE"
scene.render.resolution_x = 640; scene.render.resolution_y = 900
cam_data = bpy.data.cameras.new("QACam2"); cam = bpy.data.objects.new("QACam2", cam_data)
scene.collection.objects.link(cam); scene.camera = cam; cam_data.lens = 55
center = (mn + mx) / 2
cam.location = (center.x, mn.y - 3.2, center.z + .1)
cam.rotation_euler = (1.5708, 0, 0)
scene.render.filepath = os.path.join(ROOT, "qa", "accurig", "rest_pose2.png")
bpy.ops.render.render(write_still=True)
print("RENDER2", scene.render.filepath)
