import bpy, os
from mathutils import Vector
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC_GLB = os.path.join(ROOT, "assets", "characters", "game", "man_game_anim2.glb")
TGT_BLEND = os.path.join(ROOT, "qa", "accurig", "man_accurig_build.blend")
bpy.ops.wm.open_mainfile(filepath=TGT_BLEND)
tgt = next(o for o in bpy.data.objects if o.type == "ARMATURE")
tgt_names = set(a.name for a in bpy.data.actions)
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=SRC_GLB)
src = next(o for o in bpy.data.objects if o not in before and o.type == "ARMATURE")
print("SRC", src.name, "matrix", [round(v,3) for v in src.matrix_world.to_euler()])
print("ACTIONS", len(bpy.data.actions))
for a in bpy.data.actions:
    if a.name not in tgt_names:
        print("  new action", repr(a.name), "range", tuple(round(v,1) for v in a.frame_range), "slots", [s.name_display for s in a.slots])
ad = src.animation_data
print("ANIM DATA", bool(ad))
if ad:
    print("  action", ad.action.name if ad.action else None, "slot", ad.action_slot.name_display if ad.action_slot else None)
    for tr in ad.nla_tracks:
        print("  NLA", tr.name, "mute", tr.mute, [(s.name, s.action.name if s.action else None, s.mute) for s in tr.strips])
# tenta aplicar idle
for name in ("idle",):
    sact = next((a for a in bpy.data.actions if a.name not in tgt_names and a.name.split(".")[0] == name), None)
    if sact:
        if not ad: ad = src.animation_data_create()
        ad.action = sact
        try:
            if sact.slots: ad.action_slot = sact.slots[0]
        except Exception as e: print("slot err", e)
        for tr in ad.nla_tracks: tr.mute = True
        bpy.context.scene.frame_set(1)
        bpy.context.view_layer.update()
        for bn in ("mixamorig:LeftArm", "mixamorig:LeftHand", "mixamorig:LeftHandIndex1", "mixamorig:LeftUpLeg"):
            pb = src.pose.bones.get(bn)
            if pb:
                W = src.matrix_world
                d = (W @ pb.tail) - (W @ pb.head)
                print("  SRC DIR", bn, [round(v,3) for v in d.normalized()])
        print("  slot now", ad.action_slot.name_display if ad.action_slot else None, "action", ad.action.name)
# target idle frame 1
tact = bpy.data.actions.get("idle")
if not tgt.animation_data: tgt.animation_data_create()
tgt.animation_data.action = tact
try:
    if tact.slots: tgt.animation_data.action_slot = tact.slots[0]
except Exception as e: print("tgtslot", e)
for tr in tgt.animation_data.nla_tracks: tr.mute = True
bpy.context.scene.frame_set(1)
bpy.context.view_layer.update()
for bn in ("mixamorig:LeftArm", "mixamorig:LeftHand", "mixamorig:LeftHandIndex1", "mixamorig:LeftUpLeg"):
    pb = tgt.pose.bones.get(bn)
    if pb:
        W = tgt.matrix_world
        d = (W @ pb.tail) - (W @ pb.head)
        print("  TGT DIR", bn, [round(v,3) for v in d.normalized()])
