#!/usr/bin/env python3
"""Import each delivered STL and render it in PRINT orientation:
front view from +Z (what you see looking at the printed face) and
back view from -Z. Confirms the lettering is not mirrored in the
actual delivered files."""
import bpy, math, sys
from mathutils import Vector

BASE = "/home/hatch/workspace/logo-emblem-blender"


def setup():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 48
    scene.cycles.use_denoising = True
    scene.cycles.device = "CPU"
    scene.render.resolution_x = 800
    scene.render.resolution_y = 800
    world = bpy.data.worlds.new("W")
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.03, 0.03, 0.04, 1.0)
    bg.inputs[1].default_value = 0.7
    scene.world = world
    ld = bpy.data.lights.new("Sun", "SUN")
    ld.energy = 3.0
    lo = bpy.data.objects.new("Sun", ld)
    lo.location = (0.3, -0.4, 0.8)
    lo.rotation_euler = (math.radians(35), math.radians(15), math.radians(20))
    scene.collection.objects.link(lo)
    cam_data = bpy.data.cameras.new("Cam")
    cam_data.lens = 50
    cam = bpy.data.objects.new("Cam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    return scene, cam


def point(cam, loc):
    cam.location = loc
    d = Vector((0, 0, 0)) - Vector(loc)
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


for tag in ("flatback", "fullback"):
    scene, cam = setup()
    bpy.ops.preferences.addon_enable(module="io_mesh_stl")
    bpy.ops.import_mesh.stl(filepath=f"{BASE}/logo-emblem-{tag}.stl")
    obj = bpy.context.selected_objects[0]
    # STL units are mm: scale down to metres so the camera framing works
    obj.scale = (0.001, 0.001, 0.001)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    mat = bpy.data.materials.new("Grey")
    mat.use_nodes = True
    mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.52, 0.52, 0.55, 1)
    obj.data.materials.append(mat)
    print(f"{tag} STL dims (m): {[round(d, 4) for d in obj.dimensions]}", flush=True)
    for view, loc in (("front", (0, -0.10, 0.46)), ("back", (0, -0.10, -0.46))):
        point(cam, loc)
        scene.render.filepath = f"{BASE}/verify-{tag}-{view}.png"
        bpy.ops.render.render(write_still=True)
        print(f"rendered verify-{tag}-{view}.png", flush=True)
print("VERIFY DONE", flush=True)
