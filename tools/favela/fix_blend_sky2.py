import bpy

scene = bpy.context.scene
nt = scene.world.node_tree
gmix = next(n for n in nt.nodes if n.type == "MIX_RGB" and n.blend_type == "MIX")
gmix.inputs["Fac"].default_value = 0.10
hs = next(n for n in nt.nodes if n.type == "HUE_SAT")
hs.inputs["Saturation"].default_value = 1.20
out = bpy.path.abspath("//favela_test.blend")
bpy.ops.wm.save_as_mainfile(filepath=out)
print("SALVO", out, "mix", gmix.inputs["Fac"].default_value, "sat", hs.inputs["Saturation"].default_value)
