import bpy, math, os
from mathutils import Vector
ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
BLEND = os.path.join(ROOT, "tools", "urban", "human_base", "human-base-meshes-bundle-v1.4.1", "human_base_meshes_bundle.blend")
OUT = os.path.join(ROOT, "renders", "characters", "urban_black_guy")
bpy.ops.wm.open_mainfile(filepath=BLEND)
# isolate body + eyes
keep = [o for o in bpy.data.objects if o.name.startswith('GEO-body_male_realistic')]
print('KEEP', [o.name for o in keep])
for o in bpy.data.objects:
    if o.type in {'MESH', 'CURVE', 'ARMATURE', 'EMPTY'}:
        try:
            o.hide_render = o not in keep
            o.hide_set(o not in keep)
        except Exception:
            pass
b = bpy.data.objects['GEO-body_male_realistic']
print('BODY world bbox', [tuple(round(c,3) for c in (b.matrix_world @ Vector(v))) for v in b.bound_box][:1])
bb = [b.matrix_world @ Vector(v) for v in b.bound_box]
print('BODY z', min(v.z for v in bb), max(v.z for v in bb), 'x', min(v.x for v in bb), max(v.x for v in bb), 'y', min(v.y for v in bb), max(v.y for v in bb))
print('PARENT', b.parent, 'mods', [(m.name, m.type) for m in b.modifiers], 'mats', [m.name if m else None for m in b.data.materials])
print('UV', [u.name for u in b.data.uv_layers], 'shapekeys', [k.name for k in b.data.shape_keys.key_blocks] if b.data.shape_keys else None)
# add material if none
if not b.data.materials:
    m = bpy.data.materials.new('skin'); m.use_nodes=True
    p = next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value=(0.30,0.16,0.10,1)
    b.data.materials.append(m)
# world/camera
sc = bpy.context.scene
sc.render.engine='BLENDER_EEVEE_NEXT'; sc.render.resolution_x=760; sc.render.resolution_y=1000; sc.eevee.taa_render_samples=24
sc.view_settings.view_transform='AgX'
sc.world = bpy.data.worlds.new('W'); sc.world.use_nodes=True
bg=sc.world.node_tree.nodes['Background']; bg.inputs[0].default_value=(0.05,0.05,0.06,1); bg.inputs[1].default_value=0.5
bpy.ops.mesh.primitive_plane_add(size=20)
bpy.ops.object.light_add(type='SUN', location=(0,0,6)); sun=bpy.context.object; sun.data.energy=4; sun.rotation_euler=(math.radians(55),0,math.radians(-30))
bpy.ops.object.light_add(type='AREA', location=(-3,-3,2)); fl=bpy.context.object; fl.data.energy=300; fl.data.size=4; fl.rotation_euler=(Vector((0,0,1))-fl.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add(location=(0,-3.8,1.0)); cam=bpy.context.object; cam.data.lens=60
cam.rotation_euler=(Vector((0,0,0.95))-cam.location).to_track_quat('-Z','Y').to_euler(); sc.camera=cam
sc.render.filepath=os.path.join(OUT,'base_male_front.png'); bpy.ops.render.render(write_still=True)
cam.location=(3.8,0,1.0); cam.rotation_euler=(Vector((0,0,0.95))-cam.location).to_track_quat('-Z','Y').to_euler()
sc.render.filepath=os.path.join(OUT,'base_male_side.png'); bpy.ops.render.render(write_still=True)
cam.location=(0.7,-1.1,1.72); cam.rotation_euler=(Vector((0,0,1.66))-cam.location).to_track_quat('-Z','Y').to_euler()
sc.render.filepath=os.path.join(OUT,'base_male_head.png'); bpy.ops.render.render(write_still=True)
print('DONE')
