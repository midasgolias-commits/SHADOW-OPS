import bpy, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TGT_BLEND = os.path.join(ROOT, "qa", "accurig", "man_accurig_build.blend")
bpy.ops.wm.open_mainfile(filepath=TGT_BLEND)
tgt = next(o for o in bpy.data.objects if o.type == "ARMATURE")
ad = tgt.animation_data
print("AD", bool(ad))
if ad:
    print("ACTION", ad.action.name if ad.action else None, "slot", ad.action_slot.name_display if ad.action_slot else None)
    print("NLA TRACKS", len(ad.nla_tracks))
    for tr in ad.nla_tracks:
        print(" TRACK", tr.name, "mute", tr.mute, "solo", tr.is_solo, "strips", len(tr.strips))
        for st in tr.strips:
            print("   STRIP", st.name, st.action.name if st.action else None, "frame", st.frame_start, st.frame_end, "mute", st.mute, "influence", st.influence)
    print("use_nla", ad.use_nla)
# limpa de verdade
if ad:
    ad.action = None
    for tr in ad.nla_tracks: tr.mute = True
    ad.use_nla = False
for pb in tgt.pose.bones:
    pb.location = (0,0,0)
    pb.rotation_mode = "QUATERNION"
    pb.rotation_quaternion = (1,0,0,0)
    pb.scale = (1,1,1)
bpy.context.view_layer.update()
for bn in ("mixamorig:LeftArm","mixamorig:LeftForeArm","mixamorig:LeftHand","mixamorig:LeftUpLeg","mixamorig:Hips"):
    pb = tgt.pose.bones[bn]
    print("CLEARED", bn, [round(v,3) for v in pb.rotation_quaternion], "head", [round(v,2) for v in pb.head], "tail", [round(v,2) for v in pb.tail])
