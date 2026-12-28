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

def cyl(name, center, radius, depth, vertices=48):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=center)
    o = bpy.context.active_object
    o.name = name
    return o

def bevel(obj, width, segments=3):
    bpy.context.view_layer.objects.active = obj
    mod = obj.modifiers.new("bev", 'BEVEL')
    mod.width = width
    mod.segments = segments
    bpy.ops.object.modifier_apply(modifier=mod.name)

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
HOOK_R_OUT = 3.1
HOOK_R_IN = 1.2
HOOK_T = 2.4
CUT_Y = 11.5

bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

# ================= BLADE v4: rounded hook inner =================
prop = import_stl(SRC)
zs = [v.co.z for v in prop.data.vertices if CUT_Y + 0.5 < v.co.y < CUT_Y + 3.5]
zc = (min(zs) + max(zs)) / 2.0
chopper = box("chop", (0, CUT_Y - 60, 2.4), (80, 120, 30))
bool_op(prop, chopper, 'DIFFERENCE')
blade = prop
blade.name = "BladeHookV4"

# ring
outer = cyl("hook_out", (0, PIN_Y, zc), HOOK_R_OUT, HOOK_T)
# rounded bore cutter: straight core + torus at each rim -> flared, rounded entry both faces
core = cyl("bore_core", (0, PIN_Y, zc), HOOK_R_IN, 1.9)
cutters = [core]
for sgn in (+1, -1):
    bpy.ops.mesh.primitive_torus_add(major_radius=HOOK_R_IN, minor_radius=0.25,
                                     location=(0, PIN_Y, zc + sgn * 0.95))
    t = bpy.context.active_object
    t.name = "bore_rim"
    cutters.append(t)
bpy.ops.object.select_all(action='DESELECT')
for o in cutters:
    o.select_set(True)
bore_cutter = cutters[0]
bpy.context.view_layer.objects.active = bore_cutter
bpy.ops.object.join()
voxel(bore_cutter, 0.06)
bool_op(outer, bore_cutter, 'DIFFERENCE')
# mouth slot with rounded edges (rounds the mouth's inner corners)
slot = box("slot", (0, PIN_Y - 2.35, zc), (2.2, 5.1, HOOK_T + 2))
bevel(slot, 0.35, 3)
bool_op(outer, slot, 'DIFFERENCE')
hook = outer
print("HOOK nonmanifold:", nonmanifold(hook))

tang = box("tang", (0, 12.45, zc), (4.6, 4.3, HOOK_T))
bpy.ops.object.select_all(action='DESELECT')
for o in (blade, hook, tang):
    o.select_set(True)
bpy.context.view_layer.objects.active = blade
bpy.ops.object.join()
voxel(blade, 0.10)
print("BLADE FUSED nonmanifold:", nonmanifold(blade), "bbox:", [round(d, 2) for d in blade.dimensions])
blade.location.z -= zc
bpy.ops.object.transform_apply(location=True, rotation=False, scale=False)
export_stl(blade, os.path.join(OUT, "e99d-genblade-hook-CCW-v4.stl"))
print("EXPORTED CCW v4")

bpy.ops.object.duplicate()
cw = bpy.context.active_object
cw.scale.x = -1.0
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
bpy.context.view_layer.objects.active = cw
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.flip_normals()
bpy.ops.object.mode_set(mode='OBJECT')
print("CW nonmanifold:", nonmanifold(cw))
export_stl(cw, os.path.join(OUT, "e99d-genblade-hook-CW-v4.stl"))
print("EXPORTED CW v4")
bpy.data.objects.remove(cw, do_unlink=True)
bpy.data.objects.remove(blade, do_unlink=True)

# ================= HUB v3: rounded edges =================
parts = []
for sgn in (+1, -1):
    # stadium plate: box + end cylinders, beveled rims
    plate_parts = []
    b1 = box("plate_core", (0, 0, sgn * 1.85), (8, 13, 1.1))
    plate_parts.append(b1)
    for esgn in (+1, -1):
        cap = cyl("plate_cap", (0, esgn * 6.5, sgn * 1.85), 4.0, 1.1)
        plate_parts.append(cap)
    bpy.ops.object.select_all(action='DESELECT')
    for o in plate_parts:
        o.select_set(True)
    plate = plate_parts[0]
    bpy.context.view_layer.objects.active = plate
    bpy.ops.object.join()
    bevel(plate, 0.38, 3)
    parts.append(plate)
for sgn in (+1, -1):
    pin = cyl("pin", (0, sgn * PIN_Y, 0), 1.0, 2.6)
    parts.append(pin)
bar = cyl("barrel", (0, 0, -4.5), 3.25, 4.2)
bevel(bar, 0.35, 3)
parts.append(bar)
bpy.ops.object.select_all(action='DESELECT')
for o in parts:
    o.select_set(True)
hub = parts[0]
bpy.context.view_layer.objects.active = hub
bpy.ops.object.join()
voxel(hub, 0.12)
bore = cyl("bore", (0, 0, -4.0), 1.6, 6.4)
bool_op(hub, bore, 'DIFFERENCE')
screw = cyl("screw", (0, 0, 2.0), 1.0, 2.4)
bool_op(hub, screw, 'DIFFERENCE')
hub.name = "HubV3"
print("HUB nonmanifold:", nonmanifold(hub), "bbox:", [round(d, 2) for d in hub.dimensions])
export_stl(hub, os.path.join(OUT, "e99d-hub-v3.stl"))
print("EXPORTED HUB v3")
bpy.data.objects.remove(hub, do_unlink=True)

# ================= ASSEMBLY v4 =================
blade = import_stl(os.path.join(OUT, "e99d-genblade-hook-CCW-v4.stl"))
hub = import_stl(os.path.join(OUT, "e99d-hub-v3.stl"))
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
export_stl(asm, os.path.join(OUT, "e99d-prop-assembly-v4.stl"))
print("EXPORTED ASSEMBLY v4")

# ================= RENDERS =================
mat = bpy.data.materials.new("gray")
mat.use_nodes = True
bsdf = mat.node_tree.nodes["Principled BSDF"]
bsdf.inputs["Base Color"].default_value = (0.33, 0.33, 0.35, 1)
bsdf.inputs["Roughness"].default_value = 0.55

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

def add_lights(target):
    for loc, energy, size in (((60, -40, 90), 900, 60), ((-70, 50, 30), 450, 50)):
        ld = bpy.data.lights.new("L", 'AREA')
        ld.energy = energy
        ld.shape = 'DISK'
        ld.size = size
        lo = bpy.data.objects.new("L", ld)
        bpy.context.scene.collection.objects.link(lo)
        lo.location = loc
        d = Vector(target) - lo.location
        lo.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.samples = 56
sc.cycles.device = 'CPU'

asm.data.materials.clear()
asm.data.materials.append(mat)
add_lights((0, 0, 0))
cam.location = (95, -105, 85)
cam_data.lens = 52
look_at((0, 0, -1))
sc.render.resolution_x = 1000
sc.render.resolution_y = 800
sc.render.filepath = OUT + "/e99d-prop-v4-preview.png"
bpy.ops.render.render(write_still=True)
print("RENDER DONE assembly")

# hub solo close-up
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
solo_hub = import_stl(os.path.join(OUT, "e99d-hub-v3.stl"))
solo_hub.data.materials.clear()
solo_hub.data.materials.append(mat)
cam_data2 = bpy.data.cameras.new("Cam2")
cam2 = bpy.data.objects.new("Cam2", cam_data2)
bpy.context.scene.collection.objects.link(cam2)
bpy.context.scene.camera = cam2
def look_at2(target):
    d = Vector(target) - cam2.location
    cam2.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
for loc, energy, size in (((25, -20, 35), 700, 40), ((-25, 20, 15), 350, 40)):
    ld = bpy.data.lights.new("L2", 'AREA')
    ld.energy = energy
    ld.shape = 'DISK'
    ld.size = size
    lo = bpy.data.objects.new("L2", ld)
    bpy.context.scene.collection.objects.link(lo)
    lo.location = loc
    d = Vector((0, 0, -1)) - lo.location
    lo.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
cam2.location = (26, -30, 20)
cam_data2.lens = 55
look_at2((0, 0, -1))
sc.render.resolution_x = 900
sc.render.resolution_y = 900
sc.render.filepath = OUT + "/hub-v3-closeup.png"
bpy.ops.render.render(write_still=True)
print("RENDER DONE hub")

# blade solo top (hook inner rounding)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
solo = import_stl(os.path.join(OUT, "e99d-genblade-hook-CCW-v4.stl"))
solo.data.materials.clear()
solo.data.materials.append(mat)
cam_data3 = bpy.data.cameras.new("Cam3")
cam3 = bpy.data.objects.new("Cam3", cam_data3)
bpy.context.scene.collection.objects.link(cam3)
bpy.context.scene.camera = cam3
def look_at3(target):
    d = Vector(target) - cam3.location
    cam3.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
for loc, energy, size in (((25, -15, 40), 900, 40), ((-30, 25, 25), 450, 40)):
    ld = bpy.data.lights.new("L3", 'AREA')
    ld.energy = energy
    ld.shape = 'DISK'
    ld.size = size
    lo = bpy.data.objects.new("L3", ld)
    bpy.context.scene.collection.objects.link(lo)
    lo.location = loc
    d = Vector((-2, 13, 0)) - lo.location
    lo.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
cam3.location = (-2, 13, 42)
cam_data3.lens = 60
look_at3((-2, 13, 0))
sc.render.filepath = OUT + "/blade-hook-v4-top.png"
bpy.ops.render.render(write_still=True)
print("RENDER DONE blade")
print("BUILD V4 DONE")
