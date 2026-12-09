import bpy, os
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.abspath("assets/zombies/zombie_b.glb"))
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
meshes = [o for o in bpy.data.objects if o.type == "MESH"]

def headz(o):
    dg = bpy.context.evaluated_depsgraph_get()
    ae = o.evaluated_get(dg)
    return round((ae.matrix_world @ ae.pose.bones["Head"].head).z, 3)

def test(action_name, frame, method):
    bpy.ops.object.select_all(action="DESELECT")
    arm.select_set(True)
    for m in meshes: m.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.duplicate()
    sel = list(bpy.context.selected_objects)
    da = next(o for o in sel if o.type == "ARMATURE")
    ad = da.animation_data or da.animation_data_create()
    act = next(a for a in bpy.data.actions if a.name == action_name)
    if method == "none":
        ad.action = act
    elif method == "clear":
        ad.action = None
        bpy.context.view_layer.update()
        ad.action = act
    try:
        if act.slots: ad.action_slot = act.slots[0]
    except Exception as e:
        print("slotfail", e)
    bpy.context.scene.frame_set(frame)
    bpy.context.view_layer.update()
    print(f"{method:6s} {action_name:10s} frame {frame} act={ad.action.name if ad.action else None} slot={getattr(ad,'action_slot',None)} headz={headz(da)}")
    for o in sel: bpy.data.objects.remove(o, do_unlink=True)

for meth in ("none", "clear"):
    for name, fr in [("Idle",12),("Walk",16),("Run",8),("Run_Attack",8),("Crawl",20),("Death",17)]:
        test(name, fr, meth)
