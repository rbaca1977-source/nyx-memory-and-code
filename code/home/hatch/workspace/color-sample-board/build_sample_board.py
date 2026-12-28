import bpy, bmesh, math, os
import addon_utils

OUT = os.path.expanduser("~/workspace/color-sample-board")
os.makedirs(OUT, exist_ok=True)
MM = 0.001

def clean_scene():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)

def bake(o):
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=True, scale=True, rotation=True)
    return o

def box(name, sx, sy, sz, x, y, z):
    bpy.ops.mesh.primitive_cube_add(location=(x, y, z))
    o = bpy.context.active_object
    o.name = name
    o.scale = (sx / 2, sy / 2, sz / 2)
    return bake(o)

def sphere(name, r, x, y, z, scale_z=1.0):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=40, ring_count=24, location=(x, y, z))
    o = bpy.context.active_object
    o.name = name
    o.scale = (1, 1, scale_z)
    return bake(o)

def bool_apply(target, tool, op):
    bpy.context.view_layer.objects.active = target
    m = target.modifiers.new(name="b", type='BOOLEAN')
    m.operation = op
    m.solver = 'EXACT'
    m.object = tool
    bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.data.objects.remove(tool, do_unlink=True)

def join_all(objs, name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    o = bpy.context.active_object
    o.name = name
    return o

def remesh(o, voxel_mm):
    bpy.context.view_layer.objects.active = o
    m = o.modifiers.new(name="r", type='REMESH')
    m.mode = 'VOXEL'
    m.voxel_size = voxel_mm * MM
    bpy.ops.object.modifier_apply(modifier=m.name)
    return o

def check(o, label):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    nonman = sum(1 for e in bm.edges if len(e.link_faces) != 2)
    seen = set(); shells = 0
    for v in bm.verts:
        if v.index in seen:
            continue
        shells += 1
        stack = [v]; seen.add(v.index)
        while stack:
            cur = stack.pop()
            for e in cur.link_edges:
                ov = e.other_vert(cur)
                if ov.index not in seen:
                    seen.add(ov.index); stack.append(ov)
    bm.free()
    vs = [v.co for v in o.data.vertices]
    mins = [round(min(v[i] for v in vs) * 1000, 1) for i in range(3)]
    maxs = [round(max(v[i] for v in vs) * 1000, 1) for i in range(3)]
    print(f"CHECK {label}: bbox_min_mm={mins} bbox_max_mm={maxs} nonmanifold={nonman} shells={shells}")
    return nonman, shells

def export_stl(o, path):
    addon_utils.enable("io_mesh_stl", default_set=True)
    bpy.ops.object.select_all(action='DESELECT')
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.export_mesh.stl(filepath=path, use_selection=True, global_scale=1000.0, use_mesh_modifiers=True)

clean_scene()

# ---------------- TILE ----------------
TILE = 47.8 * MM
slab = box("slab", TILE, TILE, 5 * MM, 0, 0, 5.5 * MM)          # z 3..8
plug = box("plug", 45 * MM, 45 * MM, 4 * MM, 0, 0, 1.5 * MM)    # z -0.5..3.5 (overlaps slab)
nubs = []
for sx in (-1, 1):
    for yy in (-12 * MM, 12 * MM):
        nubs.append(sphere("nub", 1.1 * MM, sx * 22.6 * MM, yy, 1.5 * MM))
top = 8 * MM
adders = [sphere("dome", 8 * MM, -13 * MM, 12 * MM, top - 1 * MM, scale_z=0.62),
          box("plateau", 15 * MM, 15 * MM, 2.6 * MM, -13.5 * MM, -13.5 * MM, top + 0.8 * MM)]
for i in range(4):
    adders.append(box(f"rib{i}", 3 * MM, 38 * MM, 2.4 * MM, (5.5 + i * 5.2) * MM, 0, top + 0.7 * MM))
# fuse everything into ONE shell via voxel remesh BEFORE any boolean;
# sequential EXACT unions on a multi-shell joined mesh silently eat geometry
tile = join_all([slab, plug] + nubs + adders, "tile-base")
tile = remesh(tile, 0.4)
n, s = check(tile, "tile-prefused")
assert s == 1 and n == 0, "tile pre-fuse not a single manifold shell"

cutters = []
for gx in (6.5, 13.5):
    for gy in (-18.5, -11.5):
        cutters.append(sphere("pit", 2.1 * MM, gx * MM, gy * MM, top + 0.4 * MM))
for a in range(8):
    ang = math.radians(a * 45)
    cutters.append(sphere("rp", 1.3 * MM, -13 * MM + math.cos(ang) * 10.5 * MM, 12 * MM + math.sin(ang) * 10.5 * MM, top + 0.3 * MM))
cutters.append(box("chan", 16 * MM, 2.4 * MM, 2.0 * MM, -13.5 * MM, -13.5 * MM, top + 1.6 * MM))
for c in cutters:
    bool_apply(tile, c, 'DIFFERENCE')

tile = remesh(tile, 0.4)
check(tile, "tile")
export_stl(tile, os.path.join(OUT, "tile.stl"))
tile.location = (0, 0, 0)

# ---------------- BOARD ----------------
POCKET = 46.2 * MM
RIM = 4.2 * MM
DIV = 5.0 * MM
BASE_T = 3 * MM
WALL_H = 5 * MM
LABEL = 13 * MM
W = 2 * RIM + 3 * POCKET + 2 * DIV
D = 2 * RIM + 2 * POCKET + DIV + LABEL
WZ = BASE_T + WALL_H / 2 - 0.5 * MM   # walls sink 0.5mm into base for overlap
WH = WALL_H + 0.5 * MM
parts = [box("base", W, D, BASE_T, 0, 0, BASE_T / 2)]
parts.append(box("rimF", W, RIM, WH, 0, D / 2 - RIM / 2, WZ))
parts.append(box("rimB", W, RIM, WH, 0, -D / 2 + RIM / 2, WZ))
parts.append(box("rimL", RIM, D, WH, -W / 2 + RIM / 2, 0, WZ))
parts.append(box("rimR", RIM, D, WH, W / 2 - RIM / 2, 0, WZ))
pock_depth = 2 * POCKET + DIV
for i in range(2):
    x = -W / 2 + RIM + POCKET + DIV / 2 + i * (POCKET + DIV)
    parts.append(box(f"divC{i}", DIV, pock_depth + 2 * MM, WH, x, -D / 2 + RIM + pock_depth / 2, WZ))
parts.append(box("divR", 3 * POCKET + 2 * DIV + 2 * MM, DIV, WH, 0, -D / 2 + RIM + POCKET + DIV / 2, WZ))
parts.append(box("labelblock", W - 2 * RIM + 2 * MM, LABEL + 1 * MM, WH, 0, D / 2 - RIM - LABEL / 2, WZ))
board = join_all(parts, "board-base")
board = remesh(board, 0.5)
n, s = check(board, "board-prefused")
assert s == 1 and n == 0, "board pre-fuse not a single manifold shell"

bpy.ops.object.text_add(location=(0, D / 2 - RIM - LABEL / 2, BASE_T + WALL_H))
txt = bpy.context.active_object
txt.data.body = "A & R 3D CUSTOMS"
txt.data.align_x = 'CENTER'
txt.data.align_y = 'CENTER'
txt.data.size = 7.5 * MM
txt.data.extrude = 0.7 * MM
bpy.context.view_layer.objects.active = txt
bpy.ops.object.convert(target='MESH')
bool_apply(board, txt, 'UNION')

board = remesh(board, 0.5)
check(board, "board")
export_stl(board, os.path.join(OUT, "board.stl"))

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "sample-board.blend"))
print("BUILD DONE  board_mm=", round(W * 1000, 1), "x", round(D * 1000, 1))
