import bpy, os
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.abspath("assets/zombies/zombie_b.glb"))
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
ad = arm.animation_data or arm.animation_data_create()
def z(name, frame):
    a = next(x for x in bpy.data.actions if x.name == name)
    ad.action = a
    if a.slots: ad.action_slot = a.slots[0]
    bpy.context.scene.frame_set(frame)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    ae = arm.evaluated_get(dg)
    return round((ae.matrix_world @ ae.pose.bones["Head"].head).z, 3)
for name in ("Idle", "Walk", "Crawl", "Death"):
    print(name, [z(name, f) for f in range(0, 25, 4)])
