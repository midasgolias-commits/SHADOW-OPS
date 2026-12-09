"""Stage 2: decimate body, rebuild skin mask, outfit + accessories, QA renders."""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix, Quaternion

ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
RENDERS = os.path.join(ROOT, "renders", "characters", "urban_black_guy")
IN_BLEND = os.path.join(RENDERS, "urban_stage1.blend")
OUT_BLEND = os.path.join(RENDERS, "urban_stage2.blend")

bpy.ops.wm.open_mainfile(filepath=IN_BLEND)
body = bpy.data.objects['GEO-body_male_realistic']
me = body.data
sc = bpy.context.scene

# ------------------------------------------------------------------ decimate
mod = body.modifiers.new('Dec', 'DECIMATE')
mod.decimate_type = 'COLLAPSE'
mod.ratio = 0.23
mod.use_collapse_triangulate = True
bpy.ops.object.select_all(action='DESELECT')
body.select_set(True); bpy.context.view_layer.objects.active = body
bpy.ops.object.modifier_apply(modifier=mod.name)
me = body.data
print('BODY dec verts', len(me.vertices), 'tris', sum(len(p.vertices) - 2 for p in me.polygons))
for p in me.polygons:
    p.use_smooth = True

# decimate separate face pieces
for name in ('GEO-body_male_realistic.eye.L', 'GEO-body_male_realistic.eye.R',
             'iris', 'iris.001', 'pupil', 'pupil.001', 'brow_-1', 'brow_1'):
    ob = bpy.data.objects.get(name)
    if not ob:
        continue
    r = 0.5 if ('iris' in name or 'pupil' in name or 'brow' in name) else 0.35
    d = ob.modifiers.new('dec', 'DECIMATE')
    d.decimate_type = 'COLLAPSE'; d.ratio = r; d.use_collapse_triangulate = True
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True); bpy.context.view_layer.objects.active = ob
    bpy.ops.object.modifier_apply(modifier=d.name)

# ------------------------------------------------------------------ helpers
def smoothstep(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a))) if b != a else (1.0 if x >= b else 0.0)
    return t * t * (3 - 2 * t)

def hash01(p):
    n = math.sin(p.x * 127.1 + p.y * 311.7 + p.z * 74.7) * 43758.5453
    return n - math.floor(n)

def ellip(p, c, r):
    d = math.sqrt(((p.x - c[0]) / r[0]) ** 2 + ((p.y - c[1]) / r[1]) ** 2 + ((p.z - c[2]) / r[2]) ** 2)
    return 1 - smoothstep(0.70, 1.0, d)

def scalp_mask(p):
    if p.z < 1.70:
        return 0.0
    if p.y < -0.02:
        th = 1.797 + 0.022 * (abs(p.x) / 0.085) ** 2
    elif p.y > 0.03:
        th = 1.746
    else:
        t = smoothstep(-0.02, 0.03, p.y)
        th = (1.797 + 0.022 * (abs(p.x) / 0.085) ** 2) * (1 - t) + 1.746 * t
    edge = 0.012
    m = smoothstep(th - edge, th + edge * 0.4, p.z)
    if 0.0 < m < 1.0:
        m *= 0.75 + 0.25 * hash01(p)
    return m

def beard_mask(p):
    if p.y > -0.02:
        return 0.0
    m = 0.0
    m = max(m, ellip(p, (0, -0.158, 1.692), (0.042, 0.020, 0.009)) * 0.90)  # moustache
    m = max(m, ellip(p, (0, -0.152, 1.632), (0.040, 0.026, 0.024)) * 1.0)  # chin
    m = max(m, ellip(p, (0, -0.162, 1.655), (0.014, 0.016, 0.009)) * 0.95)  # soul patch
    for s in (-1, 1):
        m = max(m, ellip(p, (s * 0.064, -0.108, 1.652), (0.034, 0.036, 0.034)) * 0.85)  # jaw strip
        m = max(m, ellip(p, (s * 0.052, -0.130, 1.678), (0.030, 0.024, 0.026)) * 0.55)  # cheek stubble
        m = max(m, ellip(p, (s * 0.079, -0.042, 1.708), (0.012, 0.032, 0.034)) * 0.75)  # sideburn
    m *= 0.86 + 0.14 * hash01(p)
    return min(1.0, m)

def lip_mask(p):
    return ellip(p, (0, -0.162, 1.662), (0.034, 0.017, 0.010))

def nipple_mask(p):
    m = 0.0
    for s in (-1, 1):
        m = max(m, ellip(p, (s * 0.080, -0.164, 1.335), (0.014, 0.012, 0.010)))
    return m

old = me.color_attributes.get('hairmask')
if old:
    me.color_attributes.remove(old)
attr = me.color_attributes.new(name='hairmask', type='FLOAT_COLOR', domain='POINT')
for i, v in enumerate(me.vertices):
    h = max(scalp_mask(v.co), beard_mask(v.co))
    attr.data[i].color = (h, lip_mask(v.co), nipple_mask(v.co), 1.0)
print('MASK rebuilt')

# ------------------------------------------------------------------ skin material
skin = bpy.data.materials.get('skin') or bpy.data.materials.new('skin')
skin.use_nodes = True
nt = skin.node_tree; nt.nodes.clear()
out = nt.nodes.new('ShaderNodeOutputMaterial'); out.location = (900, 0)
bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled'); bsdf.location = (620, 0)
bsdf.inputs['Metallic'].default_value = 0.0
bsdf.inputs['Specular IOR Level'].default_value = 0.30
vc = nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'hairmask'; vc.location = (-600, 200)
sep = nt.nodes.new('ShaderNodeSeparateColor'); sep.location = (-420, 200)
nt.links.new(vc.outputs['Color'], sep.inputs['Color'])
tc = nt.nodes.new('ShaderNodeTexCoord'); tc.location = (-1000, -100)
noise = nt.nodes.new('ShaderNodeTexNoise'); noise.location = (-800, -100)
noise.inputs['Scale'].default_value = 7.0
noise.inputs['Detail'].default_value = 4.0
nt.links.new(tc.outputs['Object'], noise.inputs['Vector'])
mr = nt.nodes.new('ShaderNodeMapRange'); mr.location = (-600, -100)
mr.inputs['From Min'].default_value = 0.30
mr.inputs['From Max'].default_value = 0.70
mr.inputs['To Min'].default_value = 0.0
mr.inputs['To Max'].default_value = 0.55
nt.links.new(noise.outputs['Fac'], mr.inputs['Value'])
mix0 = nt.nodes.new('ShaderNodeMixRGB'); mix0.location = (-350, 0)
mix0.inputs['Color1'].default_value = (0.052, 0.024, 0.014, 1)
mix0.inputs['Color2'].default_value = (0.078, 0.034, 0.019, 1)
nt.links.new(mr.outputs['Result'], mix0.inputs['Fac'])
mix1 = nt.nodes.new('ShaderNodeMixRGB'); mix1.location = (-150, 100)
mix1.inputs['Color2'].default_value = (0.009, 0.007, 0.005, 1)
nt.links.new(mix0.outputs['Color'], mix1.inputs['Color1'])
nt.links.new(sep.outputs['Red'], mix1.inputs['Fac'])
mix2 = nt.nodes.new('ShaderNodeMixRGB'); mix2.location = (60, 100)
mix2.inputs['Color2'].default_value = (0.070, 0.026, 0.019, 1)
nt.links.new(mix1.outputs['Color'], mix2.inputs['Color1'])
nt.links.new(sep.outputs['Green'], mix2.inputs['Fac'])
mix3 = nt.nodes.new('ShaderNodeMixRGB'); mix3.location = (260, 100)
mix3.inputs['Color2'].default_value = (0.012, 0.005, 0.004, 1)
nt.links.new(mix2.outputs['Color'], mix3.inputs['Color1'])
nt.links.new(sep.outputs['Blue'], mix3.inputs['Fac'])
nt.links.new(mix3.outputs['Color'], bsdf.inputs['Base Color'])
rr = nt.nodes.new('ShaderNodeMapRange'); rr.location = (-150, -150)
rr.inputs['From Min'].default_value = 0.0
rr.inputs['From Max'].default_value = 1.0
rr.inputs['To Min'].default_value = 0.58
rr.inputs['To Max'].default_value = 0.76
nt.links.new(sep.outputs['Red'], rr.inputs['Value'])
nt.links.new(rr.outputs['Result'], bsdf.inputs['Roughness'])
pn = nt.nodes.new('ShaderNodeTexNoise'); pn.location = (-600, -400)
pn.inputs['Scale'].default_value = 240.0
pn.inputs['Detail'].default_value = 8.0
pn.inputs['Roughness'].default_value = 0.65
nt.links.new(tc.outputs['Object'], pn.inputs['Vector'])
bump = nt.nodes.new('ShaderNodeBump'); bump.location = (300, -400)
bump.inputs['Strength'].default_value = 0.10
bump.inputs['Distance'].default_value = 0.0012
nt.links.new(pn.outputs['Fac'], bump.inputs['Height'])
nt.links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
print('SKIN material rebuilt')

# eye / brow material tweaks
for ob in bpy.data.objects:
    if ob.type != 'MESH' or not ob.data.materials:
        continue
    n = ob.name.lower()
    m = ob.data.materials[0]
    if not m or not m.use_nodes:
        continue
    p = next((x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'), None)
    if not p:
        continue
    if 'eye' in n and ('eye.l' in n or 'eye.r' in n):
        p.inputs['Base Color'].default_value = (0.26, 0.23, 0.20, 1)
        p.inputs['Roughness'].default_value = 0.38
        p.inputs['Specular IOR Level'].default_value = 0.25
    elif n.startswith('iris'):
        p.inputs['Base Color'].default_value = (0.018, 0.009, 0.004, 1)
        p.inputs['Roughness'].default_value = 0.30
    elif n.startswith('pupil'):
        p.inputs['Base Color'].default_value = (0.002, 0.002, 0.002, 1)
        p.inputs['Roughness'].default_value = 0.25
    elif n.startswith('brow'):
        p.inputs['Base Color'].default_value = (0.006, 0.004, 0.003, 1)
        p.inputs['Roughness'].default_value = 0.75

# recess/scale the eyes slightly
for ob in bpy.data.objects:
    if ob.type != 'MESH':
        continue
    n = ob.name
    if n in ('GEO-body_male_realistic.eye.L', 'GEO-body_male_realistic.eye.R',
             'iris', 'iris.001', 'pupil', 'pupil.001'):
        bb = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
        ctr = sum(bb, Vector()) / 8.0
        piv = ob.matrix_world.inverted() @ ctr
        M = Matrix.Translation(piv) @ Matrix.Scale(0.94, 4) @ Matrix.Translation(-piv) @ Matrix.Translation((0, 0.0022, 0))
        ob.data.transform(M)
# brows were built with a z-scale applied to their position; restore height
for n in ('brow_-1', 'brow_1'):
    ob = bpy.data.objects.get(n)
    if ob:
        ob.data.transform(Matrix.Translation((0, 0, 0.794)))
print('EYES tweaked')

# spread the fingers slightly so the ring reads on the ring finger
for v in me.vertices:
    if v.co.x > 0.38 and v.co.z < 1.07 and v.co.y < -0.18:
        v.co.x = 0.46 + (v.co.x - 0.46) * 1.15

# ------------------------------------------------------------------ outfit helpers
def mat_simple(name, color, rough=0.6, metal=0.0, spec=0.4):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    p = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value = (*color, 1)
    p.inputs['Roughness'].default_value = rough
    p.inputs['Metallic'].default_value = metal
    p.inputs['Specular IOR Level'].default_value = spec
    return m

def mat_denim(name, color, rough=0.84):
    m = mat_simple(name, color, rough, 0.0, 0.3)
    nt = m.node_tree; nodes = nt.nodes; links = nt.links
    bsdf = next(n for n in nodes if n.type == 'BSDF_PRINCIPLED')
    tc = nodes.new('ShaderNodeTexCoord')
    n1 = nodes.new('ShaderNodeTexNoise')
    n1.inputs['Scale'].default_value = 380.0
    n1.inputs['Detail'].default_value = 8.0
    links.new(tc.outputs['Object'], n1.inputs['Vector'])
    bump = nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.28
    bump.inputs['Distance'].default_value = 0.0008
    links.new(n1.outputs['Fac'], bump.inputs['Height'])
    links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    n2 = nodes.new('ShaderNodeTexNoise')
    n2.inputs['Scale'].default_value = 11.0
    n2.inputs['Detail'].default_value = 5.0
    links.new(tc.outputs['Object'], n2.inputs['Vector'])
    mr = nodes.new('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value = 0.32
    mr.inputs['From Max'].default_value = 0.68
    mr.inputs['To Min'].default_value = 0.0
    mr.inputs['To Max'].default_value = 0.35
    links.new(n2.outputs['Fac'], mr.inputs['Value'])
    mix = nodes.new('ShaderNodeMixRGB')
    mix.inputs['Color1'].default_value = (*color, 1)
    mix.inputs['Color2'].default_value = (color[0] * 1.45, color[1] * 1.35, color[2] * 1.22, 1)
    links.new(mr.outputs['Result'], mix.inputs['Fac'])
    links.new(mix.outputs['Color'], bsdf.inputs['Base Color'])
    return m

def shell(name, zmin, zmax, off, mat, solid=0.0, xmax=0.30, bevel=0.0):
    d = body.copy(); d.data = body.data.copy(); d.name = name
    d.data.materials.clear(); d.data.materials.append(mat)
    bpy.context.collection.objects.link(d)
    bm = bmesh.new(); bm.from_mesh(d.data)
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-5, plane_co=(0, 0, zmax),
                           plane_no=(0, 0, 1), clear_outer=True)
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-5, plane_co=(0, 0, zmin),
                           plane_no=(0, 0, 1), clear_inner=True)
    kill = [f for f in bm.faces if abs(f.calc_center_median().x) > xmax]
    bmesh.ops.delete(bm, geom=kill, context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.normal_update()
    for v in bm.verts:
        o = off(v.co) if callable(off) else off
        v.co += v.normal * o
    bm.to_mesh(d.data); bm.free()
    if solid:
        m = d.modifiers.new('Solidify', 'SOLIDIFY'); m.thickness = solid; m.offset = 1.0
        bpy.ops.object.select_all(action='DESELECT')
        d.select_set(True); bpy.context.view_layer.objects.active = d
        bpy.ops.object.modifier_apply(modifier=m.name)
    if bevel:
        m = d.modifiers.new('Bevel', 'BEVEL'); m.width = bevel; m.segments = 2
        bpy.ops.object.modifier_apply(modifier=m.name)
    for p in d.data.polygons:
        p.use_smooth = True
    return d

def surf(a_deg, z, off=0.0):
    a = math.radians(a_deg)
    d = Vector((math.sin(a), -math.cos(a), 0))
    hit, loc, nor, idx = body.ray_cast(Vector((0, 0, z)) + d * 1.0, -d)
    if not hit:
        return None
    return loc + nor * off

def front_pt(x, z, off):
    hit, loc, nor, idx = body.ray_cast(Vector((x, -1.0, z)), Vector((0, 1, 0)))
    return (loc + nor * off) if hit else None

def back_pt(x, z, off):
    hit, loc, nor, idx = body.ray_cast(Vector((x, 1.0, z)), Vector((0, -1, 0)))
    return (loc + nor * off) if hit else None

def stitch(name, pts, mat, radius=0.0013):
    pts = [p for p in pts if p is not None]
    if len(pts) < 2:
        return None
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        sp.points[i].co = (p.x, p.y, p.z, 1)
    ob = bpy.data.objects.new(name, cu); bpy.context.collection.objects.link(ob)
    cu.bevel_depth = radius; cu.bevel_resolution = 0
    ob.data.materials.append(mat)
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True); bpy.context.view_layer.objects.active = ob
    bpy.ops.object.convert(target='MESH')
    return bpy.context.object

def tube_band(name, z0, z1, rx0, ry0, cy0, rx1, ry1, cy1, mat, solid, n=48, bevel=0.0):
    bm = bmesh.new()
    rings = []
    for z, rx, ry, cy in ((z0, rx0, ry0, cy0), (z1, rx1, ry1, cy1)):
        ring = []
        for i in range(n):
            a = i / n * math.tau
            ring.append(bm.verts.new((rx * math.sin(a), cy - ry * math.cos(a), z)))
        rings.append(ring)
    for i in range(n):
        bm.faces.new((rings[0][i], rings[0][(i + 1) % n], rings[1][(i + 1) % n], rings[1][i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me2 = bpy.data.meshes.new(name); bm.to_mesh(me2); bm.free()
    ob = bpy.data.objects.new(name, me2); bpy.context.collection.objects.link(ob)
    ob.data.materials.append(mat)
    m = ob.modifiers.new('Solidify', 'SOLIDIFY'); m.thickness = solid; m.offset = 1.0
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True); bpy.context.view_layer.objects.active = ob
    bpy.ops.object.modifier_apply(modifier=m.name)
    if bevel:
        m = ob.modifiers.new('Bevel', 'BEVEL'); m.width = bevel; m.segments = 2
        bpy.ops.object.modifier_apply(modifier=m.name)
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob

# ------------------------------------------------------------------ materials
denim = mat_denim('denim', (0.028, 0.045, 0.072))
denim_dark = mat_denim('denim_dark', (0.020, 0.032, 0.055))
stitch_m = mat_simple('denim_stitch', (0.062, 0.070, 0.078), 0.80)
leather = mat_simple('leather', (0.030, 0.012, 0.005), 0.54, 0.0, 0.4)
gold = mat_simple('gold', (0.85, 0.52, 0.10), 0.15, 1.0, 0.5)
metal_dark = mat_simple('buckle_metal', (0.035, 0.028, 0.020), 0.45, 1.0, 0.5)
underwear = mat_simple('underwear', (0.028, 0.028, 0.032), 0.90, 0.0, 0.25)
elastic = mat_simple('elastic', (0.018, 0.018, 0.020), 0.80, 0.0, 0.3)
shoe_m = mat_simple('shoe', (0.016, 0.013, 0.011), 0.46, 0.0, 0.45)
sole_m = mat_simple('sole', (0.024, 0.021, 0.018), 0.86, 0.0, 0.3)

# ------------------------------------------------------------------ jeans
_JP = [(1.00, 0.007), (0.95, 0.010), (0.85, 0.015), (0.70, 0.020),
       (0.50, 0.025), (0.30, 0.029), (0.10, 0.031)]
def jeans_off(p):
    z = p.z
    if z >= _JP[0][0]:
        return _JP[0][1]
    for (z0, o0), (z1, o1) in zip(_JP, _JP[1:]):
        if z >= z1:
            t = (z - z1) / (z0 - z1)
            return o1 + (o0 - o1) * t
    return _JP[-1][1]

jeans = shell('jeans', 0.09, 1.000, jeans_off, denim, solid=0.0, xmax=0.30)
# wrinkles + knee/ankle folds
bm = bmesh.new(); bm.from_mesh(jeans.data); bm.normal_update()
for v in bm.verts:
    z = v.co.z
    if 0.10 < z < 0.98:
        a = 0.0022 + 0.0014 * smoothstep(0.98, 0.45, z)
        w = math.sin(z * 95 + 3.0 * math.sin(v.co.x * 22) + 1.6 * math.sin(v.co.y * 17))
        w += 0.55 * math.sin(z * 47 + v.co.x * 38)
        v.co += v.normal * (a * w * 0.5)
        k = math.exp(-((z - 0.50) / 0.05) ** 2)
        v.co += v.normal * (0.0045 * k * math.sin(v.co.x * 75 + 1.0))
        an = math.exp(-((z - 0.17) / 0.045) ** 2)
        v.co += v.normal * (0.0040 * an * math.sin(v.co.x * 95))
        # seat volume so the denim does not shrink-wrap the glutes
        if 0.80 < z < 0.99 and v.co.y > 0.02:
            v.co.y += 0.010 * smoothstep(0.80, 0.95, z) * smoothstep(0.02, 0.09, v.co.y)
# relax the denim so it drapes instead of shrink-wrapping the muscles
bmesh.ops.smooth_vert(bm, verts=list(bm.verts), factor=0.35,
                      use_axis_x=True, use_axis_y=True, use_axis_z=True)
crotch = [v for v in bm.verts if 0.74 < v.co.z < 0.98]
for _ in range(2):
    bmesh.ops.smooth_vert(bm, verts=crotch, factor=0.5,
                          use_axis_x=True, use_axis_y=True, use_axis_z=True)
legs = [v for v in bm.verts if v.co.z < 0.82]
for _ in range(2):
    bmesh.ops.smooth_vert(bm, verts=legs, factor=0.4,
                          use_axis_x=True, use_axis_y=True, use_axis_z=True)
geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-5, plane_co=(0, 0, 0.095),
                       plane_no=(0, 0, 1), clear_inner=True)
geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-5, plane_co=(0, 0, 0.998),
                       plane_no=(0, 0, 1), clear_outer=True)
bm.to_mesh(jeans.data); bm.free()
print('JEANS', len(jeans.data.vertices), sum(len(p.vertices) - 2 for p in jeans.data.polygons))

# fly seam + bartack
stitch('fly', [front_pt(0, z, 0.0215) for z in (0.905, 0.925, 0.950, 0.975, 0.996)], stitch_m)
stitch('fly_bar', [front_pt(x, 0.905, 0.0215) for x in (-0.018, -0.008, 0.008, 0.018)], stitch_m)

# front pockets
for s in (-1, 1):
    pts = []
    for i in range(13):
        t = i / 12
        x = (1 - t) ** 2 * s * 0.140 + 2 * (1 - t) * t * s * 0.152 + t * t * s * 0.075
        z = (1 - t) ** 2 * 0.997 + 2 * (1 - t) * t * 0.958 + t * t * 0.915
        pts.append(front_pt(x, z, 0.0225))
    stitch(f'pocket{s}', pts, stitch_m)
    # back pocket
    pts = []
    for (x, z) in ((0.052, 0.976), (0.048, 0.930), (0.068, 0.906), (0.118, 0.906), (0.136, 0.930), (0.136, 0.976)):
        pts.append(back_pt(s * x, z, 0.0225))
    stitch(f'backpocket{s}', pts, stitch_m)

# coin pocket (character right / -x)
pts = []
for (x, z) in ((-0.118, 0.988), (-0.118, 0.966), (-0.082, 0.966), (-0.072, 0.974)):
    pts.append(front_pt(x, z, 0.0225))
stitch('coin', pts, stitch_m)

# button
bp = front_pt(0, 0.990, 0.023)
if bp:
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.0085, depth=0.004, location=bp)
    btn = bpy.context.object; btn.name = 'jeans_button'
    btn.rotation_euler = (math.radians(90), 0, 0)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    btn.data.materials.append(metal_dark)

# ------------------------------------------------------------------ underwear band
uw = tube_band('underwear', 1.005, 1.056, 0.176, 0.141, -0.012, 0.171, 0.137, -0.016,
               underwear, 0.003, bevel=0.001)
uwb = tube_band('underwear_band', 1.044, 1.056, 0.173, 0.138, -0.015, 0.171, 0.137, -0.016,
                elastic, 0.002, bevel=0.001)

# ------------------------------------------------------------------ belt + buckle + loops
belt = tube_band('belt', 0.995, 1.034, 0.184, 0.149, -0.010, 0.181, 0.147, -0.013,
                 leather, 0.006, bevel=0.0015)
# buckle plate + oval frame + prong
bp = front_pt(0, 1.016, 0.031)
if bp:
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.026, depth=0.005, location=bp)
    plate = bpy.context.object; plate.name = 'buckle_plate'
    plate.rotation_euler = (math.radians(90), 0, 0)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    plate.scale = (1.05, 1.0, 0.72)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    plate.data.materials.append(metal_dark)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.026, minor_radius=0.0035,
                                     major_segments=24, minor_segments=8,
                                     location=(bp.x, bp.y - 0.004, bp.z))
    frame = bpy.context.object; frame.name = 'buckle_frame'
    frame.rotation_euler = (math.radians(90), 0, 0)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    frame.scale = (1.05, 1.0, 0.72)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    frame.data.materials.append(metal_dark)
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.0020, depth=0.046,
                                        location=(bp.x, bp.y - 0.007, bp.z))
    prong = bpy.context.object; prong.name = 'buckle_prong'
    prong.rotation_euler = (0, math.radians(90), 0)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    prong.data.materials.append(metal_dark)
# belt loops
for i, ang in enumerate((22, 78, 138, 222, 282, 338)):
    a = math.radians(ang)
    p = Vector((0.189 * math.sin(a), -0.0125 - 0.153 * math.cos(a), 1.016))
    bpy.ops.mesh.primitive_cube_add(size=1, location=p)
    lp = bpy.context.object; lp.name = f'beltloop{i}'
    lp.scale = (0.008, 0.005, 0.044)
    lp.rotation_euler = (0, 0, a)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    lp.data.materials.append(leather)

# ------------------------------------------------------------------ shoes
SHOE_SECS = [(0.118, 0.030, 0.080), (0.100, 0.045, 0.105), (0.060, 0.050, 0.112),
             (0.010, 0.054, 0.118), (-0.035, 0.058, 0.120), (-0.075, 0.061, 0.106),
             (-0.115, 0.060, 0.086), (-0.150, 0.054, 0.068), (-0.175, 0.044, 0.052),
             (-0.190, 0.028, 0.042), (-0.198, 0.012, 0.036)]
def shoe_loft(name, cx, mat, sole=False):
    secs = SHOE_SECS
    zb = 0.024
    if sole:
        secs = [((y + 0.006) if y > 0 else (y - 0.006), hw + 0.004, 0.031)
                for y, hw, zt in SHOE_SECS]
        zb = 0.002
    bm = bmesh.new(); rings = []; n = 20
    for y, hw, zt in secs:
        zc = (zb + zt) / 2; hh = (zt - zb) / 2
        ring = []
        for i in range(n):
            a = i / n * math.tau
            ca, sa = math.cos(a), math.sin(a)
            x = cx + hw * math.copysign(abs(ca) ** 0.62, ca)
            if sole:
                z = zc + hh * math.copysign(abs(sa) ** (0.30 if sa < 0 else 0.80), sa)
            else:
                z = zc + hh * math.copysign(abs(sa) ** 0.85, sa)
            ring.append(bm.verts.new((x, y, z)))
        rings.append(ring)
    for j in range(len(rings) - 1):
        for i in range(n):
            bm.faces.new((rings[j][i], rings[j][(i + 1) % n],
                          rings[j + 1][(i + 1) % n], rings[j + 1][i]))
    for ring in (rings[0], rings[-1]):
        c = sum((v.co for v in ring), Vector()) / n
        cv = bm.verts.new(c)
        for i in range(n):
            bm.faces.new((ring[i], ring[(i + 1) % n], cv))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me2 = bpy.data.meshes.new(name); bm.to_mesh(me2); bm.free()
    ob = bpy.data.objects.new(name, me2); bpy.context.collection.objects.link(ob)
    ob.data.materials.append(mat)
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob

# shrink the hidden bare feet inside the shoes
for v in me.vertices:
    if v.co.z < 0.14:
        s = 1 if v.co.x >= 0 else -1
        c = Vector((s * 0.2275, -0.0165, 0.05))
        v.co = c + (v.co - c) * 0.90
for s in (-1, 1):
    shoe_loft(f'shoe{s}', s * 0.2275, shoe_m)
    shoe_loft(f'sole{s}', s * 0.2275, sole_m, sole=True)

# ------------------------------------------------------------------ chain
def catmull(pts, t):
    n = len(pts)
    i = int(t * n) % n
    u = t * n - int(t * n)
    p0 = pts[(i - 1) % n]; p1 = pts[i]; p2 = pts[(i + 1) % n]; p3 = pts[(i + 2) % n]
    u2 = u * u; u3 = u2 * u
    return 0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u2 + (-p0 + 3 * p1 - 3 * p2 + p3) * u3)

raw = [(0.000, -0.138, 1.372), (0.038, -0.140, 1.392), (0.075, -0.115, 1.435),
       (0.105, -0.070, 1.490), (0.105, -0.020, 1.520), (0.055, 0.070, 1.542),
       (0.000, 0.065, 1.544), (-0.055, 0.070, 1.542), (-0.105, -0.020, 1.520),
       (-0.105, -0.070, 1.490), (-0.075, -0.115, 1.435), (-0.038, -0.140, 1.392)]
cps = []
for p in raw:
    ok, loc, nor, idx = body.closest_point_on_mesh(Vector(p))
    cps.append((loc + nor * 0.007) if ok else Vector(p))
samples = [catmull(cps, i / 700) for i in range(700)]
arc = [0.0]
for i in range(1, len(samples)):
    arc.append(arc[-1] + (samples[i] - samples[i - 1]).length)
total = arc[-1]
N = 38
for k in range(N):
    target = total * k / N
    j = 0
    while j < len(arc) - 1 and arc[j + 1] < target:
        j += 1
    t = (target - arc[j]) / max(1e-9, arc[j + 1] - arc[j])
    pos = samples[j].lerp(samples[j + 1], t)
    tan = (samples[j + 1] - samples[j]).normalized()
    n = tan.cross(Vector((0, 0, 1)))
    if n.length < 1e-4:
        n = tan.cross(Vector((0, 1, 0)))
    n.normalize()
    if k % 2:
        n = tan.cross(n).normalized()
    bpy.ops.mesh.primitive_torus_add(major_radius=0.0076, minor_radius=0.0022,
                                     major_segments=8, minor_segments=4, location=pos)
    o = bpy.context.object; o.name = f'chain{k}'
    y = n.cross(tan).normalized()
    rot = Matrix((tan, y, n)).transposed().to_4x4()
    o.matrix_world = Matrix.Translation(pos) @ rot @ Matrix.Diagonal((1.55, 1.0, 1.0, 1.0))
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    o.data.materials.append(gold)
print('CHAIN', total)

# ------------------------------------------------------------------ ring (left ring finger)
fdir = Vector((0.202, -0.723, -0.661)).normalized()
bpy.ops.mesh.primitive_torus_add(major_radius=0.0105, minor_radius=0.0022,
                                 major_segments=16, minor_segments=6,
                                 location=(0.489, -0.344, 1.022))
ring = bpy.context.object; ring.name = 'ring'
ring.rotation_euler = fdir.to_track_quat('Z', 'Y').to_euler()
bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
ring.data.materials.append(gold)

# ------------------------------------------------------------------ render
for name, loc, target, lens in [
    ('outfit_front', (0, -4.3, 1.0), (0, 0, 0.95), 70),
    ('outfit_3q', (2.9, -3.2, 1.12), (0, 0, 0.95), 70),
    ('outfit_side', (4.3, 0, 1.0), (0, 0, 0.95), 70),
    ('outfit_back', (0, 4.3, 1.0), (0, 0, 0.95), 70),
    ('outfit_upper', (0.5, -2.0, 1.30), (0, -0.02, 1.30), 85),
    ('outfit_lower', (0.35, -1.8, 0.95), (0, -0.02, 0.95), 85),
    ('outfit_hand', (0.95, -1.05, 1.05), (0.46, -0.28, 1.05), 100),
    ('outfit_head', (0.28, -0.85, 1.72), (0, -0.02, 1.70), 85),
]:
    cam = sc.camera
    cam.location = loc; cam.data.lens = lens
    cam.rotation_euler = (Vector(target) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(RENDERS, f'wip2_{name}.png')
    bpy.ops.render.render(write_still=True)
    print('RENDER', name)

bpy.ops.object.select_all(action='DESELECT')
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
print('DONE stage2')


