import bpy, math, os
from mathutils import Vector

OUT = os.path.expanduser("~/workspace/blender-vase")
os.makedirs(OUT + "/renders", exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

def mat(name, rgb, rough=0.85):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    return m

CLAY   = mat("vase clay",   (0.34, 0.32, 0.30))
RELIEF = mat("relief",      (0.46, 0.44, 0.41))
DARK   = mat("dark accent", (0.04, 0.04, 0.04))
BONE   = mat("bone",        (0.66, 0.63, 0.58))
WATER  = mat("stream",      (0.52, 0.61, 0.65))
ROOFM  = mat("roof",        (0.20, 0.18, 0.17))

def assign(obj, material):
    if obj and obj.type == 'MESH':
        obj.data.materials.append(material)

# vase profile v3: belly widest, narrower mouth, 20cm tall
profile = [
    (0.001, 0.000), (0.042, 0.000), (0.048, 0.008), (0.050, 0.030),
    (0.048, 0.070), (0.042, 0.110), (0.038, 0.140), (0.034, 0.165),
    (0.036, 0.185), (0.039, 0.195), (0.037, 0.200),
    (0.032, 0.198), (0.029, 0.185), (0.027, 0.150), (0.028, 0.110),
    (0.033, 0.070), (0.036, 0.030), (0.030, 0.012), (0.001, 0.010),
]
verts = [(r, 0.0, z) for r, z in profile]
edges = [(i, i + 1) for i in range(len(verts) - 1)] + [(len(verts) - 1, 0)]
mesh = bpy.data.meshes.new("VaseMesh")
mesh.from_pydata(verts, edges, [])
mesh.update()
vase = bpy.data.objects.new("Vase", mesh)
bpy.context.collection.objects.link(vase)
screw = vase.modifiers.new("Lathe", 'SCREW')
screw.axis = 'Z'
screw.steps = 96
screw.render_steps = 96
screw.use_smooth_shade = True
bpy.context.view_layer.objects.active = vase
vase.select_set(True)
bpy.ops.object.modifier_apply(modifier="Lathe")
bpy.ops.object.shade_smooth()
assign(vase, CLAY)

def radius_at(z):
    pts = sorted(profile, key=lambda p: p[1])
    for i in range(len(pts) - 1):
        (r1, z1), (r2, z2) = pts[i], pts[i + 1]
        if z1 <= z <= z2 and z2 > z1:
            t = (z - z1) / (z2 - z1)
            return r1 + t * (r2 - r1)
    return pts[-1][0]

def surf(a, z, out=0.0):
    r = radius_at(z) + out
    return Vector((r * math.sin(a), -r * math.cos(a), z))

def box(name, loc, scale, material, rot_z=0.0, rot_x=0.0, rot_y=0.0):
    bpy.ops.mesh.primitive_cube_add(location=loc)
    o = bpy.context.object; o.name = name
    o.scale = scale
    o.rotation_euler = (rot_x, rot_y, rot_z)
    bpy.ops.object.transform_apply(scale=True)
    assign(o, material)
    return o

def sphere(name, loc, scale, material, rot_z=0.0):
    bpy.ops.mesh.primitive_uv_sphere_add(location=loc, segments=32, ring_count=16)
    o = bpy.context.object; o.name = name
    o.scale = scale
    o.rotation_euler = (0, 0, rot_z)
    bpy.ops.object.transform_apply(scale=True)
    bpy.ops.object.shade_smooth()
    assign(o, material)
    return o

def cone(name, loc, r1, r2, depth, material, rot_z=0.0, verts=24):
    bpy.ops.mesh.primitive_cone_add(location=loc, radius1=r1, radius2=r2, depth=depth, vertices=verts)
    o = bpy.context.object; o.name = name
    o.rotation_euler = (0, 0, rot_z)
    assign(o, material)
    return o

def cyl(name, loc, r, depth, material, rot_z=0.0):
    bpy.ops.mesh.primitive_cylinder_add(location=loc, radius=r, depth=depth, vertices=20)
    o = bpy.context.object; o.name = name
    o.rotation_euler = (0, 0, rot_z)
    assign(o, material)
    return o

# terrain band — subtle
bpy.ops.mesh.primitive_torus_add(location=(0, 0, 0.075), major_radius=radius_at(0.075) + 0.001,
                                 minor_radius=0.0045, major_segments=96, minor_segments=12)
band = bpy.context.object; band.name = "TerrainBand"
band.scale = (1, 1, 0.5)
bpy.ops.object.transform_apply(scale=True)
assign(band, RELIEF)

# cottage (front-left, above the band)
a_c = -0.55
cz = 0.104
base = surf(a_c, cz, out=-0.004)
box("CottageWalls", base + Vector((0, 0, 0.008)), (0.020, 0.008, 0.014), RELIEF, rot_z=a_c)
r = cone("CottageRoof", base + Vector((0, 0, 0.030)), 0.026, 0.0, 0.020, ROOFM, verts=4)
r.rotation_euler = (0, 0, a_c + math.radians(45))
ch = surf(a_c + 0.12, cz + 0.038, out=0.004)
box("Chimney", ch, (0.004, 0.004, 0.009), DARK, rot_z=a_c)
door_p = surf(a_c - 0.07, cz + 0.004, out=0.005)
box("CottageDoor", door_p, (0.0045, 0.002, 0.008), DARK, rot_z=a_c - 0.07)
win_p = surf(a_c + 0.16, cz + 0.010, out=0.005)
box("CottageWindow", win_p, (0.004, 0.002, 0.004), DARK, rot_z=a_c + 0.16)

def pine(a, z, h=0.036):
    p = surf(a, z, out=-0.002)
    cyl("Trunk", p + Vector((0, 0, h * 0.18)), 0.0026, h * 0.36, DARK, rot_z=a)
    cone("PineLow",  p + Vector((0, 0, h * 0.52)), 0.013, 0.0, h * 0.55, RELIEF, rot_z=a)
    cone("PineHigh", p + Vector((0, 0, h * 0.82)), 0.009, 0.0, h * 0.45, RELIEF, rot_z=a)

pine(-1.05, 0.098, 0.042)
pine(-0.90, 0.108, 0.030)
pine( 0.66, 0.102, 0.038)
pine( 0.92, 0.094, 0.028)
pine( 0.34, 0.112, 0.026)

# stream discs from cottage down across the front
path = [(-0.40, 0.096), (-0.27, 0.084), (-0.14, 0.072), (0.02, 0.062), (0.16, 0.052), (0.27, 0.040), (0.33, 0.028)]
for i, (a, z) in enumerate(path):
    p = surf(a, z, out=0.0005)
    sphere(f"Stream{i}", p, (0.0125 - i * 0.0007, 0.006, 0.003), WATER, rot_z=a)

# skull, forefront center, below the band
a_s = 0.02
skull_base = surf(a_s, 0.020, out=0.008)
sphere("SkullCranium", skull_base + Vector((0, 0, 0.020)), (0.019, 0.017, 0.020), BONE, rot_z=a_s)
box("SkullJaw", skull_base + Vector((0, -0.002, 0.002)), (0.012, 0.0095, 0.008), BONE, rot_z=a_s)
for side in (-1, 1):
    ep = surf(a_s + side * 0.14, 0.037, out=0.020)
    sphere("EyeSocket", ep, (0.0058, 0.0034, 0.007), DARK)
np_ = surf(a_s, 0.027, out=0.022)
cone("Nose", np_, 0.0038, 0.0005, 0.007, DARK, verts=12).rotation_euler = (math.radians(90), 0, a_s)
for i in range(3):
    tp = surf(a_s + (i - 1) * 0.06, 0.019, out=0.018)
    box("ToothLine", tp, (0.0008, 0.0014, 0.0042), DARK, rot_z=a_s + (i - 1) * 0.06)

# raven perched on TOP of the cranium, pushed forward so it silhouettes
rb = surf(a_s, 0.020, out=0.011) + Vector((0, 0, 0.043))
body = sphere("RavenBody", rb, (0.0105, 0.014, 0.010), DARK, rot_z=a_s)
body.rotation_euler = (math.radians(-18), 0, a_s)
sphere("RavenHead", rb + Vector((0.001, -0.010, 0.008)), (0.0062, 0.0062, 0.0062), DARK)
beak = cone("RavenBeak", rb + Vector((0.001, -0.017, 0.008)), 0.0026, 0.0, 0.010, DARK, verts=12)
beak.rotation_euler = (math.radians(100), 0, a_s)
box("RavenTail", rb + Vector((-0.001, 0.012, 0.004)), (0.0055, 0.011, 0.0018), DARK, rot_z=a_s, rot_x=math.radians(28))

world = bpy.data.worlds.new("W"); scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.13, 0.13, 0.15, 1)
world.node_tree.nodes["Background"].inputs[1].default_value = 0.3

def light(name, loc, energy, size=0.25):
    ld = bpy.data.lights.new(name, 'AREA'); ld.energy = energy; ld.shape = 'DISK'; ld.size = size
    lo = bpy.data.objects.new(name, ld); lo.location = loc
    bpy.context.collection.objects.link(lo)
    lo.rotation_euler = (Vector((0, 0, 0.10)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return lo

light("Key",  (-0.25, -0.30, 0.38), 5.0)
light("Fill", ( 0.30, -0.22, 0.14), 1.6)
light("Rim",  ( 0.05,  0.30, 0.30), 3.5)

cam_data = bpy.data.cameras.new("Cam")
cam = bpy.data.objects.new("Cam", cam_data)
bpy.context.collection.objects.link(cam)
scene.camera = cam
target = Vector((0, 0, 0.098))

scene.render.engine = 'CYCLES'
scene.cycles.samples = 64
scene.cycles.use_denoising = False
scene.cycles.device = 'CPU'
scene.render.resolution_x = 700
scene.render.resolution_y = 875

views = {
    "front": Vector((0.0, -0.36, 0.12)),
    "angle_left": Vector((-0.27, -0.25, 0.14)),
    "angle_right": Vector((0.27, -0.25, 0.14)),
}
for name, pos in views.items():
    cam.location = pos
    cam.rotation_euler = (target - pos).to_track_quat('-Z', 'Y').to_euler()
    scene.render.filepath = f"{OUT}/renders/vase_{name}.png"
    bpy.ops.render.render(write_still=True)

bpy.ops.wm.save_as_mainfile(filepath=f"{OUT}/gothic_vase.blend")
bpy.ops.object.select_all(action='SELECT')
# global_scale=1000: scene is modeled in meters, STL/slicers read millimeters.
# Without this the 20cm vase exports as 0.2 units tall.
bpy.ops.export_mesh.stl(filepath=f"{OUT}/gothic_vase.stl", global_scale=1000.0)
print("DONE")
