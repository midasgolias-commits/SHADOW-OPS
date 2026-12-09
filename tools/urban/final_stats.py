import json, struct, os, hashlib
from PIL import Image
ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
p = os.path.join(ROOT, 'assets', 'characters', 'urban.glb')
d = open(p, 'rb').read()
print('BYTES', len(d), 'MB', round(len(d) / 1e6, 2), 'MIB', round(len(d) / 1048576, 2))
print('SHA256', hashlib.sha256(d).hexdigest())
cl = struct.unpack_from('<I', d, 12)[0]
js = json.loads(d[20:20+cl].decode('utf-8'))
names = [js['nodes'][i].get('name') for i in js['skins'][0]['joints']]
print('JOINTS', len(names))
print('|'.join(names))
print('IMAGES')
for i in js.get('images', []):
    bv = js['bufferViews'][i['bufferView']]
    print(' ', i.get('name'), i.get('mimeType'), bv['byteLength'])
for f in ('skin_basecolor.png', 'skin_normal.png', 'skin_roughness.png',
          'denim_basecolor_v2.png', 'denim_normal.png', 'denim_roughness.png'):
    fp = os.path.join(ROOT, 'assets', 'characters', 'urban', f)
    im = Image.open(fp)
    print('TEX', f, im.size, im.mode, os.path.getsize(fp))
