import bpy, os
from mathutils import Vector

ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, 'renders', 'characters', 'urban_black_guy', 'urban_stage3.blend'))
before = set(bpy.data.objects)
bpy.ops.import_scene.fbx(filepath=os.path.join(ROOT, 'assets', 'characters', 'bot.fbx'), use_anim=False,
                         automatic_bone_orientation=False, ignore_leaf_bones=False)
bpy.context.view_layer.update()
bot = next(o for o in bpy.data.objects if o not in before and o.type == 'ARMATURE')
body = bpy.data.objects['GEO-body_male_realistic']
hand = bot.data.bones['mixamorig:LeftHand']
M = (bot.matrix_world @ hand.matrix_local).inverted()
pts = []
for v in body.data.vertices:
    p = M @ v.co
    if -8 < p.x < 10 and -3 < p.y < 26 and -8 < p.z < 8:
        pts.append((p.x, p.y, p.z, v.index))
print('PTS', len(pts))
xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; zs = [p[2] for p in pts]
print('x', min(xs), max(xs), 'y', min(ys), max(ys), 'z', min(zs), max(zs))
W = H = 800
x0, x1 = -8, 10
y0, y1 = -3, 26
img = bpy.data.images.new('handmap', width=W, height=H, alpha=False)
buf = [0.02, 0.02, 0.03, 1.0] * (W * H)
def put(ix, iy, col):
    if 0 <= ix < W and 0 <= iy < H:
        k = (iy * W + ix) * 4
        buf[k:k+4] = col
def px(x, y):
    return (int((x - x0) / (x1 - x0) * (W - 1)), int((y1 - y) / (y1 - y0) * (H - 1)))
# grid
for gx in range(-8, 11, 2):
    for iy in range(H):
        put(px(gx, 0)[0], iy, [0.10, 0.10, 0.13, 1])
for gy in range(0, 27, 2):
    for ix in range(W):
        put(ix, px(0, gy)[1], [0.10, 0.10, 0.13, 1])
# points colored by z
for x, y, z, idx in pts:
    c = max(0.0, min(1.0, (z + 8) / 16))
    col = [c, 0.25 + c * 0.4, 1.0 - c, 1]
    cx, cy = px(x, y)
    for dx in range(-2, 3):
        for dy in range(-2, 3):
            put(cx + dx, cy + dy, col)
# ring
rx, ry, rz = 5.09, 22.49, 5.84
cx, cy = px(rx, ry)
for a in range(0, 360, 5):
    import math
    put(int(cx + 6 * math.cos(math.radians(a))), int(cy + 6 * math.sin(math.radians(a))), [1, 0.85, 0, 1])
# izzy finger roots
for n, (ix, iy, iz) in {'I1': (-2.78, 10.07, -0.55), 'M1': (-0.04, 10.2, -0.5), 'R1': (2.82, 8.93, -0.81), 'T1': (-2.12, 2.01, 2.54)}.items():
    cx, cy = px(ix, iy)
    for d in range(-5, 6):
        put(cx + d, cy - 5, [0, 1, 0, 1]); put(cx + d, cy + 5, [0, 1, 0, 1])
        put(cx - 5, cy + d, [0, 1, 0, 1]); put(cx + 5, cy + d, [0, 1, 0, 1])
img.pixels = buf
img.filepath_raw = os.path.join(ROOT, 'renders', 'characters', 'urban_black_guy', 'wip4_hand_map.png')
img.file_format = 'PNG'
img.save()
print('SAVED')
