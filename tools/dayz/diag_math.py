"""Compara a rotacao desejada (formula do retarget) com a que a action realmente aplica."""
import bpy, os, math
from mathutils import Vector, Quaternion, Matrix
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC_GLB = os.path.join(ROOT, "assets", "characters", "game", "man_game_anim2.glb")
TGT_BLEND = os.path.join(ROOT, "qa", "accurig", "man_accurig_build.blend")

bpy.ops.wm.open_mainfile(filepath=TGT_BLEND)
tgt = next(o for o in bpy.data.objects if o.type == "ARMATURE")
tgt_names = set(a.name for a in bpy.data.actions)
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=SRC_GLB)
src = next(o for o in bpy.data.objects if o not in before and o.type == "ARMATURE")

def clear_pose(arm):
    if arm.animation_data:
        arm.animation_data_clear()
    for pb in arm.pose.bones:
        pb.matrix_basis.identity()
    bpy.context.view_layer.update()

def set_action(arm, act):
    if not arm.animation_data:
        arm.animation_data_create()
    arm.animation_data.action = act
    try:
        if act.slots: arm.animation_data.action_slot = act.slots[0]
    except Exception:
        pass
    for tr in arm.animation_data.nla_tracks: tr.mute = True

def make_tpose_ref(a):
    clear_pose(a)
    for side, sx in (("Left", 1.0), ("Right", -1.0)):
        b = a.pose.bones[f"mixamorig:{side}Arm"]
        c = a.pose.bones[f"mixamorig:{side}ForeArm"]
        h = b.head.copy()
        d = (c.head - h).normalized()
        q = d.rotation_difference(Vector((sx, 0, 0)))
        M = Matrix.Translation(h) @ q.to_matrix().to_4x4() @ Matrix.Translation(-h)
        b.matrix = M @ b.matrix
        bpy.context.view_layer.update()
    W = a.matrix_world.to_quaternion()
    ref = {b.name: (W @ b.matrix.to_quaternion()).copy() for b in a.pose.bones}
    clear_pose(a)
    return ref

ref = make_tpose_ref(src)
sact = next(a for a in bpy.data.actions if a.name not in tgt_names and a.name.split(".")[0] == "idle")
tact = bpy.data.actions["idle"]
set_action(src, sact)
set_action(tgt, tact)
bpy.context.scene.frame_set(64)
bpy.context.view_layer.update()

Ws = src.matrix_world.to_quaternion(); Wt = tgt.matrix_world.to_quaternion()
rest = {b.name: (Wt @ b.matrix_local.to_quaternion()).copy() for b in tgt.data.bones}
print("REST LeftArm", [round(v,3) for v in rest["mixamorig:LeftArm"]])
print("REF  LeftArm", [round(v,3) for v in ref["mixamorig:LeftArm"]])
for bn in ("mixamorig:LeftArm","mixamorig:LeftForeArm","mixamorig:LeftHand","mixamorig:LeftHandIndex1","mixamorig:LeftHandThumb1"):
    s_cur = Ws @ src.pose.bones[bn].matrix.to_quaternion()
    D = s_cur @ ref[bn].inverted()
    des = (Wt.inverted() @ (D @ rest[bn])).normalized()
    act = (Wt @ tgt.pose.bones[bn].matrix.to_quaternion()).normalized()
    ang = math.degrees(des.rotation_difference(act).angle)
    print(f"{bn:26s} src_cur {[round(v,2) for v in s_cur]} D {[round(v,2) for v in D]}")
    print(f"{'':26s} des    {[round(v,3) for v in des]}  act {[round(v,3) for v in act]}  ANG {ang:.1f}")
    # direcao
    sd = (Ws @ src.pose.bones[bn].tail) - (Ws @ src.pose.bones[bn].head)
    refd = (ref[bn] @ Vector((0,1,0)))
    print(f"{'':26s} src dir {[round(v,2) for v in sd.normalized()]}  rest dir {[round(v,2) for v in (rest[bn] @ Vector((0,1,0)))]}")
