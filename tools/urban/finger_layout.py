import bpy, os
from mathutils import Vector, Matrix

ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
bpy.ops.wm.read_factory_settings(use_empty=True)

def imp(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=path, use_anim=False, automatic_bone_orientation=False, ignore_leaf_bones=False)
    bpy.context.view_layer.update()
    return [o for o in bpy.data.objects if o not in before]

bot = next(o for o in imp(os.path.join(ROOT, 'assets', 'characters', 'bot.fbx')) if o.type == 'ARMATURE')
izzy = next(o for o in imp(os.path.join(ROOT, 'assets', 'characters', 'izzy.fbx')) if o.type == 'ARMATURE')
for side in ('Left', 'Right'):
    hb = bot.data.bones['mixamorig:' + side + 'Hand']
    hi = izzy.data.bones['mixamorig:' + side + 'Hand']
    print('===', side, 'hand bot', tuple(round(v, 2) for v in hb.head_local), tuple(round(v, 2) for v in hb.tail_local))
    for finger, (ox, oy, oz, sc) in {
        'Index': (-0.5, 3.5, 5.5, 1.20),
        'Middle': (0.0, 3.5, 5.5, 1.15),
        'Ring': (0.7, 3.0, 5.5, 1.15),
        'Thumb': (-1.0, 3.0, 4.5, 1.20),
    }.items():
        off = Matrix.Translation(Vector((ox if side == 'Left' else -ox, oy, oz))) @ Matrix.Scale(sc, 4)
        T = hb.matrix_local @ off @ hi.matrix_local.inverted()
        print(' ', finger)
        for i in range(1, 5):
            name = 'mixamorig:' + side + 'Hand' + finger + str(i)
            bi = izzy.data.bones.get(name)
            if not bi:
                continue
            M = T @ bi.matrix_local
            h = M.translation
            t = M @ Vector((0, bi.length, 0))
            # in hand local
            hl = hb.matrix_local.inverted() @ h
            tl = hb.matrix_local.inverted() @ t
            print('   ', i, 'head', tuple(round(v, 2) for v in hl), 'tail', tuple(round(v, 2) for v in tl),
                  'len', round((t - h).length, 2))
print('DONE')
