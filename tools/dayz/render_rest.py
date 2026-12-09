"""Renderiza a pose de repouso do rig AccuRIG (sem action) para ver A-pose/T-pose."""
import bpy, os, math
from mathutils import Vector
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TGT_BLEND = os.path.join(ROOT, "qa", "accurig", "man_accurig_build.blend")
OUT = os.path.join(ROOT, "qa", "accurig", "rest_pose.png")
bpy.ops.wm.open_mainfile(filepath=TGT_BLEND)
tgt = next(o for o in bpy.data.objects if o.type == "ARMATURE")
mesh = next(o for o in bpy.data.objects if o.type == "MESH" and o.parent == tgt)
if tgt.animation_data:
    tgt.animation_data.action = None
    for tr in tgt.animation_data.nla_tracks:
        tr.mute = True
for pb in tgt.pose.bones:
    pb.location = (0, 0, 0)
    pb.rotation_mode = "QUATERNION"
    pb.rotation_quaternion = (1, 0, 0, 0)
    pb.scale = (1, 1, 1)
bpy.context.view_layer.update()

# camera
scene = bpy.context.scene
scene.render.engine = "BLENDER_WORKBENCH"
scene.display.shading.light = "STUDIO"
scene.display.shading.color_type = "TEXTURE"
scene.render.resolution_x = 640
scene.render.resolution_y = 900
scene.render.film_transparent = False
cam_data = bpy.data.cameras.new("QACam"); cam = bpy.data.objects.new("QACam", cam_data)
scene.collection.objects.link(cam); scene.camera = cam
cam_data.lens = 55
# bbox mundo
mn = Vector((1e9, 1e9, 1e9)); mx = Vector((-1e9, -1e9, -1e9))
for c in mesh.bound_box:
    w = mesh.matrix_world @ Vector(c)
    for i in range(3):
        mn[i] = min(mn[i], w[i]); mx[i] = max(mx[i], w[i])
center = (mn + mx) / 2
print("BBOX", [round(v, 3) for v in mn], [round(v, 3) for v in mx], "center", [round(v, 3) for v in center])
# frente = -Y (personagem olha -Y no Blender apos +90X)
cam.location = (center.x, mn.y - 3.2, center.z + .1)
cam.rotation_euler = (math.radians(90), 0, 0)
scene.render.filepath = OUT
bpy.ops.render.render(write_still=True)
print("RENDER", OUT)
