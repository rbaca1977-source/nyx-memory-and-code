import bpy, os, math
from mathutils import Vector

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.preferences.addon_enable(module='io_mesh_stl')
FILES = os.path.expanduser('~/workspace/goals/customer-drone-propeller-hub-replication/files')

# --- verify exported STLs from disk ---
for f in ('e99d-hub-v1.stl', 'e99d-blade-A-v1.stl', 'e99d-blade-B-v1.stl', 'e99d-prop-assembly-v1.stl'):
    before = set(bpy.data.objects)
    bpy.ops.import_mesh.stl(filepath=os.path.join(FILES, f))
    new = [o for o in bpy.data.objects if o not in before]
    for o in new:
        dims = tuple(round(d*1000, 2) for d in o.dimensions)
        print(f'STL-VERIFY {f}: dims_mm={dims}')
        bpy.data.objects.remove(o, do_unlink=True)

# --- render the assembly ---
bpy.ops.import_mesh.stl(filepath=os.path.join(FILES, 'e99d-prop-assembly-v1.stl'))
asm = bpy.context.active_object
asm.scale = (0.001, 0.001, 0.001)  # STL file units are mm; bring back to meters
bpy.context.view_layer.objects.active = asm
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
mat = bpy.data.materials.new('partmat'); mat.use_nodes = True
bsdf = mat.node_tree.nodes['Principled BSDF']
bsdf.inputs['Base Color'].default_value = (0.08, 0.08, 0.09, 1)
bsdf.inputs['Roughness'].default_value = 0.55
asm.data.materials.append(mat)

# ground plane
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, -0.006))
gnd = bpy.context.active_object
gnd.scale = (0.35, 0.35, 1)
gm = bpy.data.materials.new('ground'); gm.use_nodes = True
gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.75, 0.68, 0.58, 1)
gnd.data.materials.append(gm)

# camera + lights via data API (headless-safe)
cam_data = bpy.data.cameras.new('cam')
cam = bpy.data.objects.new('cam', cam_data)
bpy.context.collection.objects.link(cam)
cam.location = (0.085, -0.105, 0.095)
_cam_dir = Vector((0, 0, 0)) - cam.location
cam.rotation_euler = _cam_dir.to_track_quat('-Z', 'Y').to_euler()
cam_data.lens = 55
bpy.context.scene.camera = cam

# dim the world so it stops blowing out the frame
w = bpy.context.scene.world
if w is None:
    w = bpy.data.worlds.new('world'); bpy.context.scene.world = w
w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (0.25, 0.24, 0.23, 1)
w.node_tree.nodes['Background'].inputs[1].default_value = 0.4

for name, loc, energy, size in (('key', (0.08, -0.06, 0.14), 25, 0.1), ('fill', (-0.1, 0.05, 0.08), 8, 0.12)):
    ld = bpy.data.lights.new(name, 'AREA'); ld.energy = energy; ld.shape = 'DISK'; ld.size = size
    lo = bpy.data.objects.new(name, ld); bpy.context.collection.objects.link(lo)
    lo.location = loc
    direction = Vector((0, 0, 0)) - lo.location
    lo.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()

sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.samples = 64
sc.cycles.device = 'CPU'
sc.render.resolution_x = 1000; sc.render.resolution_y = 750
sc.render.filepath = os.path.join(FILES, 'e99d-prop-v1-preview.png')
bpy.ops.render.render(write_still=True)
print('RENDER DONE', sc.render.filepath)
