import bpy, math, bmesh
from mathutils import Vector, Quaternion, Matrix

# Hecate PROCEDURAL DETAIL PASS — derived from build_hecate.py.
# Scripted/procedural detail only (displacement, sweeps, relief) — NOT brush sculpting.
# Outputs: hecate-detail.blend / .stl / -front.png / -angle.png. Base files untouched.

# ---------- reset ----------
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

GREY = bpy.data.materials.new("HecateGrey")
GREY.use_nodes = True
bsdf = GREY.node_tree.nodes["Principled BSDF"]
bsdf.inputs["Base Color"].default_value = (0.52, 0.52, 0.54, 1)
bsdf.inputs["Roughness"].default_value = 0.85

DARK = bpy.data.materials.new("SocketDark")
DARK.use_nodes = True
db = DARK.node_tree.nodes["Principled BSDF"]
db.inputs["Base Color"].default_value = (0.08, 0.08, 0.09, 1)
db.inputs["Roughness"].default_value = 0.95

# snake material: clone of grey + procedural Voronoi bump for scale read in render
SNAKEMAT = GREY.copy(); SNAKEMAT.name = "SnakeGrey"
nt = SNAKEMAT.node_tree
sbsdf = nt.nodes["Principled BSDF"]
texco = nt.nodes.new("ShaderNodeTexCoord"); texco.location = (-600, 0)
vor = nt.nodes.new("ShaderNodeTexVoronoi"); vor.location = (-420, 0)
vor.feature = 'F1'; vor.inputs["Scale"].default_value = 17.0
bump = nt.nodes.new("ShaderNodeBump"); bump.location = (-220, -120)
bump.inputs["Strength"].default_value = 0.55
bump.inputs["Distance"].default_value = 0.0018
nt.links.new(texco.outputs["Generated"], vor.inputs["Vector"])
nt.links.new(vor.outputs["Distance"], bump.inputs["Height"])
nt.links.new(bump.outputs["Normal"], sbsdf.inputs["Normal"])

def finish(obj, mat=GREY, smooth=True):
    if mat:
        obj.data.materials.append(mat)
    if smooth and obj.type == 'MESH':
        for p in obj.data.polygons:
            p.use_smooth = True
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    return obj

def sphere(name, loc, scale, mat=GREY, seg=24):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, segments=seg, ring_count=seg//2, location=loc)
    o = bpy.context.active_object; o.name = name
    o.scale = scale
    return finish(o, mat)

def cube(name, loc, scale, rot=(0,0,0), mat=GREY, smooth=False):
    bpy.ops.mesh.primitive_cube_add(location=loc)
    o = bpy.context.active_object; o.name = name
    o.scale = (scale[0]/2, scale[1]/2, scale[2]/2)
    o.rotation_euler = rot
    return finish(o, mat, smooth)

def cone(name, loc, r1, r2, depth, rot=(0,0,0), mat=GREY, verts=24):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=depth, location=loc)
    o = bpy.context.active_object; o.name = name
    o.rotation_euler = rot
    return finish(o, mat)

def cyl_between(name, p1, p2, r, mat=GREY, verts=16):
    p1, p2 = Vector(p1), Vector(p2)
    d = p2 - p1
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=d.length, location=(p1+p2)/2)
    o = bpy.context.active_object; o.name = name
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = Vector((0,0,1)).rotation_difference(d.normalized())
    return finish(o, mat)

def torus(name, loc, major, minor, rot=(0,0,0), scale=(1,1,1), mat=GREY):
    bpy.ops.mesh.primitive_torus_add(major_radius=major, minor_radius=minor,
        major_segments=32, minor_segments=10, location=loc)
    o = bpy.context.active_object; o.name = name
    o.rotation_euler = rot; o.scale = scale
    return finish(o, mat)

def join_remesh(objs, name, voxel=0.0016):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    o = bpy.context.active_object; o.name = name
    o.data.remesh_voxel_size = voxel
    o.data.remesh_voxel_adaptivity = 0.0
    bpy.ops.object.voxel_remesh()
    for p in o.data.polygons: p.use_smooth = True
    print(f"REMESHED {name}: dims {tuple(round(d,4) for d in o.dimensions)}")
    return o

def join_only(objs, name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    o = bpy.context.active_object; o.name = name
    print(f"JOINED {name}: dims {tuple(round(d,4) for d in o.dimensions)}")
    return o

def apply_displace(obj, tex_type, noise_scale, strength, tex_name):
    tex = bpy.data.textures.new(tex_name, tex_type)
    tex.noise_scale = noise_scale
    if tex_type == 'CLOUDS':
        tex.noise_depth = 2
    mod = obj.modifiers.new("ProcDetail", 'DISPLACE')
    mod.texture = tex
    mod.texture_coords = 'LOCAL'
    mod.strength = strength
    mod.mid_level = 0.5
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True); bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=mod.name)
    print(f"DISPLACED {obj.name} ({tex_type} scale {noise_scale} str {strength})")
    return obj

# ---------- tube sweep with radius profile (tapered tails, hair strands) ----------
def sweep_tube(name, pts, radius_fn, radial=10, mat=GREY):
    pts = [Vector(p) for p in pts]
    n = len(pts)
    # parallel-transport frames
    tangents = []
    for i in range(n):
        if i == 0: t = pts[1] - pts[0]
        elif i == n-1: t = pts[-1] - pts[-2]
        else: t = pts[i+1] - pts[i-1]
        tangents.append(t.normalized())
    N = Vector((0,0,1)).cross(tangents[0])
    if N.length < 1e-4: N = Vector((1,0,0))
    N.normalize()
    frames = []
    for i in range(n):
        if i > 0:
            q = tangents[i-1].rotation_difference(tangents[i])
            N = q @ N
        B = tangents[i].cross(N).normalized()
        Nn = B.cross(tangents[i]).normalized()
        frames.append((Nn, B))
    verts = []
    for i in range(n):
        r = radius_fn(i / (n-1))
        Nn, B = frames[i]
        for j in range(radial):
            a = 2*math.pi*j/radial
            verts.append(tuple(pts[i] + r*(math.cos(a)*Nn + math.sin(a)*B)))
    faces = []
    for i in range(n-1):
        for j in range(radial):
            j2 = (j+1) % radial
            faces.append((i*radial+j, (i+1)*radial+j, (i+1)*radial+j2, i*radial+j2))
    # end caps: center fans
    c0 = tuple(pts[0] - tangents[0]*radius_fn(0)*0.9)
    c1 = tuple(pts[-1] + tangents[-1]*radius_fn(1.0)*0.9)
    i0 = len(verts); verts.append(c0)
    i1 = len(verts); verts.append(c1)
    for j in range(radial):
        j2 = (j+1) % radial
        faces.append((i0, j2, j))
        base = (n-1)*radial
        faces.append((i1, base+j, base+j2))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    if mat: o.data.materials.append(mat)
    for p in o.data.polygons: p.use_smooth = True
    return o

def catmull(points, samples):
    P = [Vector(p) for p in points]
    P = [P[0]*2 - P[1]] + P + [P[-1]*2 - P[-2]]
    out = []
    segs = len(P) - 3
    for s in range(segs):
        p0, p1, p2, p3 = P[s], P[s+1], P[s+2], P[s+3]
        cnt = samples if s == segs-1 else samples
        for i in range(cnt):
            t = i / samples
            t2, t3 = t*t, t*t*t
            out.append(tuple(0.5*((2*p1) + (-p0+p2)*t + (2*p0-5*p1+4*p2-p3)*t2 + (-p0+3*p1-3*p2+p3)*t3)))
    out.append(tuple(P[-2]))
    return out

# ================= PLINTH (unchanged from base) =================
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=1.0, depth=0.018, location=(0,0,0.009))
plinth = bpy.context.active_object; plinth.name = "Plinth"
plinth.scale = (0.100, 0.056, 1.0)
finish(plinth, GREY, smooth=False)
rim = torus("PlinthRim", (0,0,0.0185), 0.0965, 0.0022, scale=(1.0, 0.575, 0.6))

def band_y(x):
    return -0.056 * math.sqrt(max(0.0, 1-(x/0.100)**2))

reliefs = [plinth, rim]
bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.0085, depth=0.002, location=(0, band_y(0)-0.0004, 0.009))
disc = bpy.context.active_object; disc.name = "BandPentacleDisc"
disc.rotation_euler = (math.radians(90), 0, 0); finish(disc, GREY, smooth=False); reliefs.append(disc)
ring = torus("BandPentacleRing", (0, band_y(0)-0.0016, 0.009), 0.0085, 0.0011, rot=(math.radians(90),0,0))
reliefs.append(ring)
pent_pts = []
for k in range(5):
    a = math.radians(90 + k*72)
    pent_pts.append((0.0068*math.cos(a), 0.009 + 0.0068*math.sin(a)))
for k in range(5):
    x1, z1 = pent_pts[k]; x2, z2 = pent_pts[(k+2) % 5]
    seg = cyl_between(f"BandStar{k}", (x1, band_y(0)-0.0017, z1), (x2, band_y(0)-0.0017, z2), 0.00095)
    reliefs.append(seg)
def crescent(name, x, flip):
    R, r, off = 0.0062, 0.0036, 0.0024
    poly = []
    for i in range(17):
        a = math.radians(55 + i * (250/16))
        poly.append((R*math.cos(a), R*math.sin(a)))
    for i in range(17):
        a = math.radians(235 - i * (110/16))
        poly.append((off + r*math.cos(a), r*math.sin(a)))
    n = len(poly); t = 0.0009
    verts = [(flip*u, -t, v) for u, v in poly] + [(flip*u, t, v) for u, v in poly]
    faces = [tuple(range(n-1, -1, -1)), tuple(range(n, 2*n))]
    for i in range(n):
        j = (i+1) % n
        faces.append((i, j, n+j, n+i))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    o.location = (x, band_y(x)-0.0006, 0.009)
    return finish(o, GREY, smooth=False)
reliefs.append(crescent("BandCrescentL", -0.028, 1))
reliefs.append(crescent("BandCrescentR",  0.028, -1))
for s, x in ((-1,-0.052),(1,0.052)):
    shaft = cube(f"BandKeyShaft{s}", (x, band_y(x)-0.0012, 0.009), (0.0016, 0.0012, 0.010))
    bow = torus(f"BandKeyBow{s}", (x, band_y(x)-0.0012, 0.0162), 0.0022, 0.0009, rot=(math.radians(90),0,0))
    bit = cube(f"BandKeyBit{s}", (x+0.0018, band_y(x)-0.0012, 0.0042), (0.0036, 0.0012, 0.0022))
    reliefs += [shaft, bow, bit]
for s, x in ((-1,-0.070),(1,0.070)):
    dot = sphere(f"BandDot{s}", (x, band_y(x)-0.0010, 0.009), (0.0016,0.0012,0.0016))
    reliefs.append(dot)
plinth_obj = join_only(reliefs, "PlinthWithBand")

# ================= FIGURES (detail: curved hair, leaf wreaths, drapery folds) =================
def leaf_wreath(prefix, cx, hy, hz=0.1600, rx=0.0102, ry=0.0092):
    parts = []
    for k in range(9):
        a = 2*math.pi*k/9
        lx, ly = cx + rx*math.cos(a), hy + ry*math.sin(a)
        leaf = sphere(f"{prefix}Leaf{k}", (lx, ly, hz), (0.0020, 0.0050, 0.0011))
        # re-orient: long axis (local Y after scale bake is world Y) -> tangent direction
        leaf.rotation_euler = (math.radians(22)*math.sin(a), -math.radians(22)*math.cos(a), a - math.pi/2)
        parts.append(finish(leaf))
    return parts

def figure(prefix, cx, side):
    """side: 0=center front, -1=left profile, +1=right profile"""
    parts = []
    if side == 0:
        robe = cone(f"{prefix}Robe", (cx, 0.002, 0.0705), 0.030, 0.0135, 0.105)
        robe.scale = (1, 0.78, 1); parts.append(finish(robe))
        robe_cy, robe_ry, robe_r0, robe_r1, robe_z0, robe_dz = 0.002, 0.78, 0.030, 0.0135, 0.018, 0.105
    else:
        robe = cone(f"{prefix}Robe", (cx, 0.006, 0.068), 0.024, 0.011, 0.100)
        robe.scale = (0.85, 0.75, 1); parts.append(finish(robe))
        robe_cy, robe_ry, robe_r0, robe_r1, robe_z0, robe_dz = 0.006, 0.75, 0.024, 0.011, 0.018, 0.100
    sh = sphere(f"{prefix}Shoulders", (cx, 0.002 if side==0 else 0.004, 0.126),
                (0.021, 0.013, 0.011)); parts.append(sh)
    neck = cyl_between(f"{prefix}Neck", (cx,0.002,0.128), (cx,0.002,0.140), 0.0045); parts.append(neck)
    head = sphere(f"{prefix}Head", (cx, 0.001, 0.152), (0.0097, 0.0100, 0.0118)); parts.append(head)
    hair = sphere(f"{prefix}HairMass", (cx, 0.005, 0.154), (0.0118, 0.0105, 0.0135)); parts.append(hair)
    for sx in (-1, 1):
        st = cyl_between(f"{prefix}HairStrand{sx}", (cx+sx*0.009, 0.006, 0.148), (cx+sx*0.011, 0.008, 0.100), 0.0032)
        parts.append(st)
    # leaf-wreath crown on every head (ring sized to intersect the hair mass all round)
    parts += leaf_wreath(prefix, cx, 0.004)
    # drapery fold ridges: flattened tapered tubes hugging the robe front
    def robe_r(z):
        return robe_r0 + (robe_r1 - robe_r0) * ((z - robe_z0) / robe_dz)
    fold_specs = [(-0.38, 0.118, 0.030), (0.0, 0.112, 0.026), (0.38, 0.118, 0.030)] if side == 0 else [(-0.30, 0.110, 0.032), (0.28, 0.110, 0.032)]
    for fi, (fx_off, fz_top, fz_bot) in enumerate(fold_specs):
        fpts = []
        steps = 14
        for i in range(steps+1):
            t = i/steps
            z = fz_top + (fz_bot - fz_top)*t
            r = robe_r(z)
            fx = cx + fx_off * r * (1.0 - 0.25*t)
            # robe cross-section is an ellipse: surface y at this x offset
            fy = robe_cy - robe_ry*math.sqrt(max(r*r - (fx-cx)**2, 1e-8)) - 0.0002 + 0.0012*math.sin(t*math.pi)
            fpts.append((fx, fy, z))
        fold = sweep_tube(f"{prefix}Fold{fi}", fpts,
                          lambda t: 0.0017*math.sin(math.pi*min(1.0, 0.12+0.88*t)) + 0.0003, radial=8)
        # flatten each ring against its own path point (verts are ordered ring-major, 8 per ring)
        for vi, v in enumerate(fold.data.vertices):
            ring = min(vi // 8, len(fpts)-1)
            v.co.y = fpts[ring][1] + (v.co.y - fpts[ring][1]) * 0.5
        parts.append(fold)
    if side == 0:
        # curved tapered front hair strands (replace the straight bars);
        # paths checked point-by-point to intersect hair / shoulder / robe / orb surfaces
        for sx in (-1, 1):
            strand_paths = [
                [(cx+sx*0.0070,-0.0040,0.1575),(cx+sx*0.0100,-0.0068,0.133),
                 (cx+sx*0.0120,-0.0062,0.110),(cx+sx*0.0115,-0.0118,0.0955)],
                [(cx+sx*0.0048,-0.0052,0.1600),(cx+sx*0.0068,-0.0088,0.134),
                 (cx+sx*0.0082,-0.0096,0.111),(cx+sx*0.0080,-0.0138,0.0965)],
            ]
            for k, hp in enumerate(strand_paths):
                strand = sweep_tube(f"{prefix}FrontHair{sx}_{k}", catmull(hp, 7),
                                    lambda t: 0.0031*(1-t) + 0.0011*t, radial=8)
                parts.append(strand)
        for sx in (-1, 1):
            parts.append(cyl_between(f"{prefix}UpperArm{sx}", (cx+sx*0.017,-0.004,0.124), (cx+sx*0.021,-0.015,0.107), 0.0042))
            parts.append(cyl_between(f"{prefix}Forearm{sx}", (cx+sx*0.021,-0.015,0.107), (cx+sx*0.012,-0.024,0.099), 0.0038))
            parts.append(sphere(f"{prefix}Hand{sx}", (cx+sx*0.0115,-0.0255,0.098), (0.0048,0.0042,0.0052)))
        orb = sphere(f"{prefix}Orb", (0,-0.021,0.098), (0.0155,0.0155,0.0155)); parts.append(orb)
        parts.append(torus(f"{prefix}PendantRing", (0,-0.0168,0.131), 0.0034, 0.0011, rot=(math.radians(90),0,0)))
        parts.append(cube(f"{prefix}PendantShaft", (0,-0.0172,0.1225), (0.0020,0.0014,0.010)))
        parts.append(cube(f"{prefix}PendantBit", (0.0018,-0.0172,0.1195), (0.0034,0.0014,0.0022)))
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.0072, depth=0.0016, location=(0,-0.0148,0.110))
        bd = bpy.context.active_object; bd.name = f"{prefix}BeltDisc"
        bd.rotation_euler = (math.radians(90),0,0); parts.append(finish(bd, GREY, smooth=False))
    else:
        out = side
        nose = cone(f"{prefix}Nose", (cx+out*0.0105, 0.001, 0.150), 0.0028, 0.0008, 0.007,
                    rot=(0, out*math.radians(90), 0)); parts.append(nose)
        # one curved front hair strand per side figure, hugging head -> shoulder -> chest
        hp = [(cx+out*0.006, -0.0045, 0.157),
              (cx+out*0.0045, -0.0072, 0.132),
              (cx+out*0.0028, -0.0048, 0.106)]
        strand = sweep_tube(f"{prefix}FrontHair", catmull(hp, 7),
                            lambda t: 0.0030*(1-t) + 0.0011*t, radial=8)
        parts.append(strand)
        parts.append(cyl_between(f"{prefix}OuterUpperArm", (cx+out*0.013,-0.002,0.122), (cx+out*0.027,-0.003,0.138), 0.0042))
        parts.append(cyl_between(f"{prefix}OuterForearm", (cx+out*0.027,-0.003,0.138), (cx+out*0.035,-0.003,0.156), 0.0038))
        parts.append(sphere(f"{prefix}TorchHand", (cx+out*0.0355,-0.003,0.157), (0.0046,0.0042,0.0050)))
        tx = cx + out*0.037
        parts.append(cyl_between(f"{prefix}TorchShaft", (tx,-0.003,0.146), (tx,-0.003,0.180), 0.0032))
        cup = cone(f"{prefix}TorchCup", (tx,-0.003,0.184), 0.0032, 0.0075, 0.009); parts.append(cup)
        flame = sphere(f"{prefix}Flame", (tx,-0.003,0.199), (0.0058,0.0058,0.0125)); parts.append(flame)
        tip = cone(f"{prefix}FlameTip", (tx,-0.003,0.212), 0.0042, 0.0005, 0.012); parts.append(tip)
        parts.append(cyl_between(f"{prefix}InnerArm", (cx-out*0.011,-0.002,0.120), (cx-out*0.013,-0.009,0.076), 0.0039))
        parts.append(sphere(f"{prefix}InnerHand", (cx-out*0.013,-0.0095,0.071), (0.0044,0.0040,0.0054)))
    return join_remesh(parts, f"Figure_{prefix}", voxel=0.0013)

fig_c = figure("Center", 0.0, 0)
fig_l = figure("Left", -0.040, -1)
fig_r = figure("Right", 0.040, 1)

# ================= WOLVES (fur displacement; center wolf REBUILT behind cauldron) =================
def side_wolf(prefix, cx, out):
    wy = -0.012
    parts = []
    parts.append(sphere(f"{prefix}Body", (cx,wy,0.048), (0.026,0.0135,0.0145)))
    ruff = cone(f"{prefix}Ruff", (cx+out*0.017,wy,0.050), 0.016, 0.010, 0.020,
                rot=(0, out*math.radians(90), 0)); parts.append(ruff)
    parts.append(sphere(f"{prefix}Head", (cx+out*0.025,wy,0.062), (0.0130,0.0102,0.0112)))
    snout = cone(f"{prefix}Snout", (cx+out*0.036,wy,0.058), 0.0058, 0.0028, 0.015,
                 rot=(0, out*math.radians(90), 0)); parts.append(snout)
    for ey in (-0.0055, 0.0055):
        ear = cone(f"{prefix}Ear{ey}", (cx+out*0.021, wy+ey, 0.0735), 0.0036, 0.0008, 0.010)
        parts.append(ear)
    for lx in (-0.015, 0.015):
        for ly in (-0.006, 0.006):
            parts.append(cyl_between(f"{prefix}Leg{lx}{ly}", (cx+lx, wy+ly, 0.038), (cx+lx, wy+ly, 0.018), 0.0036))
    tail = cyl_between(f"{prefix}Tail", (cx-out*0.024,wy,0.052), (cx-out*0.031,wy+0.004,0.026), 0.0042)
    parts.append(tail)
    w = join_remesh(parts, f"Wolf_{prefix}", voxel=0.0015)
    apply_displace(w, 'CLOUDS', 0.005, 0.00065, f"FurTex{prefix}")
    return w

wolf_l = side_wolf("Left", -0.060, -1)
wolf_r = side_wolf("Right", 0.060, 1)

# CENTER WOLF — head/chest clearly BEHIND the cauldron (pot back edge y=-0.0212),
# head raised (center z 0.0645, bottom 0.0525 > pot surface 0.0481 at that y),
# LONG muzzle overhanging above the pot, front legs + paws visible at the sides.
cw = []
chest = cone("CenterWolfChest", (0,-0.013,0.034), 0.021, 0.012, 0.034)
chest.scale = (1, 0.75, 1); cw.append(finish(chest))
cw.append(sphere("CenterWolfHead", (0,-0.0155,0.0645), (0.0130,0.0115,0.0120)))
cw.append(sphere("CenterWolfMuzzle", (0,-0.0265,0.0595), (0.0075,0.0110,0.0060)))   # long snout
cw.append(sphere("CenterWolfJaw", (0,-0.0240,0.0540), (0.0060,0.0080,0.0035)))
for ex in (-0.0082, 0.0082):
    cw.append(cone(f"CenterWolfEar{ex}", (ex,-0.0135,0.0760), 0.0040, 0.0008, 0.011))
for lx in (-0.0085, 0.0085):
    cw.append(cyl_between(f"CenterWolfLeg{lx}", (lx,-0.019,0.034), (lx,-0.020,0.0185), 0.0038))
    cw.append(sphere(f"CenterWolfPaw{lx}", (lx,-0.0215,0.0188), (0.0042,0.0052,0.0028)))
wolf_c = join_remesh(cw, "Wolf_Center", voxel=0.0014)
apply_displace(wolf_c, 'CLOUDS', 0.005, 0.00065, "FurTexCenter")
for ex in (-0.0056, 0.0056):
    sphere(f"CenterWolfEye{ex}", (ex,-0.0262,0.0665), (0.0016,0.0012,0.0016), mat=DARK)
sphere("CenterWolfNose", (0,-0.0368,0.0605), (0.0030,0.0018,0.0022), mat=DARK)

# ================= CAULDRON + front relief (NEW in detail pass) =================
cp = []
cp.append(sphere("CauldronBody", (0,-0.040,0.036), (0.0205,0.0188,0.0168)))
rimc = torus("CauldronRim", (0,-0.040,0.0505), 0.0168, 0.0029, scale=(1.0,0.92,0.7)); cp.append(rimc)
for hx in (-0.0205, 0.0205):
    cp.append(torus(f"CauldronHandle{hx}", (hx,-0.040,0.042), 0.0042, 0.0013, rot=(0,math.radians(90),0)))
for a in (0.3, 2.4, 4.5):
    fx, fy = 0.011*math.cos(a), -0.040 + 0.010*math.sin(a)
    cp.append(sphere(f"CauldronFoot{a}", (fx,fy,0.0205), (0.0032,0.0032,0.0032)))
cauldron = join_remesh(cp, "Cauldron", voxel=0.0013)
sphere("CauldronOpening", (0,-0.040,0.0498), (0.0152,0.0140,0.0016), mat=DARK)

# relief pieces are built in local space facing -Y, then placed tangent to the pot ellipsoid
POT_C = Vector((0,-0.040,0.036)); POT_R = Vector((0.0205,0.0188,0.0168))
def pot_place(objs, x, z):
    # solve ellipsoid front y at (x,z), gradient normal, orient local -Y onto normal
    dz = (z - POT_C.z)/POT_R.z
    dx = x/POT_R.x
    rem = max(0.05, 1 - dx*dx - dz*dz)
    y = POT_C.y - POT_R.y*math.sqrt(rem)
    n = Vector((x/(POT_R.x**2), (y-POT_C.y)/(POT_R.y**2), (z-POT_C.z)/(POT_R.z**2))).normalized()
    q = Vector((0,-1,0)).rotation_difference(n)
    M = Matrix.Translation(Vector((x, y, z)) + n*0.0006) @ q.to_matrix().to_4x4()
    for o in objs:
        o.matrix_world = M @ o.matrix_world
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return objs

# pentacle disc + ring + star at pot front center (local coords, centered origin, facing -Y)
bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.0055, depth=0.0014, location=(0,0,0))
pd = bpy.context.active_object; pd.name = "PotPentacleDisc"
pd.rotation_euler = (math.radians(90),0,0); pd = finish(pd, GREY, smooth=False)
pr = torus("PotPentacleRing", (0,-0.0011,0), 0.0055, 0.0008, rot=(math.radians(90),0,0))
pp = []
for k in range(5):
    a = math.radians(90 + k*72)
    pp.append((0.0044*math.cos(a), 0.0044*math.sin(a)))
pstars = []
for k in range(5):
    x1, z1 = pp[k]; x2, z2 = pp[(k+2) % 5]
    pstars.append(cyl_between(f"PotStar{k}", (x1,-0.0012,z1), (x2,-0.0012,z2), 0.0007))
pot_place([pd, pr] + pstars, 0.0, 0.040)
# crescents flanking, smaller version of the band crescent, built at origin facing -Y
def pot_crescent(name, flip):
    R, r, off = 0.0042, 0.0024, 0.0016
    poly = []
    for i in range(17):
        a = math.radians(55 + i * (250/16))
        poly.append((R*math.cos(a), R*math.sin(a)))
    for i in range(17):
        a = math.radians(235 - i * (110/16))
        poly.append((off + r*math.cos(a), r*math.sin(a)))
    n = len(poly); t = 0.0007
    verts = [(flip*u, -t, v) for u, v in poly] + [(flip*u, t, v) for u, v in poly]
    faces = [tuple(range(n-1, -1, -1)), tuple(range(n, 2*n))]
    for i in range(n):
        j = (i+1) % n
        faces.append((i, j, n+j, n+i))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    return finish(o, GREY, smooth=False)
pot_place([pot_crescent("PotCrescentL", 1)], -0.0118, 0.040)
pot_place([pot_crescent("PotCrescentR", -1)], 0.0118, 0.040)

# ================= SNAKES (swept tube: tapered tail, ONE continuous mesh) =================
def snake_radius(t):
    # t=0 tail tip (outer coil end) -> coil -> neck -> head end
    if t < 0.10:
        s = t/0.10; s = s*s*(3-2*s)
        return 0.0012 + (0.0044-0.0012)*s
    if t < 0.80:
        return 0.0044
    if t < 0.93:
        s = (t-0.80)/0.13
        return 0.0044 - 0.0005*math.sin(s*math.pi*0.5)
    return 0.0039 + 0.0004*((t-0.93)/0.07)

def snake(prefix, sign):
    cx, cy = sign*0.056, -0.034
    coil = []
    turns = 3.4 * math.pi
    N = 150
    for i in range(N+1):
        t = i / N
        ang = -0.4 + t * turns * sign * -1
        r = 0.0195 - t * (0.0195 - 0.0058)
        coil.append((cx + r*math.cos(ang), cy + r*math.sin(ang)*0.82, 0.0228))
    lx, ly, _ = coil[-1]
    rise_ctrl = [coil[-1],
        (lx + sign*0.0045, ly - 0.0015, 0.0285),
        (lx + sign*0.0075, ly - 0.0030, 0.0380),
        (lx + sign*0.0068, ly - 0.0045, 0.0475),
        (lx + sign*0.0042, ly - 0.0055, 0.0555)]
    rise = catmull(rise_ctrl, 10)[1:]  # drop duplicate of coil end
    pts = coil + rise
    body = sweep_tube(f"{prefix}Body", pts, snake_radius, radial=12, mat=None)
    hx, hy, hz = pts[-1]
    # defined head: flattened wide skull + jaw + brow bumps, overlapping neck end
    head = sphere(f"{prefix}Head", (hx + sign*0.0045, hy - 0.0028, hz + 0.0012),
                  (0.0105, 0.0072, 0.0050))
    head.rotation_euler = (0, 0, sign*0.35); head = finish(head)
    jaw = sphere(f"{prefix}Jaw", (hx + sign*0.0058, hy - 0.0032, hz - 0.0024),
                 (0.0088, 0.0062, 0.0032))
    jaw.rotation_euler = (0, 0, sign*0.35); jaw = finish(jaw)
    brows = []
    for bs in (-1, 1):
        b = sphere(f"{prefix}Brow{bs}", (hx + sign*0.0038, hy - 0.0028 + bs*0.0034, hz + 0.0044),
                   (0.0034, 0.0028, 0.0018))
        brows.append(b)
    tip = Vector((hx + sign*0.0138, hy - 0.0046, hz + 0.0002))
    tongues = []
    for spread in (-0.16, 0.16):
        d = Vector((sign*0.85, -0.5, spread)).normalized()
        tongues.append(cyl_between(f"{prefix}Tongue{spread}", tuple(tip), tuple(tip + d*0.0085), 0.00065))
    merged = join_remesh([body, head, jaw] + brows + tongues, f"Snake_{prefix}", voxel=0.0011)
    merged.data.materials.clear(); merged.data.materials.append(SNAKEMAT)
    apply_displace(merged, 'VORONOI', 0.0032, 0.00042, f"ScaleTex{prefix}")
    print(f"SNAKE {prefix}: verts {len(merged.data.vertices)} dims {tuple(round(d,4) for d in merged.dimensions)}")
    return merged

snake_l = snake("LeftSnake", -1)
snake_r = snake("RightSnake", 1)

# ================= SKULLS / POMEGRANATE / KEYS / EXTRAS (unchanged from base) =================
def skull(prefix, x):
    parts = [sphere(f"{prefix}Cranium", (x,-0.0465,0.0285), (0.0076,0.0080,0.0082)),
             cube(f"{prefix}Jaw", (x,-0.0485,0.0218), (0.0088,0.0078,0.0058))]
    s = join_only(parts, f"Skull_{prefix}")
    for ex in (-0.0031, 0.0031):
        sphere(f"{prefix}Eye{ex}", (x+ex,-0.0538,0.0295), (0.0017,0.0012,0.0017), mat=DARK)
    sphere(f"{prefix}NoseSocket", (x,-0.0542,0.0258), (0.0014,0.0012,0.0018), mat=DARK)
    return s
skull_l = skull("LeftSkull", -0.030)
skull_r = skull("RightSkull", 0.030)

pom_parts = []
pom = sphere("PomBody", (-0.0165,-0.0485,0.0245), (0.0068,0.0042,0.0068))
pom.rotation_euler = (math.radians(-65), 0, 0); pom_parts.append(finish(pom))
for i, (dx, dz) in enumerate([(-0.003,0.002),(0.003,0.002),(0,0.0045),(-0.0015,-0.001),(0.0028,-0.0012),(-0.004,-0.001)]):
    pom_parts.append(sphere(f"PomSeed{i}", (-0.0165+dx, -0.0528, 0.0245+dz), (0.0015,0.0010,0.0015)))
pom_obj = join_only(pom_parts, "Pomegranate")

def flat_key(prefix, ang):
    parts = []
    parts.append(cube(f"{prefix}Shaft", (0,0,0), (0.030,0.0026,0.0016)))
    parts.append(torus(f"{prefix}Bow", (-0.0185,0,0), 0.0044, 0.0012))
    parts.append(cube(f"{prefix}Bit1", (0.0135,0.0028,0), (0.0042,0.0032,0.0016)))
    parts.append(cube(f"{prefix}Bit2", (0.0135,-0.0005,0), (0.0042,0.0022,0.0016)))
    k = join_only(parts, f"Key_{prefix}")
    k.rotation_euler = (0, 0, ang)
    k.location = (0, -0.0495, 0.0192)
    bpy.ops.object.select_all(action='DESELECT'); k.select_set(True)
    bpy.context.view_layer.objects.active = k
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    k.location = (0, -0.0495, 0.0192)
    return k
key1 = flat_key("CrossA", math.radians(28))
key2 = flat_key("CrossB", math.radians(-28))

for s, x in ((-1,-0.0385),(1,0.0385)):
    g = sphere(f"Garlic{s}", (x,-0.0485,0.0235), (0.0044,0.0044,0.0052))
    cone(f"GarlicTip{s}", (x,-0.0485,0.0298), 0.0018, 0.0004, 0.004)
grapes = []
import random
random.seed(7)
for i in range(9):
    dx = random.uniform(-0.004,0.004); dy = random.uniform(-0.003,0.003); dz = random.choice([0.0215,0.0245])
    grapes.append(sphere(f"Grape{i}", (0.0415+dx,-0.0465+dy,dz), (0.0027,0.0027,0.0027)))
join_only(grapes, "Grapes")

# ================= SCENE: ground, camera, lights =================
bpy.ops.mesh.primitive_plane_add(size=3.0, location=(0,0,-0.0006))
ground = bpy.context.active_object; ground.name = "Ground"
gm = bpy.data.materials.new("GroundMat"); gm.use_nodes = True
gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.90,0.90,0.91,1)
gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 1.0
ground.data.materials.append(gm)

def look_at(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat('-Z', 'Y').to_euler()

cam_data = bpy.data.cameras.new("Cam"); cam_data.lens = 52
cam = bpy.data.objects.new("Camera", cam_data)
bpy.context.collection.objects.link(cam)
cam.location = (0, -0.415, 0.115)
look_at(cam, (0, 0, 0.100))
bpy.context.scene.camera = cam

def sun(name, loc, energy, target=(0,0,0.09)):
    ld = bpy.data.lights.new(name, 'SUN'); ld.energy = energy; ld.angle = 0.35
    lo = bpy.data.objects.new(name, ld); bpy.context.collection.objects.link(lo)
    lo.location = loc; look_at(lo, target); return lo
sun("KeySun", (-0.30,-0.35,0.42), 3.2)
sun("FillSun", (0.32,-0.28,0.16), 1.1)
sun("RimSun", (0.06,0.34,0.38), 1.6, target=(0,0,0.10))

scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = 48
scene.cycles.use_denoising = True
scene.cycles.device = 'CPU'
scene.render.resolution_x = 900
scene.render.resolution_y = 900
world = bpy.data.worlds.new("W") if not bpy.data.worlds else bpy.data.worlds[0]
scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.93,0.93,0.94,1)
world.node_tree.nodes["Background"].inputs[1].default_value = 0.30

allv = []
for o in bpy.context.scene.objects:
    if o.type == 'MESH' and o.name != 'Ground':
        allv += [o.matrix_world @ Vector(c) for c in o.bound_box]
xs = [v.x for v in allv]; ys = [v.y for v in allv]; zs = [v.z for v in allv]
print(f"OVERALL mm: X {1000*(max(xs)-min(xs)):.1f} Y {1000*(max(ys)-min(ys)):.1f} Z {1000*(max(zs)-min(zs)):.1f}")

bpy.ops.wm.save_as_mainfile(filepath="/home/hatch/workspace/hecate-blender/hecate-detail.blend")
print("SAVED BLEND")

bpy.ops.preferences.addon_enable(module='io_mesh_stl')
bpy.ops.object.select_all(action='DESELECT')
for o in bpy.context.scene.objects:
    if o.type == 'MESH' and o.name != 'Ground':
        o.select_set(True)
bpy.ops.export_mesh.stl(filepath="/home/hatch/workspace/hecate-blender/hecate-detail.stl",
                        use_selection=True, global_scale=1000.0,
                        axis_forward='Y', axis_up='Z')
print("EXPORTED STL")

scene.render.filepath = "/home/hatch/workspace/hecate-blender/hecate-detail-front.png"
bpy.ops.render.render(write_still=True)
print("RENDERED FRONT")

cam.location = (0.295, -0.335, 0.205)
look_at(cam, (0, 0, 0.095))
scene.render.filepath = "/home/hatch/workspace/hecate-blender/hecate-detail-angle.png"
bpy.ops.render.render(write_still=True)
print("RENDERED ANGLE")
