import bpy, os
ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, 'renders', 'characters', 'urban_black_guy', 'urban_stage3.blend'))
print('=== MATERIALS ===')
for m in bpy.data.materials:
    if not m.use_nodes:
        print('MAT', m.name, 'no nodes'); continue
    texs = []
    for n in m.node_tree.nodes:
        if n.type == 'TEX_IMAGE' and n.image:
            texs.append((n.image.name, n.image.size[:], n.image.filepath))
    p = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    print('MAT', m.name, 'tex', texs, 'base', tuple(round(v, 3) for v in p.inputs['Base Color'].default_value[:3]) if p else None,
          'rough', round(p.inputs['Roughness'].default_value, 2) if p else None, 'metal', round(p.inputs['Metallic'].default_value, 2) if p else None)
print('=== OBJECTS ===')
for o in bpy.data.objects:
    if o.type != 'MESH': continue
    print('OBJ', o.name, 'uv', [u.name for u in o.data.uv_layers], 'col', [c.name for c in o.data.color_attributes],
          'mats', [m.name if m else None for m in o.data.materials], 'tris', sum(len(p.vertices)-2 for p in o.data.polygons))
print('=== IMAGES ===')
for im in bpy.data.images:
    if im.source == 'FILE' or im.packed_file:
        print('IMG', im.name, im.size[:], im.filepath, 'packed', bool(im.packed_file))
print('DONE')
