"""Stage 3a: unwrap body/jeans, enhance skin, bake PBR textures + AO."""
import bpy, math, os
import numpy as np

ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
RENDERS = os.path.join(ROOT, "renders", "characters", "urban_black_guy")
OUT = os.path.join(ROOT, "assets", "characters", "urban")
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.open_mainfile(filepath=os.path.join(RENDERS, "urban_stage2.blend"))
sc = bpy.context.scene
body = bpy.data.objects['GEO-body_male_realistic']
jeans = bpy.data.objects['jeans']

sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.use_denoising = False
sc.render.bake.margin = 16
sc.render.bake.use_clear = True

def unwrap(ob, angle=66, margin=0.004):
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True); bpy.context.view_layer.objects.active = ob
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(angle),
                             island_margin=margin, correct_aspect=True,
                             scale_to_bounds=False)
    bpy.ops.object.mode_set(mode='OBJECT')
    uv = np.array([d.uv[:] for d in ob.data.uv_layers.active.data])
    print('UNWRAP', ob.name, 'bounds', [round(v, 3) for v in uv.min(0)] +
          [round(v, 3) for v in uv.max(0)])

unwrap(body)
unwrap(jeans, margin=0.006)

# ---- rebuild the hair/beard mask with a softer hairline and fuller stubble
def smoothstep(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a))) if b != a else (1.0 if x >= b else 0.0)
    return t * t * (3 - 2 * t)

def hash01(p):
    n = math.sin(p.x * 127.1 + p.y * 311.7 + p.z * 74.7) * 43758.5453
    return n - math.floor(n)

def ellip(p, c, r):
    d = math.sqrt(((p.x - c[0]) / r[0]) ** 2 + ((p.y - c[1]) / r[1]) ** 2 + ((p.z - c[2]) / r[2]) ** 2)
    return 1 - smoothstep(0.70, 1.0, d)

def scalp_mask(p):
    if p.z < 1.70:
        return 0.0
    if p.y < -0.02:
        th = 1.797 + 0.022 * (abs(p.x) / 0.085) ** 2
    elif p.y > 0.03:
        th = 1.746
    else:
        t = smoothstep(-0.02, 0.03, p.y)
        th = (1.797 + 0.022 * (abs(p.x) / 0.085) ** 2) * (1 - t) + 1.746 * t
    edge = 0.020
    m = smoothstep(th - edge, th + edge * 0.4, p.z)
    if 0.0 < m < 1.0:
        m *= 0.70 + 0.30 * hash01(p)
    return m

def beard_mask(p):
    if p.y > -0.02:
        return 0.0
    m = 0.0
    m = max(m, ellip(p, (0, -0.158, 1.692), (0.042, 0.020, 0.009)) * 0.90)
    m = max(m, ellip(p, (0, -0.152, 1.632), (0.040, 0.026, 0.024)) * 1.0)
    m = max(m, ellip(p, (0, -0.162, 1.655), (0.014, 0.016, 0.009)) * 0.95)
    for s in (-1, 1):
        m = max(m, ellip(p, (s * 0.064, -0.108, 1.652), (0.034, 0.036, 0.034)) * 0.95)
        m = max(m, ellip(p, (s * 0.052, -0.130, 1.678), (0.030, 0.024, 0.026)) * 0.72)
        m = max(m, ellip(p, (s * 0.079, -0.042, 1.708), (0.012, 0.032, 0.034)) * 0.85)
    m *= 0.86 + 0.14 * hash01(p)
    return min(1.0, m)

def lip_mask(p):
    return ellip(p, (0, -0.162, 1.662), (0.034, 0.017, 0.010))

def nipple_mask(p):
    m = 0.0
    for s in (-1, 1):
        m = max(m, ellip(p, (s * 0.080, -0.164, 1.335), (0.016, 0.013, 0.011)))
    return m

me = body.data
old = me.color_attributes.get('hairmask')
if old:
    me.color_attributes.remove(old)
attr = me.color_attributes.new(name='hairmask', type='FLOAT_COLOR', domain='POINT')
for i, v in enumerate(me.vertices):
    h = max(scalp_mask(v.co), beard_mask(v.co))
    attr.data[i].color = (h, lip_mask(v.co), nipple_mask(v.co), 1.0)
print('MASK rebuilt')

# ---- skin material: stronger mottling and large-scale tone variation
skin = bpy.data.materials['skin']
nt = skin.node_tree
bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
tc = next(n for n in nt.nodes if n.type == 'TEX_COORD')
mix0 = next(n for n in nt.nodes if n.type == 'MIX_RGB'
            and abs(n.inputs['Color1'].default_value[0] - 0.052) < 0.01)
mix0.inputs['Color1'].default_value = (0.040, 0.018, 0.010, 1)
mix0.inputs['Color2'].default_value = (0.085, 0.038, 0.022, 1)
# textured buzz cut / stubble: high-frequency variation inside the hair mask
mix1 = next(n for n in nt.nodes if n.type == 'MIX_RGB'
            and abs(n.inputs['Color2'].default_value[0] - 0.009) < 0.0015
            and abs(n.inputs['Color2'].default_value[1] - 0.007) < 0.0015)
n5 = nt.nodes.new('ShaderNodeTexNoise'); n5.location = (-150, -350)
n5.inputs['Scale'].default_value = 950.0
n5.inputs['Detail'].default_value = 8.0
n5.inputs['Roughness'].default_value = 0.7
nt.links.new(tc.outputs['Object'], n5.inputs['Vector'])
mr5 = nt.nodes.new('ShaderNodeMapRange'); mr5.location = (20, -350)
mr5.inputs['From Min'].default_value = 0.30
mr5.inputs['From Max'].default_value = 0.70
mr5.inputs['To Min'].default_value = 0.30
mr5.inputs['To Max'].default_value = 1.45
nt.links.new(n5.outputs['Fac'], mr5.inputs['Value'])
mixH = nt.nodes.new('ShaderNodeMixRGB'); mixH.location = (-180, 30)
mixH.inputs['Color1'].default_value = (0.004, 0.003, 0.002, 1)
mixH.inputs['Color2'].default_value = (0.020, 0.015, 0.011, 1)
nt.links.new(mr5.outputs['Result'], mixH.inputs['Fac'])
nt.links.new(mixH.outputs['Color'], mix1.inputs['Color2'])
mix3 = next(n for n in nt.nodes if n.type == 'MIX_RGB'
            and abs(n.inputs['Color2'].default_value[0] - 0.012) < 0.002
            and abs(n.inputs['Color2'].default_value[1] - 0.005) < 0.002)
mix3.inputs['Color2'].default_value = (0.006, 0.003, 0.002, 1)
for link in list(nt.links):
    if link.from_node == mix3 and link.to_socket == bsdf.inputs['Base Color']:
        nt.links.remove(link)
n4 = nt.nodes.new('ShaderNodeTexNoise'); n4.location = (300, -250)
n4.inputs['Scale'].default_value = 2.4
n4.inputs['Detail'].default_value = 3.0
nt.links.new(tc.outputs['Object'], n4.inputs['Vector'])
mr4 = nt.nodes.new('ShaderNodeMapRange'); mr4.location = (450, -250)
mr4.inputs['From Min'].default_value = 0.35
mr4.inputs['From Max'].default_value = 0.65
mr4.inputs['To Min'].default_value = 0.92
mr4.inputs['To Max'].default_value = 1.08
nt.links.new(n4.outputs['Fac'], mr4.inputs['Value'])
mix4 = nt.nodes.new('ShaderNodeMixRGB'); mix4.location = (500, 100)
mix4.blend_type = 'MULTIPLY'; mix4.inputs['Fac'].default_value = 1.0
nt.links.new(mix3.outputs['Color'], mix4.inputs['Color1'])
nt.links.new(mr4.outputs['Result'], mix4.inputs['Color2'])
nt.links.new(mix4.outputs['Color'], bsdf.inputs['Base Color'])
bump = next(n for n in nt.nodes if n.type == 'BUMP')
bump.inputs['Strength'].default_value = 0.32
bump.inputs['Distance'].default_value = 0.0018
print('SKIN tuned')

def make_image(name, size, srgb):
    img = bpy.data.images.get(name)
    if img:
        bpy.data.images.remove(img)
    img = bpy.data.images.new(name, size, size, alpha=False, float_buffer=False)
    img.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'
    return img

def bake_to(ob, img, bake_type, samples=1, **kw):
    sc.cycles.samples = samples
    kw.setdefault('margin', 16)
    mat = ob.data.materials[0]
    nt2 = mat.node_tree
    node = nt2.nodes.new('ShaderNodeTexImage')
    node.image = img
    for n in nt2.nodes:
        n.select = False
    node.select = True
    nt2.nodes.active = node
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.bake(type=bake_type, **kw)
    path = os.path.join(OUT, img.name + '.png')
    img.filepath_raw = path
    img.file_format = 'PNG'
    img.save()
    print('BAKED', img.name)

# hide outfit while baking the body
for ob in sc.objects:
    if ob.type == 'MESH' and ob is not body:
        ob.hide_render = True

skin_base = make_image('skin_basecolor', 4096, True)
bake_to(body, skin_base, 'DIFFUSE', pass_filter={'COLOR'})
skin_rough = make_image('skin_roughness', 1024, False)
bake_to(body, skin_rough, 'ROUGHNESS')
skin_normal = make_image('skin_normal', 2048, False)
bake_to(body, skin_normal, 'NORMAL', normal_space='TANGENT')

# multiply AO into the base colour
def apply_ao(base_img, ao_img, strength):
    w, h = base_img.size
    bw, bh = ao_img.size
    a = np.array(base_img.pixels[:], dtype=np.float32).reshape(h, w, 4)
    b = np.array(ao_img.pixels[:], dtype=np.float32).reshape(bh, bw, 4)
    if (bw, bh) != (w, h):
        fy, fx = h // bh, w // bw
        b = np.repeat(np.repeat(b, fy, axis=0), fx, axis=1)
    fac = (1.0 - strength) + strength * np.clip(b[:, :, :3].mean(2), 0.0, 1.0)
    a[:, :, :3] *= fac[:, :, None]
    base_img.pixels = a.ravel()
    base_img.filepath_raw = os.path.join(OUT, base_img.name + '.png')
    base_img.file_format = 'PNG'
    base_img.save()
    print('AO applied', base_img.name)

# (AO maps are baked separately and kept as optional assets; not multiplied in)

# denim
for ob in sc.objects:
    ob.hide_render = False
for ob in sc.objects:
    if ob.type == 'MESH' and ob is not jeans:
        ob.hide_render = True
denim_base = make_image('denim_basecolor', 1024, True)
bake_to(jeans, denim_base, 'DIFFUSE', pass_filter={'COLOR'})
denim_rough = make_image('denim_roughness', 512, False)
bake_to(jeans, denim_rough, 'ROUGHNESS')
denim_normal = make_image('denim_normal', 1024, False)
bake_to(jeans, denim_normal, 'NORMAL', normal_space='TANGENT')
# (denim AO optional, not multiplied in)

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(RENDERS, 'urban_stage3.blend'))
print('DONE bake')
