"""Compara direcao real dos membros (juntas) fonte x alvo depois do bake."""
import bpy, os, sys, math
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "tools", "dayz"))
import retarget_lib as R

SRC = os.path.join(ROOT, r"assets\zombies\sketchfab\pxltiger\scene.gltf")
TGT = os.path.join(ROOT, r"assets\zombies\sketchfab\hazmat_src\source\ZombieCompleteAnimations.fbx")

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

bpy.ops.import_scene.gltf(filepath=SRC)
src = next(o for o in bpy.data.objects if o.type == "ARMATURE")
src_meshes = [o for o in bpy.data.objects if o.type == "MESH" and any(m.type == "ARMATURE" for m in o.modifiers)]
bpy.ops.import_scene.fbx(filepath=TGT)
tgt = next(o for o in bpy.data.objects if o.type == "ARMATURE" and o is not src)
tgt_meshes = [o for o in bpy.data.objects if o.type == "MESH" and any(m.type == "ARMATURE" for m in o.modifiers) and o not in src_meshes]

pairs, missing = R.build_map(src, tgt)
kids = R._mapped_children(pairs)
sh, th = R.rig_heights(src_meshes, tgt_meshes)
scale = th / sh
align = R.build_rest_alignment(src, tgt, pairs)

print("ALIGN arm:", tuple(round(math.degrees(2*math.acos(min(1,abs(align[b.name].w)))),1) for b in tgt.data.bones if b.name in ("mixamorig:LeftArm","mixamorig:RightArm")))
for n in ("mixamorig:LeftArm", "mixamorig:RightArm", "mixamorig:LeftForeArm"):
    q = align.get(n)
    if q:
        ax, an = q.to_axis_angle()
        print("ALIGN", n, round(math.degrees(an),1), "axis", tuple(round(x,2) for x in ax))

def jd(arm, bone, child):
    w = arm.matrix_world
    return ((w @ arm.pose.bones[child.name].head) - (w @ arm.pose.bones[bone.name].head)).normalized()

for act_name in ("Idle", "Walk", "Run"):
    act = bpy.data.actions.get(act_name)
    R.bake_action(src, tgt, act, "DIAG_" + act_name, scale, with_fingers=False, tgt_meshes=None)
    R.set_action(tgt, bpy.data.actions.get("DIAG_" + act_name))
    print("=== ", act_name)
    for f in (0, 12, 24, 36):
        if f > act.frame_range[1]:
            continue
        scene.frame_set(f); bpy.context.view_layer.update()
        out = []
        for key in ("LeftArm", "RightArm", "LeftForeArm"):
            sk = "Base Human" + key.replace("Left", "LArm").replace("Right", "RArm")
            # acha o par pelo nome do alvo
            pair = next(((s, t) for s, t in pairs if t.name == "mixamorig:" + key), None)
            if not pair: continue
            sb, tb = pair
            k = kids.get(tb.name)
            if not k: continue
            s2, t2 = k
            ds = jd(src, sb, s2)
            dt = jd(tgt, tb, t2)
            ang = math.degrees(math.acos(max(-1, min(1, ds.dot(dt)))))
            out.append(f"{key} {ang:5.1f} src({ds.x:+.2f},{ds.y:+.2f},{ds.z:+.2f}) tgt({dt.x:+.2f},{dt.y:+.2f},{dt.z:+.2f})")
        print(" F", f, " | ".join(out))
print("FIM")
