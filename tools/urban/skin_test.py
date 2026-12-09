"""Test: skin-modifier humanoid base body."""
import bpy, math, os
from mathutils import Vector

ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
OUT = os.path.join(ROOT, "renders", "characters", "urban_black_guy", "skin_test.png")

bpy.ops.wm.read_factory_settings(use_empty=True)

# graph: (name, pos, (rx,ry))
V = []
E = []
def add(name, p, r):
    V.append((name, Vector(p), r))
    return len(V) - 1
def edge(a, b): E.append((a, b))

pelvis = add('pelvis', (0, 0.0, 0.97), (0.165, 0.115))
sp1 = add('sp1', (0, 0.0, 1.09), (0.150, 0.100))
sp2 = add('sp2', (0, -0.005, 1.22), (0.175, 0.115))
chest = add('chest', (0, -0.005, 1.36), (0.205, 0.130))
neckb = add('neckb', (0, 0.0, 1.50), (0.100, 0.095))
neck = add('neck', (0, -0.005, 1.58), (0.060, 0.062))
headb = add('headb', (0, -0.005, 1.66), (0.075, 0.080))
edge(pelvis, sp1); edge(sp1, sp2); edge(sp2, chest); edge(chest, neckb); edge(neckb, neck); edge(neck, headb)

for s in (-1, 1):
    sh = add('sh', (s * 0.10, 0, 1.48), (0.095, 0.095))
    arm = add('arm', (s * 0.19, 0, 1.44), (0.078, 0.078))
    el = add('el', (s * 0.34, -0.03, 1.295), (0.052, 0.052))
    wr = add('wr', (s * 0.423, -0.179, 1.18), (0.034, 0.034))
    hd = add('hd', (s * 0.437, -0.255, 1.143), (0.048, 0.020))
    edge(chest, sh); edge(sh, arm); edge(arm, el); edge(el, wr); edge(wr, hd)
    hip = add('hip', (s * 0.104, 0, 0.95), (0.105, 0.105))
    kn = add('kn', (s * 0.121, 0.03, 0.516), (0.066, 0.066))
    an = add('an', (s * 0.123, 0.062, 0.118), (0.043, 0.043))
    toe = add('toe', (s * 0.133, -0.10, 0.03), (0.045, 0.030))
    edge(pelvis, hip); edge(hip, kn); edge(kn, an); edge(an, toe)

me = bpy.data.meshes.new('body')
me.from_pydata([v[1] for v in V], E, [])
me.update()
ob = bpy.data.objects.new('body', me)
bpy.context.collection.objects.link(ob)
bpy.context.view_layer.objects.active = ob

sk = ob.modifiers.new('Skin', 'SKIN')
sk.use_smooth_shade = True
sk.branch_smoothing = 0.5
sv = ob.data.skin_vertices[0].data
for i, (n, p, r) in enumerate(V):
    sv[i].radius = r
sv[pelvis].use_root = True

ss = ob.modifiers.new('Subsurf', 'SUBSURF')
ss.levels = 2
ss.render_levels = 2
bpy.ops.object.modifier_apply(modifier=sk.name)
bpy.ops.object.modifier_apply(modifier=ss.name)
for p in ob.data.polygons:
    p.use_smooth = True
print('TRIS', len(ob.data.loop_triangles), 'VERTS', len(ob.data.vertices))

mat = bpy.data.materials.new('skin')
mat.use_nodes = True
b = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
b.inputs['Base Color'].default_value = (0.075, 0.038, 0.022, 1)
b.inputs['Roughness'].default_value = 0.5
ob.data.materials.append(mat)

# scene
sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE_NEXT'
sc.render.resolution_x = 720; sc.render.resolution_y = 1000
sc.eevee.taa_render_samples = 24
sc.view_settings.view_transform = 'AgX'
sc.world = bpy.data.worlds.new('W'); sc.world.use_nodes = True
bg = sc.world.node_tree.nodes['Background']; bg.inputs[0].default_value = (0.04, 0.042, 0.05, 1); bg.inputs[1].default_value = 0.4
bpy.ops.mesh.primitive_plane_add(size=20)
bpy.ops.object.light_add(type='SUN', location=(0, 0, 6)); sun = bpy.context.object
sun.data.energy = 3.5; sun.rotation_euler = (math.radians(55), 0, math.radians(-30))
bpy.ops.object.light_add(type='AREA', location=(-2.5, -3, 2.2)); fl = bpy.context.object
fl.data.energy = 250; fl.data.size = 3; fl.rotation_euler = (Vector((0, 0, 1.1)) - fl.location).to_track_quat('-Z', 'Y').to_euler()
bpy.ops.object.camera_add(location=(0, -4, 1.0)); cam = bpy.context.object
cam.data.lens = 65
cam.rotation_euler = (Vector((0, 0, 0.95)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
sc.camera = cam
sc.render.filepath = OUT
bpy.ops.render.render(write_still=True)
print('RENDER', OUT)
