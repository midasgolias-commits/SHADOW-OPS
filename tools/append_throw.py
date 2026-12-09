"""Adiciona o arremesso de granada (janela 50..72 do clipe Mixamo) a um GLB já assado.

O clipe é retargetado só nos ossos de tronco/braços com Copy Rotation em espaço de mundo,
assado numa ação 'throw' e exportado junto com as ações que o blend já tem. Assim os
personagens com rig próprio (soldier, military, thug2) também animam o arremesso.

Uso:
  blender --background --factory-startup --python tools/append_throw.py -- <soldier|military|thug2>
"""
import bpy, os, sys, json, struct, re, shutil, tempfile

ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
CLIP = os.path.join(ROOT, "assets", "anims", "with gun", "Grenade Throw.fbx")
TMP_TEX = os.path.join(tempfile.gettempdir(), "opencode", "soldier_tex")
START, END = 50, 72
UPPER = re.compile(r'(Spine|Neck|Head|Shoulder|Arm|Hand|Thumb|Index|Middle|Ring|Pinky)')

TARGETS = {
    "soldier": {
        "blend": os.path.join(ROOT, "renders", "characters", "soldier_baked.blend"),
        "glb": os.path.join(ROOT, "assets", "characters", "soldier.glb"),
        "qa": os.path.join(ROOT, "renders", "characters", "soldier_qa", "throw"),
        "scale_cm": True,     # soldado: GLB em centímetros (o jogo aplica .01)
        "rest_scale": .01,    # o blend de trabalho fica em centímetros
        "quality": 80,
    },
    "military": {
        "blend": os.path.join(ROOT, "renders", "characters", "military", "military_baked.blend"),
        "glb": os.path.join(ROOT, "assets", "characters", "military.glb"),
        "qa": os.path.join(ROOT, "renders", "characters", "military", "qa_baked", "throw"),
        "scale_cm": False,
        "quality": 80,
    },
    "thug2": {
        "blend": os.path.join(ROOT, "renders", "characters", "thug2", "thug2_baked.blend"),
        "glb": os.path.join(ROOT, "assets", "characters", "thug2.glb"),
        "qa": os.path.join(ROOT, "renders", "characters", "thug2", "qa_baked", "throw"),
        "scale_cm": False,
        "quality": 82,
    },
}


def args():
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    return a[0] if a else 'thug2'


def setup_qa(outdir):
    sc = bpy.context.scene
    camd = bpy.data.cameras.new('qa_cam'); cam = bpy.data.objects.new('qa_cam', camd)
    sc.collection.objects.link(cam); sc.camera = cam; camd.lens = 55
    from mathutils import Vector
    cam.location = Vector((2.5, -3.5, 1.55))
    cam.rotation_euler = (Vector((0, 0, 1.0)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
    sc.render.resolution_x = 540; sc.render.resolution_y = 760
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    sc.eevee.taa_render_samples = 12
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Medium High Contrast'
    if sc.world is None:
        sc.world = bpy.data.worlds.new('W')
    sc.world.use_nodes = True
    sc.world.node_tree.nodes['Background'].inputs[0].default_value = (.05, .055, .065, 1)
    sc.world.node_tree.nodes['Background'].inputs[1].default_value = .6
    bpy.ops.mesh.primitive_plane_add(size=8, location=(0, 0, 0))
    fl = bpy.context.object
    fm = bpy.data.materials.new('qa_floor'); fm.use_nodes = True
    next(n for n in fm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (.16, .17, .19, 1)
    fl.data.materials.append(fm)

    def area(name, loc, e, c, s):
        d = bpy.data.lights.new(name, 'AREA'); d.energy = e; d.color = c; d.size = s
        o = bpy.data.objects.new(name, d); sc.collection.objects.link(o); o.location = loc
        o.rotation_euler = (Vector((0, 0, 1.1)) - o.location).to_track_quat('-Z', 'Y').to_euler()
    area('K', (2.5, -3.5, 3), 650, (1, .95, .9), 3.2)
    area('F', (-3, -2, 1.8), 260, (.7, .8, 1), 4)
    area('R', (0, 3.5, 3), 500, (1, .9, .8), 3)
    os.makedirs(outdir, exist_ok=True)
    return cam


def cleanup_qa():
    for o in list(bpy.data.objects):
        if o.name.startswith('qa_') or (o.type == 'MESH' and o.name.startswith('Plane')):
            bpy.data.objects.remove(o, do_unlink=True)


def resize_images():
    """Mesma redução do bake_soldier: 2048 rosto/corpo, 1024 roupas, 512 olhos etc. (só na memória, não salva)."""
    if os.path.isdir(TMP_TEX):
        shutil.rmtree(TMP_TEX, ignore_errors=True)
    os.makedirs(TMP_TEX, exist_ok=True)
    for img in list(bpy.data.images):
        if img.name == 'Render Result' or img.size[0] == 0 or img.size[1] == 0:
            continue
        name = img.name
        if any(k in name for k in ('Head', 'Body')):
            side = 2048
        elif any(k in name for k in ('Eye', 'Teeth', 'Tongue', 'Cornea', 'Tear', 'Nails', 'Eyelash')):
            side = 512
        else:
            side = 1024
        w, h = img.size
        if max(w, h) > side:
            k = side / max(w, h)
            img.scale(max(1, int(w * k)), max(1, int(h * k)))
        cs = img.colorspace_settings.name
        path = os.path.join(TMP_TEX, re.sub(r'[^A-Za-z0-9_.-]+', '_', name) + '.png')
        img.filepath_raw = path
        img.file_format = 'PNG'
        img.save()
        new = bpy.data.images.load(path)
        new.name = name
        try:
            new.colorspace_settings.name = cs
        except Exception:
            pass
        for mat in bpy.data.materials:
            if mat.use_nodes:
                for n in mat.node_tree.nodes:
                    if n.type == 'TEX_IMAGE' and n.image is img:
                        n.image = new
        bpy.data.images.remove(img)
        print('TEX', name, '->', new.size[:])


def main():
    tag = args()
    if tag not in TARGETS:
        raise SystemExit('alvo invalido: ' + tag)
    cfg = TARGETS[tag]
    print('==== ALVO', tag)
    bpy.ops.wm.open_mainfile(filepath=cfg['blend'])
    arm = bpy.data.objects['Armature']
    meshes = [o for o in bpy.data.objects if o.type == 'MESH' and o.parent == arm]
    if cfg.get('rest_scale'):
        arm.scale = (cfg['rest_scale'],) * 3   # soldado: blend de trabalho em centímetros (reexecução segura)
    bpy.context.scene.render.fps = 30
    arm.animation_data_create()
    arm.animation_data.action = None

    # remove uma ação throw antiga (reexecução segura)
    old = bpy.data.actions.get('throw')
    if old:
        bpy.data.actions.remove(old)

    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=CLIP, use_anim=True, automatic_bone_orientation=False, ignore_leaf_bones=False)
    src = next(o for o in (set(bpy.data.objects) - before) if o.type == 'ARMATURE')
    act = src.animation_data.action
    print('fonte', act.name, 'range', tuple(round(v, 1) for v in act.frame_range))

    targets = []
    for pb in arm.pose.bones:
        if not UPPER.search(pb.name):
            continue
        if not src.pose.bones.get(pb.name):
            continue
        c = pb.constraints.new('COPY_ROTATION')
        c.name = 'RT_THROW'; c.target = src; c.subtarget = pb.name
        c.target_space = 'WORLD'; c.owner_space = 'WORLD'
        targets.append(pb.name)
    print('ossos retarget', len(targets))

    sc = bpy.context.scene
    sc.frame_start = START; sc.frame_end = END; sc.frame_set(START)
    bpy.ops.object.select_all(action='DESELECT')
    arm.select_set(True); bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='POSE')
    bpy.ops.pose.select_all(action='DESELECT')
    for n in targets:
        pb = arm.pose.bones.get(n)
        if pb:
            pb.bone.select = True
    bpy.ops.nla.bake(frame_start=START, frame_end=END, step=1, only_selected=True,
                     visual_keying=True, clear_constraints=True, clear_parents=False,
                     use_current_action=False, bake_types={'POSE'})
    bpy.ops.object.mode_set(mode='OBJECT')
    baked = arm.animation_data.action
    baked.name = 'throw'; baked.use_fake_user = True
    # o exportador glTF usa o tempo ABSOLUTO dos quadros; desloca para começar no 1 como as outras ações
    shift = START - 1
    for fc in baked.fcurves:
        for kp in fc.keyframe_points:
            kp.co.x -= shift
            kp.handle_left.x -= shift
            kp.handle_right.x -= shift
        fc.update()
    print('assado', tuple(round(v, 1) for v in baked.frame_range), 'fcurves', len(baked.fcurves), 'shift', shift)
    arm.animation_data.action = None

    for o in set(bpy.data.objects) - before:
        bpy.data.objects.remove(o, do_unlink=True)
    if act.name in bpy.data.actions:
        bpy.data.actions.remove(act)

    # QA: 3 quadros do arremesso
    setup_qa(cfg['qa'])
    arm.animation_data.action = baked
    try:
        if baked.slots:
            arm.animation_data.action_slot = baked.slots[0]
    except Exception:
        pass
    for name, f in (('armando', 1), ('soltura', 11), ('final', END - START - 1)):
        sc.frame_set(f); bpy.context.view_layer.update()
        sc.render.filepath = os.path.join(cfg['qa'], name + '.png')
        bpy.ops.render.render(write_still=True)
        print('QA', name, f)
    arm.animation_data.action = None
    cleanup_qa()

    # NLA para o exportador enxergar todas as ações (menos a ação padrão vazia)
    for t in list(arm.animation_data.nla_tracks):
        arm.animation_data.nla_tracks.remove(t)
    kept = 0
    for a in sorted(bpy.data.actions, key=lambda x: x.name):
        if a.name == 'Armature|Default' or not a.fcurves:
            continue
        tr = arm.animation_data.nla_tracks.new(); tr.name = a.name
        st = tr.strips.new(a.name, int(a.frame_range[0]), a); st.name = a.name
        tr.mute = True; kept += 1
    print('NLA', kept)

    # salva o blend ANTES de mexer em escala/texturas (o blend de trabalho fica em cm e com texturas cheias)
    bpy.ops.wm.save_as_mainfile(filepath=cfg['blend'])
    print('BLEND salvo')

    if cfg['scale_cm']:
        arm.scale = (1.0, 1.0, 1.0)   # convenção do jogo: GLB em centímetros
        bpy.context.view_layer.update()
    if cfg['scale_cm']:
        resize_images()

    bpy.ops.object.select_all(action='DESELECT')
    arm.select_set(True)
    for m in meshes:
        m.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.export_scene.gltf(
        filepath=cfg['glb'], export_format='GLB', use_selection=True, export_apply=False,
        export_yup=True, export_skins=True, export_morph=False,
        export_animations=True, export_animation_mode='ACTIONS', export_nla_strips=True,
        export_anim_single_armature=True, export_optimize_animation_size=True,
        export_optimize_animation_keep_anim_armature=True, export_force_sampling=True,
        export_frame_range=False, export_rest_position_armature=True,
        export_materials='EXPORT', export_image_format='WEBP', export_image_quality=cfg['quality'],
        export_extras=False, export_cameras=False, export_lights=False,
    )
    print('GLB', cfg['glb'], os.path.getsize(cfg['glb']), 'bytes')

    data = open(cfg['glb'], 'rb').read()
    clen = struct.unpack_from('<I', data, 12)[0]
    js = json.loads(data[20:20 + clen].decode('utf-8'))
    anims = [a.get('name') for a in js.get('animations', [])]
    print('GLB anims', len(anims), 'throw?', 'throw' in anims)
    print('extras', sorted(set(anims) - {a.name for a in bpy.data.actions}))
    print('NAO salvar depois do export (texturas reduzidas ficam só na memória)')


main()
