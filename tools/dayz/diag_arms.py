"""Diagnostico: compara a direcao dos ossos do braco entre fonte (pxltiger) e alvo Hazmat.
Roda: blender --background --python tools/dayz/diag_arms.py
"""
import bpy, os, sys, math
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "tools", "dayz"))
import retarget_lib as R

SRC = os.path.join(ROOT, r"assets\zombies\sketchfab\pxltiger\scene.gltf")
TGT = os.path.join(ROOT, r"assets\zombies\sketchfab\hazmat_src\source\ZombieCompleteAnimations.fbx")

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

print("SLOTS/ACOES na fonte:")
bpy.ops.import_scene.gltf(filepath=SRC)
src_arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
src_meshes = [o for o in bpy.data.objects if o.type == "MESH" and any(m.type == "ARMATURE" for m in o.modifiers)]
for a in bpy.data.actions:
    print("  ACTION", a.name, [s.identifier for s in a.slots])

bpy.ops.import_scene.fbx(filepath=TGT)
tgt_arm = next(o for o in bpy.data.objects if o.type == "ARMATURE" and o is not src_arm)
tgt_meshes = [o for o in bpy.data.objects if o.type == "MESH" and any(m.type == "ARMATURE" for m in o.modifiers) and o not in src_meshes]
print("TGT", tgt_arm.name, "bones", len(tgt_arm.data.bones))
for b in tgt_arm.data.bones:
    if "Arm" in b.name or "Shoulder" in b.name or "Hand" in b.name:
        print("  BONE", b.name, "parent", b.parent.name if b.parent else None)

pairs, missing = R.build_map(src_arm, tgt_arm)
pairs_by_key = {}
for b in src_arm.data.bones:
    pairs_by_key.setdefault(b.name, b)
print("PARES braco:")
for sb, tb in pairs:
    if any(k in tb.name for k in ("Arm", "Shoulder", "Hand")):
        print("  ", sb.name, "->", tb.name, "| parent src", sb.parent.name if sb.parent else None, "| parent tgt", tb.parent.name if tb.parent else None)

sh, th = R.rig_heights(src_meshes, tgt_meshes)
scale = th / sh

for act_name in ("Idle", "Walk", "Run", "Attack"):
    src_act = bpy.data.actions.get(act_name)
    if not src_act:
        print("SEM", act_name); continue
    R.bake_action(src_arm, tgt_arm, src_act, "DIAG_" + act_name, scale, with_fingers=False, tgt_meshes=None)
    print("=== BAKED", act_name)
    for f in (0, 12, 24, 36, 48):
        if f > src_act.frame_range[1]:
            continue
        scene.frame_set(f)
        bpy.context.view_layer.update()
        out = []
        for key in ("RArmUpperarm", "LArmUpperarm", "RArmForearm", "LArmForearm"):
            sb = next((b for b in src_arm.data.bones if b.name.startswith("Base Human" + key)), None)
            tbname = None
            for s2, t2 in pairs:
                if s2.name == sb.name:
                    tbname = t2.name
            if not sb or not tbname:
                continue
            spb = src_arm.pose.bones[sb.name]
            tpb = tgt_arm.pose.bones[tbname]
            sd = (spb.tail - spb.head).normalized()
            td = (tpb.tail - tpb.head).normalized()
            ang = math.degrees(math.acos(max(-1, min(1, sd.dot(td)))))
            out.append(f"{key} {ang:5.1f}deg src({sd.x:+.2f},{sd.y:+.2f},{sd.z:+.2f}) tgt({td.x:+.2f},{td.y:+.2f},{td.z:+.2f})")
        print(" F", f, " | ".join(out))
print("FIM")
