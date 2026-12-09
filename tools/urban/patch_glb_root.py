"""Patch an exported GLB so the Mixamo skeleton uses the FBX root convention.

The glTF exporter puts the armature object's +90 deg rotation on the root node and
compensates it inside the Hips bone. External Mixamo FBX clips animate the Hips in the
FBX convention (identity rest rotation), so that extra root rotation breaks them.
Here we move the +90 from the armature root to the skinned mesh node: the world rest
pose and the inverse bind matrices stay identical, but the Hips local transform matches
the FBX clips again.
"""
import json, struct, sys, os

def load(path):
    d = open(path, 'rb').read()
    magic, ver, total = struct.unpack_from('<III', d, 0)
    assert magic == 0x46546C67, 'not a glb'
    off = 12
    chunks = []
    while off < len(d):
        ln, ty = struct.unpack_from('<II', d, off)
        chunks.append((ty, d[off + 8:off + 8 + ln]))
        off += 8 + ln
    js = json.loads(chunks[0][1].decode('utf-8'))
    bin = chunks[1][1] if len(chunks) > 1 else b''
    return js, bin

def save(path, js, bin):
    jb = json.dumps(js, separators=(',', ':')).encode('utf-8')
    jb += b' ' * ((4 - len(jb) % 4) % 4)
    bb = bin + b'\x00' * ((4 - len(bin) % 4) % 4)
    total = 12 + 8 + len(jb) + (8 + len(bb) if bb else 0)
    out = struct.pack('<III', 0x46546C67, 2, total)
    out += struct.pack('<II', len(jb), 0x4E4F534A) + jb
    if bb:
        out += struct.pack('<II', len(bb), 0x004E4942) + bb
    open(path, 'wb').write(out)
    print('WROTE', path, len(out))

def patch(src, dst, arm_name=None, mesh_name=None, hips='Hips'):
    js, bin = load(src)
    nodes = js['nodes']
    roots = js['scenes'][0]['nodes']
    arm = None
    for i in roots:
        n = nodes[i]
        if n.get('name') == arm_name or (arm_name is None and n.get('children') and any(nodes[c].get('name', '').endswith(hips) for c in n['children'])):
            arm = n; break
    if arm is None:
        raise SystemExit('armature root not found')
    print('ARM', arm.get('name'), arm.get('rotation'), arm.get('scale'))
    # find hips
    hn = None
    for i, n in enumerate(nodes):
        if n.get('name', '').endswith(hips) and n.get('translation'):
            hn = n; break
    if hn is None:
        raise SystemExit('hips not found')
    print('HIPS before', hn.get('translation'), hn.get('rotation'))
    # find mesh node (has mesh + skin) and its parent
    mn = None
    for i, n in enumerate(nodes):
        if n.get('mesh') is not None and n.get('skin') is not None:
            mn = n; break
    if mn is None:
        raise SystemExit('skinned mesh node not found')
    print('MESH before', mn.get('name'), mn.get('rotation'), mn.get('translation'), mn.get('scale'))
    # save the armature rotation, move it to the mesh node
    ar = arm.get('rotation', [0, 0, 0, 1])
    arm.pop('rotation', None)
    arm.pop('scale', None)
    arm.pop('translation', None)
    # mesh world was armature_world (armature local was identity), keep that world
    mn['rotation'] = ar
    # hips: FBX rest values (cm, Y up)
    hn['translation'] = [0.0, 100.31283569335938, -1.4808883666992188]
    hn['rotation'] = [0.0, 0.0, 0.0, 1.0]
    save(dst, js, bin)

if __name__ == '__main__':
    src = sys.argv[1]; dst = sys.argv[2]
    arm_name = sys.argv[3] if len(sys.argv) > 3 else None
    mesh_name = sys.argv[4] if len(sys.argv) > 4 else None
    patch(src, dst, arm_name, mesh_name)
