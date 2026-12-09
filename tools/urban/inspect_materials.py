import bpy, os
ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, 'renders', 'characters', 'urban_black_guy', 'urban_rigged_fixed.blend'))
o = bpy.data.objects['urban']
print('UV LAYERS', [u.name for u in o.data.uv_layers], 'active', o.data.uv_layers.active.name if o.data.uv_layers.active else None)
for i, m in enumerate(o.data.materials):
    print('MAT', i, m.name if m else None)
    if not m or not m.use_nodes:
        continue
    for n in m.node_tree.nodes:
        if n.type == 'TEX_IMAGE':
            print('   IMG', n.name, n.image.name if n.image else None, n.image.filepath if n.image else None, 'colorspace', n.image.colorspace_settings.name if n.image else None)
        if n.type == 'BSDF_PRINCIPLED':
            bc = n.inputs['Base Color']
            print('   BASE', tuple(round(v, 3) for v in bc.default_value), 'linked', bc.is_linked)
            for inp in ('Roughness', 'Metallic', 'Normal'):
                s = n.inputs[inp]
                print('   ', inp, 'linked', s.is_linked, 'val', getattr(s, 'default_value', None) if inp != 'Normal' else '')
    # count polygons per material
import collections
cnt = collections.Counter(p.material_index for p in o.data.polygons)
print('POLYS PER MAT', dict(cnt))
print('DONE')
