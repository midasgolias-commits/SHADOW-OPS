import bpy, os, math
from mathutils import Vector
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC_GLB = os.path.join(ROOT, "assets", "characters", "game", "man_game_anim2.glb")
TGT_BLEND = os.path.join(ROOT, "qa", "accurig", "man_accurig_build.blend")
bpy.ops.wm.open_mainfile(filepath=TGT_BLEND)
for o in bpy.data.objects:
    if o.type == "ARMATURE":
        print("ARM", o.name, len(o.data.bones), "scale", [round(v,4) for v in o.scale], "children", [c.name for c in o.children])
tgt = max((o for o in bpy.data.objects if o.type == "ARMATURE"), key=lambda o: len(o.data.bones))
print("TGT", tgt.name, len(tgt.data.bones))
for bn in ("mixamorig:LeftShoulder","mixamorig:LeftArm","mixamorig:LeftForeArm","mixamorig:LeftHand","mixamorig:LeftHandIndex1","mixamorig:LeftHandThumb1","mixamorig:Hips","mixamorig:LeftUpLeg","mixamorig:LeftFoot"):
    b = tgt.data.bones.get(bn)
    if not b: print("missing", bn); continue
    d = (b.tail_local - b.head_local).normalized()
    print(f"REST {bn:26s} {[round(v,3) for v in d]}")
# limpa pose do alvo
if tgt.animation_data:
    tgt.animation_data.action = None
    for tr in tgt.animation_data.nla_tracks: tr.mute = True
for pb in tgt.pose.bones:
    pb.location=(0,0,0); pb.rotation_mode="QUATERNION"; pb.rotation_quaternion=(1,0,0,0); pb.scale=(1,1,1)
bpy.context.view_layer.update()
print("CLEARED dirs")
W = tgt.matrix_world
for bn in ("mixamorig:LeftArm","mixamorig:LeftForeArm","mixamorig:LeftHand","mixamorig:LeftHandIndex1","mixamorig:LeftHandThumb1"):
    pb = tgt.pose.bones[bn]
    d = (W @ pb.tail) - (W @ pb.head)
    print(f"  {bn:26s} {[round(v,3) for v in d.normalized()]}")
# atribui idle
tact = bpy.data.actions.get("idle")
if not tgt.animation_data: tgt.animation_data_create()
tgt.animation_data.action = tact
try:
    if tact.slots: tgt.animation_data.action_slot = tact.slots[0]
except Exception as e: print("sloterr", e)
print("assigned", tgt.animation_data.action.name, tgt.animation_data.action_slot.name_display if tgt.animation_data.action_slot else None)
bpy.context.scene.frame_set(64)
bpy.context.view_layer.update()
print("IDLE64 dirs")
for bn in ("mixamorig:LeftArm","mixamorig:LeftForeArm","mixamorig:LeftHand","mixamorig:LeftHandIndex1","mixamorig:LeftHandThumb1"):
    pb = tgt.pose.bones[bn]
    d = (W @ pb.tail) - (W @ pb.head)
    print(f"  {bn:26s} {[round(v,3) for v in d.normalized()]}")
