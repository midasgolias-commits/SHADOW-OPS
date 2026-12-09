import bpy, os
from mathutils import Vector
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TGT_BLEND = os.path.join(ROOT, "qa", "accurig", "man_accurig_build.blend")
bpy.ops.wm.open_mainfile(filepath=TGT_BLEND)
tgt = next(o for o in bpy.data.objects if o.type == "ARMATURE")
print("TGT matrix_world", [[round(v,3) for v in row] for row in tgt.matrix_world])
print("TGT euler", [round(v,3) for v in tgt.matrix_world.to_euler()])
for bn in ("mixamorig:LeftShoulder","mixamorig:LeftArm","mixamorig:LeftForeArm","mixamorig:LeftHand","mixamorig:LeftHandIndex1","mixamorig:LeftHandThumb1","mixamorig:Hips","mixamorig:LeftUpLeg","mixamorig:LeftFoot"):
    b = tgt.data.bones.get(bn)
    if not b: print("missing", bn); continue
    d = (b.tail_local - b.head_local).normalized()
    q = b.matrix_local.to_quaternion()
    qd = q @ Vector((0,1,0))
    print(f"{bn:26s} restdir {[round(v,3) for v in d]} qdir {[round(v,3) for v in qd]} head {[round(v,3) for v in b.head_local]} tail {[round(v,3) for v in b.tail_local]}")
print("POSE saved")
for bn in ("mixamorig:LeftArm","mixamorig:LeftForeArm","mixamorig:LeftHand"):
    pb = tgt.pose.bones[bn]
    print(f"{bn:26s} basis {[round(v,3) for v in pb.rotation_quaternion]} loc {[round(v,3) for v in pb.location]}")
