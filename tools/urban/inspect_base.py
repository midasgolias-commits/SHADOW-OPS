import bpy, math, os
from mathutils import Vector
ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
OUT = os.path.join(ROOT, "renders", "characters", "urban_black_guy", "base_human.png")
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.obj_import(filepath=os.path.join(ROOT, "tools", "urban", "base_human.obj"))
ob = [o for o in bpy.data.objects if o.type == 'MESH'][0]
print('OBJ', ob.name, 'verts', len(ob.data.vertices), 'tris', sum(len(p.vertices)-2 for p in ob.data.polygons))
print('DIMS', tuple(round(v,3) for v in ob.dimensions), 'LOC', tuple(round(v,3) for v in ob.location), 'ROT', tuple(round(v,3) for v in ob.rotation_euler), 'SCALE', tuple(round(v,3) for v in ob.scale))
print('BBOX', [tuple(round(c,3) for c in (ob.matrix_world @ Vector(b))) for b in ob.bound_box][:2])
# orient: makehuman is Y-up; rotate X +90 to Z-up
ob.rotation_euler = (math.radians(90), 0, 0)
bpy.context.view_layer.update()
print('DIMS2', tuple(round(v,3) for v in ob.dimensions))
mat = bpy.data.materials.new('skin'); mat.use_nodes = True
b = next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
b.inputs['Base Color'].default_value=(0.35,0.18,0.11,1); b.inputs['Roughness'].default_value=0.5
ob.data.materials.append(mat)
sc=bpy.context.scene; sc.render.engine='BLENDER_EEVEE_NEXT'; sc.render.resolution_x=700; sc.render.resolution_y=1000; sc.eevee.taa_render_samples=16
sc.view_settings.view_transform='AgX'
sc.world=bpy.data.worlds.new('W'); sc.world.use_nodes=True
bg=sc.world.node_tree.nodes['Background']; bg.inputs[0].default_value=(0.05,0.05,0.06,1); bg.inputs[1].default_value=0.5
bpy.ops.mesh.primitive_plane_add(size=20)
bpy.ops.object.light_add(type='SUN', location=(0,0,6)); sun=bpy.context.object; sun.data.energy=4; sun.rotation_euler=(math.radians(55),0,math.radians(-30))
bpy.ops.object.light_add(type='AREA', location=(-3,-3,2)); fl=bpy.context.object; fl.data.energy=300; fl.data.size=4; fl.rotation_euler=(Vector((0,0,1))-fl.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add(location=(0,-4.2,1.0)); cam=bpy.context.object; cam.data.lens=60
cam.rotation_euler=(Vector((0,0,0.95))-cam.location).to_track_quat('-Z','Y').to_euler(); sc.camera=cam
sc.render.filepath=OUT; bpy.ops.render.render(write_still=True)
print('RENDER', OUT)
