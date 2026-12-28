#!/usr/bin/env python3
"""
Corner Hekate Hide — corner-unit remodel of the stepped tiered stand
(obj_1_Body1.stl) with Hekate relief decor.

Design (all dims mm, built in meters per workspace convention):
  - Corner wedge: 90 deg back corner at origin, wall edges 230 mm along +X and +Y,
    short wing-end faces (60 mm), front = circular arc (center (40,40), r=191).
  - 3 stepped tiers rising toward the back corner: tops at z=30 / 52 / 100,
    front boundaries inset 0 / 16 / 32 from the base footprint. Walls stay plain.
  - Fluted band: vertical half-round ribs (r=3.2) along the front arc and both
    wing faces, z 0.5..25.5.
  - Curved tower: cylinder r=36 at the +X wing end (192,38), top z=92 + cap lip.
  - Hekate relief on the diagonal front faces only:
      triple-moon medallion in a ring (tier-3 face, 45 deg),
      crossed keys (tier-3 face, 19 deg), torch (tier-3 face, 71 deg),
      sparkle star dots (tier-2 + tier-3 faces),
      one continuous tapered serpent along the tier-1 step ledge, wing to wing.
  - Additive build -> join duplicates -> voxel remesh 1.2 mm -> STL export
    (legacy exporter, global_scale=1000). Named source parts kept in the .blend
    in a hidden 'SourceParts' collection.
"""
import bpy, math, os
from mathutils import Vector, Matrix

MM = 0.001
OUT_DIR = '/home/hatch/workspace/corner-hekate-hide'
CX, CY = 40.0, 40.0            # front arc center (mm)
WALL = 230.0                   # wall edge length (mm)

# ---------------------------------------------------------------- helpers
def bake_obj(ob):
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

def apply_matrix(ob, M):
    ob.matrix_world = M @ ob.matrix_world
    bake_obj(ob)

def outline_area(pts):
    a = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i]; x2, y2 = pts[(i + 1) % len(pts)]
        a += x1 * y2 - x2 * y1
    return a / 2.0

def prism(name, outline, z0, z1):
    """Vertical prism from a 2D outline (mm). Auto-fixes winding."""
    pts = list(outline)
    if outline_area(pts) < 0:
        pts.reverse()
    n = len(pts)
    verts = [(x * MM, y * MM, z0 * MM) for x, y in pts] + \
            [(x * MM, y * MM, z1 * MM) for x, y in pts]
    faces = [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, j, n + j, n + i))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    return ob

def add_cylinder(name, r, depth, loc, rot=(0, 0, 0), verts=32):
    bpy.ops.mesh.primitive_cylinder_add(radius=r * MM, depth=depth * MM,
                                        vertices=verts,
                                        location=(loc[0] * MM, loc[1] * MM, loc[2] * MM),
                                        rotation=rot)
    ob = bpy.context.object; ob.name = name; bake_obj(ob); return ob

def add_cone(name, r1, r2, depth, loc, rot=(0, 0, 0), verts=24):
    bpy.ops.mesh.primitive_cone_add(radius1=r1 * MM, radius2=r2 * MM,
                                    depth=depth * MM, vertices=verts,
                                    location=(loc[0] * MM, loc[1] * MM, loc[2] * MM),
                                    rotation=rot)
    ob = bpy.context.object; ob.name = name; bake_obj(ob); return ob

def add_torus(name, R, minor, loc, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R * MM, minor_radius=minor * MM,
                                     major_segments=48, minor_segments=12,
                                     location=(loc[0] * MM, loc[1] * MM, loc[2] * MM),
                                     rotation=rot)
    ob = bpy.context.object; ob.name = name; bake_obj(ob); return ob

def add_cube(name, size, loc):
    bpy.ops.mesh.primitive_cube_add(size=1.0,
                                    location=(loc[0] * MM, loc[1] * MM, loc[2] * MM))
    ob = bpy.context.object; ob.name = name
    ob.scale = (size[0] * MM, size[1] * MM, size[2] * MM)
    bake_obj(ob); return ob

def add_sphere(name, r, loc, scale=(1, 1, 1), rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r * MM, segments=24, ring_count=16,
                                         location=(loc[0] * MM, loc[1] * MM, loc[2] * MM),
                                         rotation=rot)
    ob = bpy.context.object; ob.name = name
    ob.scale = scale
    bake_obj(ob); return ob

PARTS = []   # every named source part, in creation order

def reg(ob):
    PARTS.append(ob); return ob

# ---------------------------------------------------------------- scene reset
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.preferences.addon_enable(module='io_mesh_stl')

# ---------------------------------------------------------------- tiers
def tier_outline(wing_x, arc_r):
    wy = CY + math.sqrt(arc_r ** 2 - (wing_x - CX) ** 2)
    a0 = math.atan2(wy - CY, wing_x - CX)
    a1 = math.atan2(wing_x - CX, wy - CY)
    pts = [(0.0, 0.0), (wing_x, 0.0), (wing_x, wy)]
    steps = 26
    for i in range(1, steps):
        t = a0 + (a1 - a0) * i / steps
        pts.append((CX + arc_r * math.cos(t), CY + arc_r * math.sin(t)))
    pts.append((wy, wing_x))
    pts.append((0.0, wing_x))
    return pts

reg(prism('Tier1_Base', tier_outline(230.0, 191.0), 0.0, 30.0))
reg(prism('Tier2_Mid',  tier_outline(214.0, 175.0), 0.0, 52.0))
reg(prism('Tier3_Top',  tier_outline(198.0, 159.0), 0.0, 100.0))

# ---------------------------------------------------------------- tower (+X wing end)
reg(add_cylinder('Tower', 36.0, 92.0, (192.0, 38.0, 46.0), verts=48))
reg(add_cylinder('TowerCap', 37.5, 3.0, (192.0, 38.0, 93.5), verts=48))

# ---------------------------------------------------------------- fluted ribs
rib_i = 0
def rib(x, y):
    global rib_i
    rib_i += 1
    reg(add_cylinder('Rib_%02d' % rib_i, 3.2, 25.0, (x, y, 13.0), verts=16))

a = 8.0
while a <= 82.01:                      # front arc, r=190.2 (2.4 mm proud)
    t = math.radians(a)
    rib(CX + 190.2 * math.cos(t), CY + 190.2 * math.sin(t))
    a += 2.6
y = 5.0
while y <= 55.01:                      # +X wing face (x=230)
    rib(229.2, y); y += 8.33
x = 5.0
while x <= 55.01:                      # +Y wing face (y=230)
    rib(x, 229.2); x += 8.33

# ---------------------------------------------------------------- motif placement
def face_matrix(phi_deg, arc_r, z_center, embed=1.5):
    phi = math.radians(phi_deg)
    n = Vector((math.cos(phi), math.sin(phi), 0.0))
    P = Vector(((CX + arc_r * math.cos(phi)) * MM,
                (CY + arc_r * math.sin(phi)) * MM,
                z_center * MM)) - n * (embed * MM)
    X = Vector((-math.sin(phi), math.cos(phi), 0.0))
    Y = Vector((0.0, 0.0, 1.0))
    M = Matrix(((X.x, Y.x, n.x, P.x),
                (X.y, Y.y, n.y, P.y),
                (X.z, Y.z, n.z, P.z),
                (0, 0, 0, 1)))
    return M

def place(parts, phi_deg, arc_r, z_center):
    M = face_matrix(phi_deg, arc_r, z_center)
    for ob in parts:
        apply_matrix(ob, M)
        reg(ob)

RELIEF_Z = 76.0   # center height of the tier-3 front face (52..100)

# ---- triple moon medallion (ring + full moon + two crescents), 45 deg
def crescent_outline2(rc, cut_r, d, mirror=False):
    aa = (rc * rc - cut_r * cut_r + d * d) / (2 * d)
    h = math.sqrt(max(rc * rc - aa * aa, 0.0))
    top_tip = (aa, h); bot_tip = (aa, -h)
    pts = []
    # outer arc: from top tip CCW (through 180 deg) to bottom tip
    a_top = math.atan2(h, aa); a_bot = math.atan2(-h, aa)
    steps = 18
    for i in range(steps + 1):
        t = a_top + (a_bot + 2 * math.pi - a_top) * i / steps
        pts.append((rc * math.cos(t), rc * math.sin(t)))
    # inner arc: from bottom tip back to top tip through inner circle's leftmost point
    b_bot = math.atan2(-h, aa - d); b_top = math.atan2(h, aa - d)
    # travel from b_bot decreasing through -pi/pi to b_top (the long way around the left)
    sweep = (b_top - b_bot) - 2 * math.pi   # negative sweep passing through +-pi
    steps = 14
    for i in range(1, steps + 1):
        t = b_bot + sweep * i / steps
        pts.append((d + cut_r * math.cos(t), cut_r * math.sin(t)))
    if mirror:
        pts = [(-px, py) for px, py in pts]
    return pts

med = []
med.append(add_torus('Medallion_Ring', 20.5, 1.7, (0, 0, 2.0)))
med.append(add_cylinder('Medallion_Moon', 7.5, 4.0, (0, 0, 2.0)))
cl = prism('Medallion_CrescentL', [(px - 11.8, py) for px, py in crescent_outline2(6.5, 5.6, 2.95)], 0.0, 4.0)
cr = prism('Medallion_CrescentR', [(px + 11.8, py) for px, py in crescent_outline2(6.5, 5.6, 2.95, mirror=True)], 0.0, 4.0)
med += [cl, cr]
place(med, 45.0, 159.0, RELIEF_Z)

# ---- crossed keys, 19 deg
def build_key(tag, bit_side):
    parts = []
    parts.append(add_cylinder('Key%s_Shaft' % tag, 1.9, 21.0, (0, -1.5, 2.0),
                              rot=(math.radians(90), 0, 0)))
    parts.append(add_torus('Key%s_Bow' % tag, 5.0, 1.8, (0, 13.0, 2.0)))
    parts.append(add_torus('Key%s_Collar' % tag, 2.7, 1.05, (0, 7.5, 2.0),
                           rot=(math.radians(90), 0, 0)))
    parts.append(add_cube('Key%s_Bit' % tag, (5.0, 5.5, 3.6), (bit_side * 2.2, -10.5, 2.0)))
    parts.append(add_cube('Key%s_Tooth' % tag, (3.2, 3.0, 3.6), (bit_side * 1.9, -6.5, 2.0)))
    return parts

keys = []
for tag, ang, side in (('A', 33.0, 1), ('B', -33.0, -1)):
    kp = build_key(tag, side)
    Rz = Matrix.Rotation(math.radians(ang), 4, 'Z')
    for ob in kp:
        apply_matrix(ob, Rz)
    keys += kp
place(keys, 19.0, 159.0, RELIEF_Z)

# ---- torch, 71 deg
torch = []
torch.append(add_cone('Torch_Handle', 2.1, 3.3, 15.0, (0, -6.0, 2.0),
                      rot=(math.radians(-90), 0, 0)))
torch.append(add_cone('Torch_Cup', 2.4, 5.0, 5.5, (0, 3.5, 2.0),
                      rot=(math.radians(-90), 0, 0)))
torch.append(add_sphere('Torch_Flame', 5.2, (0, 12.5, 2.0), scale=(0.85, 1.55, 0.85)))
torch.append(add_sphere('Torch_FlameInner', 3.4, (0, 11.0, 2.2), scale=(0.8, 1.5, 0.8)))
place(torch, 71.0, 159.0, RELIEF_Z)

# ---- sparkle star dots
def star_outline(R):
    k = 0.32 * R
    return [(0, R), (k, k), (R, 0), (k, -k), (0, -R), (-k, -k), (-R, 0), (-k, k)]

star_i = 0
for phi, arc_r, zc, R in ((30.0, 175.0, 41.0, 5.5), (60.0, 175.0, 41.0, 5.5),
                          (12.0, 175.0, 41.0, 5.5), (78.0, 175.0, 41.0, 5.5),
                          (32.0, 159.0, RELIEF_Z, 4.5), (58.0, 159.0, RELIEF_Z, 4.5)):
    star_i += 1
    st = prism('Star_%02d' % star_i, star_outline(R), 0.0, 3.0)
    place([st], phi, arc_r, zc)

# ---------------------------------------------------------------- serpent (one continuous tube)
def serp_r(th_deg):
    return 1.6 + (84.0 - th_deg) / 75.0 * 3.0

def serp_path(th_deg):
    t = math.radians(th_deg)
    r = 178.0 + 2.0 * math.sin(t * 3.0 + 0.7)
    rad = serp_r(th_deg)
    z = 30.0 + rad - 1.2 + 1.6 * math.sin(t * 2.2 + 1.3)
    return (CX + r * math.cos(t), CY + r * math.sin(t), z, rad)

cu = bpy.data.curves.new('SerpentCurve', 'CURVE')
cu.dimensions = '3D'
cu.bevel_depth = 1.0 * MM
cu.bevel_resolution = 4
try:
    cu.use_fill_caps = True
except Exception:
    pass
sp = cu.splines.new('POLY')
ths = []
th = 84.0
while th >= 8.99:
    ths.append(th); th -= 1.5
sp.points.add(len(ths) - 1)
for i, thd in enumerate(ths):
    x, y, z, rad = serp_path(thd)
    sp.points[i].co = (x * MM, y * MM, z * MM, 1.0)
    sp.points[i].radius = rad
serp_ob = bpy.data.objects.new('Serpent', cu)
bpy.context.collection.objects.link(serp_ob)
bpy.ops.object.select_all(action='DESELECT')
serp_ob.select_set(True); bpy.context.view_layer.objects.active = serp_ob
bpy.ops.object.convert(target='MESH')
serp_ob.name = 'Serpent'
reg(serp_ob)

# serpent head at the low-angle (tower-side) end
hx, hy, hz, _ = serp_path(6.0)
tang = math.atan2(-math.cos(math.radians(6.0)), math.sin(math.radians(6.0)))
reg(add_sphere('SerpentHead', 1.0, (hx, hy, hz - 0.3), scale=(7.5, 5.2, 3.0),
               rot=(0, 0, tang)))
jx = hx + math.sin(math.radians(6.0)) * 2.2
jy = hy - math.cos(math.radians(6.0)) * 2.2
reg(add_sphere('SerpentJaw', 1.0, (jx, jy, hz - 1.9), scale=(5.2, 3.6, 1.6),
               rot=(0, 0, tang)))

print('PARTS BUILT:', len(PARTS))

# ---------------------------------------------------------------- join + remesh
bpy.ops.object.select_all(action='DESELECT')
for ob in PARTS:
    ob.select_set(True)
bpy.context.view_layer.objects.active = PARTS[0]
bpy.ops.object.duplicate()
dups = list(bpy.context.selected_objects)
bpy.context.view_layer.objects.active = dups[0]
bpy.ops.object.join()
final = bpy.context.view_layer.objects.active
final.name = 'CornerHekateHide'
print('JOINED, pre-remesh polys:', len(final.data.polygons))

final.data.remesh_voxel_size = 1.2 * MM
final.data.remesh_voxel_adaptivity = 0.0
bpy.ops.object.select_all(action='DESELECT')
final.select_set(True); bpy.context.view_layer.objects.active = final
bpy.ops.object.voxel_remesh()
print('REMESHED, polys:', len(final.data.polygons))
print('FINAL DIMS (m):', tuple(round(d, 4) for d in final.dimensions))

# stash the named source parts in a hidden collection for the .blend record
parts_coll = bpy.data.collections.new('SourceParts')
bpy.context.scene.collection.children.link(parts_coll)
for ob in PARTS:
    for c in list(ob.users_collection):
        c.objects.unlink(ob)
    parts_coll.objects.link(ob)
parts_coll.hide_render = True
try:
    lc = bpy.context.view_layer.layer_collection.children.get('SourceParts')
    if lc: lc.exclude = True
except Exception as e:
    print('layer exclude note:', e)

# ---------------------------------------------------------------- save + export
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT_DIR, 'corner-hekate-hide.blend'))
bpy.ops.object.select_all(action='DESELECT')
final.select_set(True); bpy.context.view_layer.objects.active = final
bpy.ops.export_mesh.stl(filepath=os.path.join(OUT_DIR, 'corner-hekate-hide.stl'),
                        use_selection=True, global_scale=1000.0)
print('EXPORTED STL')
