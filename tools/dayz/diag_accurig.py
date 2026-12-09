"""Diagnostico do retarget: compara a DIRECAO de cada osso (mundo) entre a origem
Mixamo (man_game_anim2.glb) e o destino AccuRIG (man_accurig_build.blend).

Mostra o erro angular medio/maximo por osso e por clipe, para achar dedos/ombros
torcidos.  Uso:
  blender --background --python tools\\dayz\\diag_accurig.py
"""
import bpy, os, math, json
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC_GLB = os.path.join(ROOT, "assets", "characters", "game", "man_game_anim2.glb")
TGT_BLEND = os.path.join(ROOT, "qa", "accurig", "man_accurig_build.blend")
OUT = os.path.join(ROOT, "qa", "accurig", "diag_retarget.json")

CLIPS = ["idle", "fire", "turn_l", "turn_r", "walk_f", "run_f", "crouch_f", "crouch_fire", "jump", "sprint_f"]
SAMPLES = 9  # frames por clipe


def bone_dirs(arm):
    W = arm.matrix_world
    out = {}
    for pb in arm.pose.bones:
        h = W @ pb.head
        t = W @ pb.tail
        d = t - h
        if d.length > 1e-6:
            out[pb.name] = d.normalized()
    return out


def main():
    bpy.ops.wm.open_mainfile(filepath=TGT_BLEND)
    tgt = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    tgt_action_names = set(a.name for a in bpy.data.actions)
    # importa a origem (entra como nova coleção/objetos); as acoes novas sao as da origem
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=SRC_GLB)
    src = next(o for o in bpy.data.objects if o not in before and o.type == "ARMATURE")
    src_actions = {}
    for a in bpy.data.actions:
        if a.name in tgt_action_names:
            continue
        base = a.name.split(".")[0]
        if base in CLIPS:
            src_actions[base] = a
    scene = bpy.context.scene

    report = {}
    for name in CLIPS:
        sact = src_actions.get(name)
        tact = bpy.data.actions.get(name)
        if not sact or not tact:
            print("FALTA", name, bool(sact), bool(tact))
            continue
        if not src.animation_data:
            src.animation_data_create()
        src.animation_data.action = sact
        try:
            if sact.slots: src.animation_data.action_slot = sact.slots[0]
        except Exception:
            pass
        if not tgt.animation_data:
            tgt.animation_data_create()
        tgt.animation_data.action = tact
        try:
            if tact.slots: tgt.animation_data.action_slot = tact.slots[0]
        except Exception:
            pass

        f0, f1 = int(round(sact.frame_range[0])), int(round(sact.frame_range[1]))
        frames = sorted(set(int(round(f0 + (f1 - f0) * i / (SAMPLES - 1))) for i in range(SAMPLES)))
        per_bone = {}
        for f in frames:
            scene.frame_set(f)
            bpy.context.view_layer.update()
            sd = bone_dirs(src)
            td = bone_dirs(tgt)
            for b, d in sd.items():
                if b not in td:
                    continue
                ang = math.degrees(d.angle(td[b], 0.0))
                per_bone.setdefault(b, []).append(ang)
        # resumo: ossos com maior erro medio
        rows = []
        for b, vals in per_bone.items():
            rows.append((b, sum(vals) / len(vals), max(vals)))
        rows.sort(key=lambda r: -r[1])
        report[name] = {"frames": frames, "top": [{"bone": b, "mean": round(m, 1), "max": round(mx, 1)} for b, m, mx in rows[:12]],
                        "all": {b: round(sum(v) / len(v), 1) for b, v in per_bone.items()}}
        print("\n==", name)
        for b, m, mx in rows[:12]:
            print(f"  {b:34s} mean {m:6.1f}  max {mx:6.1f}")

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=1)
    print("SALVO", OUT)


main()
