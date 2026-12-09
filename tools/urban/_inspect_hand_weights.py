import bpy, os
from collections import Counter
ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
RENDERS = os.path.join(ROOT, "renders", "characters", "urban_black_guy")
for fn in ('urban_rigged_final.blend', 'urban_rigged_grip.blend'):
    bpy.ops.wm.open_mainfile(filepath=os.path.join(RENDERS, fn))
    arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
    me = next(o for o in bpy.data.objects if o.type == 'MESH')
    print('FILE', fn, 'pose_position', arm.data.pose_position,
          'action', arm.animation_data.action.name if arm.animation_data and arm.animation_data.action else None)
    for side in ('Left', 'Right'):
        g = me.vertex_groups['mixamorig:' + side + 'Hand'].index
        cnt = Counter()
        mixed = []
        for v in me.data.vertices:
            ws = [(ge.group, ge.weight) for ge in v.groups if ge.weight > 0.001]
            if any(gi == g for gi, w in ws):
                n = len(ws)
                cnt[n] += 1
                if n > 1:
                    mixed.append((v.index, [(me.vertex_groups[gi].name, round(w, 2)) for gi, w in ws]))
        print(side, 'weights_per_vertex', dict(cnt), 'mixed', len(mixed))
        for x in mixed[:6]:
            print('  ', x)
print('DONE')
