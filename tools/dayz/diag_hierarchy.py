import bpy, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TGT_BLEND = os.path.join(ROOT, "qa", "accurig", "man_accurig_build.blend")
bpy.ops.wm.open_mainfile(filepath=TGT_BLEND)
tgt = max((o for o in bpy.data.objects if o.type == "ARMATURE"), key=lambda o: len(o.data.bones))
for bn in ("mixamorig:Head","mixamorig:Neck","mixamorig:LeftUpLeg","mixamorig:LeftLeg","mixamorig:LeftFoot","mixamorig:LeftToeBase","mixamorig:LeftArm","mixamorig:RightHand"):
    b = tgt.data.bones.get(bn)
    if not b: print("missing", bn); continue
    chain = []
    p = b.parent
    while p:
        chain.append(p.name)
        p = p.parent
    print(f"{bn:28s} <- " + " <- ".join(chain))
print("\nEXTRA BONES entre Hips e pernas / Spine e cabeca:")
for b in tgt.data.bones:
    if any(k in b.name for k in ("Pelvis","Twist","Neck","Spine","Thigh","Calf","Foot","Toe")):
        print(" ", b.name, "<-", b.parent.name if b.parent else None)
