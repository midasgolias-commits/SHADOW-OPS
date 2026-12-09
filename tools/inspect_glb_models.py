import struct, json, os

def read_glb(path):
    with open(path, 'rb') as f:
        magic, ver, ln = struct.unpack('<III', f.read(12))
        off = 12
        js = None
        binlen = 0
        while off < ln:
            f.seek(off)
            clen, ctype = struct.unpack('<II', f.read(8))
            off += 8
            if ctype == 0x4E4F534A:
                js = json.loads(f.read(clen).decode('utf-8'))
            else:
                binlen = clen
                f.seek(clen, 1)
            off += clen
    return js, ln, binlen

for path in [
    r'C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS\renders\characters\thug2\thug_2.glb',
    r'C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS\renders\characters\military\military_tactical.glb',
]:
    print('=' * 100)
    print(os.path.basename(path), os.path.getsize(path))
    js, ln, binlen = read_glb(path)
    print('asset', js.get('asset'))
    print('scenes', len(js.get('scenes', [])), 'nodes', len(js.get('nodes', [])), 'meshes', len(js.get('meshes', [])),
          'skins', len(js.get('skins', [])), 'anims', len(js.get('animations', [])), 'materials', len(js.get('materials', [])),
          'textures', len(js.get('textures', [])), 'images', len(js.get('images', [])))
    print('animation names', [a.get('name') for a in js.get('animations', [])][:20])
    print('skin joints', [len(s.get('joints', [])) for s in js.get('skins', [])][:5])
    print('root nodes', js.get('scenes', [{}])[0].get('nodes'))
    mins = [1e9] * 3
    maxs = [-1e9] * 3
    for m in js.get('meshes', []):
        for p in m.get('primitives', []):
            ai = p.get('attributes', {}).get('POSITION')
            if ai is None:
                continue
            a = js['accessors'][ai]
            if 'min' in a and 'max' in a:
                for i in range(3):
                    mins[i] = min(mins[i], a['min'][i])
                    maxs[i] = max(maxs[i], a['max'][i])
    print('POSITION bounds min', [round(v, 3) for v in mins], 'max', [round(v, 3) for v in maxs],
          'size', [round(maxs[i] - mins[i], 3) for i in range(3)])
    for i, n in enumerate(js.get('nodes', [])[:30]):
        print(i, n.get('name'), 'mesh', n.get('mesh'), 'skin', n.get('skin'), 'T', n.get('translation'),
              'R', n.get('rotation'), 'S', n.get('scale'), 'children', n.get('children'))
    print('images', [(im.get('name'), im.get('mimeType'), (im.get('uri') or '')[:60]) for im in js.get('images', [])][:10])
