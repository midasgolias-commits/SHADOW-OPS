import bpy, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TGT_BLEND = os.path.join(ROOT, "qa", "accurig", "man_accurig_build.blend")
bpy.ops.wm.open_mainfile(filepath=TGT_BLEND)
tgt = next(o for o in bpy.data.objects if o.type == "ARMATURE")
print("ARMATURE", tgt.name, "pose_position", tgt.data.pose_position)
n = 0
for pb in tgt.pose.bones:
    for c in pb.constraints:
        n += 1
        print("CONSTRAINT", pb.name, c.type, c.name, "target", getattr(c, "target", None), "subtarget", getattr(c, "subtarget", None), "influence", c.influence, "mute", c.mute)
print("TOTAL CONSTRAINTS", n)
for pb in tgt.pose.bones:
    if pb.name.startswith("mixamorig") and ("Arm" in pb.name or "Hand" in pb.name or "Leg" in pb.name or "Foot" in pb.name):
        print("PB", pb.name, "rotmode", pb.rotation_mode, "constraints", len(pb.constraints), "ik", pb.is_inverse_kinematics if hasattr(pb,"is_inverse_kinematics") else "?")
print("MESH MODIFIERS")
mesh = next(o for o in bpy.data.objects if o.type == "MESH" and o.parent == tgt)
for m in mesh.modifiers:
    print("  ", m.type, m.name, getattr(m, "object", None))
print("SHAPE KEYS", bool(mesh.data.shape_keys))
