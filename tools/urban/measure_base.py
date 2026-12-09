import bpy, os, math
from mathutils import Vector
ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
BLEND = os.path.join(ROOT, "tools", "urban", "human_base", "human-base-meshes-bundle-v1.4.1", "human_base_meshes_bundle.blend")
bpy.ops.wm.open_mainfile(filepath=BLEND)
body = bpy.data.objects['GEO-body_male_realistic']
# apply multires level 1
for m in list(body.modifiers):
    if m.type == 'MULTIRES':
        m.levels = 1
        bpy.context.view_layer.objects.active = body
        bpy.ops.object.modifier_apply(modifier=m.name)
bb = [body.matrix_world @ Vector(c) for c in body.bound_box]
cx = (min(v.x for v in bb) + max(v.x for v in bb)) / 2
zmin = min(v.z for v in bb)
body.location = (body.location.x - cx, body.location.y, body.location.z - zmin)
bpy.context.view_layer.update()
bb = [body.matrix_world @ Vector(c) for c in body.bound_box]
s = 1.85 / (max(v.z for v in bb) - min(v.z for v in bb))
body.scale = (s, s, s)
bpy.context.view_layer.objects.active = body
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
print('VERTS', len(body.data.vertices), 'TRIS', sum(len(p.vertices) - 2 for p in body.data.polygons))
co = [v.co.copy() for v in body.data.vertices]
print('BBOX z', round(min(v.z for v in co), 3), round(max(v.z for v in co), 3),
      'x', round(min(v.x for v in co), 3), round(max(v.x for v in co), 3),
      'y', round(min(v.y for v in co), 3), round(max(v.y for v in co), 3))
# cross sections (torso only, exclude arms: |x|<0.35)
for z in [0.90, 0.95, 1.00, 1.05, 1.10, 1.15, 1.20, 1.25, 1.30, 1.35, 1.40, 1.45, 1.48, 1.50, 1.55, 1.60, 1.65, 1.70, 1.75, 1.80, 1.83]:
    sel = [v for v in co if abs(v.z - z) < 0.008 and abs(v.x) < 0.36]
    if not sel:
        continue
    xs = [v.x for v in sel]; ys = [v.y for v in sel]
    print(f'Z {z:.2f} n {len(sel):4d} x {min(xs):+.3f}..{max(xs):+.3f} (w {max(xs)-min(xs):.3f}) y {min(ys):+.3f}..{max(ys):+.3f}')
# arm extents at heights (right side)
for z in [1.42, 1.38, 1.30, 1.20, 1.10]:
    sel = [v for v in co if abs(v.z - z) < 0.01 and v.x > 0.12]
    if sel:
        print(f'ARM z {z:.2f} x {min(v.x for v in sel):+.3f}..{max(v.x for v in sel):+.3f} y {min(v.y for v in sel):+.3f}..{max(v.y for v in sel):+.3f}')
# head landmarks
head = [v for v in co if v.z > 1.56]
print('HEAD verts', len(head), 'x', round(min(v.x for v in head), 3), round(max(v.x for v in head), 3),
      'y', round(min(v.y for v in head), 3), round(max(v.y for v in head), 3))
# eye objects
for o in bpy.data.objects:
    if 'eye' in o.name.lower():
        print('EYEOBJ', o.name, 'parent', o.parent.name if o.parent else None, 'loc', tuple(round(v, 3) for v in o.location),
              'world', tuple(round(v, 3) for v in o.matrix_world.translation), 'dims', tuple(round(v, 3) for v in o.dimensions),
              'verts', len(o.data.vertices) if o.type == 'MESH' else '-', 'mats', [m.name if m else None for m in o.data.materials] if o.type == 'MESH' else '-')
# bone landmark scan of izzy for comparison
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=os.path.join(ROOT, 'assets', 'characters', 'izzy.fbx'), use_anim=False)
arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
print('IZZY arm', arm.name, 'rot', tuple(round(v, 3) for v in arm.rotation_euler), 'scale', tuple(round(v, 3) for v in arm.scale))
for b in arm.data.bones:
    if b.name.split(':')[-1] in ('Hips', 'Spine', 'Spine1', 'Spine2', 'Neck', 'Head', 'HeadTop_End', 'LeftArm', 'LeftForeArm', 'LeftHand', 'RightArm', 'RightForeArm', 'RightHand', 'LeftUpLeg', 'LeftLeg', 'LeftFoot', 'LeftToeBase', 'LeftHandMiddle1', 'LeftHandRing1', 'LeftHandPinky1'):
        h = arm.matrix_world @ b.head_local
        print('IZB', b.name, tuple(round(v, 3) for v in h))
