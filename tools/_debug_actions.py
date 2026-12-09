import bpy, os
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.abspath("assets/zombies/zombie_b.glb"))
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
meshes = [o for o in bpy.data.objects if o.type == "MESH"]
print("ARM", arm.name, "bones", [b.name for b in arm.pose.bones][:20])
print("MESHES", [m.name for m in meshes])
ad = arm.animation_data
print("current action", ad.action.name if ad and ad.action else None)
acts = sorted(bpy.data.actions, key=lambda a: a.name)
for a in acts:
    if a.name.startswith("CharacterArmature|"): continue
    fr = a.frame_range
    mid = int((fr[0]+fr[1])/2)
    ad.action = a
    try:
        if a.slots: ad.action_slot = a.slots[0]
    except Exception as e: print("slot err", e)
    bpy.context.scene.frame_set(mid)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    heads = {}
    for b in arm.pose.bones:
        if b.name in ("Head","Hips","Torso","Neck","Hand.L","Hand.R","Foot.L","Foot.R"):
            heads[b.name] = round((arm.matrix_world @ b.head).z,2)
    print(f"{a.name:12s} frames {fr[0]:.0f}-{fr[1]:.0f} mid {mid} z {heads}")
