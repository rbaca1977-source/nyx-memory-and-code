import bpy, math, os
from mathutils import Vector

BASE = os.path.expanduser("~/workspace/goals/customer-drone-propeller-hub-replication/files/")

bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
bpy.ops.preferences.addon_enable(module='io_mesh_stl')

def imp(name):
    before = set(bpy.data.objects)
    bpy.ops.import_mesh.stl(filepath=BASE + name)
    return [o for o in bpy.data.objects if o not in before][0]

blade = imp("e99d-genblade-hook-CCW-v2.stl")
hub = imp("e99d-hub-v2.stl")

bpy.ops.object.select_all(action='DESELECT')
blade.select_set(True)
bpy.context.view_layer.objects.active = blade
bpy.ops.object.duplicate()
blade_b = bpy.context.active_object
blade_b.rotation_euler = (0, 0, math.pi)
bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)

bpy.ops.object.select_all(action='DESELECT')
for o in (blade, blade_b, hub):
    o.select_set(True)
bpy.context.view_layer.objects.active = blade
bpy.ops.object.join()
asm = blade
asm.name = "AssemblyV2"
print("ASSEMBLY bbox:", [round(d, 2) for d in asm.dimensions])

bpy.ops.object.select_all(action='DESELECT')
asm.select_set(True)
bpy.context.view_layer.objects.active = asm
bpy.ops.export_mesh.stl(filepath=BASE + "e99d-prop-assembly-v2.stl", use_selection=True, global_scale=1.0)
print("ASSEMBLY EXPORTED")

# ---------- render ----------
mat = bpy.data.materials.new("gray")
mat.use_nodes = True
bsdf = mat.node_tree.nodes["Principled BSDF"]
bsdf.inputs["Base Color"].default_value = (0.35, 0.35, 0.37, 1)
bsdf.inputs["Roughness"].default_value = 0.6
asm.data.materials.clear()
asm.data.materials.append(mat)

world = bpy.data.worlds.new("W")
bpy.context.scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1)
world.node_tree.nodes["Background"].inputs[1].default_value = 0.5

def look_at(cam, target):
    d = Vector(target) - cam.location
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

cam_data = bpy.data.cameras.new("Cam")
cam = bpy.data.objects.new("Cam", cam_data)
bpy.context.scene.collection.objects.link(cam)
cam.location = (95, -105, 85)
look_at(cam, (0, 0, -1))
cam_data.lens = 52
bpy.context.scene.camera = cam

for loc, energy, size in (((60, -40, 90), 900, 60), ((-70, 50, 30), 400, 50)):
    ld = bpy.data.lights.new("L", 'AREA')
    ld.energy = energy
    ld.shape = 'DISK'
    ld.size = size
    lo = bpy.data.objects.new("L", ld)
    bpy.context.scene.collection.objects.link(lo)
    lo.location = loc
    d = Vector((0, 0, 0)) - lo.location
    lo.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.samples = 64
sc.cycles.device = 'CPU'
sc.render.resolution_x = 1000
sc.render.resolution_y = 800
sc.render.filepath = BASE + "e99d-prop-v2-preview.png"
bpy.ops.render.render(write_still=True)
print("RENDER DONE", sc.render.filepath)
