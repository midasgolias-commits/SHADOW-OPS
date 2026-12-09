"""Stage 3b: project tattoo decals into the skin UV atlas and rebuild PBR materials."""
import bpy, math, os
import numpy as np
from mathutils import Vector

ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
RENDERS = os.path.join(ROOT, "renders", "characters", "urban_black_guy")
OUT = os.path.join(ROOT, "assets", "characters", "urban")

bpy.ops.wm.open_mainfile(filepath=os.path.join(RENDERS, "urban_stage3.blend"))
sc = bpy.context.scene
body = bpy.data.objects['GEO-body_male_realistic']
me = body.data
uvl = me.uv_layers.active.data
print('UV layer', me.uv_layers.active.name)

skin_img = bpy.data.images['skin_basecolor']
W, H = skin_img.size
arr = np.array(skin_img.pixels[:], dtype=np.float32).reshape(H, W, 4)
tat = np.zeros((H, W), dtype=np.float32)

def decal_pixels(path):
    img = bpy.data.images.load(path, check_existing=False)
    w, h = img.size
    px = np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)
    return px, w, h

def uv_for_point(loc, idx):
    poly = me.polygons[idx]
    if len(poly.vertices) != 3:
        return None
    p0, p1, p2 = (me.vertices[i].co for i in poly.vertices)
    q = loc
    v0 = p1 - p0; v1 = p2 - p0; v2 = q - p0
    d00 = v0.dot(v0); d01 = v0.dot(v1); d11 = v1.dot(v1)
    d20 = v2.dot(v0); d21 = v2.dot(v1)
    den = d00 * d11 - d01 * d01
    if abs(den) < 1e-14:
        return None
    bv = (d11 * d20 - d01 * d21) / den
    bw = (d00 * d21 - d01 * d20) / den
    bu = 1.0 - bv - bw
    if min(bu, bv, bw) < -0.15:
        return None
    uvs = [uvl[li].uv for li in poly.loop_indices]
    uv = uvs[0] * bu + uvs[1] * bv + uvs[2] * bw
    return uv

def splat(path, map_fn, alpha_scale, valid=None, name=''):
    px, w, h = decal_pixels(path)
    ys, xs = np.nonzero(px[:, :, 3] > 0.05)
    hits = 0
    for y, x in zip(ys, xs):
        u = float((x + 0.5) / w)
        v = float((y + 0.5) / h)
        P = map_fn(u, v)
        ok, loc, nor, idx = body.closest_point_on_mesh(P)
        if not ok:
            continue
        if valid and not valid(loc, P):
            continue
        uv = uv_for_point(loc, idx)
        if uv is None:
            continue
        tx = int(uv.x * W); ty = int(uv.y * H)
        if not (0 <= tx < W and 0 <= ty < H):
            continue
        a = float(px[y, x, 3]) * alpha_scale
        for dy in (0, 1):
            for dx in (0, 1):
                xx = min(W - 1, max(0, tx + dx)); yy = min(H - 1, max(0, ty + dy))
                if a > tat[yy, xx]:
                    tat[yy, xx] = a
        hits += 1
    print('SPLAT', name, 'hits', hits)

def plane_map(C, T, U, w, h):
    C = Vector(C); T = Vector(T).normalized(); U = Vector(U).normalized()
    return lambda u, v: C + (u - 0.5) * w * T + (v - 0.5) * h * U

# THUG LIFE on the character's right pec (-x)
splat(os.path.join(OUT, 'decal_thug.png'),
      plane_map((-0.088, -0.160, 1.355), (1, 0, 0), (0, 0, 1), 0.160, 0.078),
      0.55, valid=lambda loc, P: -0.21 < loc.x < 0.02 and 1.27 < loc.z < 1.46 and loc.y < -0.09,
      name='thug')
# stars on the left pec (+x)
splat(os.path.join(OUT, 'decal_stars.png'),
      plane_map((0.078, -0.160, 1.372), (1, 0, 0), (0, 0, 1), 0.125, 0.110),
      0.55, valid=lambda loc, P: 0.0 < loc.x < 0.20 and 1.28 < loc.z < 1.47 and loc.y < -0.09,
      name='stars')
# blackletter band on the abdomen
splat(os.path.join(OUT, 'decal_goth.png'),
      plane_map((0.0, -0.158, 1.158), (1, 0, 0), (0, 0, 1), 0.140, 0.055),
      0.55, valid=lambda loc, P: abs(loc.x) < 0.14 and 1.09 < loc.z < 1.22 and loc.y < -0.09,
      name='goth')

# ornamental sleeve on the character's right upper arm (-x)
S = Vector((-0.200, -0.015, 1.445))
E = Vector((-0.385, -0.020, 1.185))
A = (E - S).normalized()
L = (E - S).length
S2 = S - A * 0.015
L2 = L + 0.015
e1 = A.cross(Vector((0, 0, 1)))
if e1.length < 1e-4:
    e1 = A.cross(Vector((0, 1, 0)))
e1.normalize()
e2 = A.cross(e1).normalized()
R = 0.060

def sleeve_map(u, v):
    th = u * math.tau
    return S2 + A * (v * L2) + (math.cos(th) * e1 + math.sin(th) * e2) * R

def sleeve_valid(loc, P):
    rel = loc - S2
    t = rel.dot(A)
    if t < -0.03 or t > L2 + 0.03:
        return False
    radial = (rel - A * t).length
    return radial < 0.105

splat(os.path.join(OUT, 'decal_sleeve.png'), sleeve_map, 0.50,
      valid=sleeve_valid, name='sleeve')

# dilate the tattoo mask a little so it bleeds over UV seams
for _ in range(1):
    tat = np.maximum.reduce([tat, np.roll(tat, 1, 0), np.roll(tat, -1, 0),
                             np.roll(tat, 1, 1), np.roll(tat, -1, 1)])
ink = np.array((0.010, 0.014, 0.022), dtype=np.float32)
arr[:, :, :3] = arr[:, :, :3] * (1.0 - tat[:, :, None]) + ink * tat[:, :, None]
skin_img.pixels = arr.ravel()
skin_img.filepath_raw = os.path.join(OUT, 'skin_basecolor.png')
skin_img.file_format = 'PNG'
skin_img.save()
print('TATTOOS baked into skin_basecolor')

# ---------------------------------------------------------------- rebuild materials
def pbr_material(name, base_path, normal_path, rough_path, normal_strength=0.6):
    m = bpy.data.materials[name]
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); out.location = (600, 0)
    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled'); bsdf.location = (300, 0)
    bsdf.inputs['Metallic'].default_value = 0.0
    bsdf.inputs['Specular IOR Level'].default_value = 0.32
    tex = nt.nodes.new('ShaderNodeTexImage'); tex.location = (-400, 250)
    tex.image = bpy.data.images.load(base_path, check_existing=True)
    nt.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
    tn = nt.nodes.new('ShaderNodeTexImage'); tn.location = (-400, -20)
    tn.image = bpy.data.images.load(normal_path, check_existing=True)
    tn.image.colorspace_settings.name = 'Non-Color'
    nm = nt.nodes.new('ShaderNodeNormalMap'); nm.location = (-80, -20)
    nm.inputs['Strength'].default_value = normal_strength
    nt.links.new(tn.outputs['Color'], nm.inputs['Color'])
    nt.links.new(nm.outputs['Normal'], bsdf.inputs['Normal'])
    tr = nt.nodes.new('ShaderNodeTexImage'); tr.location = (-400, -280)
    tr.image = bpy.data.images.load(rough_path, check_existing=True)
    tr.image.colorspace_settings.name = 'Non-Color'
    nt.links.new(tr.outputs['Color'], bsdf.inputs['Roughness'])
    nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    return m

pbr_material('skin', os.path.join(OUT, 'skin_basecolor.png'),
             os.path.join(OUT, 'skin_normal.png'),
             os.path.join(OUT, 'skin_roughness.png'), 0.25)
pbr_material('denim', os.path.join(OUT, 'denim_basecolor.png'),
             os.path.join(OUT, 'denim_normal.png'),
             os.path.join(OUT, 'denim_roughness.png'), 0.8)

def set_flat(name, color, rough=None, metal=None):
    m = bpy.data.materials.get(name)
    if not m or not m.use_nodes:
        return
    p = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if not p:
        return
    p.inputs['Base Color'].default_value = (*color, 1)
    if rough is not None:
        p.inputs['Roughness'].default_value = rough
    if metal is not None:
        p.inputs['Metallic'].default_value = metal

set_flat('underwear', (0.012, 0.012, 0.014))
set_flat('elastic', (0.006, 0.006, 0.007))
set_flat('sole', (0.034, 0.030, 0.026))
set_flat('buckle_metal', (0.020, 0.018, 0.015), 0.50)
print('MATERIALS rebuilt')

# ---------------------------------------------------------------- QA renders
for ob in sc.objects:
    ob.hide_render = False
    ob.hide_viewport = False
sc.cycles.samples = 48
sc.cycles.use_denoising = True
for name, loc, target, lens in [
    ('texture_front', (0, -4.3, 1.0), (0, 0, 0.95), 70),
    ('texture_3q', (2.9, -3.2, 1.12), (0, 0, 0.95), 70),
    ('texture_back', (0, 4.3, 1.0), (0, 0, 0.95), 70),
    ('texture_torso', (0.28, -1.45, 1.27), (0, -0.06, 1.26), 85),
    ('texture_arm', (-1.05, -0.95, 1.28), (-0.30, -0.02, 1.30), 95),
    ('texture_head', (0.28, -0.85, 1.72), (0, -0.02, 1.70), 85),
    ('texture_lower', (0.35, -1.8, 0.95), (0, -0.02, 0.95), 85),
]:
    cam = sc.camera
    cam.location = loc; cam.data.lens = lens
    cam.rotation_euler = (Vector(target) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(RENDERS, f'wip3_{name}.png')
    bpy.ops.render.render(write_still=True)
    print('RENDER', name)

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(RENDERS, 'urban_stage3.blend'))
print('DONE tattoos')
