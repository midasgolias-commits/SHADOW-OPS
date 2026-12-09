"""Stage 1: base body from Blender Studio Human Base Meshes (CC0), reshaped to the
reference, arms posed to the Mixamo rest pose, plus buzz cut / beard / brows / eyes.

Run: blender --background --factory-startup --python tools/urban/build_stage1.py
"""
import bpy, bmesh, math, os
from mathutils import Vector, Matrix, Quaternion

ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
BUNDLE = os.path.join(ROOT, "tools", "urban", "human_base", "human-base-meshes-bundle-v1.4.1", "human_base_meshes_bundle.blend")
RENDERS = os.path.join(ROOT, "renders", "characters", "urban_black_guy")
OUT_BLEND = os.path.join(RENDERS, "urban_stage1.blend")
os.makedirs(RENDERS, exist_ok=True)

bpy.ops.wm.open_mainfile(filepath=BUNDLE)
body = bpy.data.objects['GEO-body_male_realistic']
eyeL = bpy.data.objects['GEO-body_male_realistic.eye.L']
eyeR = bpy.data.objects['GEO-body_male_realistic.eye.R']

# keep only the realistic male body + eyes
for o in list(bpy.data.objects):
    if o not in (body, eyeL, eyeR):
        bpy.data.objects.remove(o, do_unlink=True)

# ---- apply multires level 1 -------------------------------------------------
for m in list(body.modifiers):
    if m.type == 'MULTIRES':
        m.levels = 1
        bpy.ops.object.select_all(action='DESELECT')
        body.select_set(True)
        bpy.context.view_layer.objects.active = body
        bpy.ops.object.modifier_apply(modifier=m.name)

# ---- bake object transforms into mesh data ---------------------------------
body.data.transform(body.matrix_world)
body.matrix_world = Matrix.Identity(4)
for e in (eyeL, eyeR):
    e.data.transform(e.matrix_world)
    e.parent = None
    e.matrix_world = Matrix.Identity(4)

# ---- scale/center body (mesh data) -----------------------------------------
me = body.data
xs = [v.co.x for v in me.vertices]; zs = [v.co.z for v in me.vertices]
cx = (min(xs) + max(xs)) / 2
zmin = min(zs)
S = 1.85 / (max(zs) - zmin)
T = Matrix.Translation(Vector((-cx * S, 0, -zmin * S))) @ Matrix.Scale(S, 4)
me.transform(T)
for e in (eyeL, eyeR):
    e.data.transform(T)
xs = [v.co.x for v in me.vertices]; zs = [v.co.z for v in me.vertices]
print('BODY verts', len(me.vertices), 'tris', sum(len(p.vertices) - 2 for p in me.polygons))
print('BODY bbox x', round(min(xs), 3), round(max(xs), 3), 'z', round(min(zs), 3), round(max(zs), 3))

# ---- body / face reshaping -------------------------------------------------
def smoothstep(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)

def bulge(center, radius, offset, only=None):
    c = Vector(center); off = Vector(offset); r2 = radius * radius
    for v in me.vertices:
        if only and not only(v.co):
            continue
        d2 = (v.co - c).length_squared
        if d2 < r2:
            w = (1 - d2 / r2) ** 2
            v.co += off * w

def scale_region(center, radius, factor, axis='x', pivot=0.0, only=None):
    c = Vector(center); r2 = radius * radius
    for v in me.vertices:
        if only and not only(v.co):
            continue
        d2 = (v.co - c).length_squared
        if d2 < r2:
            w = (1 - d2 / r2) ** 2
            k = 1 + (factor - 1) * w
            if axis == 'x':
                v.co.x = pivot + (v.co.x - pivot) * k
            elif axis == 'y':
                v.co.y = pivot + (v.co.y - pivot) * k
            else:
                v.co.z = pivot + (v.co.z - pivot) * k

# shoulders / delts a touch wider and higher
for s in (-1, 1):
    bulge((s * 0.265, -0.005, 1.435), 0.10, (s * 0.014, 0, 0.004))
    bulge((s * 0.19, 0.03, 1.33), 0.09, (s * 0.008, 0, 0))       # lats
    bulge((s * 0.075, -0.128, 1.355), 0.075, (0, -0.010, 0))      # pecs
    bulge((s * 0.13, -0.07, 1.37), 0.10, (s * 0.007, 0, 0))       # chest width
    bulge((s * 0.285, -0.005, 1.34), 0.08, (s * 0.010, -0.004, 0))  # biceps
    bulge((s * 0.36, -0.04, 1.14), 0.07, (s * 0.006, -0.004, 0))    # forearm
    bulge((s * 0.165, 0.0, 1.13), 0.085, (-s * 0.012, 0, 0))      # waist
    bulge((s * 0.065, 0.105, 0.985), 0.09, (0, 0.010, 0))         # glutes
    bulge((s * 0.135, -0.03, 0.72), 0.09, (0, -0.006, 0))         # quads
    bulge((s * 0.13, 0.07, 0.36), 0.07, (0, 0.006, 0))            # calves
# thicker neck
bulge((0, 0.005, 1.57), 0.075, (0, 0.004, 0))
bulge((0, 0.02, 1.54), 0.09, (0, 0.004, 0))
# trapezius
for s in (-1, 1):
    bulge((s * 0.07, 0.03, 1.48), 0.075, (0, 0.004, 0.006))

# --- face -------------------------------------------------------------------
# narrow the jaw progressively toward the chin
for v in me.vertices:
    z = v.co.z
    if 1.60 < z < 1.72 and abs(v.co.x) < 0.115 and v.co.y < 0.02:
        t = smoothstep(1.72, 1.615, z)
        v.co.x *= 1 - 0.075 * t
# angular jaw corners + forward chin
for s in (-1, 1):
    bulge((s * 0.072, -0.045, 1.665), 0.045, (-s * 0.004, 0, -0.002))
    bulge((s * 0.065, -0.085, 1.68), 0.04, (0, 0.006, 0))        # gaunt cheeks
    bulge((s * 0.075, -0.055, 1.725), 0.045, (s * 0.004, -0.004, 0))  # cheekbones
    bulge((s * 0.04, -0.10, 1.755), 0.035, (0, -0.004, 0))       # brow ridge
    bulge((s * 0.025, -0.125, 1.697), 0.028, (s * 0.005, -0.002, 0))  # nose wings
    bulge((s * 0.04, -0.10, 1.712), 0.03, (0, 0.003, 0))         # deep-set eyes
bulge((0, -0.145, 1.695), 0.028, (0, -0.006, 0))                 # nose tip
bulge((0, -0.115, 1.625), 0.032, (0, -0.007, -0.003))            # chin
bulge((0, -0.135, 1.668), 0.030, (0, -0.006, 0.001))            # upper lip
bulge((0, -0.133, 1.655), 0.029, (0, -0.007, 0))                 # lower lip
bulge((0, -0.15, 1.60), 0.03, (0, 0.002, 0))                     # under-chin
bulge((0, -0.105, 1.618), 0.042, (0, -0.009, -0.006))            # stronger chin
for s in (-1, 1):
    bulge((s * 0.072, -0.045, 1.662), 0.035, (0, -0.004, 0))     # jaw corner
    bulge((s * 0.074, -0.078, 1.723), 0.040, (s * 0.005, -0.003, 0))  # cheekbone
    bulge((s * 0.062, -0.098, 1.680), 0.035, (0, 0.005, 0))      # cheek hollow
    bulge((s * 0.080, -0.028, 1.652), 0.028, (0, -0.002, 0))     # mandible edge
# narrow the eye opening a touch (upper lid down, lower lid up)
for s in (-1, 1):
    ex, ey, ez = s * 0.036, -0.132, 1.729
    for v in me.vertices:
        if abs(v.co.x - ex) < 0.018 and abs(v.co.z - ez) < 0.016 and v.co.y < -0.108:
            if v.co.z > ez + 0.004:
                v.co.z -= 0.0016 * smoothstep(0.018, 0.006, abs(v.co.x - ex))
            elif v.co.z < ez - 0.005:
                v.co.z += 0.0010 * smoothstep(0.018, 0.006, abs(v.co.x - ex))
# skull: slightly narrower sides, taller crown
for v in me.vertices:
    if v.co.z > 1.76 and v.co.y > -0.06:
        v.co.x *= 1 - 0.025 * smoothstep(1.76, 1.82, v.co.z)
    if 1.66 < v.co.z < 1.80 and abs(v.co.x) > 0.075:
        v.co.x *= 0.972                                            # temples tighter
    if abs(v.co.x) > 0.078 and 1.675 < v.co.z < 1.785 and -0.035 < v.co.y < 0.06:
        v.co.x = math.copysign(0.078 + (abs(v.co.x) - 0.078) * 0.60, v.co.x)  # ears flatter
    if v.co.z > 1.70 and v.co.y > 0.06:
        v.co.y *= 0.96                                             # flatter back skull

me.update()

# ---- buzz cut + stubble beard mask as vertex colours -----------------------
def smoothstep(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)

def hash01(p):
    n = math.sin(p.x * 127.1 + p.y * 311.7 + p.z * 74.7) * 43758.5453
    return n - math.floor(n)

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
        m *= 0.70 + 0.30 * hash01(p)
    return m

def ellip(p, c, r):
    d = math.sqrt(((p.x - c[0]) / r[0]) ** 2 + ((p.y - c[1]) / r[1]) ** 2 + ((p.z - c[2]) / r[2]) ** 2)
    return 1 - smoothstep(0.70, 1.0, d)

def beard_mask(p):
    if p.y > -0.02:
        return 0.0
    m = 0.0
    m = max(m, ellip(p, (0, -0.158, 1.692), (0.040, 0.018, 0.007)))       # moustache
    m = max(m, ellip(p, (0, -0.152, 1.632), (0.034, 0.022, 0.020)))       # chin
    m = max(m, ellip(p, (0, -0.162, 1.655), (0.012, 0.014, 0.007)))       # soul patch
    for s in (-1, 1):
        m = max(m, ellip(p, (s * 0.062, -0.105, 1.655), (0.030, 0.032, 0.030)) * 0.60)  # jaw strip
        m = max(m, ellip(p, (s * 0.079, -0.040, 1.712), (0.011, 0.030, 0.032)) * 0.55)  # sideburn
    m *= 0.82 + 0.18 * hash01(p)
    return min(1.0, m) * 0.75

def lip_mask(p):
    return ellip(p, (0, -0.162, 1.662), (0.032, 0.016, 0.009))

def nipple_mask(p):
    m = 0.0
    for s in (-1, 1):
        m = max(m, ellip(p, (s * 0.080, -0.164, 1.335), (0.014, 0.012, 0.010)))
    return m

attr = me.color_attributes.new(name='hairmask', type='FLOAT_COLOR', domain='POINT')
for i, v in enumerate(me.vertices):
    h = max(scalp_mask(v.co), beard_mask(v.co))
    l = lip_mask(v.co)
    n = nipple_mask(v.co)
    attr.data[i].color = (h, l, n, 1.0)
print('MASK built')

# ---- pose arms to Mixamo rest pose (manual smooth weights) -------------------
def pose_arms():
    ad = bpy.data.armatures.new('temp_rig')
    rig = bpy.data.objects.new('temp_rig', ad)
    bpy.context.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode='EDIT')
    eb = ad.edit_bones
    root = eb.new('root')
    root.head = (0, 0, 0.95); root.tail = (0, 0, 1.55)
    info = {}
    for s in (-1, 1):
        Sb = Vector((s * 0.190, 0.000, 1.435))
        Eb = Vector((s * 0.300, 0.005, 1.250))
        Wb = Vector((s * 0.400, -0.055, 1.045))
        Ht = Vector((s * 0.440, -0.160, 0.800))
        u = eb.new(f'up{s}'); u.head = Sb; u.tail = Eb; u.parent = root
        f = eb.new(f'fore{s}'); f.head = Eb; f.tail = Wb; f.parent = u; f.use_connect = True
        h = eb.new(f'hand{s}'); h.head = Wb; h.tail = Ht; h.parent = f; h.use_connect = True
        info[s] = (Sb, Eb, Wb, Ht)
    bpy.ops.object.mode_set(mode='OBJECT')

    def seg_dist(p, a, b):
        ab = b - a
        t = max(0.0, min(1.0, (p - a).dot(ab) / max(1e-9, ab.length_squared)))
        return (p - (a + ab * t)).length, t

    groups = {}
    for s in (-1, 1):
        for name in (f'up{s}', f'fore{s}', f'hand{s}'):
            groups[name] = body.vertex_groups.new(name=name)
    groups['root'] = body.vertex_groups.new(name='root')

    for v in me.vertices:
        p = v.co
        best = None
        for s in (-1, 1):
            Sb, Eb, Wb, Ht = info[s]
            if p.x * s < 0.10:
                continue
            for si, (aa, bb) in enumerate(((Sb, Eb), (Eb, Wb), (Wb, Ht))):
                d, t = seg_dist(p, aa, bb)
                if best is None or d < best[0]:
                    best = (d, t, si, s)
        if best is None or best[0] > 0.20:
            groups['root'].add([v.index], 1.0, 'REPLACE')
            continue
        dmin, t, si, s = best
        Sb, Eb, Wb, Ht = info[s]
        du = seg_dist(p, Sb, Eb)[0]
        df = seg_dist(p, Eb, Wb)[0]
        dh = seg_dist(p, Wb, Ht)[0]
        eu = 1.0 / (du + 0.012) ** 3
        ef = 1.0 / (df + 0.012) ** 3
        eh = 1.0 / (dh + 0.012) ** 3
        tot = eu + ef + eh
        wu, wf, wh = eu / tot, ef / tot, eh / tot
        arm = 1.0 - smoothstep(0.030, 0.130, dmin) if si == 0 else 1.0 - smoothstep(0.10, 0.20, dmin)
        w_root = 1.0 - arm
        if wu * arm > 0: groups[f'up{s}'].add([v.index], wu * arm, 'REPLACE')
        if wf * arm > 0: groups[f'fore{s}'].add([v.index], wf * arm, 'REPLACE')
        if wh * arm > 0: groups[f'hand{s}'].add([v.index], wh * arm, 'REPLACE')
        if w_root > 0: groups['root'].add([v.index], w_root, 'REPLACE')
    mod = body.modifiers.new('Armature', 'ARMATURE')
    mod.object = rig

    for s in (-1, 1):
        Sb, Eb, Wb, Ht = info[s]
        St = Vector((s * 0.188, -0.003, 1.444))
        Et = Vector((s * 0.339, -0.030, 1.296))
        Wt = Vector((s * 0.423, -0.179, 1.180))
        Tt = Vector((s * 0.439, -0.335, 1.035))
        R1 = (Eb - Sb).normalized().rotation_difference((Et - St).normalized())
        R2 = (R1 @ (Wb - Eb).normalized()).rotation_difference((Wt - Et).normalized())
        R3 = (R1 @ R2 @ (Ht - Wb).normalized()).rotation_difference((Tt - Wt).normalized())
        print('ARM', s, 'R1 %.1f R2 %.1f R3 %.1f' % (math.degrees(R1.angle), math.degrees(R2.angle), math.degrees(R3.angle)))
        for name, head_rest, head_t, R in (
                (f'up{s}', Sb, St, R1),
                (f'fore{s}', Eb, Et, R1 @ R2),
                (f'hand{s}', Wb, Wt, R1 @ R2 @ R3)):
            pb = rig.pose.bones[name]
            pb.matrix = (Matrix.Translation(head_t) @ R.to_matrix().to_4x4()
                         @ Matrix.Translation(-head_rest) @ pb.bone.matrix_local)
            bpy.context.view_layer.update()

    bpy.ops.object.select_all(action='DESELECT')
    body.select_set(True)
    bpy.context.view_layer.objects.active = body
    for m in list(body.modifiers):
        if m.type == 'ARMATURE':
            bpy.ops.object.modifier_apply(modifier=m.name)
    # relax the armpit crease left by the shoulder rotation
    body.parent = None
    body.matrix_world = Matrix.Identity(4)
    for g in list(body.vertex_groups):
        body.vertex_groups.remove(g)
    bpy.data.objects.remove(rig, do_unlink=True)
    hb = [v.co for v in me.vertices if v.co.x > 0.38 and v.co.z < 1.15]
    print('HAND after x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f' % (
        min(v.x for v in hb), max(v.x for v in hb), min(v.y for v in hb), max(v.y for v in hb),
        min(v.z for v in hb), max(v.z for v in hb)))

pose_arms()
me.update()
# ---- eyeballs: iris + pupil -------------------------------------------------
def make_uv_sphere(name, loc, scale, seg=20, ring=12):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=ring, radius=1.0, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return o

eye_parts = [eyeL, eyeR]
for e, sx in ((eyeL, 1), (eyeR, -1)):
    # recess and shrink the eyeballs a touch so the lids cover them
    for v in e.data.vertices:
        v.co.y += 0.0040
    xs = [v.co.x for v in e.data.vertices]; ys = [v.co.y for v in e.data.vertices]; zs = [v.co.z for v in e.data.vertices]
    ctr = Vector(((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, (min(zs) + max(zs)) / 2))
    r0 = (max(zs) - min(zs)) / 2
    for v in e.data.vertices:
        v.co = ctr + (v.co - ctr) * 0.86
    r = r0 * 0.86
    front = ctr.y - r
    iris = make_uv_sphere('iris', (ctr.x, front + 0.0011, ctr.z), (r * 0.46, r * 0.14, r * 0.46), 20, 12)
    pupil = make_uv_sphere('pupil', (ctr.x, front - 0.0004, ctr.z), (r * 0.20, r * 0.09, r * 0.20), 16, 10)
    eye_parts += [iris, pupil]
    print('EYE center', round(ctr.x, 3), round(ctr.y, 3), round(ctr.z, 3), 'r', round(r, 4))

# ---- hair cap / beard / brows ----------------------------------------------
# buzz cut and stubble are painted through the vertex-colour mask (baked later)
# eyebrows: curves -> mesh
def curve_tube(name, pts, radius, mat, zscale=1.0):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        bp = sp.bezier_points[i]; bp.co = p
        bp.handle_left_type = bp.handle_right_type = 'AUTO'
    cu.bevel_depth = radius; cu.bevel_resolution = 2; cu.resolution_u = 10
    o = bpy.data.objects.new(name, cu)
    bpy.context.collection.objects.link(o)
    bpy.ops.object.select_all(action='DESELECT')
    o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.convert(target='MESH')
    o = bpy.context.object
    o.scale.z = zscale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(mat)
    return o

# materials
def mat_simple(name, color, rough=0.5, metal=0.0, spec=0.5):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    p = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value = (*color, 1)
    p.inputs['Roughness'].default_value = rough
    p.inputs['Metallic'].default_value = metal
    p.inputs['Specular IOR Level'].default_value = spec
    return m

def make_skin():
    m = bpy.data.materials.new('skin')
    m.use_nodes = True
    nt = m.node_tree; nodes = nt.nodes; links = nt.links
    bsdf = next(n for n in nodes if n.type == 'BSDF_PRINCIPLED')
    bsdf.inputs['Roughness'].default_value = 0.44
    bsdf.inputs['Specular IOR Level'].default_value = 0.42
    vc = nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'hairmask'
    sep = nodes.new('ShaderNodeSeparateColor')
    links.new(vc.outputs['Color'], sep.inputs['Color'])
    mix = nodes.new('ShaderNodeMixRGB')
    mix.inputs['Color1'].default_value = (0.042, 0.019, 0.011, 1)
    mix.inputs['Color2'].default_value = (0.028, 0.020, 0.014, 1)
    links.new(sep.outputs['Red'], mix.inputs['Fac'])
    mix2 = nodes.new('ShaderNodeMixRGB')
    mix2.inputs['Color2'].default_value = (0.058, 0.022, 0.016, 1)
    links.new(mix.outputs['Color'], mix2.inputs['Color1'])
    links.new(sep.outputs['Green'], mix2.inputs['Fac'])
    mix3 = nodes.new('ShaderNodeMixRGB')
    mix3.inputs['Color2'].default_value = (0.012, 0.005, 0.004, 1)
    links.new(mix2.outputs['Color'], mix3.inputs['Color1'])
    links.new(sep.outputs['Blue'], mix3.inputs['Fac'])
    # subtle tone variation
    tc = nodes.new('ShaderNodeTexCoord')
    tn = nodes.new('ShaderNodeTexNoise')
    tn.inputs['Scale'].default_value = 9.0
    tn.inputs['Detail'].default_value = 4.0
    links.new(tc.outputs['Object'], tn.inputs['Vector'])
    tr = nodes.new('ShaderNodeMapRange')
    tr.inputs['From Min'].default_value = 0.30
    tr.inputs['From Max'].default_value = 0.70
    tr.inputs['To Min'].default_value = 0.0
    tr.inputs['To Max'].default_value = 0.16
    links.new(tn.outputs['Fac'], tr.inputs['Value'])
    mix4 = nodes.new('ShaderNodeMixRGB')
    mix4.inputs['Color2'].default_value = (0.058, 0.026, 0.016, 1)
    links.new(mix3.outputs['Color'], mix4.inputs['Color1'])
    links.new(tr.outputs['Result'], mix4.inputs['Fac'])
    links.new(mix4.outputs['Color'], bsdf.inputs['Base Color'])
    # pores
    pn = nodes.new('ShaderNodeTexNoise')
    pn.inputs['Scale'].default_value = 230.0
    pn.inputs['Detail'].default_value = 8.0
    pn.inputs['Roughness'].default_value = 0.65
    links.new(tc.outputs['Object'], pn.inputs['Vector'])
    bump = nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.13
    bump.inputs['Distance'].default_value = 0.0015
    links.new(pn.outputs['Fac'], bump.inputs['Height'])
    links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    rmap = nodes.new('ShaderNodeMapRange')
    rmap.inputs['From Min'].default_value = 0.0
    rmap.inputs['From Max'].default_value = 1.0
    rmap.inputs['To Min'].default_value = 0.44
    rmap.inputs['To Max'].default_value = 0.70
    links.new(sep.outputs['Red'], rmap.inputs['Value'])
    links.new(rmap.outputs['Result'], bsdf.inputs['Roughness'])
    return m

skin = make_skin()
hair_m = mat_simple('hair', (0.012, 0.008, 0.006), 0.62, 0.0, 0.3)
eye_w = mat_simple('eye_white', (0.38, 0.34, 0.30), 0.22, 0.0, 0.5)
eye_i = mat_simple('eye_iris', (0.028, 0.013, 0.005), 0.22, 0.0, 0.5)
eye_p = mat_simple('eye_pupil', (0.003, 0.002, 0.002), 0.10, 0.0, 0.5)

body.data.materials.clear(); body.data.materials.append(skin)
for o in (eyeL, eyeR): o.data.materials.clear(); o.data.materials.append(eye_w)
for o in eye_parts[2:4]: o.data.materials.append(eye_i)
for o in eye_parts[4:6]: o.data.materials.append(eye_p)

brows = []
for s in (-1, 1):
    pts = [Vector((s * 0.012, -0.1105, 1.757)), Vector((s * 0.030, -0.1130, 1.766)),
           Vector((s * 0.050, -0.1080, 1.763)), Vector((s * 0.062, -0.0990, 1.754))]
    brows.append(curve_tube(f'brow_{s}', pts, 0.0038, hair_m, 0.55))

# ---- scene / lights / camera ----------------------------------------------
sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE_NEXT'
sc.render.resolution_x = 760; sc.render.resolution_y = 1000
sc.eevee.taa_render_samples = 32
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Medium High Contrast'
sc.world = bpy.data.worlds.new('W'); sc.world.use_nodes = True
bg = sc.world.node_tree.nodes['Background']
bg.inputs[0].default_value = (0.035, 0.037, 0.045, 1); bg.inputs[1].default_value = 0.45

bpy.ops.mesh.primitive_plane_add(size=30)
floor = bpy.context.object
fm = mat_simple('floor', (0.055, 0.055, 0.06), 0.8)
floor.data.materials.append(fm)

def add_light(kind, loc, energy, size=2.0, rot=None):
    bpy.ops.object.light_add(type=kind, location=loc)
    o = bpy.context.object
    o.data.energy = energy
    if kind == 'AREA':
        o.data.size = size
        o.rotation_euler = (Vector((0, 0, 1.15)) - o.location).to_track_quat('-Z', 'Y').to_euler()
    else:
        o.rotation_euler = rot or (math.radians(55), 0, math.radians(-30))
    return o

add_light('SUN', (0, 0, 8), 3.2, rot=(math.radians(52), 0, math.radians(-35)))
add_light('AREA', (-2.6, -3.2, 2.4), 380, 3.2)
add_light('AREA', (2.8, -1.6, 1.9), 120, 2.0)
add_light('AREA', (0.0, 3.4, 2.2), 220, 2.6)

bpy.ops.object.camera_add(location=(0, -4.3, 1.0))
cam = bpy.context.object; cam.data.lens = 70
sc.camera = cam

def render(name, loc, target=(0, 0, 0.95), lens=70):
    cam.location = loc
    cam.data.lens = lens
    cam.rotation_euler = (Vector(target) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(RENDERS, f'wip1_{name}.png')
    bpy.ops.render.render(write_still=True)
    print('RENDER', sc.render.filepath)

render('front', (0, -4.3, 1.0))
if os.environ.get('URBAN_FAST'):
    render('head', (0.45, -1.05, 1.72), (0, -0.02, 1.71), 85)
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    print('DONE stage1 fast'); raise SystemExit

render('3q', (2.9, -3.2, 1.12))
render('side', (4.3, 0, 1.0))
render('back', (0, 4.3, 1.0))
render('head', (0.45, -1.05, 1.72), (0, -0.02, 1.71), 85)
render('head_side', (0.95, -0.55, 1.73), (0, -0.02, 1.71), 85)

bpy.ops.object.select_all(action='DESELECT')
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
print('DONE stage1')











