import bpy, os
from mathutils import Vector

BASE = os.path.expanduser("~/workspace/goals/customer-drone-propeller-hub-replication/files/")

bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
bpy.ops.preferences.addon_enable(module='io_mesh_stl')
before = set(bpy.data.objects)
bpy.ops.import_mesh.stl(filepath=BASE + "e99d-genblade-hook-CCW-v2.stl")
blade = [o for o in bpy.data.objects if o not in before][0]

mat = bpy.data.materials.new("gray")
mat.use_nodes = True
bsdf = mat.node_tree.nodes["Principled BSDF"]
bsdf.inputs["Base Color"].default_value = (0.32, 0.32, 0.34, 1)
bsdf.inputs["Roughness"].default_value = 0.55
blade.data.materials.clear()
blade.data.materials.append(mat)

world = bpy.data.worlds.new("W")
bpy.context.scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1)
world.node_tree.nodes["Background"].inputs[1].default_value = 0.5

cam_data = bpy.data.cameras.new("Cam")
cam = bpy.data.objects.new("Cam", cam_data)
bpy.context.scene.collection.objects.link(cam)
bpy.context.scene.camera = cam

def look_at(target):
    d = Vector(target) - cam.location
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

for loc, energy, size in (((25, -15, 40), 900, 40), ((-30, 25, 25), 450, 40)):
    ld = bpy.data.lights.new("L", 'AREA')
    ld.energy = energy
    ld.shape = 'DISK'
    ld.size = size
    lo = bpy.data.objects.new("L", ld)
    bpy.context.scene.collection.objects.link(lo)
    lo.location = loc
    d = Vector((-2, 13, 0)) - lo.location
    lo.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.samples = 48
sc.cycles.device = 'CPU'
sc.render.resolution_x = 900
sc.render.resolution_y = 900

# top-down close-up of the root/hook
cam.location = (-2, 13, 42)
cam_data.lens = 60
look_at((-2, 13, 0))
sc.render.filepath = BASE + "blade-hook-top.png"
bpy.ops.render.render(write_still=True)
print("RENDER DONE top")

# angled close-up
cam.location = (22, -6, 20)
look_at((-2, 12, 0))
sc.render.filepath = BASE + "blade-hook-angle.png"
bpy.ops.render.render(write_still=True)
print("RENDER DONE angle")
