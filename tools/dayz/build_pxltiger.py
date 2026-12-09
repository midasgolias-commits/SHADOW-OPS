"""Exporta o pxltiger (fonte das animacoes) como GLB limpo, com as 10 acoes."""
import bpy, os, json

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, r"assets\zombies\sketchfab\pxltiger\scene.gltf")
OUTDIR = os.path.join(ROOT, "assets", "zombies", "game")
os.makedirs(OUTDIR, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)

ico = bpy.data.objects.get("Icosphere")
if ico:
    bpy.data.objects.remove(ico, do_unlink=True)
    print("Icosphere removido")

arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
arm.name = "PxltigerRig"
meshes = [o for o in bpy.data.objects if o.type == "MESH" and any(m.type == "ARMATURE" for m in o.modifiers)]
print("rig", arm.name, "malhas", len(meshes))

# remove acoes que nao sejam as 10
KEEP = {"Idle", "Walk", "Walk1", "Run", "Attack", "FallingBack", "FallingForward",
        "Walk_InPlace", "Run_InPlace", "Walk1_InPlace"}
for a in list(bpy.data.actions):
    if a.name not in KEEP:
        print("removendo acao", a.name)
        bpy.data.actions.remove(a)

# deixa Idle ativa
ad = arm.animation_data or arm.animation_data_create()
ad.action = bpy.data.actions.get("Idle")
try:
    if ad.action and ad.action.slots:
        ad.action_slot = ad.action.slots[0]
except Exception:
    pass

bpy.ops.object.select_all(action="SELECT")
ico = bpy.data.objects.get("Icosphere")
if ico:
    ico.select_set(False)
bpy.context.view_layer.objects.active = arm

glb = os.path.join(OUTDIR, "zombie_pxltiger.glb")
bpy.ops.export_scene.gltf(filepath=glb, use_selection=True, export_yup=True,
                          export_animations=True, export_animation_mode="ACTIONS",
                          export_nla_strips=False)
print("GLB", glb, os.path.getsize(glb))
print("ACOES", sorted(a.name for a in bpy.data.actions))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUTDIR, "zombie_pxltiger.blend"))
print("FIM")
