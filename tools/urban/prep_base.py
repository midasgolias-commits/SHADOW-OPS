import bpy, math, os
from mathutils import Vector
ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
BLEND = os.path.join(ROOT, "tools", "urban", "human_base", "human-base-meshes-bundle-v1.4.1", "human_base_meshes_bundle.blend")
OUT = os.path.join(ROOT, "renders", "characters", "urban_black_guy")
bpy.ops.wm.open_mainfile(filepath=BLEND)

body = bpy.data.objects['GEO-body_male_realistic']
print('VERTS base', len(body.data.vertices), 'polys', len(body.data.polygons))
print('MODS', [(m.name, m.type, getattr(m, 'levels', None), getattr(m, 'total_levels', None)) for m in body.modifiers])
print('MATS', [m.name if m else None for m in body.data.materials])
print('UV', [u.name for u in body.data.uv_layers])
print('VGROUPS', len(body.vertex_groups), [g.name for g in body.vertex_groups][:20])

# keep only body + eyes
keep = [o for o in bpy.data.objects if o.name.startswith('GEO-body_male_realistic')]
for o in bpy.data.objects:
    if o.type in {'MESH', 'CURVE', 'ARMATURE', 'EMPTY'}:
        try:
            o.hide_render = o not in keep
            o.hide_set(o not in keep)
        except Exception:
            pass

# apply multires at level 2 for detail (check counts)
for m in list(body.modifiers):
    if m.type == 'MULTIRES':
        m.levels = 2
        m.sculpt_levels = 2
        bpy.context.view_layer.objects.active = body
        bpy.ops.object.modifier_apply(modifier=m.name)
print('VERTS applied', len(body.data.vertices), 'polys', len(body.data.polygons))

# move to origin and scale to 1.85m
bb = [body.matrix_world @ Vector(c) for c in body.bound_box]
cx = (min(v.x for v in bb) + max(v.x for v in bb)) / 2
zmin = min(v.z for v in bb)
body.location = (body.location.x - cx, body.location.y, body.location.z - zmin)
bpy.context.view_layer.update()
bb = [body.matrix_world @ Vector(c) for c in body.bound_box]
h = max(v.z for v in bb) - min(v.z for v in bb)
s = 1.85 / h
body.scale = (s, s, s)
bpy.context.view_layer.objects.active = body
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
bb = [body.matrix_world @ Vector(c) for c in body.bound_box]
print('FINAL dims', tuple(round(v, 3) for v in body.dimensions), 'z', round(min(v.z for v in bb), 3), round(max(v.z for v in bb), 3))
# landmark z heights for build
print('Z head top', max(v.co.z for v in body.data.vertices))
print('X max', max(v.co.x for v in body.data.vertices), 'Y min', min(v.co.y for v in body.data.vertices))

mat = bpy.data.materials.new('skin'); mat.use_nodes = True
p = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
p.inputs['Base Color'].default_value = (0.075, 0.036, 0.020, 1)
p.inputs['Roughness'].default_value = 0.46
p.inputs['Specular IOR Level'].default_value = 0.4
body.data.materials.append(mat)

sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.render.resolution_x = 760; sc.render.resolution_y = 1000
sc.eevee.taa_render_samples = 24
sc.view_settings.view_transform = 'AgX'
sc.world = bpy.data.worlds.new('W'); sc.world.use_nodes = True
bg = sc.world.node_tree.nodes['Background']; bg.inputs[0].default_value = (0.045, 0.047, 0.055, 1); bg.inputs[1].default_value = 0.55
bpy.ops.mesh.primitive_plane_add(size=20)
bpy.ops.object.light_add(type='SUN', location=(0, 0, 6)); sun = bpy.context.object
sun.data.energy = 3.5; sun.rotation_euler = (math.radians(55), 0, math.radians(-30))
bpy.ops.object.light_add(type='AREA', location=(-2.5, -3, 2.2)); fl = bpy.context.object
fl.data.energy = 300; fl.data.size = 3
fl.rotation_euler = (Vector((0, 0, 1.1)) - fl.location).to_track_quat('-Z', 'Y').to_euler()
bpy.ops.object.camera_add(location=(0, -4.2, 1.0)); cam = bpy.context.object
cam.data.lens = 70
cam.rotation_euler = (Vector((0, 0, 0.95)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
sc.camera = cam
sc.render.filepath = os.path.join(OUT, 'base_male_front.png'); bpy.ops.render.render(write_still=True)
cam.location = (3.4, -2.6, 1.1)
cam.rotation_euler = (Vector((0, 0, 0.95)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
sc.render.filepath = os.path.join(OUT, 'base_male_3q.png'); bpy.ops.render.render(write_still=True)
cam.location = (0.55, -0.95, 1.70); cam.data.lens = 85
cam.rotation_euler = (Vector((0, -0.01, 1.66)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
sc.render.filepath = os.path.join(OUT, 'base_male_head.png'); bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'base_male.blend'))
print('DONE')
