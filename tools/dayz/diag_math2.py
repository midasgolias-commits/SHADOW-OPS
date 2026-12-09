import bpy, os, math
from mathutils import Vector, Matrix
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC_GLB = os.path.join(ROOT, "assets", "characters", "game", "man_game_anim2.glb")
TGT_BLEND = os.path.join(ROOT, "qa", "accurig", "man_accurig_build.blend")
bpy.ops.wm.open_mainfile(filepath=TGT_BLEND)
tgt = max((o for o in bpy.data.objects if o.type == "ARMATURE"), key=lambda o: len(o.data.bones))
tgt_names = set(a.name for a in bpy.data.actions)
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=SRC_GLB)
src = next(o for o in bpy.data.objects if o not in before and o.type == "ARMATURE")

def clear_pose(a):
    if a.animation_data:
        a.animation_data.action = None
        for tr in a.animation_data.nla_tracks: tr.mute = True
    for pb in a.pose.bones:
        pb.location=(0,0,0); pb.rotation_mode="QUATERNION"; pb.rotation_quaternion=(1,0,0,0); pb.scale=(1,1,1)
    bpy.context.view_layer.update()

def make_tpose_ref(a):
    clear_pose(a)
    for side, sx in (("Left",1.0),("Right",-1.0)):
        b=a.pose.bones[f"mixamorig:{side}Arm"]; c=a.pose.bones[f"mixamorig:{side}ForeArm"]
        h=b.head.copy(); d=(c.head-h).normalized(); q=d.rotation_difference(Vector((sx,0,0)))
        M=Matrix.Translation(h) @ q.to_matrix().to_4x4() @ Matrix.Translation(-h)
        b.matrix = M @ b.matrix; bpy.context.view_layer.update()
    W=a.matrix_world.to_quaternion(); ref={b.name:(W@b.matrix.to_quaternion()).copy() for b in a.pose.bones}
    clear_pose(a); return ref

ref=make_tpose_ref(src)
tgt_rest={b.name:(tgt.matrix_world.to_quaternion()@b.matrix_local.to_quaternion()).normalized() for b in tgt.data.bones}
Ws=src.matrix_world.to_quaternion(); Wt=tgt.matrix_world.to_quaternion()
def assign(a, act):
    if not a.animation_data: a.animation_data_create()
    a.animation_data.action=act
    try:
        if act.slots: a.animation_data.action_slot=act.slots[0]
    except Exception: pass
    for tr in a.animation_data.nla_tracks: tr.mute=True
sact=next(a for a in bpy.data.actions if a.name not in tgt_names and a.name.split(".")[0]=="idle")
tact=bpy.data.actions["idle"]
assign(src,sact); assign(tgt,tact)
fmid = int(round((sact.frame_range[0] + sact.frame_range[1]) / 2))
print("FRAME", fmid, "range", tuple(sact.frame_range), "fps", bpy.context.scene.render.fps)
bpy.context.scene.frame_set(fmid); bpy.context.view_layer.update()
for bn in ("mixamorig:LeftUpLeg","mixamorig:LeftLeg","mixamorig:LeftFoot","mixamorig:LeftToeBase","mixamorig:Head","mixamorig:RightHand"):
    pb_s=src.pose.bones[bn]; pb_t=tgt.pose.bones[bn]
    s_cur=(Ws@pb_s.matrix.to_quaternion()).normalized()
    t_cur=(Wt@pb_t.matrix.to_quaternion()).normalized()
    D=s_cur @ ref[bn].inverted()
    Dt=t_cur @ tgt_rest[bn].inverted()
    des=(Wt.inverted() @ (D @ tgt_rest[bn])).normalized()
    ang_des_act=math.degrees(2*math.acos(min(1,abs(des.dot(t_cur)))))
    ang_delta=math.degrees(2*math.acos(min(1,abs(D.dot(Dt)))))
    print(f"{bn:26s} des-vs-act {ang_des_act:6.2f}  delta_s-vs-delta_t {ang_delta:6.2f}")
    print(f"   D  {[round(v,3) for v in D]}")
    print(f"   Dt {[round(v,3) for v in Dt]}")
    print(f"   ref {[round(v,3) for v in ref[bn]]} rest {[round(v,3) for v in tgt_rest[bn]]}")
