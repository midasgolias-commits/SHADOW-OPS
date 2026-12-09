"""Build the Urban Black Guy character for SHADOW-OPS (procedural, Blender 4.5).

Stage 1: body + head + hands, proportions matched to bot.fbx Mixamo rig.
Run: blender -b --factory-startup --python build_urban.py -- body
"""
import bpy, bmesh, math, os, sys, json, random
from mathutils import Vector, Matrix, Euler
from math import sin, cos, pi, radians, exp, copysign

ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
BOT = os.path.join(ROOT, "assets", "characters", "bot.fbx")
OUT_BLEND = os.path.join(ROOT, "renders", "characters", "urban_black_guy", "urban_build.blend")
RENDERS = os.path.join(ROOT, "renders", "characters", "urban_black_guy")
os.makedirs(RENDERS, exist_ok=True)
random.seed(7)


# ---------------------------------------------------------------- helpers
def clean():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def link(ob):
    bpy.context.collection.objects.link(ob)
    return ob


def mesh_obj(name, verts, faces):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.validate(verbose=False)
    me.update()
    ob = bpy.data.objects.new(name, me)
    return link(ob)


def recalc(ob):
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode='OBJECT')


def sphere(name, loc, scale, rot=(0, 0, 0), seg=20, rings=14):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=1.0, location=loc)
    ob = bpy.context.object
    ob.name = name
    ob.scale = scale
    ob.rotation_euler = Euler(rot, 'XYZ')
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    return ob


def cyl_between(name, p0, p1, r0, r1, n=14):
    p0 = Vector(p0); p1 = Vector(p1)
    d = p1 - p0
    L = d.length
    bpy.ops.mesh.primitive_cone_add(vertices=n, radius1=r0, radius2=r1, depth=L, location=(p0 + p1) / 2)
    ob = bpy.context.object
    ob.name = name
    ob.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    return ob


def join_objs(objs, name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    ob = bpy.context.object
    ob.name = name
    return ob


def remesh_smooth(ob, voxel, target_tris, smooth_iters=2, smooth_factor=0.5):
    bpy.context.view_layer.objects.active = ob
    m = ob.modifiers.new('Remesh', 'REMESH')
    m.mode = 'VOXEL'
    m.voxel_size = voxel
    m.use_smooth_shade = True
    bpy.ops.object.modifier_apply(modifier=m.name)
    if smooth_iters:
        sm = ob.modifiers.new('Smooth', 'SMOOTH')
        sm.factor = smooth_factor
        sm.iterations = smooth_iters
        bpy.ops.object.modifier_apply(modifier=sm.name)
    ob.data.calc_loop_triangles()
    tris = len(ob.data.loop_triangles)
    if tris > target_tris:
        dm = ob.modifiers.new('Decimate', 'DECIMATE')
        dm.ratio = target_tris / tris
        bpy.ops.object.modifier_apply(modifier=dm.name)
    for p in ob.data.polygons:
        p.use_smooth = True
    ob.data.calc_loop_triangles()
    print('MESH', ob.name, 'verts', len(ob.data.vertices), 'tris', len(ob.data.loop_triangles))
    return ob


def mat_simple(name, color, rough=0.5, metal=0.0, sss=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    bsdf.inputs['Base Color'].default_value = (*color, 1)
    bsdf.inputs['Roughness'].default_value = rough
    bsdf.inputs['Metallic'].default_value = metal
    if sss and 'Subsurface Weight' in bsdf.inputs:
        bsdf.inputs['Subsurface Weight'].default_value = sss
        bsdf.inputs['Subsurface Radius'].default_value = (0.6, 0.25, 0.12)
    return m


# ---------------------------------------------------------------- rig
def import_rig():
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=BOT, use_anim=False, automatic_bone_orientation=False, ignore_leaf_bones=False)
    new = [o for o in bpy.data.objects if o not in before]
    arm = next(o for o in new if o.type == 'ARMATURE')
    # remove the guard mesh/textures, keep only the skeleton
    for o in list(new):
        if o.type == 'MESH':
            bpy.data.objects.remove(o, do_unlink=True)
    for a in list(bpy.data.actions):
        bpy.data.actions.remove(a, do_unlink=True)
    for im in list(bpy.data.images):
        if im.name != 'Render Result':
            try:
                bpy.data.images.remove(im)
            except Exception:
                pass
    # keep the imported transform (scale .01, rot +90) but hide it while we model
    arm.hide_render = True
    arm.hide_viewport = True
    bpy.context.view_layer.update()
    W = arm.matrix_world
    bones = {b.name: (W @ b.head_local, W @ b.tail_local) for b in arm.data.bones}
    print('RIG', arm.name, 'scale', tuple(arm.scale), 'bones', len(bones))
    for k in ('mixamorig:Hips', 'mixamorig:Head', 'mixamorig:LeftArm', 'mixamorig:LeftForeArm',
              'mixamorig:LeftHand', 'mixamorig:LeftUpLeg', 'mixamorig:LeftLeg', 'mixamorig:LeftFoot'):
        print('  ', k, tuple(round(v, 3) for v in bones[k][0]), '->', tuple(round(v, 3) for v in bones[k][1]))
    return arm, bones


# ---------------------------------------------------------------- torso
TORSO = [
    # z, halfwidth, halfdepth, y-center
    (0.975, 0.176, 0.118, 0.012),
    (1.000, 0.172, 0.116, 0.010),
    (1.040, 0.162, 0.108, 0.006),
    (1.080, 0.152, 0.101, 0.002),
    (1.120, 0.150, 0.100, 0.000),
    (1.160, 0.158, 0.105, -0.002),
    (1.200, 0.172, 0.112, -0.004),
    (1.240, 0.190, 0.120, -0.006),
    (1.280, 0.204, 0.127, -0.007),
    (1.320, 0.214, 0.132, -0.007),
    (1.360, 0.214, 0.133, -0.006),
    (1.400, 0.204, 0.126, -0.004),
    (1.440, 0.184, 0.116, -0.001),
    (1.470, 0.150, 0.104, 0.001),
    (1.500, 0.105, 0.092, 0.001),
    (1.530, 0.075, 0.082, -0.003),
    (1.570, 0.064, 0.078, -0.007),
    (1.610, 0.058, 0.075, -0.010),
    (1.645, 0.052, 0.072, -0.012),
]


def torso_ring(z, rx, ry, yc, n=32):
    pts = []
    for i in range(n):
        a = 2 * pi * i / n
        c, s = cos(a), sin(a)
        # superellipse: slightly flat chest/back, round sides
        x = copysign(abs(c) ** (2 / 2.05), c) * rx
        y = copysign(abs(s) ** (2 / 2.05), s) * ry
        if y < 0:
            y *= 1.02  # chest a touch deeper
        pts.append(Vector((x, yc + y, z)))
    return pts


def build_torso():
    rings = [torso_ring(*t) for t in TORSO]
    n = len(rings[0])
    verts = [v for r in rings for v in r]
    faces = []
    for k in range(len(rings) - 1):
        a, b = k * n, (k + 1) * n
        for i in range(n):
            j = (i + 1) % n
            faces.append((a + i, a + j, b + j, b + i))
    faces.append(tuple(range(n - 1, -1, -1)))
    faces.append(tuple(range((len(rings) - 1) * n, len(rings) * n)))
    ob = mesh_obj('torso_src', verts, faces)
    recalc(ob)
    return ob


def build_muscles():
    out = []
    # hips: two masses + lower belly + crotch bridge (avoids a boxy pelvis)
    for sx in (-1, 1):
        out.append(sphere('hip', (sx * 0.095, 0.010, 0.958), (0.105, 0.130, 0.150), (0, 0, 0), 24, 16))
    out.append(sphere('lowbelly', (0, -0.010, 1.005), (0.135, 0.095, 0.085), (0, 0, 0), 20, 14))
    out.append(sphere('crotch', (0, 0.018, 0.900), (0.062, 0.075, 0.070), (0, 0, 0), 20, 12))
    for sx in (-1, 1):
        # pecs: broad, shallow, blended
        out.append(sphere('pec', (sx * 0.064, -0.124, 1.348), (0.078, 0.026, 0.048), (radians(4), 0, radians(-sx * 3)), 20, 12))
        out.append(sphere('abs', (sx * 0.028, -0.126, 1.258), (0.028, 0.008, 0.022), (0, 0, 0), 12, 8))
        out.append(sphere('abs', (sx * 0.028, -0.122, 1.214), (0.028, 0.008, 0.020), (0, 0, 0), 12, 8))
        out.append(sphere('abs', (sx * 0.027, -0.118, 1.172), (0.026, 0.007, 0.019), (0, 0, 0), 12, 8))
        out.append(sphere('oblique', (sx * 0.098, -0.078, 1.185), (0.030, 0.030, 0.060), (0, 0, radians(-sx * 10)), 12, 8))
        out.append(sphere('lat', (sx * 0.150, 0.030, 1.300), (0.055, 0.060, 0.100), (0, 0, 0), 16, 10))
        out.append(sphere('trap', (sx * 0.050, 0.028, 1.470), (0.062, 0.050, 0.038), (0, 0, 0), 14, 10))
        out.append(sphere('glute', (sx * 0.065, 0.105, 0.965), (0.090, 0.060, 0.080), (0, 0, 0), 14, 10))
        out.append(sphere('deltoid', (sx * 0.196, -0.006, 1.443), (0.078, 0.072, 0.080), (0, radians(sx * 15), 0), 20, 12))
    out.append(sphere('ribcage', (0, -0.040, 1.305), (0.132, 0.105, 0.145), (0, 0, 0), 20, 14))
    return out


# ---------------------------------------------------------------- limbs
def limb_points(bones, side):
    L = 'Left' if side > 0 else 'Right'
    sh = bones[f'mixamorig:{L}Arm'][0]
    el = bones[f'mixamorig:{L}ForeArm'][0]
    wr = bones[f'mixamorig:{L}Hand'][0]
    mid1 = sh.lerp(el, 0.45) + Vector((0, -0.004, 0.008))
    mid2 = el.lerp(wr, 0.45) + Vector((0, -0.010, 0.004))
    return [sh.lerp(el, -0.18), sh, mid1, el, mid2, wr]


def tube_along(name, pts, radii, n=18, up=Vector((0, 0, 1))):
    rings = []
    for i, p in enumerate(pts):
        if i == 0:
            t = (pts[1] - pts[0]).normalized()
        elif i == len(pts) - 1:
            t = (pts[-1] - pts[-2]).normalized()
        else:
            t = (pts[i + 1] - pts[i - 1]).normalized()
        side = t.cross(up)
        if side.length < 1e-5:
            side = t.cross(Vector((1, 0, 0)))
        side.normalize()
        nrm = side.cross(t).normalized()
        r = radii[i]
        rx, ry = (r, r) if isinstance(r, (int, float)) else r
        ring = []
        for k in range(n):
            a = 2 * pi * k / n
            ring.append(p + side * (cos(a) * rx) + nrm * (sin(a) * ry))
        rings.append(ring)
    verts = [v for r in rings for v in r]
    faces = []
    for k in range(len(rings) - 1):
        a, b = k * n, (k + 1) * n
        for i in range(n):
            j = (i + 1) % n
            faces.append((a + i, a + j, b + j, b + i))
    faces.append(tuple(range(n - 1, -1, -1)))
    faces.append(tuple(range((len(rings) - 1) * n, len(rings) * n)))
    ob = mesh_obj(name, verts, faces)
    recalc(ob)
    return ob


def build_arm(bones, side):
    L = 'Left' if side > 0 else 'Right'
    pts = limb_points(bones, side)
    radii = [0.078, 0.076, 0.068, 0.052, 0.060, 0.037]
    arm = tube_along(f'arm_{L}', pts, radii, 18)
    parts = [arm]
    sh, el, wr = pts[1], pts[3], pts[5]
    bicep = sh.lerp(el, 0.45)
    fore = el.lerp(wr, 0.45)
    parts.append(sphere('bicep', bicep + Vector((0, -0.014, 0.006)), (0.044, 0.050, 0.065), (0, 0, 0), 16, 10))
    parts.append(sphere('tricep', bicep + Vector((0, 0.020, -0.004)), (0.040, 0.045, 0.066), (0, 0, 0), 16, 10))
    parts.append(sphere('forearm', fore + Vector((0, -0.006, 0)), (0.035, 0.050, 0.058), (0, 0, 0), 16, 10))
    parts.append(sphere('wrist', wr, (0.033, 0.033, 0.035), (0, 0, 0), 14, 10))
    return join_objs(parts, f'arm_src_{L}')


def build_foot(bones, side):
    L = 'Left' if side > 0 else 'Right'
    ank = bones[f'mixamorig:{L}Foot'][0]
    toe = bones[f'mixamorig:{L}Foot'][1]
    fwd = (toe - ank).normalized()
    # simple foot mass under the ankle, hidden by the shoe later
    pts = [ank + Vector((0, 0.02, 0.01)), ank.lerp(toe, 0.35), ank.lerp(toe, 0.75), toe + fwd * 0.03]
    radii = [(0.042, 0.038), (0.048, 0.035), (0.048, 0.030), (0.038, 0.022)]
    return tube_along(f'foot_{L}', pts, radii, 14)


def build_leg(bones, side):
    L = 'Left' if side > 0 else 'Right'
    hip = bones[f'mixamorig:{L}UpLeg'][0]
    knee = bones[f'mixamorig:{L}Leg'][0]
    ank = bones[f'mixamorig:{L}Foot'][0]
    pts = [hip + Vector((0, 0.006, 0.025)), hip.lerp(knee, 0.35), hip.lerp(knee, 0.72), knee,
           knee.lerp(ank, 0.35), knee.lerp(ank, 0.75), ank]
    radii = [0.108, 0.104, 0.086, 0.069, 0.077, 0.056, 0.043]
    leg = tube_along(f'leg_{L}', pts, radii, 18)
    parts = [leg, build_foot(bones, side)]
    parts.append(sphere('quad', hip.lerp(knee, 0.42) + Vector((0, -0.045, 0)), (0.062, 0.045, 0.125), (radians(-4), 0, 0), 16, 12))
    parts.append(sphere('ham', hip.lerp(knee, 0.42) + Vector((0, 0.045, 0)), (0.052, 0.040, 0.110), (0, 0, 0), 14, 10))
    parts.append(sphere('calf', knee.lerp(ank, 0.30) + Vector((0, 0.032, 0)), (0.055, 0.052, 0.095), (0, 0, 0), 16, 10))
    parts.append(sphere('shin', knee.lerp(ank, 0.28) + Vector((0, -0.030, 0)), (0.040, 0.036, 0.090), (0, 0, 0), 14, 10))
    return join_objs(parts, f'leg_src_{L}')


# ---------------------------------------------------------------- hands
def hand_frame(bones, side):
    L = 'Left' if side > 0 else 'Right'
    wr = bones[f'mixamorig:{L}Hand'][0]
    tip = bones[f'mixamorig:{L}Hand'][1]
    fwd = (tip - wr).normalized()
    palm_n = Vector((-1, 0, 0)) if side > 0 else Vector((1, 0, 0))
    palm_n = (palm_n - fwd * palm_n.dot(fwd)).normalized()
    width = fwd.cross(palm_n).normalized()  # roughly down
    return wr, fwd, width, palm_n


def build_hand(bones, side):
    L = 'Left' if side > 0 else 'Right'
    wr, fwd, width, pn = hand_frame(bones, side)
    # palm: loft with rounded rectangular rings from wrist to knuckles
    rings = []
    for t, w, th, off in [(0.0, 0.048, 0.020, 0.0), (0.30, 0.055, 0.021, 0.0),
                          (0.68, 0.053, 0.018, 0.0), (1.0, 0.047, 0.015, 0.0)]:
        c = wr + fwd * (0.098 * t)
        ring = []
        n = 16
        for k in range(n):
            a = 2 * pi * k / n
            ring.append(c + width * (cos(a) * w) + pn * (sin(a) * th))
        rings.append(ring)
    verts = [v for r in rings for v in r]
    faces = []
    n = 16
    for k in range(len(rings) - 1):
        a, b = k * n, (k + 1) * n
        for i in range(n):
            j = (i + 1) % n
            faces.append((a + i, a + j, b + j, b + i))
    faces.append(tuple(range(n - 1, -1, -1)))
    faces.append(tuple(range((len(rings) - 1) * n, len(rings) * n)))
    palm = mesh_obj(f'palm_{L}', verts, faces)
    recalc(palm)
    parts = [palm]
    base = wr + fwd * 0.090
    # four fingers: index top (width negative), pinky bottom
    fingers = [('Index', -0.031, 0.0112), ('Middle', -0.010, 0.0116), ('Ring', 0.011, 0.0112), ('Pinky', 0.032, 0.0098)]
    for fname, woff, rad in fingers:
        b = base + width * woff
        if fname in ('Index',):
            fb = bones.get(f'mixamorig:{L}Hand{fname}1')
            if fb:
                b = fb[0]
        # 3 segments, slight curl toward palm normal
        lens = [0.034, 0.026, 0.021]
        dirs = [fwd, fwd + pn * 0.08, fwd + pn * 0.18]
        cur = b
        for i, (ln, d) in enumerate(zip(lens, dirs)):
            d = d.normalized()
            nxt = cur + d * ln
            parts.append(cyl_between(f'{L}_{fname}{i}', cur, nxt, rad * (1.0 - i * 0.07), rad * (0.96 - i * 0.07), 10))
            parts.append(sphere(f'{L}_{fname}{i}_k', nxt, (rad, rad, rad), (0, 0, 0), 10, 6))
            cur = nxt
    # thumb from actual bones
    tb = bones.get(f'mixamorig:{L}HandThumb1')
    if tb:
        p = tb[0]
        for i in range(1, 5):
            b = bones.get(f'mixamorig:{L}HandThumb{i}')
            if not b:
                continue
            parts.append(cyl_between(f'{L}_thumb{i}', b[0], b[1], 0.0115 - i * 0.0012, 0.0105 - i * 0.0012, 10))
            parts.append(sphere(f'{L}_thumb{i}_k', b[1], (0.011 - i * 0.0012,) * 3, (0, 0, 0), 10, 6))
    return join_objs(parts, f'hand_src_{L}')


# ---------------------------------------------------------------- head
def gauss(v, c, r):
    d = (v - Vector(c)).length
    return exp(-(d / r) ** 2)


def build_head():
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=42, radius=1.0, location=(0, 0, 0))
    ob = bpy.context.object
    ob.name = 'head_src'
    me = ob.data
    C = Vector((0, -0.005, 1.732))
    for v in me.vertices:
        p = v.co.copy()
        x = p.x * 0.078
        y = p.y * 0.102
        z = p.z * 0.125
        w = Vector((x, y, z)) + C
        # jaw taper
        t = max(0.0, min(1.0, (1.708 - w.z) / 0.080))
        w.x *= 1.0 - 0.42 * (t ** 1.25)
        w.y *= 1.0 - 0.12 * t
        w.y -= 0.012 * (t ** 2)          # chin forward
        w.z += 0.003 * t                 # lift chin slightly
        # cheekbones
        s = 1 if w.x >= 0 else -1
        g = gauss(w, (s * 0.060, -0.064, 1.712), 0.038)
        w.x += s * 0.007 * g
        w.y -= 0.005 * g
        # brow ridge
        g = gauss(w, (s * 0.034, -0.082, 1.762), 0.033)
        w.y -= 0.008 * g
        # eye sockets
        g = gauss(w, (s * 0.034, -0.084, 1.745), 0.026)
        w.y += 0.014 * g
        # temples
        g = gauss(w, (s * 0.070, -0.015, 1.782), 0.034)
        w.x -= s * 0.006 * g
        # back of skull rounder
        g = gauss(w, (0, 0.075, 1.760), 0.070)
        w.y += 0.005 * g
        v.co = w
    # nose wedge: bridge -> tip
    nose_pts = [Vector((0, -0.090, 1.772)), Vector((0, -0.101, 1.742)),
                Vector((0, -0.111, 1.716)), Vector((0, -0.113, 1.702))]
    nose_r = [(0.006, 0.008), (0.010, 0.011), (0.014, 0.013), (0.016, 0.009)]
    nose = tube_along('nose_src', nose_pts, nose_r, 14, up=Vector((0, 0, 1)))
    # nostril wings
    wings = [sphere('wing', (sx * 0.017, -0.104, 1.703), (0.010, 0.011, 0.009), (0, 0, 0), 12, 8) for sx in (-1, 1)]
    # ears
    ears = []
    for sx in (-1, 1):
        e = sphere('ear', (sx * 0.078, 0.004, 1.735), (0.010, 0.021, 0.031), (0, 0, radians(sx * 8)), 16, 12)
        ears.append(e)
    # chin pad
    chin = sphere('chin', (0, -0.091, 1.657), (0.025, 0.017, 0.019), (0, 0, 0), 14, 10)
    allp = [ob, nose] + wings + ears + [chin]
    head = join_objs(allp, 'head_src')
    return head


def sphere_cap(name, loc, r, keep='top', thresh=0.0, seg=24, rings=16):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=r, location=loc)
    ob = bpy.context.object
    ob.name = name
    me = ob.data
    bm = bmesh.new()
    bm.from_mesh(me)
    kill = []
    for f in bm.faces:
        z = f.calc_center_median().z
        if (keep == 'top' and z < thresh) or (keep == 'bottom' and z > thresh):
            kill.append(f)
    bmesh.ops.delete(bm, geom=kill, context='FACES')
    bm.to_mesh(me)
    bm.free()
    return ob


def build_face_details():
    skin = bpy.data.materials.get('skin') or mat_simple('skin', (0.075, 0.038, 0.022), 0.52, 0.0, 0.06)
    lid_mat = skin
    hair_mat = bpy.data.materials.get('hair') or mat_simple('hair', (0.018, 0.010, 0.006), 0.85)
    lip_mat = bpy.data.materials.get('lips') or mat_simple('lips', (0.105, 0.040, 0.030), 0.42)
    out = {'eyes': [], 'iris': [], 'pupil': [], 'lids': [], 'brows': [], 'lips': []}
    for sx in (-1, 1):
        c = Vector((sx * 0.0340, -0.0780, 1.7440))
        eye = sphere('eyeball', c, (0.0115, 0.0115, 0.0115), (0, 0, 0), 24, 16)
        iris = sphere('iris', c + Vector((0, -0.0109, 0)), (0.0052, 0.0014, 0.0052), (0, 0, 0), 18, 10)
        pup = sphere('pupil', c + Vector((0, -0.0120, 0)), (0.0024, 0.0009, 0.0024), (0, 0, 0), 14, 8)
        up = sphere_cap('lid_up', c, 0.0128, 'top', 0.0020, 28, 18)
        lo = sphere_cap('lid_low', c, 0.0126, 'bottom', -0.0060, 28, 18)
        for o in (eye, iris, pup, up, lo):
            o.data.materials.append(skin if o in (up, lo) else
                                    (mat_simple('eye_white', (0.52, 0.48, 0.44), 0.18) if o is eye else
                                     (mat_simple('eye_iris', (0.050, 0.020, 0.007), 0.22) if o is iris else
                                      mat_simple('eye_pupil', (0.004, 0.003, 0.002), 0.12))))
        out['eyes'].append(eye); out['iris'].append(iris); out['pupil'].append(pup)
        out['lids'] += [up, lo]
        # eyebrow: beveled curve
        pts = [Vector((sx * 0.010, -0.0975, 1.759)), Vector((sx * 0.030, -0.1025, 1.766)),
               Vector((sx * 0.050, -0.0985, 1.763)), Vector((sx * 0.061, -0.0900, 1.757))]
        cu = bpy.data.curves.new('brow_curve', 'CURVE')
        cu.dimensions = '3D'
        sp = cu.splines.new('BEZIER')
        sp.bezier_points.add(len(pts) - 1)
        for i, p in enumerate(pts):
            bp = sp.bezier_points[i]
            bp.co = p
            bp.handle_left_type = bp.handle_right_type = 'AUTO'
        cu.bevel_depth = 0.0034
        cu.bevel_resolution = 2
        cu.resolution_u = 8
        bro = bpy.data.objects.new('brow', cu)
        link(bro)
        bpy.context.view_layer.objects.active = bro
        bro.select_set(True)
        bpy.ops.object.convert(target='MESH')
        bro = bpy.context.object
        bro.data.materials.append(hair_mat)
        out['brows'].append(bro)
    # lips
    upper = sphere('lip_up', (0, -0.1030, 1.6815), (0.026, 0.0080, 0.0060), (0, 0, 0), 20, 12)
    lower = sphere('lip_low', (0, -0.1020, 1.6695), (0.024, 0.0090, 0.0080), (0, 0, 0), 20, 12)
    upper.data.materials.append(lip_mat); lower.data.materials.append(lip_mat)
    out['lips'] = [upper, lower]
    return out


# ---------------------------------------------------------------- scene
def setup_scene():
    sc = bpy.context.scene
    try:
        sc.render.engine = 'BLENDER_EEVEE_NEXT'
    except TypeError:
        sc.render.engine = 'BLENDER_EEVEE'
    sc.render.resolution_x = 720
    sc.render.resolution_y = 1000
    sc.eevee.taa_render_samples = 32
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Medium High Contrast'
    if sc.world is None:
        sc.world = bpy.data.worlds.new('World')
    sc.world.use_nodes = True
    bg = sc.world.node_tree.nodes.get('Background')
    bg.inputs[0].default_value = (0.04, 0.042, 0.05, 1)
    bg.inputs[1].default_value = 0.35

    bpy.ops.mesh.primitive_plane_add(size=20, location=(0, 0, 0))
    floor = bpy.context.object
    fm = mat_simple('floor_qa', (0.08, 0.08, 0.09), 0.9)
    floor.data.materials.append(fm)

    bpy.ops.object.light_add(type='SUN', location=(0, 0, 6))
    sun = bpy.context.object
    sun.data.energy = 3.5
    sun.rotation_euler = (radians(55), 0, radians(-30))
    bpy.ops.object.light_add(type='AREA', location=(-2.5, -3.0, 2.2))
    fill = bpy.context.object
    fill.data.energy = 220
    fill.data.size = 3.0
    fill.rotation_euler = (Vector((0, 0, 1.1)) - fill.location).to_track_quat('-Z', 'Y').to_euler()
    bpy.ops.object.light_add(type='AREA', location=(3.0, -1.0, 1.8))
    rim = bpy.context.object
    rim.data.energy = 180
    rim.data.size = 2.0
    rim.rotation_euler = (Vector((0, 0, 1.3)) - rim.location).to_track_quat('-Z', 'Y').to_euler()

    bpy.ops.object.camera_add(location=(0, -3.2, 1.15))
    cam = bpy.context.object
    cam.data.lens = 70
    cam.rotation_euler = (Vector((0, 0, 1.05)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = cam
    return cam


def render_views(cam, tag):
    sc = bpy.context.scene
    target = Vector((0, 0, 0.95))
    views = {
        'front': Vector((0, -4.0, 1.05)),
        '3q': Vector((2.7, -3.1, 1.15)),
        'side': Vector((4.0, 0, 1.05)),
        'back': Vector((0, 4.0, 1.05)),
    }
    for name, loc in views.items():
        cam.location = loc
        cam.rotation_euler = (target - loc).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = os.path.join(RENDERS, f'wip_{tag}_{name}.png')
        bpy.ops.render.render(write_still=True)
        print('RENDER', sc.render.filepath)
    # head close-up
    cam.location = Vector((0.55, -1.05, 1.76))
    cam.rotation_euler = (Vector((0, -0.01, 1.74)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(RENDERS, f'wip_{tag}_head.png')
    bpy.ops.render.render(write_still=True)
    print('RENDER', sc.render.filepath)


# ---------------------------------------------------------------- main
def main():
    clean()
    arm, bones = import_rig()
    cam = setup_scene()

    torso = build_torso()
    muscles = build_muscles()
    arms = [build_arm(bones, 1), build_arm(bones, -1)]
    legs = [build_leg(bones, 1), build_leg(bones, -1)]
    hands = [build_hand(bones, 1), build_hand(bones, -1)]
    body = join_objs([torso] + muscles + arms + legs + hands, 'body_src')
    body = remesh_smooth(body, 0.0032, 18000, smooth_iters=3, smooth_factor=0.5)

    skin = mat_simple('skin', (0.072, 0.036, 0.020), 0.52, 0.0, 0.06)
    hair_mat = mat_simple('hair', (0.016, 0.009, 0.005), 0.85)
    lip_mat = mat_simple('lips', (0.105, 0.045, 0.032), 0.42)
    body.data.materials.append(skin)

    head = build_head()
    head = remesh_smooth(head, 0.0019, 9000, smooth_iters=2, smooth_factor=0.4)
    head.data.materials.append(skin)

    face = build_face_details()
    for o in face['brows']:
        o.data.materials.clear(); o.data.materials.append(hair_mat)
    for o in face['lips']:
        o.data.materials.clear(); o.data.materials.append(lip_mat)

    # temp: unparented objects, rig hidden
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    render_views(cam, 'body')
    print('DONE body')


if __name__ == '__main__':
    main()
