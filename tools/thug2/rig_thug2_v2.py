"""Rig v2 do Thug 2: encaixa os braços do esqueleto do bot na malha e refaz os pesos.

O rig do bot tem braços curtos (ombro->punho ~33 cm); o Thug tem braços de ~63 cm.
Alonga a cadeia dos braços 1,9x (mão 1,2x), com o ombro como pivô, limpa a malha,
calcula pesos automáticos, corrige acessórios (boné/bandana -> cabeça) e testa as animações.
Exporta FBX (o jogo carrega como o bot, com os clipes Mixamo normais).

Uso:
  blender --background --factory-startup --python tools/thug2/rig_thug2_v2.py -- [--export] [--no-test]
"""
import bpy, os, sys, math
from collections import defaultdict
from mathutils import Vector

ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
BOT = os.path.join(ROOT, "assets", "characters", "bot.fbx")
THUG = os.path.join(ROOT, "renders", "characters", "thug2", "thug_2.glb")
ANIMS = os.path.join(ROOT, "assets", "anims")
OUT_FBX = os.path.join(ROOT, "assets", "characters", "thug2.fbx")
OUT_BLEND = os.path.join(ROOT, "renders", "characters", "thug2", "thug2_rigged_v2.blend")
QA = os.path.join(ROOT, "renders", "characters", "thug2", "qa_v2")
os.makedirs(QA, exist_ok=True)
TARGET_HEIGHT = 1.854
ARM_K = 1.9
HAND_K = 1.2


def import_fbx(path, anim=False):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=path, use_anim=anim, automatic_bone_orientation=False, ignore_leaf_bones=False)
    bpy.context.view_layer.update()
    return [o for o in bpy.data.objects if o not in before]


def bounds(objs):
    deps = bpy.context.evaluated_depsgraph_get()
    mins = Vector((1e9, 1e9, 1e9)); maxs = Vector((-1e9, -1e9, -1e9))
    for o in objs:
        ev = o.evaluated_get(deps); me = ev.to_mesh(); mw = ev.matrix_world
        for v in me.vertices:
            w = mw @ v.co
            for i in range(3):
                mins[i] = min(mins[i], w[i]); maxs[i] = max(maxs[i], w[i])
        ev.to_mesh_clear()
    return mins, maxs


def fit_arms_to_mesh(arm, mesh):
    """Encaixa a cadeia dos braços nos braços reais da malha (ombro -> ponta dos dedos)."""
    me = mesh.data
    comps = connected_components(me)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='EDIT')
    eb = arm.data.edit_bones
    for side, sx in (('Left', 1), ('Right', -1)):
        up = eb.get(f'mixamorig:{side}Arm'); fore = eb.get(f'mixamorig:{side}ForeArm'); hand = eb.get(f'mixamorig:{side}Hand')
        if not (up and fore and hand):
            continue
        S = arm.matrix_world @ up.head
        # componente do braço: pele, centro no lado certo, entre o quadril e o ombro
        best = None
        for comp in comps:
            if len(comp) < 200:
                continue
            pts = [mesh.matrix_world @ me.vertices[vi].co for vi in comp]
            c = sum(pts, Vector()) / len(pts)
            zmin = min(p.z for p in pts); zmax = max(p.z for p in pts)
            if c.x * sx < .2 or zmin < .75 or zmax > 1.55:
                continue
            if best is None or len(comp) > best[0]:
                best = (len(comp), pts)
        if not best:
            print('SEM COMPONENTE DE BRAÇO', side)
            continue
        pts = best[1]
        far = max(pts, key=lambda p: (p - S).length)
        D = (far - S).normalized()
        W_new = far - D * .105          # punho ~10,5 cm antes da ponta dos dedos
        E = S + (W_new - S) * .52       # cotovelo no meio
        W0 = arm.matrix_world @ fore.tail
        hand0_tail = arm.matrix_world @ hand.tail
        hand_vec_old = hand0_tail - W0
        # braço/cotovelo/punho
        up.tail = arm.matrix_world.inverted() @ E
        fore.tail = arm.matrix_world.inverted() @ W_new
        hand.tail = arm.matrix_world.inverted() @ far
        # dedos acompanham o punho e a nova direção da mão
        q = hand_vec_old.rotation_difference(far - W_new)
        k = (far - W_new).length / max(hand_vec_old.length, 1e-6)
        for b in eb:
            if b.name.startswith(f'mixamorig:{side}Hand') and b.name != f'mixamorig:{side}Hand':
                h0 = arm.matrix_world @ b.head; t0 = arm.matrix_world @ b.tail
                nh = W_new + q @ ((h0 - W0) * k)
                nt = W_new + q @ ((t0 - W0) * k)
                b.head = arm.matrix_world.inverted() @ nh
                b.tail = arm.matrix_world.inverted() @ nt
        L1 = (up.tail - up.head).length; L2 = (fore.tail - up.tail).length
        print(side, 'ombro', tuple(round(v, 1) for v in up.head), 'cotovelo', tuple(round(v, 1) for v in up.tail),
              'punho', tuple(round(v, 1) for v in fore.tail), 'ponta', tuple(round(v, 1) for v in far * 100),
              'comprimentos', round(L1, 1), round(L2, 1))
    bpy.ops.object.mode_set(mode='OBJECT')
    bpy.context.view_layer.update()


def connected_components(me):
    adj = defaultdict(set)
    for e in me.edges:
        a, b = e.vertices; adj[a].add(b); adj[b].add(a)
    seen = set(); comps = []
    for v in range(len(me.vertices)):
        if v in seen:
            continue
        st = [v]; comp = []; seen.add(v)
        while st:
            x = st.pop(); comp.append(x)
            for y in adj[x]:
                if y not in seen:
                    seen.add(y); st.append(y)
        comps.append(comp)
    return comps


def main():
    do_export = '--export' in sys.argv
    no_test = '--no-test' in sys.argv
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps = 30

    bot_objs = import_fbx(BOT)
    arm = next(o for o in bot_objs if o.type == 'ARMATURE')
    for o in bot_objs:
        if o is not arm:
            bpy.data.objects.remove(o, do_unlink=True)
    arm.name = 'Armature'
    print('RIG base', len(arm.data.bones), 'ossos')

    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=THUG)
    thug = [o for o in bpy.data.objects if o not in before and o.type == 'MESH']
    bpy.ops.object.select_all(action='DESELECT')
    for o in thug:
        o.select_set(True)
    bpy.context.view_layer.objects.active = thug[0]
    bpy.ops.object.join()
    mesh = bpy.context.object; mesh.name = 'Thug2'
    mw = mesh.matrix_world.copy(); mesh.parent = None; mesh.matrix_world = mw

    # escala/posição
    mins, maxs = bounds([mesh])
    s = TARGET_HEIGHT / (maxs.z - mins.z)
    mesh.scale = (s, s, s); mesh.rotation_euler = (0, 0, math.pi)
    bpy.context.view_layer.update()
    mins, maxs = bounds([mesh])
    mesh.location.x -= (mins.x + maxs.x) / 2
    mesh.location.y -= (mins.y + maxs.y) / 2
    mesh.location.z -= mins.z
    bpy.context.view_layer.update()
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

    # limpa a malha (o heat weighting falha com os vértices duplicados do glTF)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.remove_doubles(threshold=0.0005)
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.object.shade_smooth()
    print('MALHA verts', len(mesh.data.vertices), 'polys', len(mesh.data.polygons))
    fit_arms_to_mesh(arm, mesh)

    # pesos automáticos
    bpy.ops.object.select_all(action='DESELECT')
    mesh.select_set(True); arm.select_set(True)
    bpy.context.view_layer.objects.active = arm
    print('pesos automáticos...')
    bpy.ops.object.parent_set(type='ARMATURE_AUTO')
    bpy.context.view_layer.update()
    me = mesh.data
    none = sum(1 for v in me.vertices if sum(g.weight for g in v.groups) <= 1e-6)
    print('AUTO sem peso', none, 'de', len(me.vertices))

    # componentes sem peso / acessórios da cabeça
    comps = connected_components(me)
    vg = {g.name: g for g in mesh.vertex_groups}
    deform = [(b.name, arm.matrix_world @ b.head_local, arm.matrix_world @ b.tail_local)
              for b in arm.data.bones if b.use_deform]
    def nearest_bone(p):
        best = None
        for name, h, t in deform:
            d = t - h; L2 = d.length_squared
            u = 0 if L2 < 1e-12 else max(0, min(1, (p - h).dot(d) / L2))
            dist = (p - (h + d * u)).length
            if best is None or dist < best[1]:
                best = (name, dist)
        return best[0]
    fixed = 0
    for comp in comps:
        pts = [mesh.matrix_world @ me.vertices[vi].co for vi in comp]
        c = sum(pts, Vector()) / len(pts)
        zmin = min(p.z for p in pts); zmax = max(p.z for p in pts)
        unweighted = all(sum(g.weight for g in me.vertices[vi].groups) <= 1e-6 for vi in comp)
        head_accessory = zmin > 1.55 and abs(c.x) < .22 and abs(c.y) < .22 and len(comp) < 1500
        if unweighted or head_accessory:
            if head_accessory or zmin > 1.5:
                bn = 'mixamorig:Head'
            elif zmax < .3:
                bn = 'mixamorig:LeftFoot' if c.x > 0 else 'mixamorig:RightFoot'
            else:
                bn = nearest_bone(c)
            if bn in vg:
                vg[bn].add(comp, 1.0, 'REPLACE')
                fixed += len(comp)
                print('  componente', len(comp), 'z', round(zmin, 2), '-', round(zmax, 2), '->', bn)
    print('componentes corrigidos', fixed)
    none = sum(1 for v in me.vertices if sum(g.weight for g in v.groups) <= 1e-6)
    print('sem peso depois', none)

    # suaviza pesos para não rasgar o ombro
    bpy.context.view_layer.objects.active = mesh
    bpy.ops.object.mode_set(mode='WEIGHT_PAINT')
    bpy.ops.object.vertex_group_smooth(group_select_mode='ALL', factor=0.5, repeat=3, expand=0.0)
    bpy.ops.object.mode_set(mode='OBJECT')
    print('pesos suavizados')

    # QA
    if not no_test:
        camd = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', camd)
        bpy.context.scene.collection.objects.link(cam); bpy.context.scene.camera = cam; camd.lens = 60
        cam.location = Vector((2.5, -3.6, 1.5))
        cam.rotation_euler = (Vector((0, 0, 1.0)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
        sc = bpy.context.scene
        sc.render.engine = 'BLENDER_EEVEE_NEXT'
        sc.render.resolution_x = 640; sc.render.resolution_y = 900; sc.eevee.taa_render_samples = 16
        sc.view_settings.view_transform = 'AgX'
        bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 0, 0))
        fl = bpy.context.object
        fm = bpy.data.materials.new('f'); fm.use_nodes = True
        fb = next(n for n in fm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); fb.inputs['Base Color'].default_value = (.17, .18, .2, 1)
        fl.data.materials.append(fm)
        w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[1].default_value = .8
        def area(name, loc, e, c, s):
            d = bpy.data.lights.new(name, 'AREA'); d.energy = e; d.color = c; d.size = s
            o = bpy.data.objects.new(name, d); sc.collection.objects.link(o); o.location = loc
            o.rotation_euler = (Vector((0, 0, 1)) - o.location).to_track_quat('-Z', 'Y').to_euler()
        area('K', (2.5, -3.5, 2), 800, (1, .95, .9), 3.5)
        area('F', (-3, -2, 1), 350, (.7, .8, 1), 4)
        area('R', (0, 3.5, 2.5), 600, (1, .9, .8), 3)

        def render(name):
            sc.render.filepath = os.path.join(QA, name + '.png')
            bpy.ops.render.render(write_still=True)
            print('RENDER', name)

        render('rest')
        for cid, folder, name in [('idle', 'with gun', 'Rifle Idle'), ('run_f', 'with gun', 'Run Forward'),
                                  ('fire', 'with gun', 'idle Firing Rifle'), ('crouch_idle', 'crouch with rifle', 'Crouch Idle'),
                                  ('jump', 'with gun', 'Rifle Jump Idle')]:
            objs = import_fbx(os.path.join(ANIMS, folder, name + '.fbx'), anim=True)
            src = next((o for o in objs if o.type == 'ARMATURE'), None)
            act = src.animation_data.action if src and src.animation_data else None
            if not act:
                print('SEM ACAO', cid); continue
            if arm.animation_data is None:
                arm.animation_data_create()
            arm.animation_data.action = act
            try:
                if act.slots:
                    arm.animation_data.action_slot = act.slots[0]
            except Exception:
                pass
            sc.frame_set(9 if cid not in ('reload',) else 24)
            bpy.context.view_layer.update()
            render('anim_' + cid)
            arm.animation_data.action = None
            for o in objs:
                bpy.data.objects.remove(o, do_unlink=True)
            try:
                bpy.data.actions.remove(act, do_unlink=True)
            except Exception:
                pass
        for o in list(bpy.data.objects):
            if o.type in {'CAMERA', 'LIGHT'} or (o.type == 'MESH' and o.name.startswith('Plane')):
                bpy.data.objects.remove(o, do_unlink=True)

    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    print('BLEND', OUT_BLEND)

    if do_export:
        bpy.ops.object.select_all(action='DESELECT')
        arm.select_set(True); mesh.select_set(True)
        bpy.context.view_layer.objects.active = arm
        bpy.ops.export_scene.fbx(
            filepath=OUT_FBX, use_selection=True, object_types={'ARMATURE', 'MESH'},
            add_leaf_bones=False, bake_anim=False, embed_textures=True, path_mode='COPY',
            mesh_smooth_type='FACE', use_mesh_modifiers=False,
        )
        print('FBX', OUT_FBX, os.path.getsize(OUT_FBX), 'bytes')
    print('OK')


main()
