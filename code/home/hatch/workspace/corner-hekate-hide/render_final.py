import bpy, math, os
from mathutils import Vector

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.preferences.addon_enable(module='io_mesh_stl')
bpy.ops.import_mesh.stl(filepath='/home/hatch/workspace/corner-hekate-hide/corner-hekate-hide.stl')
obj = bpy.context.selected_objects[0]
bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY', center='BOUNDS')
obj.location = (0, 0, 0)
dims = obj.dimensions
obj.location.z = dims.z / 2

mat = bpy.data.materials.new('clay'); mat.use_nodes = True
bsdf = mat.node_tree.nodes['Principled BSDF']
bsdf.inputs['Base Color'].default_value = (0.55, 0.53, 0.5, 1)
bsdf.inputs['Roughness'].default_value = 0.9
obj.data.materials.append(mat)

scene = bpy.context.scene
scene.render.engine = 'CYCLES'; scene.cycles.samples = 48; scene.cycles.device = 'CPU'
scene.render.resolution_x = 800; scene.render.resolution_y = 800
scene.render.film_transparent = False
world = bpy.data.worlds.new('W'); scene.world = world; world.use_nodes = True
world.node_tree.nodes['Background'].inputs[0].default_value = (0.08, 0.08, 0.08, 1)
world.node_tree.nodes['Background'].inputs[1].default_value = 1.0

cam_data = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', cam_data)
scene.collection.objects.link(cam); scene.camera = cam
sun_data = bpy.data.lights.new('s', 'SUN'); sun_data.energy = 3
sun = bpy.data.objects.new('s', sun_data); scene.collection.objects.link(sun)
sun.rotation_euler = (math.radians(50), 0, math.radians(30))
fill_data = bpy.data.lights.new('f', 'SUN'); fill_data.energy = 1.2
fill = bpy.data.objects.new('f', fill_data); scene.collection.objects.link(fill)
fill.rotation_euler = (math.radians(60), 0, math.radians(200))

def look(cam, loc, target):
    cam.location = loc
    d = Vector(target) - cam.location
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

R = max(dims) * 1.75
T = (0, 0, dims.z * 0.42)
views = {
    'view-front-diagonal': ((0.72 * R, 0.72 * R, 0.52 * R), T),
    'view-left-wing':      ((R, 0.30 * R, 0.38 * R), T),
    'view-right-wing':     ((0.30 * R, R, 0.38 * R), T),
    'view-back-corner':    ((-0.72 * R, -0.72 * R, 0.52 * R), (0, 0, dims.z * 0.5)),
    'view-top':            ((0.01, -0.35 * R, 1.25 * R), (0, 0, 0)),
}
for name, (loc, tgt) in views.items():
    look(cam, Vector(loc), tgt)
    scene.render.filepath = f'/home/hatch/workspace/corner-hekate-hide/{name}.png'
    bpy.ops.render.render(write_still=True)
    print('RENDERED', name)
print('DONE', list(dims))
