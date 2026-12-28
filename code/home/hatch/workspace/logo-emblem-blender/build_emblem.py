#!/usr/bin/env python3
"""Build the A & R logo emblem relief (flat-back + full-back variants) in
Blender 4.0.2 from the precomputed height/mask grids (preprocess.py).

Geometry: standing emblem, X = image right, Z = image up, Y = depth
(front surface at +Y). After rendering, the object is rotated +90 deg about X
so it lies flat (front facing +Z) for the saved .blend and STL export.
Run: blender -b --python build_emblem.py
"""
import bpy, bmesh, json, math, os, struct, sys
import numpy as np
from mathutils import Vector

BASE = "/home/hatch/workspace/logo-emblem-blender"
meta = json.load(open(f"{BASE}/meta.json"))
W, H = meta["grid_w"], meta["grid_h"]
CELL = meta["cell_mm"] / 1000.0  # metres

domain = np.load(f"{BASE}/domain.npy")
zfront = np.load(f"{BASE}/zfront.npy").astype(np.float64) / 1000.0

idx = -np.ones((H, W), dtype=np.int64)
idx[domain] = np.arange(int(domain.sum()))
NV = int(domain.sum())
print(f"domain verts per surface: {NV}", flush=True)

# NOTE: x is NEGATED so the relief reads correctly (not mirrored) when the
# front (+Y) is viewed head-on: image-right must sit at world -X.
xs = ((W - 1) / 2.0 - np.arange(W)) * CELL
zs = ((H - 1 - np.arange(H)) - (H - 1) / 2.0) * CELL


def build_mesh(zback_mm_file):
    zback = np.load(f"{BASE}/{zback_mm_file}").astype(np.float64) / 1000.0
    verts = np.empty((2 * NV, 3), dtype=np.float64)
    rr, cc = np.nonzero(domain)
    verts[:NV, 0] = xs[cc]
    verts[:NV, 1] = zfront[domain]
    verts[:NV, 2] = zs[rr]
    verts[NV:, 0] = xs[cc]
    verts[NV:, 1] = zback[domain]
    verts[NV:, 2] = zs[rr]

    faces = []
    edge_dir = {}  # undirected edge -> directed (p, q) from a front tri
    A = idx[:-1, :-1]; B = idx[:-1, 1:]; C = idx[1:, 1:]; D = idx[1:, :-1]
    valid = (A >= 0) & (B >= 0) & (C >= 0) & (D >= 0)
    quads = np.stack([A[valid], B[valid], C[valid], D[valid]], axis=1)
    print(f"front quads: {len(quads)}", flush=True)
    for a, b, c, d in quads:
        a, b, c, d = int(a), int(b), int(c), int(d)
        # front (+Y): (A, D, C), (A, C, B)
        faces.append((a, d, c)); faces.append((a, c, b))
        # back (-Y): bottom indices offset by NV, winding (A, B, C), (A, C, D)
        faces.append((a + NV, b + NV, c + NV)); faces.append((a + NV, c + NV, d + NV))
        for p, q in ((a, d), (d, c), (c, a), (a, c), (c, b), (b, a)):
            key = (p, q) if p < q else (q, p)
            if key in edge_dir:
                del edge_dir[key]
            else:
                edge_dir[key] = (p, q)
    print(f"boundary edges: {len(edge_dir)}", flush=True)
    for p, q in edge_dir.values():
        faces.append((p, p + NV, q + NV))
        faces.append((p, q + NV, q))
    print(f"total tris: {len(faces)}", flush=True)

    me = bpy.data.meshes.new("EmblemMesh")
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.update()
    # smooth shading
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    # orientation check: signed volume must be positive
    bm = bmesh.new(); bm.from_mesh(me)
    vol = bm.calc_volume(signed=True)
    print(f"signed volume (m^3): {vol:.6e}", flush=True)
    if vol < 0:
        for f in bm.faces:
            f.normal_flip()
        bm.to_mesh(me)
        print("normals flipped", flush=True)
    bm.free()
    return me


def make_material():
    mat = bpy.data.materials.new("StoneGrey")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.52, 0.52, 0.55, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.62
    return mat


def setup_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 64
    scene.cycles.use_denoising = True
    scene.cycles.device = "CPU"
    scene.render.resolution_x = 900
    scene.render.resolution_y = 900
    world = bpy.data.worlds.new("W")
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.03, 0.03, 0.04, 1.0)
    bg.inputs[1].default_value = 0.7
    scene.world = world
    # lights via data API
    for name, loc, energy, rot in (
        ("KeySun", (0.4, 0.6, 0.8), 3.0, (math.radians(50), math.radians(20), math.radians(-30))),
        ("FillSun", (-0.6, -0.4, 0.5), 1.4, (math.radians(60), math.radians(-15), math.radians(140))),
        ("FrontFill", (0.0, -0.9, 0.25), 1.1, (math.radians(75), 0.0, math.radians(180))),
    ):
        ld = bpy.data.lights.new(name, "SUN")
        ld.energy = energy
        lo = bpy.data.objects.new(name, ld)
        lo.location = loc
        lo.rotation_euler = rot
        scene.collection.objects.link(lo)
    cam_data = bpy.data.cameras.new("Cam")
    cam_data.lens = 50
    cam = bpy.data.objects.new("Cam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    return scene, cam


def point_cam(cam, loc, target=(0, 0, 0)):
    cam.location = loc
    direction = Vector(target) - Vector(loc)
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def stl_bbox(path):
    data = open(path, "rb").read()
    n = struct.unpack("<I", data[80:84])[0]
    mins = [1e18] * 3; maxs = [-1e18] * 3
    for i in range(n):
        f = struct.unpack("<12fH", data[84 + i * 50: 84 + (i + 1) * 50])
        for k in range(3):
            for ax in range(3):
                v = f[3 + k * 3 + ax]
                mins[ax] = min(mins[ax], v); maxs[ax] = max(maxs[ax], v)
    return [maxs[i] - mins[i] for i in range(3)], n


def build_variant(tag, zback_file, front_png, back_png, angle_png, extra_renders=()):
    scene, cam = setup_scene()
    me = build_mesh(zback_file)
    obj = bpy.data.objects.new(f"LogoEmblem_{tag}", me)
    obj.data.materials.append(make_material())
    scene.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    print(f"{tag} standing dims (m): {[round(d, 4) for d in obj.dimensions]}", flush=True)

    # --- renders (standing) ---
    for png, loc in ((front_png, (0, 0.47, 0.01)),
                     (back_png, (0, -0.47, 0.01)),
                     (angle_png, (0.34, 0.38, 0.26))) + tuple(extra_renders):
        point_cam(cam, loc)
        scene.render.filepath = f"{BASE}/{png}"
        bpy.ops.render.render(write_still=True)
        print(f"rendered {png}", flush=True)

    # --- rotate to print orientation: front faces +Z, lying flat,
    # image-top toward +Y, image-right toward +X ---
    obj.rotation_euler = (math.radians(90), 0, 0)
    bpy.context.view_layer.update()
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    obj.rotation_euler = (0, 0, math.radians(180))
    bpy.context.view_layer.update()
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    print(f"{tag} print dims (m): {[round(d, 4) for d in obj.dimensions]}", flush=True)

    blend_path = f"{BASE}/logo-emblem-{tag}.blend"
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    print(f"saved {blend_path}", flush=True)

    # --- STL export with axis verification ---
    bpy.ops.preferences.addon_enable(module="io_mesh_stl")
    stl_path = f"{BASE}/logo-emblem-{tag}.stl"
    thick = float(obj.dimensions.z) * 1000.0
    for fwd, up in (("Y", "Z"), ("-Z", "Y"), ("X", "Z"), ("-Y", "Z")):
        bpy.ops.export_mesh.stl(filepath=stl_path, use_selection=True,
                                global_scale=1000.0, ascii=False,
                                axis_forward=fwd, axis_up=up)
        dims, ntri = stl_bbox(stl_path)
        print(f"  axes fwd={fwd} up={up}: STL dims mm {[round(d, 2) for d in dims]} tris {ntri}", flush=True)
        if abs(dims[0] - 200.0) < 1.5 and abs(dims[1] - meta['height_mm']) < 2.0 and abs(dims[2] - thick) < 1.0:
            print(f"  axis OK: fwd={fwd} up={up}", flush=True)
            break
    return stl_path


_args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if not _args or "flatback" in _args:
    build_variant("flatback", "zback_flat.npy",
                  "logo-flatback-front.png", "logo-flatback-back.png", "logo-flatback-angle.png")
if not _args or "fullback" in _args:
    build_variant("fullback", "zback_full.npy",
                  "logo-fullback-front.png", "logo-fullback-back.png", "logo-fullback-angle.png",
                  extra_renders=(("logo-fullback-backangle.png", (-0.36, -0.36, 0.27)),))
print("DONE", flush=True)
