"""Test 2: skin base + muscle volumes + remesh."""
import bpy, math, os
from mathutils import Vector

ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
OUT = os.path.join(ROOT, "renders", "characters", "urban_black_guy", "skin_test2.png")

bpy.ops.wm.read_factory_settings(use_empty=True)

V = []; E = []
def add(p, r):
    V.append((Vector(p), r)); return len(V) - 1
def edge(a, b): E.append((a, b))

pelvis = add((0, 0.0, 0.98), (0.170, 0.118))
waist = add((0, 0.0, 1.10), (0.145, 0.100))
ribs = add((0, -0.005, 1.24), (0.175, 0.115))
chest = add((0, -0.005, 1.36), (0.190, 0.125))
neckb = add((0, 0.0, 1.48), (0.110, 0.095))
neck = add((0, -0.005, 1.57), (0.060, 0.062))
headb = add((0, -0.005, 1.65), (0.070, 0.075))
for a, b in [(pelvis, waist), (waist, ribs), (ribs, chest), (chest, neckb), (neckb, neck), (neck, headb)]:
    edge(a, b)

for s in (-1, 1):
    clav = add((s * 0.09, 0, 1.46), (0.085, 0.080))
    delt = add((s * 0.20, 0, 1.445), (0.076, 0.076))
    arm = add((s * 0.245, -0.005, 1.40), (0.072, 0.072))
    el = add((s * 0.339, -0.030, 1.295), (0.050, 0.050))
    wr = add((s * 0.423, -0.179, 1.180), (0.033, 0.033))
    hd = add((s * 0.437, -0.245, 1.147), (0.045, 0.018))
    edge(chest, clav); edge(clav, delt); edge(delt, arm); edge(arm, el); edge(el, wr); edge(wr, hd)
    hip = add((s * 0.105, 0, 0.95), (0.105, 0.105))
    thigh = add((s * 0.112, 0.01, 0.78), (0.088, 0.088))
    kn = add((s * 0.121, 0.031, 0.516), (0.064, 0.064))
    an = add((s * 0.123, 0.062, 0.118), (0.042, 0.042))
    edge(pelvis, hip); edge(hip, thigh); edge(thigh, kn); edge(kn, an)

me = bpy.data.meshes.new('body'); me.from_pydata([v[0] for v in V], E, []); me.update()
ob = bpy.data.objects.new('body', me); bpy.context.collection.objects.link(ob)
bpy.context.view_layer.objects.active = ob
sk = ob.modifiers.new('Skin', 'SKIN'); sk.use_smooth_shade = True; sk.branch_smoothing = 0.6
sv = ob.data.skin_vertices[0].data
for i, (p, r) in enumerate(V): sv[i].radius = r
sv[pelvis].use_root = True
ss = ob.modifiers.new('Subsurf', 'SUBSURF'); ss.levels = 2
bpy.ops.object.modifier_apply(modifier=sk.name)
bpy.ops.object.modifier_apply(modifier=ss.name)
base = ob
print('BASE tris', len(base.data.loop_triangles))

def sph(name, loc, scale, rot=(0,0,0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=14, radius=1, location=loc)
    o = bpy.context.object; o.name = name; o.scale = scale; o.rotation_euler = rot
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    return o

parts = [base]
for s in (-1, 1):
    parts.append(sph('pec', (s*0.064, -0.120, 1.350), (0.080, 0.030, 0.050)))
    parts.append(sph('abs', (s*0.028, -0.120, 1.258), (0.029, 0.010, 0.023)))
    parts.append(sph('abs', (s*0.028, -0.116, 1.214), (0.029, 0.009, 0.021)))
    parts.append(sph('abs', (s*0.027, -0.112, 1.172), (0.027, 0.008, 0.020)))
    parts.append(sph('lat', (s*0.160, 0.020, 1.300), (0.050, 0.055, 0.100)))
    parts.append(sph('delt', (s*0.205, -0.005, 1.445), (0.072, 0.070, 0.078)))
    parts.append(sph('bicep', (s*0.265, -0.030, 1.375), (0.045, 0.048, 0.075), (0, 0, 0)))
    parts.append(sph('tricep', (s*0.265, 0.020, 1.370), (0.040, 0.042, 0.078), (0, 0, 0)))
    parts.append(sph('fore', (s*0.385, -0.100, 1.235), (0.038, 0.050, 0.060)))
    parts.append(sph('glute', (s*0.065, 0.105, 0.965), (0.090, 0.060, 0.080)))
    parts.append(sph('quad', (s*0.112, -0.050, 0.730), (0.060, 0.050, 0.130)))
    parts.append(sph('calf', (s*0.123, 0.085, 0.330), (0.050, 0.050, 0.095)))
parts.append(sph('lowbelly', (0, -0.01, 1.01), (0.135, 0.095, 0.085)))
parts.append(sph('crotch', (0, 0.018, 0.905), (0.060, 0.075, 0.070)))

bpy.ops.object.select_all(action='DESELECT')
for o in parts: o.select_set(True)
bpy.context.view_layer.objects.active = base
bpy.ops.object.join()
body = bpy.context.object; body.name = 'body'
m = body.modifiers.new('Remesh', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = 0.004; m.use_smooth_shade = True
bpy.ops.object.modifier_apply(modifier=m.name)
sm = body.modifiers.new('Smooth', 'SMOOTH'); sm.factor = 0.5; sm.iterations = 2
bpy.ops.object.modifier_apply(modifier=sm.name)
body.data.calc_loop_triangles()
print('REMESH tris', len(body.data.loop_triangles))
if len(body.data.loop_triangles) > 16000:
    dm = body.modifiers.new('Dec', 'DECIMATE'); dm.ratio = 16000 / len(body.data.loop_triangles)
    bpy.ops.object.modifier_apply(modifier=dm.name)
for p in body.data.polygons: p.use_smooth = True
body.data.calc_loop_triangles()
print('FINAL tris', len(body.data.loop_triangles))

mat = bpy.data.materials.new('skin'); mat.use_nodes = True
b = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
b.inputs['Base Color'].default_value = (0.075, 0.038, 0.022, 1); b.inputs['Roughness'].default_value = 0.5
body.data.materials.append(mat)

sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE_NEXT'
sc.render.resolution_x = 720; sc.render.resolution_y = 1000; sc.eevee.taa_render_samples = 24
sc.view_settings.view_transform = 'AgX'
sc.world = bpy.data.worlds.new('W'); sc.world.use_nodes = True
bg = sc.world.node_tree.nodes['Background']; bg.inputs[0].default_value = (0.04, 0.042, 0.05, 1); bg.inputs[1].default_value = 0.4
bpy.ops.mesh.primitive_plane_add(size=20)
bpy.ops.object.light_add(type='SUN', location=(0, 0, 6)); sun = bpy.context.object
sun.data.energy = 3.5; sun.rotation_euler = (math.radians(55), 0, math.radians(-30))
bpy.ops.object.light_add(type='AREA', location=(-2.5, -3, 2.2)); fl = bpy.context.object
fl.data.energy = 250; fl.data.size = 3; fl.rotation_euler = (Vector((0,0,1.1)) - fl.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add(location=(0, -4, 1.0)); cam = bpy.context.object; cam.data.lens = 65
cam.rotation_euler = (Vector((0,0,0.95)) - cam.location).to_track_quat('-Z','Y').to_euler()
sc.camera = cam; sc.render.filepath = OUT
bpy.ops.render.render(write_still=True)
print('RENDER', OUT)
