import bpy, os, math
from mathutils import Vector
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC_GLB = os.path.join(ROOT, "assets", "characters", "game", "man_game_anim2.glb")
TGT_BLEND = os.path.join(ROOT, "qa", "accurig", "man_accurig_build.blend")
bpy.ops.wm.open_mainfile(filepath=TGT_BLEND)
tgt = next(o for o in bpy.data.objects if o.type == "ARMATURE")
tgt_names = set(a.name for a in bpy.data.actions)

def dirs(arm):
    W = arm.matrix_world
    out = {}
    for bn in ("mixamorig:LeftArm","mixamorig:LeftForeArm","mixamorig:LeftHand","mixamorig:LeftHandIndex1","mixamorig:LeftHandThumb1"):
        pb = arm.pose.bones.get(bn)
        if pb:
            d = (W @ pb.tail) - (W @ pb.head)
            out[bn.split(":")[1]] = [round(v,3) for v in d.normalized()]
    return out

def assign(arm, act):
    if not arm.animation_data: arm.animation_data_create()
    arm.animation_data.action = act
    try:
        if act.slots: arm.animation_data.action_slot = act.slots[0]
    except Exception as e: print("sloterr", e)
    for tr in arm.animation_data.nla_tracks: tr.mute = True

bpy.context.scene.frame_set(64)
bpy.context.view_layer.update()
tact = bpy.data.actions.get("idle")
print("TACT slots", [(s.name_display, s.target_id_type) for s in tact.slots])
print("TGT before", dirs(tgt))
assign(tgt, tact)
bpy.context.scene.frame_set(64)
bpy.context.view_layer.update()
print("TGT after assign", dirs(tgt))
pb = tgt.pose.bones["mixamorig:LeftArm"]
print("TGT basis", [round(v,3) for v in pb.rotation_quaternion], "loc", [round(v,3) for v in pb.location])
print("TGT matrix_basis", [[round(v,2) for v in row] for row in pb.matrix_basis])
# fcurve cru
path = 'pose.bones["mixamorig:LeftArm"].rotation_quaternion'
fcs = [fc for fc in tact.fcurves if fc.data_path == path]
print("FCURVES", len(fcs), [(fc.array_index, round(fc.evaluate(64),3)) for fc in fcs])

# origem
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=SRC_GLB)
src = next(o for o in bpy.data.objects if o not in before and o.type == "ARMATURE")
sact = next(a for a in bpy.data.actions if a.name not in tgt_names and a.name.split(".")[0] == "idle")
assign(src, sact)
bpy.context.scene.frame_set(64)
bpy.context.view_layer.update()
print("SRC", dirs(src))
print("SRC basis", [round(v,3) for v in src.pose.bones["mixamorig:LeftArm"].rotation_quaternion])
