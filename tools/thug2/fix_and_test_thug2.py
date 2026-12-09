"""Corrige os pesos que sobraram (bandana, cadarços, olhos) e testa com as animações reais."""
import bpy, os, math
from collections import defaultdict
from mathutils import Vector
ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
ANIMS = os.path.join(ROOT, "assets", "anims")
bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, "renders", "characters", "thug2", "thug2_rigged2.blend"))
mesh = bpy.data.objects['Thug2']; arm = bpy.data.objects['Armature']
me = mesh.data

# ---- componentes conectados ----
adj = defaultdict(set)
for e in me.edges:
    a, b = e.vertices
    adj[a].add(b); adj[b].add(a)
seen = set(); comps = []
for v in range(len(me.vertices)):
    if v in seen:
        continue
    stack = [v]; comp = []; seen.add(v)
    while stack:
        x = stack.pop(); comp.append(x)
        for y in adj[x]:
            if y not in seen:
                seen.add(y); stack.append(y)
    comps.append(comp)

# ossos deformáveis em coordenadas do mundo
def bone_world(name):
    b = arm.data.bones.get(name)
    return (arm.matrix_world @ b.head_local, arm.matrix_world @ b.tail_local)
bones = [(b.name, *bone_world(b.name)) for b in arm.data.bones if b.use_deform]
def nearest_bone(p):
    best = None
    for name, h, t in bones:
        d = t - h
        L2 = d.length_squared
        u = 0 if L2 < 1e-12 else max(0, min(1, (p - h).dot(d) / L2))
        q = h + d * u
        dist = (p - q).length
        if best is None or dist < best[1]:
            best = (name, dist)
    return best[0]

vg = {g.name: g for g in mesh.vertex_groups}
fixed = 0
for comp in comps:
    if any(sum(g.weight for g in me.vertices[vi].groups) > 1e-6 for vi in comp):
        continue
    pts = [mesh.matrix_world @ me.vertices[vi].co for vi in comp]
    c = sum(pts, Vector()) / len(pts)
    zmin = min(p.z for p in pts); zmax = max(p.z for p in pts)
    if zmin > 1.5:
        bn = 'mixamorig:Head' if c.x ** 2 + c.y ** 2 < .3 ** 2 else nearest_bone(c)
    elif zmax < .3:
        bn = 'mixamorig:LeftFoot' if c.x > 0 else 'mixamorig:RightFoot'
    else:
        bn = nearest_bone(c)
    print('componente', len(comp), 'centro', tuple(round(v, 2) for v in c), '->', bn)
    g = vg.get(bn)
    if g:
        g.add(comp, 1.0, 'REPLACE')
        fixed += len(comp)
print('vertices corrigidos', fixed)
none = sum(1 for v in me.vertices if sum(g.weight for g in v.groups) <= 1e-6)
print('ainda sem peso', none, 'de', len(me.vertices))

# ---- testa animações reais ----
def import_fbx(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=path, use_anim=True, automatic_bone_orientation=False, ignore_leaf_bones=False)
    bpy.context.view_layer.update()
    return [o for o in bpy.data.objects if o not in before]

camd = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', camd)
bpy.context.scene.collection.objects.link(cam); bpy.context.scene.camera = cam; camd.lens = 60
cam.location = Vector((2.5, -3.6, 1.5))
cam.rotation_euler = (Vector((0, 0, 1.0)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE_NEXT'
sc.render.resolution_x = 640; sc.render.resolution_y = 900; sc.eevee.taa_render_samples = 16
sc.view_settings.view_transform = 'AgX'
bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 0, 0))
fl = bpy.context.object
fm = bpy.data.materials.new('f'); fm.use_nodes = True
fb = next(n for n in fm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); fb.inputs['Base Color'].default_value = (.17, .18, .2, 1)
fl.data.materials.append(fm)
w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[1].default_value = .8
def area(name, loc, e, c, s):
    d = bpy.data.lights.new(name, 'AREA'); d.energy = e; d.color = c; d.size = s
    o = bpy.data.objects.new(name, d); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector((0, 0, 1)) - o.location).to_track_quat('-Z', 'Y').to_euler()
area('K', (2.5, -3.5, 2), 800, (1, .95, .9), 3.5)
area('F', (-3, -2, 1), 350, (.7, .8, 1), 4)
area('R', (0, 3.5, 2.5), 600, (1, .9, .8), 3)

for cid, folder, name in [('idle', 'with gun', 'Rifle Idle'), ('run_f', 'with gun', 'Run Forward'),
                          ('fire', 'with gun', 'idle Firing Rifle'), ('crouch_idle', 'crouch with rifle', 'Crouch Idle'),
                          ('jump', 'with gun', 'Rifle Jump Idle')]:
    objs = import_fbx(os.path.join(ANIMS, folder, name + '.fbx'))
    src = next((o for o in objs if o.type == 'ARMATURE'), None)
    act = src.animation_data.action if src and src.animation_data else None
    if not act:
        print('SEM ACAO', cid); continue
    if arm.animation_data is None:
        arm.animation_data_create()
    arm.animation_data.action = act
    try:
        if act.slots:
            arm.animation_data.action_slot = act.slots[0]
    except Exception:
        pass
    f = 9 if cid != 'reload' else 24
    sc.frame_set(f); bpy.context.view_layer.update()
    sc.render.filepath = os.path.join(ROOT, 'renders', 'characters', 'thug2', 'qa_rig', 'fix_' + cid + '.png')
    bpy.ops.render.render(write_still=True)
    print('RENDER', cid)
    arm.animation_data.action = None
    for o in objs:
        bpy.data.objects.remove(o, do_unlink=True)
    try:
        bpy.data.actions.remove(act, do_unlink=True)
    except Exception:
        pass

# limpa QA e salva
for o in list(bpy.data.objects):
    if o.type in {'CAMERA', 'LIGHT'} or (o.type == 'MESH' and o.name.startswith('Plane')):
        bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, 'renders', 'characters', 'thug2', 'thug2_rigged3.blend'))
print('SALVO')
