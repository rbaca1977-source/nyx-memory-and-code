import bpy, math, os
from mathutils import Vector

OUT = os.path.expanduser("~/workspace/blender-vase")

bpy.ops.wm.open_mainfile(filepath=f"{OUT}/gothic_vase.blend")
scene = bpy.context.scene

# ---- seat the raven: back over the crown (+Y toward axis) and down ----
RAVEN = ["RavenBody", "RavenHead", "RavenBeak", "RavenTail"]
for name in RAVEN:
    o = bpy.data.objects.get(name)
    if o:
        o.location += Vector((0.0, 0.005, -0.004))
        print("moved", name, o.location)

# ---- join every mesh into one object ----
bpy.ops.object.select_all(action='DESELECT')
meshes = [o for o in bpy.data.objects if o.type == 'MESH']
for o in meshes:
    o.select_set(True)
bpy.context.view_layer.objects.active = bpy.data.objects["Vase"]
bpy.ops.object.join()
vase = bpy.context.view_layer.objects.active
print("joined objects:", len(meshes), "-> verts:", len(vase.data.vertices))

# ---- voxel remesh: fuses all intersecting shells into one manifold mesh ----
rem = vase.modifiers.new("Fuse", 'REMESH')
rem.mode = 'VOXEL'
rem.voxel_size = 0.0012
rem.use_smooth_shade = True
bpy.ops.object.modifier_apply(modifier="Fuse")
print("after remesh verts:", len(vase.data.vertices), "polys:", len(vase.data.polygons))

# ---- manifold check ----
import bmesh
bm = bmesh.new()
bm.from_mesh(vase.data)
nonmanifold = sum(1 for e in bm.edges if not e.is_manifold)
print("NONMANIFOLD EDGES:", nonmanifold)
bm.free()

# ---- render two check views ----
cam = bpy.data.objects.get("Cam")
target = Vector((0, 0, 0.098))
scene.camera = cam
scene.render.engine = 'CYCLES'
scene.cycles.samples = 64
scene.cycles.use_denoising = False
scene.render.resolution_x = 700
scene.render.resolution_y = 875
for name, pos in {"front": Vector((0.0, -0.36, 0.12)),
                  "angle_left": Vector((-0.27, -0.25, 0.14))}.items():
    cam.location = pos
    cam.rotation_euler = (target - pos).to_track_quat('-Z', 'Y').to_euler()
    scene.render.filepath = f"{OUT}/renders/vase_union_{name}.png"
    bpy.ops.render.render(write_still=True)

# ---- export STL in millimeters ----
bpy.ops.object.select_all(action='DESELECT')
vase.select_set(True)
bpy.context.view_layer.objects.active = vase
bpy.ops.export_mesh.stl(filepath=f"{OUT}/gothic_vase_union_200mm.stl",
                        use_selection=True, global_scale=1000.0)
bpy.ops.wm.save_as_mainfile(filepath=f"{OUT}/gothic_vase_union.blend")
print("DONE")
