import json, struct, sys
for f in ["assets/zombies/zombie_a.glb","assets/zombies/zombie_b.glb"]:
    data = open(f,'rb').read()
    magic, ver, length = struct.unpack('<III', data[:12])
    off = 12
    js = None
    while off < len(data):
        clen, ctype = struct.unpack('<II', data[off:off+8]); off += 8
        chunk = data[off:off+clen]; off += clen
        if ctype == 0x4E4F534A: js = json.loads(chunk.decode('utf-8'))
    print('=====', f, 'ver', ver, 'bytes', length)
    print('meshes:', [m.get('name') for m in js.get('meshes',[])])
    print('nodes:', len(js.get('nodes',[])), [n.get('name') for n in js.get('nodes',[])][:12])
    print('animations:', [(a.get('name'), len(a.get('channels',[]))) for a in js.get('animations',[])])
    print('skins:', len(js.get('skins',[])), 'materials:', [m.get('name') for m in js.get('materials',[])])
    print('images:', [i.get('mimeType') for i in js.get('images',[])])
    accs = js.get('accessors',[])
    mins = [a.get('min') for a in accs if a.get('min') and len(a.get('min',[]))==3]
    maxs = [a.get('max') for a in accs if a.get('max') and len(a.get('max',[]))==3]
    if mins:
        print('pos bounds min', [round(min(m[i] for m in mins),3) for i in range(3)], 'max', [round(max(m[i] for m in maxs),3) for i in range(3)])
