"""Inspeciona os blends assados dos três personagens: rig, ações e tracks de NLA."""
import bpy, os

ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
BLENDS = {
    "soldier": os.path.join(ROOT, "renders", "characters", "soldier_baked.blend"),
    "military": os.path.join(ROOT, "renders", "characters", "military", "military_baked.blend"),
    "thug2": os.path.join(ROOT, "renders", "characters", "thug2", "thug2_baked.blend"),
}
for tag, path in BLENDS.items():
    print("====", tag, path, os.path.exists(path))
    if not os.path.exists(path):
        continue
    bpy.ops.wm.open_mainfile(filepath=path)
    for o in bpy.data.objects:
        if o.type in {'ARMATURE', 'MESH'}:
            print("OBJ", o.type, o.name, "parent", o.parent.name if o.parent else None,
                  "scale", tuple(round(v, 4) for v in o.scale))
            if o.type == 'ARMATURE':
                print("  bones", len(o.data.bones), [b.name for b in o.data.bones][:6])
                print("  action", o.animation_data.action.name if o.animation_data and o.animation_data.action else None,
                      "nla", len(o.animation_data.nla_tracks) if o.animation_data else 0)
    acts = sorted(a.name for a in bpy.data.actions)
    print("ACOES", len(acts), "throw?", 'throw' in acts)
    print(acts)
