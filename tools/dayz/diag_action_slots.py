import bpy, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TGT_BLEND = os.path.join(ROOT, "qa", "accurig", "man_accurig_build.blend")
bpy.ops.wm.open_mainfile(filepath=TGT_BLEND)
tgt = next(o for o in bpy.data.objects if o.type == "ARMATURE")
ad = tgt.animation_data
print("SAVED action", ad.action.name if ad and ad.action else None)
print("SAVED slot", ad.action_slot.name_display if ad and ad.action_slot else None,
      "handle", ad.action_slot.handle if ad and ad.action_slot else None)
for name in ("idle", "fire", "walk_f", "turn_l"):
    a = bpy.data.actions.get(name)
    print("\n==", name, "users", a.users, "slots", len(a.slots), "layers", len(a.layers))
    for s in a.slots:
        print("   slot", repr(s.name_display), "handle", s.handle, "target", s.target_id_type, "users", s.users)
    for layer in a.layers:
        for strip in layer.strips:
            for cb in strip.channelbags:
                print("   channelbag slot", repr(cb.slot.name_display), "handle", cb.slot.handle, "fcurves", len(cb.fcurves))
    # compat: action.fcurves
    print("   action.fcurves", len(a.fcurves))
