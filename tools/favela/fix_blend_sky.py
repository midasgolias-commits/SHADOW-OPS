import os

import bpy

scene = bpy.context.scene
nt = scene.world.node_tree
env = next(n for n in nt.nodes if n.type == "TEX_ENVIRONMENT")
tc = next(n for n in nt.nodes if n.type == "TEX_COORD")
mp = next((n for n in nt.nodes if n.type == "MAPPING"), None)
if mp:
    for l in list(mp.inputs["Vector"].links):
        nt.links.remove(l)
    for l in list(mp.outputs["Vector"].links):
        nt.links.remove(l)
for l in list(env.inputs["Vector"].links):
    nt.links.remove(l)
nt.links.new(tc.outputs["Generated"], env.inputs["Vector"])
out = bpy.path.abspath("//favela_test.blend")
bpy.ops.wm.save_as_mainfile(filepath=out)
print("SALVO", out)
