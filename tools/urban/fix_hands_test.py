"""Fecha as mÃ£os do Urban Black Guy em punho (malha rÃ­gida, sem ossos de dedo vÃ¡lidos).

O rig do Urban tem os 16 ossos de dedo ~1,1 m fora do punho e as mÃ£os sÃ£o 100%
pesadas no osso da mÃ£o; os clipes nÃ£o fecham os dedos. Em vez de tentar animar
ossos invÃ¡lidos, este script dobra os vÃ©rtices das mÃ£os para a pose de punho
(uma vez, na malha de repouso). Assim todos os clipes seguram a arma com a mÃ£o
fechada.

Uso:
  blender --background --factory-startup --python tools/urban/fix_hands.py
SaÃ­da:
  renders/characters/urban_black_guy/urban_rigged_grip.blend
"""
import math
import os

import bpy
from mathutils import Vector

ROOT = r"C:\Users\Coutinho\Documents\Projeto PadrÃ£o\SHADOW-OPS"
RENDERS = os.path.join(ROOT, "renders", "characters", "urban_black_guy")
SRC = os.path.join(RENDERS, "urban_rigged_final.blend")
DST = os.path.join(RENDERS, "urban_rigged_grip.blend")

bpy.ops.wm.open_mainfile(filepath=SRC)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
me = next(o for o in bpy.data.objects if o.type == 'MESH')


def rot_x(p, ang, pivot):
    v = p - pivot
    c, s = math.cos(ang), math.sin(ang)
    return Vector((v.x, v.y * c - v.z * s, v.y * s + v.z * c)) + pivot


def rot_z(p, ang, pivot):
    v = p - pivot
    c, s = math.cos(ang), math.sin(ang)
    return Vector((v.x * c - v.y * s, v.x * s + v.y * c, v.z)) + pivot


def hand_vertices(side):
    """VÃ©rtices da mÃ£o = grupo da mÃ£o + ossos de dedo (inclui o anel)."""
    names = ['mixamorig:' + side + 'Hand']
    for f in ('Index', 'Middle', 'Ring', 'Pinky', 'Thumb'):
        for i in range(1, 5):
            names.append('mixamorig:' + side + 'Hand' + f + str(i))
    groups = {me.vertex_groups[n].index for n in names if n in me.vertex_groups}
    out = []
    for v in me.data.vertices:
        if any(ge.group in groups and ge.weight > 0.2 for ge in v.groups):
            out.append(v)
    return out


def rigid_hand(side):
    """Tira o peso do antebraÃ§o do miolo da mÃ£o (o auto-weight deixava 95% no antebraÃ§o
    e a dobra dos dedos esticava a malha). O punho continua com mistura. O anel vai junto."""
    bone = arm.data.bones['mixamorig:' + side + 'Hand']
    Binv = bone.matrix_local.inverted()
    Ainv = arm.matrix_world.inverted()
    gh = me.vertex_groups['mixamorig:' + side + 'Hand']
    gf = me.vertex_groups.get('mixamorig:' + side + 'ForeArm')
    ring = me.vertex_groups.get('mixamorig:' + side + 'HandRing4')
    n = 0
    for v in me.data.vertices:
        is_hand = any(ge.group == gh.index and ge.weight > 0.2 for ge in v.groups)
        is_ring = ring is not None and any(ge.group == ring.index and ge.weight > 0.2 for ge in v.groups)
        if not (is_hand or is_ring):
            continue
        p = Binv @ (Ainv @ (me.matrix_world @ v.co))
        if is_ring or p.y > 4.0:
            gh.add([v.index], 1.0, 'REPLACE')
            if gf:
                gf.remove([v.index])
            n += 1
    print('RIGID', side, n)


def fist(side):
    bone = arm.data.bones['mixamorig:' + side + 'Hand']
    Binv = bone.matrix_local.inverted()
    Ainv = arm.matrix_world.inverted()
    palm = 1          # lado da palma no quadro do osso
    side_sign = 1 if side == 'Right' else -1     # eixo X local Ã© espelhado no lado direito
    zc = 5.0 if side == 'Left' else 4.5          # centro da palma
    y1, y2, y3 = 13.5, 19.5, 24.5                # nÃ³s dos dedos
    a1, a2, a3 = (50, 60, 40)                    # dobra acumulada
    j1 = Vector((0, y1, zc)); j2 = Vector((0, y2, zc)); j3 = Vector((0, y3, zc))
    j2p = rot_x(j2, math.radians(palm * a1), j1)
    j3p = rot_x(rot_x(j3, math.radians(palm * a1), j1), math.radians(palm * a2), j2p)
    tb = Vector((0, 9.0, zc))                    # base do polegar
    changed = 0
    for v in hand_vertices(side):
        p = Binv @ (Ainv @ (me.matrix_world @ v.co))
        y0 = p.y
        is_thumb = p.x < -1.8 if side == 'Left' else p.x > -1.8
        if is_thumb:                             # polegar: atravessa a palma
            p = rot_z(p, math.radians(palm * 38), tb)
            p = rot_x(p, math.radians(palm * 25), tb)
        elif y0 > y1:                            # quatro dedos: punho em trÃªs falanges
            if y0 > y1:
                p = rot_x(p, math.radians(palm * a1), j1)
            if y0 > y2:
                p = rot_x(p, math.radians(palm * a2), j2p)
            if y0 > y3:
                p = rot_x(p, math.radians(palm * a3), j3p)
        else:
            continue
        v.co = me.matrix_world.inverted() @ (arm.matrix_world @ (bone.matrix_local @ p))
        changed += 1
    print('FIST', side, 'verts', changed)
    return changed


rigid_hand('Left')
rigid_hand('Right')
total = fist('Left') + fist('Right')
me.data.update()
print('TOTAL', total)
bpy.ops.wm.save_as_mainfile(filepath=DST)
print('SAVED', DST)

