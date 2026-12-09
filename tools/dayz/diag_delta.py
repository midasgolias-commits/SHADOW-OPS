"""Compara o DELTA de pose (mundo) de cada osso: origem Mixamo x destino AccuRIG.
delta = rotacao_atual_mundo * rotacao_repouso_mundo^-1.
Se o retarget estiver certo, os dois deltas sao iguais (erro ~0)."""
import bpy, os, math, json
from mathutils import Vector, Matrix
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC_GLB = os.path.join(ROOT, "assets", "characters", "game", "man_game_anim2.glb")
TGT_BLEND = os.path.join(ROOT, "qa", "accurig", "man_accurig_build.blend")
OUT = os.path.join(ROOT, "qa", "accurig", "diag_delta.json")
SAMPLES = 5

bpy.ops.wm.open_mainfile(filepath=TGT_BLEND)
tgt = max((o for o in bpy.data.objects if o.type == "ARMATURE"), key=lambda o: len(o.data.bones))
tgt_names = set(a.name for a in bpy.data.actions)
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=SRC_GLB)
src = next(o for o in bpy.data.objects if o not in before and o.type == "ARMATURE")
print("SRC", src.name, len(src.data.bones), "TGT", tgt.name, len(tgt.data.bones))

def clear_pose(arm):
    if arm.animation_data:
        arm.animation_data.action = None
        for tr in arm.animation_data.nla_tracks: tr.mute = True
    for pb in arm.pose.bones:
        pb.location=(0,0,0); pb.rotation_mode="QUATERNION"; pb.rotation_quaternion=(1,0,0,0); pb.scale=(1,1,1)
    bpy.context.view_layer.update()

def make_tpose_ref(a):
    clear_pose(a)
    for side, sx in (("Left", 1.0), ("Right", -1.0)):
        b = a.pose.bones[f"mixamorig:{side}Arm"]
        c = a.pose.bones[f"mixamorig:{side}ForeArm"]
        h = b.head.copy(); d = (c.head - h).normalized()
        q = d.rotation_difference(Vector((sx, 0, 0)))
        M = Matrix.Translation(h) @ q.to_matrix().to_4x4() @ Matrix.Translation(-h)
        b.matrix = M @ b.matrix
        bpy.context.view_layer.update()
    W = a.matrix_world.to_quaternion()
    ref = {b.name: (W @ b.matrix.to_quaternion()).copy() for b in a.pose.bones}
    clear_pose(a)
    return ref

ref = make_tpose_ref(src)
tgt_rest = {b.name: (tgt.matrix_world.to_quaternion() @ b.matrix_local.to_quaternion()).normalized() for b in tgt.data.bones}
Ws = src.matrix_world.to_quaternion(); Wt = tgt.matrix_world.to_quaternion()

def assign(arm, act):
    if not arm.animation_data: arm.animation_data_create()
    arm.animation_data.action = act
    try:
        if act.slots: arm.animation_data.action_slot = act.slots[0]
    except Exception: pass
    for tr in arm.animation_data.nla_tracks: tr.mute = True

scene = bpy.context.scene
report = {}; worst = []
for tact in sorted(bpy.data.actions, key=lambda a: a.name):
    name = tact.name
    if name.startswith("SRC_"): continue
    sact = next((a for a in bpy.data.actions if a.name not in tgt_names and a.name.split(".")[0] == name), None)
    if not sact: continue
    assign(src, sact); assign(tgt, tact)
    f0, f1 = int(round(sact.frame_range[0])), int(round(sact.frame_range[1]))
    frames = sorted(set(int(round(f0 + (f1 - f0) * i / (SAMPLES - 1))) for i in range(SAMPLES)))
    per = {}
    for f in frames:
        scene.frame_set(f); bpy.context.view_layer.update()
        for bn, r0 in ref.items():
            if bn not in tgt.pose.bones or bn not in tgt_rest: continue
            ds = (Ws @ src.pose.bones[bn].matrix.to_quaternion()) @ r0.inverted()
            dt = (Wt @ tgt.pose.bones[bn].matrix.to_quaternion()) @ tgt_rest[bn].inverted()
            dot = min(1.0, abs(ds.dot(dt)))   # q e -q sao a mesma rotacao
            per.setdefault(bn, []).append(math.degrees(2.0 * math.acos(dot)))
    rows = sorted(((b, sum(v)/len(v), max(v)) for b,v in per.items()), key=lambda r: -r[1])
    report[name] = [{"bone": b, "mean": round(m,1), "max": round(mx,1)} for b,m,mx in rows[:8]]
    worst.append((name, rows[0][1], rows[0][0]))
    print(f"== {name:14s} " + " | ".join(f"{b.split(':')[-1]} {m:.0f}/{mx:.0f}" for b,m,mx in rows[:4]))

with open(OUT, "w", encoding="utf-8") as fh: json.dump(report, fh, indent=1)
print("\nPIORES")
for name, m, b in sorted(worst, key=lambda x: -x[1])[:15]:
    print(f"  {name:14s} {b:34s} {m:.1f}")
print("SALVO", OUT)
