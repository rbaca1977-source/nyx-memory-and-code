import bpy, os, math
from mathutils import Vector

OUT = os.path.expanduser("~/workspace/color-sample-board")
MM = 0.001

def look_at(obj, pt):
    obj.rotation_euler = (Vector(pt) - obj.location).to_track_quat('-Z', 'Y').to_euler()

def mat(name, rgb):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*rgb, 1)
    bsdf.inputs["Roughness"].default_value = 0.55
    return m

scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = 32
scene.cycles.use_denoising = False
scene.cycles.device = 'CPU'
scene.render.resolution_x = 1100
scene.render.resolution_y = 850
w = bpy.data.worlds.new("w") if not scene.world else scene.world
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.9, 0.9, 0.92, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 0.3

tile = bpy.data.objects.get("tile-base") or bpy.data.objects.get("tile")
board = bpy.data.objects.get("board-base") or bpy.data.objects.get("board")
print("OBJECTS:", [o.name for o in bpy.data.objects])

grey = mat("grey", (0.45, 0.45, 0.48))
board.data.materials.clear(); board.data.materials.append(mat("boardmat", (0.10, 0.09, 0.12)))

POCKET = 46.2; RIM = 4.2; DIV = 5.0
W = 2*RIM + 3*POCKET + 2*DIV
D = 118.8
cols = [-W/2 + RIM + POCKET/2 + i*(POCKET + DIV) for i in range(3)]
rows = [-D/2 + RIM + POCKET/2, -D/2 + RIM + POCKET + DIV + POCKET/2]
colors = [(0.42, 0.22, 0.66), (0.85, 0.80, 0.72), (0.55, 0.08, 0.10),
          (0.10, 0.35, 0.30), (0.75, 0.55, 0.15), (0.30, 0.30, 0.32)]
tiles = []
idx = 0
for r in rows:
    for c in cols:
        t = tile.copy()
        t.data = tile.data.copy()
        scene.collection.objects.link(t)
        t.location = (c * MM, r * MM, 3.5 * MM)
        t.data.materials.clear()
        t.data.materials.append(mat(f"c{idx}", colors[idx]))
        tiles.append(t)
        idx += 1
tile.hide_render = True

# lights + camera (data API only; ops crash headless here)
def add_light(name, ltype, loc, energy, size=None):
    ld = bpy.data.lights.new(name, ltype)
    ld.energy = energy
    if size:
        ld.size = size
    ob = bpy.data.objects.new(name, ld)
    scene.collection.objects.link(ob)
    ob.location = loc
    return ob
s = add_light("sun", 'SUN', (0.1, -0.1, 0.3), 1.6)
s.rotation_euler = (math.radians(50), math.radians(10), math.radians(-30))
add_light("fill", 'AREA', (0, -0.25, 0.2), 60, size=0.3)

cam_data = bpy.data.cameras.new("cam")
cam = bpy.data.objects.new("cam", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam

# 1) assembled 3/4 view
cam.location = (0.16, -0.24, 0.20)
look_at(cam, (0, 0, 0.005))
scene.render.filepath = os.path.join(OUT, "preview-assembled.png")
bpy.ops.render.render(write_still=True)

# 2) one tile solo, top angle (use first copy, move others out of frame is complex; instead hide board+copies, show original)
for t in tiles: t.hide_render = True
board.hide_render = True
tile.hide_render = False
tile.location = (0, 0, 0)
tile.data.materials.clear(); tile.data.materials.append(mat("tilemat", (0.42, 0.22, 0.66)))
cam.location = (0.055, -0.075, 0.085)
look_at(cam, (0, 0, 0.006))
scene.render.filepath = os.path.join(OUT, "preview-tile-top.png")
bpy.ops.render.render(write_still=True)

# 3) tile side view (shows skirt + snap nubs + texture profile)
cam.location = (0.0, -0.11, 0.018)
look_at(cam, (0, 0, 0.005))
scene.render.filepath = os.path.join(OUT, "preview-tile-side.png")
bpy.ops.render.render(write_still=True)
print("RENDERS DONE")
