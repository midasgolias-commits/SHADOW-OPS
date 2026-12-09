"""Prepara o Military Tactical Suit (Sketchfab, FBX) para QA no Blender.

- Importa o FBX (rig Mixamo, 87 ossos).
- Religa as texturas da pasta textures/ (o FBX veio com caminhos quebrados).
- Reconstrói materiais simples (albedo + normal) para o jogo.
- Ajusta a altura para 1,84 m (mesma do soldado).
- Renderiza frente / 3/4 / lado / costas de corpo inteiro.

Uso:
  blender --background --factory-startup --python tools/military/prep_military.py
"""
import bpy
import os
import math
from mathutils import Vector

ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
BASE = os.path.join(ROOT, "renders", "characters", "military")
SRC = os.path.join(BASE, "source_fbx", "Anim_Idle_MIL_R5.fbx")
TEX = os.path.join(BASE, "source_fbx", "textures")
OUT = os.path.join(BASE, "qa")
os.makedirs(OUT, exist_ok=True)

TARGET_HEIGHT = 1.84

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=SRC, use_anim=False, automatic_bone_orientation=False,
                         ignore_leaf_bones=False)

arm = next(o for o in bpy.context.scene.objects if o.type == 'ARMATURE')
meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH' and o.parent == arm]
print("ARMATURE", arm.name, "bones", len(arm.data.bones), "meshes", len(meshes), "scale", tuple(arm.scale))

# ---- escala: altura do esqueleto (HeadTop_End -> menor pé) ----
top = arm.data.bones['mixamorig:HeadTop_End'].head_local.z
low = min(arm.data.bones[n].head_local.z for n in ('mixamorig:LeftToeBase', 'mixamorig:RightToeBase'))
h = top - low
factor = TARGET_HEIGHT / h
print("ALTURA repouso", round(h, 4), "fator", round(factor, 5))
arm.scale = (factor, factor, factor)
bpy.context.view_layer.update()

# ---- religa texturas ----
files = {}
for f in os.listdir(TEX):
    files[f.lower()] = os.path.join(TEX, f)
for img in list(bpy.data.images):
    if img.name in ('Render Result', 'Viewer Node'):
        continue
    base = os.path.basename(img.filepath.replace('\\', '/')).lower()
    hit = files.get(base)
    if hit:
        img.filepath = hit
        img.reload()
        print("TEX OK", img.name, img.size[:], base)
    else:
        print("TEX FALTA", img.name, base, os.path.exists(img.filepath))

print("=== MATERIAIS ===")
for m in bpy.data.materials:
    if not m.use_nodes:
        continue
    nodes = m.node_tree.nodes
    imgs = [(n.image.name if n.image else '?') for n in nodes if n.type == 'TEX_IMAGE']
    print("mat", m.name, "imgs", imgs)


def tex_for(mat_name, kind):
    """Procura a textura do material pelo prefixo (albedo/normal)."""
    norm = lambda s: ''.join(ch for ch in s.lower() if ch.isalnum())
    key = norm(mat_name)
    cands = []
    for low, path in files.items():
        base = os.path.basename(low)
        if kind not in base:
            continue
        # nome do material costuma ser prefixo do arquivo (Mil_Suit_R5 -> Mil_Suit_R5_albedo)
        stem = low.rsplit('.', 1)[0]
        stem = stem.replace('albedo', '').replace('normal', '').strip('_- ')
        score = 0
        if norm(stem).startswith(key):
            score = len(key)
        elif key.startswith(norm(stem)):
            score = len(stem)
        if score:
            cands.append((score, path))
    cands.sort(reverse=True)
    return cands[0][1] if cands else None


def make_material(m):
    """Reconstrói o material: Principled + albedo (sRGB) + normal (não-cor)."""
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); out.location = (600, 0)
    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled'); bsdf.location = (280, 0)
    nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    bsdf.inputs['Roughness'].default_value = 0.78
    bsdf.inputs['Metallic'].default_value = 0.0
    alb = tex_for(m.name, 'albedo')
    nor = tex_for(m.name, 'normal')
    if alb:
        n = nt.nodes.new('ShaderNodeTexImage'); n.location = (-380, 260); n.image = bpy.data.images.load(alb, check_existing=True)
        n.image.colorspace_settings.name = 'sRGB'
        nt.links.new(n.outputs['Color'], bsdf.inputs['Base Color'])
        print("  albedo", m.name, "->", os.path.basename(alb))
    if nor:
        n = nt.nodes.new('ShaderNodeTexImage'); n.location = (-380, -220); n.image = bpy.data.images.load(nor, check_existing=True)
        n.image.colorspace_settings.name = 'Non-Color'
        nm = nt.nodes.new('ShaderNodeNormalMap'); nm.location = (-80, -220)
        nt.links.new(n.outputs['Color'], nm.inputs['Color'])
        nt.links.new(nm.outputs['Normal'], bsdf.inputs['Normal'])
        print("  normal", m.name, "->", os.path.basename(nor))
    # olhos: brilho
    if 'eye' in m.name.lower():
        bsdf.inputs['Roughness'].default_value = 0.15


for m in bpy.data.materials:
    if m.users and m.name not in ('QA_Floor',):
        make_material(m)

# ---- caixa real deformada (pose de repouso) ----
deps = bpy.context.evaluated_depsgraph_get()
mins = Vector((1e9, 1e9, 1e9)); maxs = Vector((-1e9, -1e9, -1e9))
for o in meshes:
    ev = o.evaluated_get(deps)
    me = ev.to_mesh()
    mw = ev.matrix_world
    for v in me.vertices:
        w = mw @ v.co
        for i in range(3):
            mins[i] = min(mins[i], w[i]); maxs[i] = max(maxs[i], w[i])
    ev.to_mesh_clear()
center = (mins + maxs) / 2
size = maxs - mins
print("CAIXA", tuple(round(v, 3) for v in mins), tuple(round(v, 3) for v in maxs),
      "tam", tuple(round(v, 3) for v in size))

# ---- cena de QA ----
bpy.ops.mesh.primitive_plane_add(size=8, location=(center.x, center.y, mins.z))
floor = bpy.context.object
fm = bpy.data.materials.new('QA_Floor'); fm.use_nodes = True
fb = next(n for n in fm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
fb.inputs['Base Color'].default_value = (0.16, 0.17, 0.2, 1); fb.inputs['Roughness'].default_value = .9
floor.data.materials.append(fm)

world = bpy.data.worlds.new("World"); bpy.context.scene.world = world; world.use_nodes = True
bg = world.node_tree.nodes.get('Background'); bg.inputs[0].default_value = (0.035, 0.04, 0.05, 1); bg.inputs[1].default_value = .55

def add_area(name, loc, energy, color, s):
    d = bpy.data.lights.new(name, 'AREA'); d.energy = energy; d.color = color; d.size = s
    o = bpy.data.objects.new(name, d); bpy.context.scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (center - o.location).to_track_quat('-Z', 'Y').to_euler()

add_area("Key", center + Vector((2.8, -3.5, 1.8)), 700, (1.0, .95, .88), 3)
add_area("Fill", center + Vector((-3.6, -2.2, 1.0)), 350, (.7, .8, 1.0), 4)
add_area("Rim", center + Vector((0, 3.5, 2.4)), 600, (1.0, .9, .78), 2.5)

cam_data = bpy.data.cameras.new("QA_Cam"); cam = bpy.data.objects.new("QA_Cam", cam_data)
bpy.context.scene.collection.objects.link(cam); bpy.context.scene.camera = cam
cam_data.lens = 60

sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE_NEXT'
sc.render.resolution_x = 700; sc.render.resolution_y = 900
sc.eevee.taa_render_samples = 24
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Medium High Contrast'

target = Vector((center.x, center.y, min(maxs.z, mins.z + TARGET_HEIGHT) * .5))
dist = TARGET_HEIGHT * 1.9
for name, pos in {
    "front": target + Vector((0, -dist, 0.05)),
    "three_quarter": target + Vector((dist * .7, -dist * .7, 0.05)),
    "side": target + Vector((dist, 0, 0.05)),
    "back": target + Vector((0, dist, 0.05)),
}.items():
    cam.location = pos
    cam.rotation_euler = (target - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(OUT, f"military_{name}.png")
    bpy.ops.render.render(write_still=True)
    print("RENDER", sc.render.filepath)

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BASE, "military_prep.blend"))
print("SALVO", os.path.join(BASE, "military_prep.blend"))
