import bpy, os, math
from mathutils import Vector
ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
BLEND = os.path.join(ROOT, "tools", "urban", "human_base", "human-base-meshes-bundle-v1.4.1", "human_base_meshes_bundle.blend")
bpy.ops.wm.open_mainfile(filepath=BLEND)
body = bpy.data.objects['GEO-body_male_realistic']
for m in list(body.modifiers):
    if m.type == 'MULTIRES':
        m.levels = 1
        bpy.context.view_layer.objects.active = body
        bpy.ops.object.modifier_apply(modifier=m.name)
# bake full world matrix into mesh, reset
me = body.data
me.transform(body.matrix_world)
body.matrix_world.identity()
# scale/center
zs = [v.co.z for v in me.vertices]
s = 1.85 / (max(zs) - min(zs))
for v in me.vertices:
    v.co *= s
zs = [v.co.z for v in me.vertices]
dz = -min(zs)
for v in me.vertices:
    v.co.z += dz
print('VERTS', len(me.vertices), 'TRIS', sum(len(p.vertices) - 2 for p in me.polygons))
# arm cluster: slices, take x>0.14, cluster by x gap
for z in [0.85, 0.90, 0.95, 1.00, 1.05, 1.10, 1.15, 1.20, 1.25, 1.30, 1.35, 1.40, 1.44]:
    sel = [v.co for v in me.vertices if abs(v.co.z - z) < 0.006 and v.co.x > 0.14]
    if not sel:
        continue
    xs = sorted(v.x for v in sel)
    # split at largest gap
    best = 0; gi = -1
    for i in range(len(xs) - 1):
        g = xs[i + 1] - xs[i]
        if g > best:
            best = g; gi = i
    if best > 0.015 and gi > 0:
        arm = [v for v in sel if v.x > xs[gi] + 0.001]
    else:
        arm = [v for v in sel if v.x > 0.22]
    if arm:
        cx = sum(v.x for v in arm) / len(arm); cy = sum(v.y for v in arm) / len(arm)
        print(f'A {z:.2f} cx {cx:.3f} cy {cy:.3f} x {min(v.x for v in arm):.3f}..{max(v.x for v in arm):.3f} y {min(v.y for v in arm):.3f}..{max(v.y for v in arm):.3f} n {len(arm)}')
# hand extremes
hand = [v.co for v in me.vertices if v.co.x > 0.34 and v.co.z < 1.0]
if hand:
    print('HAND x', round(min(v.x for v in hand), 3), round(max(v.x for v in hand), 3),
          'y', round(min(v.y for v in hand), 3), round(max(v.y for v in hand), 3),
          'z', round(min(v.z for v in hand), 3), round(max(v.z for v in hand), 3))
# head width profile
for z in [1.58, 1.62, 1.66, 1.70, 1.74, 1.78, 1.82, 1.85]:
    sel = [v.co for v in me.vertices if abs(v.co.z - z) < 0.006]
    if sel:
        print(f'H {z:.2f} x {min(v.x for v in sel):+.3f}..{max(v.x for v in sel):+.3f} y {min(v.y for v in sel):+.3f}..{max(v.y for v in sel):+.3f} n {len(sel)}')
# eye centers from parented eye objects (world after body transform)
for o in bpy.data.objects:
    if o.name in ('GEO-body_male_realistic.eye.L', 'GEO-body_male_realistic.eye.R'):
        w = body.matrix_world @ o.matrix_world.translation if o.parent is body else o.matrix_world.translation
        # they are parented to body; after baking body matrix, their world = old world * s? easier: use old world coords from before (0.036,-0.133,1.728) scaled
        print('EYE', o.name, 'worldpre', tuple(round(v, 3) for v in (o.matrix_world.translation)))
print('DONE')
