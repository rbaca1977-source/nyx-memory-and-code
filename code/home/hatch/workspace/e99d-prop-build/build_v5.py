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

def lathe_cutter(name, center):
    # profile (r, z): straight 1.2 bore, quarter-round flare to 1.5 at the faces (z = +/-1.2)
    prof = [(0.0, -1.7), (1.5, -1.7), (1.5, -1.2)]
    for a_deg in (15, 30, 45, 60, 75):
        a = math.radians(a_deg)
        prof.append((1.2 + 0.3 * math.cos(a), -1.2 + 0.3 * math.sin(a)))
    prof.append((1.2, 0.9))
    for a_deg in (75, 60, 45, 30, 15):
        a = math.radians(a_deg)
        prof.append((1.2 + 0.3 * math.cos(a), 1.2 - 0.3 * math.sin(a)))
    prof.append((1.5, 1.7))
    prof.append((0.0, 1.7))
    bm = bmesh.new()
    verts = [bm.verts.new((r, 0.0, z)) for (r, z) in prof]
    edges = [bm.edges.new((verts[i], verts[i + 1])) for i in range(len(verts) - 1)]
    geom = verts + edges
    bmesh.ops.spin(bm, geom=geom, axis=(0, 0, 1), angle=math.radians(360), steps=48, use_merge=True)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.001)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = center
    return obj

PIN_Y = 9.0
HOOK_R_OUT = 3.1
HOOK_T = 2.4
CUT_Y = 11.5

bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

prop = import_stl(SRC)
zs = [v.co.z for v in prop.data.vertices if CUT_Y + 0.5 < v.co.y < CUT_Y + 3.5]
zc = (min(zs) + max(zs)) / 2.0
chopper = box("chop", (0, CUT_Y - 60, 2.4), (80, 120, 30))
bool_op(prop, chopper, 'DIFFERENCE')
blade = prop
blade.name = "BladeHookV5"

outer = cyl("hook_out", (0, PIN_Y, zc), HOOK_R_OUT, HOOK_T)
bore = lathe_cutter("bore_lathe", (0, PIN_Y, zc))
bool_op(outer, bore, 'DIFFERENCE')
slot = box("slot", (0, PIN_Y - 2.35, zc), (2.2, 5.1, HOOK_T + 2))
bevel(slot, 0.35, 3)
bool_op(outer, slot, 'DIFFERENCE')
hook = outer
print("HOOK nonmanifold:", nonmanifold(hook))

# neck: fully outboard of the hub plates (Y from 10.6), thicker (3.0) for a stronger bond to the twisted root
tang = box("tang", (0, 12.8, zc), (4.6, 4.4, 3.0))
bpy.ops.object.select_all(action='DESELECT')
for o in (blade, hook, tang):
    o.select_set(True)
bpy.context.view_layer.objects.active = blade
bpy.ops.object.join()
voxel(blade, 0.10)
print("BLADE FUSED nonmanifold:", nonmanifold(blade), "bbox:", [round(d, 2) for d in blade.dimensions])
blade.location.z -= zc
bpy.ops.object.transform_apply(location=True, rotation=False, scale=False)

# ray tests on the finished blade (hook center now at (0,9,0))
def count_hits(obj, x, y):
    origin = Vector((x, y, -6.0))
    d = Vector((0, 0, 1.0))
    hits = 0
    for _ in range(12):
        ok, loc, nrm, idx = obj.ray_cast(origin, d)
        if not ok:
            break
        hits += 1
        origin = loc + d * 0.01
    return hits

for label, x, y, exp in (("bore center", 0.0, 9.0, 0), ("bore inner far", 0.0, 10.0, 0),
                          ("mouth slot", 0.0, 7.0, 0), ("ring material", -2.2, 9.0, 2),
                          ("neck/root", 0.0, 13.0, 2), ("airfoil", 0.0, 30.0, 2)):
    h = count_hits(blade, x, y)
    print("RAY %s: hits=%d expected=%d %s" % (label, h, exp, "OK" if h == exp else "MISMATCH"))

export_stl(blade, os.path.join(OUT, "e99d-genblade-hook-CCW-v5.stl"))
print("EXPORTED CCW v5")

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
export_stl(cw, os.path.join(OUT, "e99d-genblade-hook-CW-v5.stl"))
print("EXPORTED CW v5")
bpy.data.objects.remove(cw, do_unlink=True)

# assembly v5 with hub v3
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
export_stl(asm, os.path.join(OUT, "e99d-prop-assembly-v5.stl"))
print("EXPORTED ASSEMBLY v5")

# renders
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
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.samples = 56
sc.cycles.device = 'CPU'

asm.data.materials.clear()
asm.data.materials.append(mat)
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
cam.location = (95, -105, 85)
cam_data.lens = 52
look_at((0, 0, -1))
sc.render.resolution_x = 1000
sc.render.resolution_y = 800
sc.render.filepath = OUT + "/e99d-prop-v5-preview.png"
bpy.ops.render.render(write_still=True)
print("RENDER DONE assembly")

bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
solo = import_stl(os.path.join(OUT, "e99d-genblade-hook-CCW-v5.stl"))
solo.data.materials.clear()
solo.data.materials.append(mat)
cam_data2 = bpy.data.cameras.new("Cam2")
cam2 = bpy.data.objects.new("Cam2", cam_data2)
bpy.context.scene.collection.objects.link(cam2)
bpy.context.scene.camera = cam2
def look_at2(target):
    d = Vector(target) - cam2.location
    cam2.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
for loc, energy, size in (((25, -15, 40), 900, 40), ((-30, 25, 25), 450, 40)):
    ld = bpy.data.lights.new("L2", 'AREA')
    ld.energy = energy
    ld.shape = 'DISK'
    ld.size = size
    lo = bpy.data.objects.new("L2", ld)
    bpy.context.scene.collection.objects.link(lo)
    lo.location = loc
    d = Vector((-2, 13, 0)) - lo.location
    lo.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
cam2.location = (-2, 13, 42)
cam_data2.lens = 60
look_at2((-2, 13, 0))
sc.render.resolution_x = 900
sc.render.resolution_y = 900
sc.render.filepath = OUT + "/blade-hook-v5-top.png"
bpy.ops.render.render(write_still=True)
print("RENDER DONE blade")
print("BUILD V5 DONE")
