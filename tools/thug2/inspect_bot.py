import bpy, os
from mathutils import Vector
ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
SRC = os.path.join(ROOT, "assets", "characters", "bot.fbx")
OUT = os.path.join(ROOT, "renders", "characters", "thug2")
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=SRC, use_anim=False, automatic_bone_orientation=False)
arm = next(o for o in bpy.context.scene.objects if o.type == 'ARMATURE')
meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
print('ARM', arm.name, 'scale', tuple(arm.scale), 'bones', len(arm.data.bones))
for n in ('mixamorig:Hips', 'mixamorig:Spine2', 'mixamorig:Head', 'mixamorig:LeftShoulder',
          'mixamorig:LeftArm', 'mixamorig:LeftForeArm', 'mixamorig:LeftHand',
          'mixamorig:RightArm', 'mixamorig:RightForeArm', 'mixamorig:RightHand',
          'mixamorig:LeftUpLeg', 'mixamorig:LeftLeg', 'mixamorig:LeftFoot',
          'mixamorig:RightUpLeg', 'mixamorig:RightLeg', 'mixamorig:RightFoot'):
    b = arm.data.bones.get(n)
    if b:
        print('BONE', n, 'head', tuple(round(v, 3) for v in b.head_local), 'tail', tuple(round(v, 3) for v in b.tail_local))
for o in meshes:
    print('MESH', o.name, 'verts', len(o.data.vertices), 'scale', tuple(round(v, 5) for v in o.scale), 'loc', tuple(round(v, 3) for v in o.location))
print('actions', [a.name for a in bpy.data.actions])

# render rest front/side
mins = Vector((1e9, 1e9, 1e9)); maxs = Vector((-1e9, -1e9, -1e9))
deps = bpy.context.evaluated_depsgraph_get()
for o in meshes:
    ev = o.evaluated_get(deps); me = ev.to_mesh(); mw = ev.matrix_world
    for v in me.vertices:
        w = mw @ v.co
        for i in range(3):
            mins[i] = min(mins[i], w[i]); maxs[i] = max(maxs[i], w[i])
    ev.to_mesh_clear()
center = (mins + maxs) / 2; size = maxs - mins
print('CAIXA', tuple(round(v, 3) for v in mins), tuple(round(v, 3) for v in maxs), 'tam', tuple(round(v, 3) for v in size))

bpy.ops.mesh.primitive_plane_add(size=6, location=(center.x, center.y, mins.z))
fl = bpy.context.object
fm = bpy.data.materials.new('floor'); fm.use_nodes = True
fb = next(n for n in fm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
fb.inputs['Base Color'].default_value = (.18, .19, .22, 1)
fl.data.materials.append(fm)
world = bpy.data.worlds.new('W'); bpy.context.scene.world = world; world.use_nodes = True
world.node_tree.nodes['Background'].inputs[0].default_value = (.04, .045, .05, 1)
world.node_tree.nodes['Background'].inputs[1].default_value = .7
def area(name, loc, e, c, s):
    d = bpy.data.lights.new(name, 'AREA'); d.energy = e; d.color = c; d.size = s
    o = bpy.data.objects.new(name, d); bpy.context.scene.collection.objects.link(o)
    o.location = loc; o.rotation_euler = (center - o.location).to_track_quat('-Z', 'Y').to_euler()
area('K', center + Vector((2.5, -3.5, 2)), 600, (1, .95, .9), 3)
area('F', center + Vector((-3, -2, 1)), 300, (.7, .8, 1), 4)
camd = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', camd)
bpy.context.scene.collection.objects.link(cam); bpy.context.scene.camera = cam; camd.lens = 60
sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE_NEXT'
sc.render.resolution_x = 600; sc.render.resolution_y = 800; sc.eevee.taa_render_samples = 16
sc.view_settings.view_transform = 'AgX'
dist = max(size.z * 1.6, 3)
for nm, p in {'front': center + Vector((0, -dist, 0)), 'side': center + Vector((dist, 0, 0)),
              'three_quarter': center + Vector((dist * .65, -dist * .75, 0))}.items():
    cam.location = p; cam.rotation_euler = (center - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(OUT, f'bot_rest_{nm}.png')
    bpy.ops.render.render(write_still=True)
    print('RENDER', sc.render.filepath)
