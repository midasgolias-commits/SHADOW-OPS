"""Compara repouso x Idle no blend do jogador; procura vertices presos ao _rootJoint."""
import bpy, os
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BLEND = os.path.join(ROOT, r"assets\characters\game\player_survivor.blend")
bpy.ops.wm.open_mainfile(filepath=BLEND)
scene = bpy.context.scene
rig = bpy.data.objects["PlayerRig"]
body = bpy.data.objects["PlayerBody"]

print("RIG scale", tuple(round(x, 4) for x in rig.scale), "world", [round(x, 3) for x in rig.matrix_world.to_translation()])
print("BODY dims obj", tuple(round(x, 3) for x in body.dimensions), "scale", tuple(round(x, 3) for x in body.scale))
h = rig.pose.bones["Hips"]
print("HIP rest head world", tuple(round(x, 3) for x in (rig.matrix_world @ rig.data.bones["Hips"].head_local)))

def eval_bbox(frame, act_name):
    if act_name:
        act = bpy.data.actions.get(act_name)
        ad = rig.animation_data or rig.animation_data_create()
        ad.action = act
        try:
            if act.slots: ad.action_slot = act.slots[0]
        except Exception: pass
    else:
        if rig.animation_data: rig.animation_data.action = None
        for pb in rig.pose.bones: pb.matrix_basis.identity()
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    oe = body.evaluated_get(dg)
    me = oe.to_mesh()
    pts = [oe.matrix_world @ v.co for v in me.vertices]
    lo = [min(p[i] for p in pts) for i in range(3)]
    hi = [max(p[i] for p in pts) for i in range(3)]
    oe.to_mesh_clear()
    hip = rig.pose.bones["Hips"]
    print("POSE", act_name, frame, "bbox", [round(x, 2) for x in lo], [round(x, 2) for x in hi],
          "hip head world", tuple(round(x, 3) for x in (rig.matrix_world @ hip.head)))

eval_bbox(0, None)
eval_bbox(1, "Idle")
eval_bbox(31, "Idle")

# pesos no _rootJoint
vg = body.vertex_groups.get("_rootJoint")
print("VGROUP _rootJoint", vg.index if vg else None)
if vg:
    zs = []
    for v in body.data.vertices:
        for g in v.groups:
            if g.group == vg.index and g.weight > 0.001:
                zs.append((round(v.co.z, 2), round(g.weight, 2)))
    print("VERTS _rootJoint", len(zs), "exemplos", zs[:10])

# escala dos ossos rest
for name in ("Hips", "Spine", "LeftUpLeg", "LeftArm"):
    b = rig.data.bones[name]
    print("BONE", name, "scale", tuple(round(x, 3) for x in b.matrix_local.to_scale()),
          "head", tuple(round(x, 2) for x in b.head_local), "tail", tuple(round(x, 2) for x in b.tail_local))
print("FIM")
