import bpy, bmesh, math, os
from mathutils import Vector

SRC = os.path.expanduser("~/workspace/user/files/Propeller_Generator.stl")
OUT = os.path.expanduser("~/workspace/goals/customer-drone-propeller-hub-replication/files")

# ---------- helpers ----------
def clean_scene():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    for coll in (bpy.data.meshes, bpy.data.curves, bpy.data.cameras, bpy.data.lights):
        pass

def import_stl(path):
    bpy.ops.preferences.addon_enable(module='io_mesh_stl')
    before = set(bpy.data.objects)
    bpy.ops.import_mesh.stl(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    return new[0]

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

PIN_Y = 9.0        # pin distance from center (mm, photo-measured)
HOOK_R_OUT = 2.9   # hook outer radius
HOOK_R_IN = 1.2    # hook bore radius (for 2.0 pin + clearance)
HOOK_T = 2.4       # hook axial thickness
CUT_Y = 11.5       # where the generated blade is cut free of its hub

clean_scene()
prop = import_stl(SRC)
print("PROP bbox:", [round(d, 2) for d in prop.dimensions])

# --- measure blade root mid-plane z near the cut ---
zs = [v.co.z for v in prop.data.vertices if CUT_Y + 0.5 < v.co.y < CUT_Y + 3.5]
zc = (min(zs) + max(zs)) / 2.0
print("ROOT z range near cut: %.2f .. %.2f  center %.2f" % (min(zs), max(zs), zc))

# --- isolate +Y blade: chop everything with y < CUT_Y ---
chopper = box("chop", (0, CUT_Y - 60, 2.4), (80, 120, 30))
bool_op(prop, chopper, 'DIFFERENCE')
blade = prop
blade.name = "BladeHooked"
print("BLADE piece bbox:", [round(d, 2) for d in blade.dimensions], "nonmanifold:", nonmanifold(blade))

# --- hook: ring sector centered on the pin, mouth toward rotation center ---
outer = cyl("hook_out", (0, PIN_Y, zc), HOOK_R_OUT, HOOK_T)
inner = cyl("hook_in", (0, PIN_Y, zc), HOOK_R_IN, HOOK_T + 2)
bool_op(outer, inner, 'DIFFERENCE')
slot = box("slot", (0, PIN_Y - 2.6, zc), (2.6, 5.6, HOOK_T + 2))
bool_op(outer, slot, 'DIFFERENCE')
hook = outer
print("HOOK nonmanifold:", nonmanifold(hook))

# --- tang: flat block bridging hook to blade root ---
tang = box("tang", (0, 10.6, zc), (6.2, 7.4, 2.6))

# --- join and fuse ---
bpy.ops.object.select_all(action='DESELECT')
for o in (blade, hook, tang):
    o.select_set(True)
bpy.context.view_layer.objects.active = blade
bpy.ops.object.join()
voxel(blade, 0.12)
print("FUSED blade nonmanifold:", nonmanifold(blade), "bbox:", [round(d, 2) for d in blade.dimensions])

# recenter: hook plane to z=0
blade.location.z -= zc
bpy.ops.object.transform_apply(location=True, rotation=False, scale=False)
export_stl(blade, os.path.join(OUT, "e99d-genblade-hook-CCW-v2.stl"))
print("EXPORTED CCW")

# --- CW version: mirror across YZ plane (X -> -X), fix winding ---
bpy.ops.object.duplicate()
cw = bpy.context.active_object
cw.name = "BladeHookedCW"
cw.scale.x = -1.0
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
bpy.context.view_layer.objects.active = cw
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.flip_normals()
bpy.ops.object.mode_set(mode='OBJECT')
print("CW nonmanifold:", nonmanifold(cw))
export_stl(cw, os.path.join(OUT, "e99d-genblade-hook-CW-v2.stl"))
print("EXPORTED CW")
bpy.data.objects.remove(cw, do_unlink=True)

# ================= HUB v2 (sandwich, photo-corrected) =================
parts = []
# plates along Y: 8 wide (X) x 21 long (Y) x 1.1 thick, gap 2.6 between inner faces
for sgn in (+1, -1):
    p = box("plate", (0, 0, sgn * 1.85), (8, 21, 1.1))
    parts.append(p)
# pins at Y = +/-9 spanning the gap
for sgn in (+1, -1):
    pin = cyl("pin", (0, sgn * PIN_Y, 0), 1.0, 2.6)
    parts.append(pin)
# barrel below bottom plate
bar = cyl("barrel", (0, 0, -4.5), 3.25, 4.2)
parts.append(bar)
bpy.ops.object.select_all(action='DESELECT')
for o in parts:
    o.select_set(True)
hub = parts[0]
bpy.context.view_layer.objects.active = hub
bpy.ops.object.join()
voxel(hub, 0.25)
# bore through barrel + bottom plate (not through top plate)
bore = cyl("bore", (0, 0, -4.0), 1.6, 6.4)
bool_op(hub, bore, 'DIFFERENCE')
# screw hole through top plate only
screw = cyl("screw", (0, 0, 2.0), 1.0, 2.4)
bool_op(hub, screw, 'DIFFERENCE')
hub.name = "HubV2"
print("HUB nonmanifold:", nonmanifold(hub), "bbox:", [round(d, 2) for d in hub.dimensions])
export_stl(hub, os.path.join(OUT, "e99d-hub-v2.stl"))
print("EXPORTED HUB")

# ================= assembly reference =================
bpy.ops.object.duplicate()
blade_b = bpy.context.active_object
blade_b.name = "BladeB"
blade_b.rotation_euler = (0, 0, math.pi)
bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
bpy.ops.object.select_all(action='DESELECT')
for o in (blade, blade_b, hub):
    o.select_set(True)
bpy.context.view_layer.objects.active = blade
bpy.ops.object.join()
asm = blade
asm.name = "AssemblyV2"
export_stl(asm, os.path.join(OUT, "e99d-prop-assembly-v2.stl"))
print("EXPORTED ASSEMBLY bbox:", [round(d, 2) for d in asm.dimensions])
print("BUILD DONE")
