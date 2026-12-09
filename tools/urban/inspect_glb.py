import json, struct, os
p = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS\assets\characters\urban.glb"
d = open(p, 'rb').read()
cl = struct.unpack_from('<I', d, 12)[0]
js = json.loads(d[20:20+cl].decode('utf-8'))
print('SIZE', len(d))
print('SKINS', len(js.get('skins', [])), 'JOINTS', len(js['skins'][0]['joints']))
print('MESHES', len(js.get('meshes', [])))
for m in js['meshes']:
    print(' MESH', m.get('name'), 'PRIMS', len(m['primitives']), 'MATS', [pr.get('material') for pr in m['primitives']])
print('MATERIALS', [m.get('name') for m in js.get('materials', [])])
print('IMAGES', [(i.get('mimeType'), i.get('name')) for i in js.get('images', [])])
print('TEXTURES', len(js.get('textures', [])))
print('NODES', len(js['nodes']))
for i in js['scenes'][0]['nodes']:
    n = js['nodes'][i]
    print('ROOT', i, n.get('name'), 'T', n.get('translation'), 'R', n.get('rotation'), 'S', n.get('scale'), 'mesh', n.get('mesh'), 'skin', n.get('skin'))
for i, n in enumerate(js['nodes']):
    if n.get('name', '').endswith(('Hips', 'Head', 'LeftHand', 'RightHand')):
        print('BONE', i, n.get('name'), 'T', n.get('translation'), 'R', n.get('rotation'))
print('ANIMS', len(js.get('animations', [])))
pos = js['accessors'][js['meshes'][0]['primitives'][0]['attributes']['POSITION']]
print('POSITION min', pos.get('min'), 'max', pos.get('max'), 'count', pos['count'])
print('DONE')
