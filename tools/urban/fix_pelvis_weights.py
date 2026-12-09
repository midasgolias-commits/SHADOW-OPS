"""Fix the pelvis/seat weights: the bone-heat solve gave the seat centre too much
UpLeg influence (and an asymmetric left/right split), so the jeans collapse in a crouch.
Blend the pelvis region toward a Hips-dominant, side-correct distribution."""
import bpy, os
from mathutils import Vector

ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
RENDERS = os.path.join(ROOT, "renders", "characters", "urban_black_guy")
bpy.ops.wm.open_mainfile(filepath=os.path.join(RENDERS, "urban_rigged.blend"))
o = bpy.data.objects['urban']
me = o.data
groups = {g.name: g for g in o.vertex_groups}
gname = {g.index: g.name for g in o.vertex_groups}

def smoothstep(a, b, x):
    if b == a:
        return 1.0 if x >= b else 0.0
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)

def clamp(x, a, b):
    return max(a, min(b, x))

count = 0
for v in me.vertices:
    x, z = v.co.x, v.co.z
    if not (0.78 < z < 1.06 and abs(x) < 0.30):
        continue
    t = smoothstep(0.78, 1.02, z)
    c = 1.0 - smoothstep(0.04, 0.20, abs(x))
    hips = min(0.90, 0.15 + 0.55 * t + 0.25 * c)
    spine = 0.15 * smoothstep(0.95, 1.04, z)
    leg = max(0.0, 1.0 - hips - spine)
    left = clamp(0.5 + x / 0.10, 0.0, 1.0)
    target = {
        'mixamorig:Hips': hips,
        'mixamorig:Spine': spine * 0.6,
        'mixamorig:Spine1': spine * 0.4,
        'mixamorig:LeftUpLeg': leg * left,
        'mixamorig:RightUpLeg': leg * (1.0 - left),
    }
    old = {gname[g.group]: g.weight for g in v.groups}
    k = 0.80
    new = {name: w * (1.0 - k) for name, w in old.items()}
    for name, w in target.items():
        new[name] = new.get(name, 0.0) + w * k
    new = {name: w for name, w in new.items() if w > 1e-4}
    s = sum(new.values())
    if s <= 0:
        continue
    for name in set(old) | set(new):
        g = groups.get(name)
        if not g:
            continue
        if name in new:
            g.add([v.index], new[name] / s, 'REPLACE')
        else:
            g.remove([v.index])
    count += 1
print('FIXED', count, 'vertices')

# report sample weights
pts = [('seat center', (0.0, 0.12, 0.92)), ('seat L', (0.09, 0.10, 0.92)),
       ('waist center', (0.0, 0.13, 0.99)), ('waist L', (0.15, 0.0, 0.99)),
       ('belt center', (0.0, 0.15, 1.01)), ('jeans waist center', (0.0, 0.14, 0.99))]
for label, p in pts:
    best = min(me.vertices, key=lambda v: (v.co - Vector(p)).length)
    ws = sorted(((gname[g.group], round(g.weight, 3)) for g in best.groups if g.weight > 0.001), key=lambda t: -t[1])
    print(label, tuple(round(c, 3) for c in best.co), ws)

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(RENDERS, "urban_rigged_fixed.blend"))
print('SAVED')
print('DONE')
