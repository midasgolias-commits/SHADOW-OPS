"""Veste o Thug 2 (malha estática) no esqueleto Mixamo do bot.fbx e testa as animações.

- Importa o bot.fbx, mantém só o esqueleto (A-pose, 41 ossos, cm).
- Importa o Thug 2, junta as 4 malhas, escala para 1,854 m, gira para olhar -Y
  (mesma convenção do bot/soldado) e apoia os pés no chão.
- Parenteia com pesos automáticos.
- Testa idle/run/fire com as animações reais e renderiza QA.
- Exporta assets/characters/thug2.glb em centímetros (o jogo aplica escala .01).

Uso:
  blender --background --factory-startup --python tools/thug2/rig_thug2.py -- [--export]
"""
import bpy
import os
import sys
import math
from mathutils import Vector, Matrix

ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
BOT = os.path.join(ROOT, "assets", "characters", "bot.fbx")
THUG = os.path.join(ROOT, "renders", "characters", "thug2", "thug_2.glb")
ANIMS = os.path.join(ROOT, "assets", "anims")
OUT_GLB = os.path.join(ROOT, "assets", "characters", "thug2.glb")
OUT_BLEND = os.path.join(ROOT, "renders", "characters", "thug2", "thug2_rigged.blend")
QA = os.path.join(ROOT, "renders", "characters", "thug2", "qa_rig")
os.makedirs(QA, exist_ok=True)

TARGET_HEIGHT = 1.854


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


def main():
    do_export = '--export' in sys.argv
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps = 30

    # ---- esqueleto do bot (A-pose) ----
    bot_objs = import_fbx(BOT, anim=False)
    arm = next(o for o in bot_objs if o.type == 'ARMATURE')
    for o in bot_objs:
        if o is not arm:
            bpy.data.objects.remove(o, do_unlink=True)
    arm.name = 'Armature'
    arm.show_in_front = True
    print('RIG', arm.name, 'bones', len(arm.data.bones), 'scale', tuple(arm.scale))

    # ---- Thug 2: 4 malhas, sem rig ----
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=THUG)
    thug = [o for o in bpy.data.objects if o not in before and o.type == 'MESH']
    print('THUG malhas', [o.name for o in thug])
    bpy.ops.object.select_all(action='DESELECT')
    for o in thug:
        o.select_set(True)
    bpy.context.view_layer.objects.active = thug[0]
    bpy.ops.object.join()
    mesh = bpy.context.object
    mesh.name = 'Thug2'
    print('THUG tris', sum(len(p.vertices) - 2 for p in mesh.data.polygons), 'verts', len(mesh.data.vertices))

    # limpa hierarquia do GLB (fica só a malha)
    mw = mesh.matrix_world.copy()
    mesh.parent = None
    mesh.matrix_world = mw

    # escala / rotação / posição: 1,854 m, olhando -Y, pés no chão
    mins, maxs = bounds([mesh])
    h = maxs.z - mins.z
    s = TARGET_HEIGHT / h
    mesh.scale = (s, s, s)
    mesh.rotation_euler = (0, 0, math.pi)
    bpy.context.view_layer.update()
    mins, maxs = bounds([mesh])
    mesh.location.x -= (mins.x + maxs.x) / 2
    mesh.location.y -= (mins.y + maxs.y) / 2
    mesh.location.z -= mins.z
    bpy.context.view_layer.update()
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    mins, maxs = bounds([mesh])
    print('THUG caixa', tuple(round(v, 3) for v in mins), tuple(round(v, 3) for v in maxs))

    # ---- pesos automáticos ----
    bpy.ops.object.select_all(action='DESELECT')
    mesh.select_set(True)
    arm.select_set(True)
    bpy.context.view_layer.objects.active = arm
    print('calculando pesos automáticos...')
    bpy.ops.object.parent_set(type='ARMATURE_AUTO')
    bpy.context.view_layer.update()

    # confere grupos
    names = sorted(vg.name for vg in mesh.vertex_groups)
    print('GRUPOS', len(names), names[:50])
    mod = next((m for m in mesh.modifiers if m.type == 'ARMATURE'), None)
    print('MOD', mod.name if mod else None, 'arm', mod.object.name if mod else None)

    # ---- QA: pose de repouso + idle + run + fire ----
    cam_data = bpy.data.cameras.new('Cam'); cam = bpy.data.objects.new('Cam', cam_data)
    bpy.context.scene.collection.objects.link(cam); bpy.context.scene.camera = cam
    cam_data.lens = 62
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
    sc.render.resolution_x = 640; sc.render.resolution_y = 900
    sc.eevee.taa_render_samples = 20
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Medium High Contrast'

    world = bpy.data.worlds.new('W'); sc.world = world; world.use_nodes = True
    bg = world.node_tree.nodes['Background']; bg.inputs[0].default_value = (.035, .04, .05, 1); bg.inputs[1].default_value = .7
    bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 0, 0))
    fl = bpy.context.object
    fm = bpy.data.materials.new('floor'); fm.use_nodes = True
    fb = next(n for n in fm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    fb.inputs['Base Color'].default_value = (.17, .18, .21, 1); fb.inputs['Roughness'].default_value = .9
    fl.data.materials.append(fm)

    def area(name, loc, e, c, s):
        d = bpy.data.lights.new(name, 'AREA'); d.energy = e; d.color = c; d.size = s
        o = bpy.data.objects.new(name, d); sc.collection.objects.link(o)
        o.location = loc; o.rotation_euler = (Vector((0, 0, 1.0)) - o.location).to_track_quat('-Z', 'Y').to_euler()
    area('Key', Vector((2.8, -3.5, 2.2)), 900, (1, .95, .88), 3.5)
    area('Fill', Vector((-3.5, -2.0, 1.2)), 400, (.7, .8, 1), 4)
    area('Rim', Vector((0.5, 3.5, 2.8)), 700, (1, .9, .78), 3)
    area('Front', Vector((0, -4, 1.2)), 250, (.85, .9, 1), 3)

    target = Vector((0, 0, .95))

    def render(name):
        cam.location = Vector((2.4, -3.6, 1.55))
        cam.rotation_euler = (target - cam.location).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = os.path.join(QA, name + '.png')
        bpy.ops.render.render(write_still=True)
        print('RENDER', sc.render.filepath)

    render('rest')

    # animações reais: importa o FBX e usa a ação no rig do bot
    for cid, folder, name in [('idle', 'with gun', 'Rifle Idle'), ('run_f', 'with gun', 'Run Forward'),
                              ('fire', 'with gun', 'idle Firing Rifle'), ('crouch_idle', 'crouch with rifle', 'Crouch Idle')]:
        clip_objs = import_fbx(os.path.join(ANIMS, folder, name + '.fbx'), anim=True)
        src = next((o for o in clip_objs if o.type == 'ARMATURE'), None)
        act = src.animation_data.action if src and src.animation_data else None
        if not act:
            print('SEM ACAO', cid)
            continue
        print('TESTE', cid, 'frames', tuple(act.frame_range))
        if arm.animation_data is None:
            arm.animation_data_create()
        arm.animation_data.action = act
        try:
            if act.slots:
                arm.animation_data.action_slot = act.slots[0]
        except Exception:
            pass
        f = min(int(act.frame_range[0]) + 8, int(act.frame_range[1]))
        sc.frame_set(f)
        bpy.context.view_layer.update()
        render('anim_' + cid)
        arm.animation_data.action = None
        for o in clip_objs:
            bpy.data.objects.remove(o, do_unlink=True)
        try:
            bpy.data.actions.remove(act, do_unlink=True)
        except Exception:
            pass

    # limpa QA
    for o in list(bpy.data.objects):
        if o.type in {'CAMERA', 'LIGHT'} or (o.type == 'MESH' and o.name.startswith('Plane')):
            bpy.data.objects.remove(o, do_unlink=True)

    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    print('BLEND', OUT_BLEND)

    if do_export:
        # dados em centímetros e raiz sem escala: o jogo aplica .01 (mesma convenção do soldado)
        arm.scale = (1, 1, 1)
        bpy.context.view_layer.update()
        mins, maxs = bounds([mesh])
        print('EXPORT caixa mundo', tuple(round(v, 2) for v in mins), tuple(round(v, 2) for v in maxs))
        bpy.ops.object.select_all(action='DESELECT')
        arm.select_set(True); mesh.select_set(True)
        bpy.context.view_layer.objects.active = arm
        bpy.ops.export_scene.gltf(
            filepath=OUT_GLB, export_format='GLB', use_selection=True, export_apply=False,
            export_yup=True, export_skins=True, export_morph=False, export_animations=False,
            export_materials='EXPORT', export_image_format='WEBP', export_image_quality=82,
            export_cameras=False, export_lights=False,
        )
        print('GLB', OUT_GLB, os.path.getsize(OUT_GLB), 'bytes')

        # inspeciona o GLB
        import struct, json
        data = open(OUT_GLB, 'rb').read()
        clen = struct.unpack_from('<I', data, 12)[0]
        js = json.loads(data[20:20 + clen].decode('utf-8'))
        print('GLB nodes', len(js.get('nodes', [])), 'skins', len(js.get('skins', [])),
              'meshes', len(js.get('meshes', [])), 'anims', len(js.get('animations', [])))
        for i in js['scenes'][0]['nodes']:
            nd = js['nodes'][i]
            print('GLB root', i, nd.get('name'), 'scale', nd.get('scale'), 'translation', nd.get('translation'))
        mins = [1e9] * 3; maxs = [-1e9] * 3
        for m in js.get('meshes', []):
            for p in m.get('primitives', []):
                a = js['accessors'][p['attributes']['POSITION']]
                if 'min' in a:
                    for i in range(3):
                        mins[i] = min(mins[i], a['min'][i]); maxs[i] = max(maxs[i], a['max'][i])
        print('GLB POS bounds', [round(v, 1) for v in mins], [round(v, 1) for v in maxs])
    print('OK')


main()
