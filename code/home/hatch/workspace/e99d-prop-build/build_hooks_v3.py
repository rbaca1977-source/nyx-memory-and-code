import bpy, bmesh, math, os
from mathutils import Vector

SRC = os.path.expanduser("~/workspace/user/files/Propeller_Generator.stl")
OUT = os.path.expanduser("~/workspace/goals/customer-drone-propeller-hub-replication/files")

def import_stl(path):
    bpy.ops.preferences.addon_enable(module='io_mesh_stl')
    before = set(bpy.data.objects)
    bpy.ops.import_mesh.stl(filepath=path)
    return [o for o in bpy.data.objects if o not in before][0]

def export_stl(obj, path):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.export_mesh.stl(filepath=path, use_selection=True, global_scale=1.0)

def bool_op(obj, cutter, op):
    bpy.context.view_layer.objects.active = obj
    mod = obj.modifiers.new("bool", 'BOOLEAN')
    mod.operation = op
    mod.solver = 'EXACT'
    mod.object = cutter
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(cutter, do_unlink=True)

def box(name, center, size):
    bpy.ops.mesh.primitive_cube_add(location=center)
    o = bpy.context.active_object
    o.name = name
    o.dimensions = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return o

def cyl(name, center, radius, depth):
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=radius, depth=depth, location=center)
    o = bpy.context.active_object
    o.name = name
    return o

def nonmanifold(obj):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    n = sum(1 for e in bm.edges if not e.is_manifold)
    bm.free()
    return n

def voxel(obj, size):
    obj.data.remesh_voxel_size = size
    obj.data.remesh_voxel_adaptivity = 0.0
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.voxel_remesh()

PIN_Y = 9.0
HOOK_R_OUT = 3.1    # ring stands proud of the neck, like the real boss
HOOK_R_IN = 1.2
HOOK_T = 2.4
CUT_Y = 11.5

bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

prop = import_stl(SRC)
zs = [v.co.z for v in prop.data.vertices if CUT_Y + 0.5 < v.co.y < CUT_Y + 3.5]
zc = (min(zs) + max(zs)) / 2.0
print("root z center: %.2f" % zc)

chopper = box("chop", (0, CUT_Y - 60, 2.4), (80, 120, 30))
bool_op(prop, chopper, 'DIFFERENCE')
blade = prop
blade.name = "BladeHookV3"

# hook ring: full annulus first
outer = cyl("hook_out", (0, PIN_Y, zc), HOOK_R_OUT, HOOK_T)
inner = cyl("hook_in", (0, PIN_Y, zc), HOOK_R_IN, HOOK_T + 2)
bool_op(outer, inner, 'DIFFERENCE')
# mouth: 2.2-wide slot from the center side, stopping just past hook center
slot = box("slot", (0, PIN_Y - 2.35, zc), (2.2, 5.1, HOOK_T + 2))
bool_op(outer, slot, 'DIFFERENCE')
hook = outer
print("HOOK nonmanifold:", nonmanifold(hook))

# neck: outboard of the bore only (starts at Y=10.3, bore edge is 10.2), narrower than the ring
tang = box("tang", (0, 12.45, zc), (4.6, 4.3, HOOK_T))

bpy.ops.object.select_all(action='DESELECT')
for o in (blade, hook, tang):
    o.select_set(True)
bpy.context.view_layer.objects.active = blade
bpy.ops.object.join()
voxel(blade, 0.12)
print("FUSED nonmanifold:", nonmanifold(blade), "bbox:", [round(d, 2) for d in blade.dimensions])

blade.location.z -= zc
bpy.ops.object.transform_apply(location=True, rotation=False, scale=False)
export_stl(blade, os.path.join(OUT, "e99d-genblade-hook-CCW-v3.stl"))
print("EXPORTED CCW v3")

bpy.ops.object.duplicate()
cw = bpy.context.active_object
cw.name = "BladeHookCWv3"
cw.scale.x = -1.0
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
bpy.context.view_layer.objects.active = cw
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.flip_normals()
bpy.ops.object.mode_set(mode='OBJECT')
print("CW nonmanifold:", nonmanifold(cw))
export_stl(cw, os.path.join(OUT, "e99d-genblade-hook-CW-v3.stl"))
print("EXPORTED CW v3")
bpy.data.objects.remove(cw, do_unlink=True)

# ---------- assembly v3: hub v2 from file + two CCW blades ----------
hub = import_stl(os.path.join(OUT, "e99d-hub-v2.stl"))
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
print("ASSEMBLY bbox:", [round(d, 2) for d in asm.dimensions])
export_stl(asm, os.path.join(OUT, "e99d-prop-assembly-v3.stl"))
print("EXPORTED ASSEMBLY v3")

# ---------- renders ----------
mat = bpy.data.materials.new("gray")
mat.use_nodes = True
bsdf = mat.node_tree.nodes["Principled BSDF"]
bsdf.inputs["Base Color"].default_value = (0.33, 0.33, 0.35, 1)
bsdf.inputs["Roughness"].default_value = 0.55
asm.data.materials.clear()
asm.data.materials.append(mat)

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

for loc, energy, size in (((60, -40, 90), 900, 60), ((-70, 50, 30), 450, 50)):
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
sc.cycles.samples = 56
sc.cycles.device = 'CPU'

# full assembly
cam.location = (95, -105, 85)
cam_data.lens = 52
look_at((0, 0, -1))
sc.render.resolution_x = 1000
sc.render.resolution_y = 800
sc.render.filepath = OUT + "/e99d-prop-v3-preview.png"
bpy.ops.render.render(write_still=True)
print("RENDER DONE assembly")

# blade alone, top view of the hook end: hide hub by rendering a fresh import
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
solo = import_stl(os.path.join(OUT, "e99d-genblade-hook-CCW-v3.stl"))
solo.data.materials.clear()
solo.data.materials.append(mat)
cam.location = (-2, 14, 44)
cam_data.lens = 62
look_at((-2, 13, 0))
sc.render.resolution_x = 900
sc.render.resolution_y = 900
sc.render.filepath = OUT + "/blade-hook-v3-top.png"
bpy.ops.render.render(write_still=True)
print("RENDER DONE solo top")
print("BUILD V3 DONE")
