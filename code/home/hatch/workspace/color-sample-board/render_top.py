import bpy, os
from mathutils import Vector
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = 24
scene.cycles.use_denoising = False
scene.render.resolution_x = 900
scene.render.resolution_y = 900
w = scene.world or bpy.data.worlds.new("w")
scene.world = w
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[1].default_value = 0.25
tile = bpy.data.objects["tile-base"]
board = bpy.data.objects["board-base"]
board.hide_render = True
m = bpy.data.materials.new("dark")
m.use_nodes = True
m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.35, 0.33, 0.38, 1)
m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.7
tile.data.materials.clear(); tile.data.materials.append(m)
ld = bpy.data.lights.new("s", 'SUN'); ld.energy = 2.0
s = bpy.data.objects.new("s", ld); scene.collection.objects.link(s)
s.rotation_euler = (0.6, 0.2, -0.5)
cd = bpy.data.cameras.new("c"); cd.type = 'ORTHO'; cd.ortho_scale = 0.062
cam = bpy.data.objects.new("c", cd); scene.collection.objects.link(cam)
cam.location = (0, 0, 0.1)
cam.rotation_euler = (0, 0, 0)
scene.camera = cam
scene.render.filepath = os.path.expanduser("~/workspace/color-sample-board/preview-tile-ortho.png")
bpy.ops.render.render(write_still=True)
print("ORTHO DONE")
