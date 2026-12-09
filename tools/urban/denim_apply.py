import bpy, os
ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
RENDERS = os.path.join(ROOT, 'renders', 'characters', 'urban_black_guy')
bpy.ops.wm.open_mainfile(filepath=os.path.join(RENDERS, 'urban_rigged_fixed.blend'))
img = bpy.data.images.get('denim_basecolor')
new_path = os.path.join(ROOT, 'assets', 'characters', 'urban', 'denim_basecolor_v2.png')
if img is None:
    img = bpy.data.images.load(new_path)
    img.name = 'denim_basecolor'
else:
    img.filepath = new_path
    img.reload()
mat = bpy.data.materials['denim']
for n in mat.node_tree.nodes:
    if n.type == 'TEX_IMAGE' and n.image and n.image.name == 'denim_basecolor':
        n.image = img
        print('REPOINTED', n.name, img.filepath)
o = bpy.data.objects['urban']
print('TRIS', sum(len(p.vertices) - 2 for p in o.data.polygons), 'VERTS', len(o.data.vertices), 'MATS', len(o.data.materials))
print('OBJECTS', [(x.name, x.type) for x in bpy.data.objects])
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(RENDERS, 'urban_rigged_final.blend'))
print('SAVED')
print('DONE')
