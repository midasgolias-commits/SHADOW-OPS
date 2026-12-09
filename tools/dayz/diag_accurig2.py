"""Diagnostico correto: compara direcoes mundo entre a origem Mixamo e o rig AccuRIG
(Armature.001, 101 ossos). Mede tambem o erro de orientacao completa das maos."""
import bpy, os, math, json
from mathutils import Vector
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC_GLB = os.path.join(ROOT, "assets", "characters", "game", "man_game_anim2.glb")
TGT_BLEND = os.path.join(ROOT, "qa", "accurig", "man_accurig_build.blend")
OUT = os.path.join(ROOT, "qa", "accurig", "diag_retarget2.json")
CLIPS = ["idle", "fire", "turn_l", "turn_r", "walk_f", "run_f", "crouch_f", "crouch_fire", "jump", "sprint_f"]
SAMPLES = 9

bpy.ops.wm.open_mainfile(filepath=TGT_BLEND)
tgt = max((o for o in bpy.data.objects if o.type == "ARMATURE"), key=lambda o: len(o.data.bones))
tgt_names = set(a.name for a in bpy.data.actions)
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=SRC_GLB)
src = next(o for o in bpy.data.objects if o not in before and o.type == "ARMATURE")
print("SRC", src.name, len(src.data.bones), "TGT", tgt.name, len(tgt.data.bones))

def assign(arm, act):
    if not arm.animation_data:
        arm.animation_data_create()
    arm.animation_data.action = act
    try:
        if act.slots: arm.animation_data.action_slot = act.slots[0]
    except Exception:
        pass
    for tr in arm.animation_data.nla_tracks: tr.mute = True

def dirs(arm):
    W = arm.matrix_world
    out = {}
    for pb in arm.pose.bones:
        d = (W @ pb.tail) - (W @ pb.head)
        if d.length > 1e-6: out[pb.name] = d.normalized()
    return out

def world_rot(arm, bn):
    return (arm.matrix_world.to_quaternion() @ arm.pose.bones[bn].matrix.to_quaternion()).normalized()

scene = bpy.context.scene
report = {}
for name in CLIPS:
    sact = next((a for a in bpy.data.actions if a.name not in tgt_names and a.name.split(".")[0] == name), None)
    tact = bpy.data.actions.get(name)
    if not sact or not tact: print("FALTA", name, bool(sact), bool(tact)); continue
    assign(src, sact); assign(tgt, tact)
    f0, f1 = int(round(sact.frame_range[0])), int(round(sact.frame_range[1]))
    frames = sorted(set(int(round(f0 + (f1 - f0) * i / (SAMPLES - 1))) for i in range(SAMPLES)))
    per = {}
    hand_err = {"L": [], "R": []}
    for f in frames:
        scene.frame_set(f); bpy.context.view_layer.update()
        sd, td = dirs(src), dirs(tgt)
        for b, d in sd.items():
            if b in td: per.setdefault(b, []).append(math.degrees(d.angle(td[b], 0.0)))
        for side, bn in (("L", "mixamorig:LeftHand"), ("R", "mixamorig:RightHand")):
            if bn in src.pose.bones and bn in tgt.pose.bones:
                qs, qt = world_rot(src, bn), world_rot(tgt, bn)
                hand_err[side].append(math.degrees(qs.rotation_difference(qt).angle))
    rows = sorted(((b, sum(v)/len(v), max(v)) for b, v in per.items()), key=lambda r: -r[1])
    report[name] = {"top": [{"bone": b, "mean": round(m,1), "max": round(mx,1)} for b,m,mx in rows[:14]],
                    "hand_rot": {k: round(sum(v)/len(v),1) for k,v in hand_err.items()},
                    "hand_rot_max": {k: round(max(v),1) for k,v in hand_err.items()}}
    print("\n==", name, "hand rot", report[name]["hand_rot"], "max", report[name]["hand_rot_max"])
    for b,m,mx in rows[:14]: print(f"  {b:34s} mean {m:6.1f}  max {mx:6.1f}")

with open(OUT, "w", encoding="utf-8") as fh: json.dump(report, fh, indent=1)
print("SALVO", OUT)
