import bpy, bmesh, math
from mathutils import Vector

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.preferences.addon_enable(module='io_curve_svg')
bpy.ops.preferences.addon_enable(module='io_mesh_stl')

bpy.ops.import_curve.svg(filepath='/home/hatch/workspace/hecate-suncatcher/design.svg')
objs = list(bpy.context.scene.objects)
print('imported objects:', [(o.name, o.type) for o in objs])
for o in objs:
    bpy.context.view_layer.objects.active = o
    o.select_set(True)

# join curves if more than one
if len(objs) > 1:
    bpy.ops.object.join()
obj = bpy.context.view_layer.objects.active
print('curve dims before scale:', tuple(round(d,4) for d in obj.dimensions))

# scale XY so width = 0.200 m (200 mm diameter)
sx = 0.200 / obj.dimensions.x
sy = 0.200 / obj.dimensions.y
obj.scale = (sx, sy, 1.0)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
print('curve dims after scale:', tuple(round(d,5) for d in obj.dimensions))

# fill + extrude: total thickness 6.35 mm -> extrude 3.175 mm each side
obj.data.fill_mode = 'BOTH'
obj.data.extrude = 0.00635 / 2
bpy.ops.object.convert(target='MESH')
obj = bpy.context.view_layer.objects.active

# center XY on origin, base at z=0
me = obj.data
xs = [v.co.x for v in me.vertices]; ys = [v.co.y for v in me.vertices]; zs = [v.co.z for v in me.vertices]
cx, cy, zmin = (min(xs)+max(xs))/2, (min(ys)+max(ys))/2, min(zs)
for v in me.vertices:
    v.co.x -= cx; v.co.y -= cy; v.co.z -= zmin
me.update()
print('mesh dims (m):', tuple(round(d,5) for d in obj.dimensions))

# checks: shells + non-manifold edges
bm = bmesh.new(); bm.from_mesh(me)
nonman = [e for e in bm.edges if not e.is_manifold]
print('non-manifold edges:', len(nonman))
# shell count via flood fill on faces
seen = set(); shells = 0
faces = list(bm.faces)
fset = set(faces)
while fset:
    shells += 1
    stack = [fset.pop()]
    while stack:
        f = stack.pop()
        for e in f.edges:
            for lf in e.link_faces:
                if lf in fset:
                    fset.remove(lf); stack.append(lf)
print('shells:', shells)
bm.free()

bpy.ops.object.select_all(action='DESELECT')
obj.select_set(True)
bpy.context.view_layer.objects.active = obj
bpy.ops.export_mesh.stl(filepath='/home/hatch/workspace/hecate-suncatcher/hecate_suncatcher_200mm.stl',
                        global_scale=1000.0, use_mesh_modifiers=True, ascii=False)
print('STL exported')

# ---- preview render (Cycles CPU, data-API camera/light per headless lessons) ----
me2 = obj.data
mat = bpy.data.materials.new('frame'); mat.diffuse_color = (0.08,0.08,0.09,1)
me2.materials.append(mat)
cam_data = bpy.data.cameras.new('cam'); cam_data.type = 'ORTHO'; cam_data.ortho_scale = 0.23
cam = bpy.data.objects.new('cam', cam_data); cam.location = (0,0,0.3)
bpy.context.scene.collection.objects.link(cam)
bpy.context.scene.camera = cam
sun_data = bpy.data.lights.new('sun', 'SUN'); sun_data.energy = 3
sun = bpy.data.objects.new('sun', sun_data); sun.location = (0.05,0.05,0.2); sun.rotation_euler = (0.3,0.2,0)
bpy.context.scene.collection.objects.link(sun)
w = bpy.data.worlds.new('w'); w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (0.95,0.95,0.95,1)
w.node_tree.nodes['Background'].inputs[1].default_value = 1.0
bpy.context.scene.world = w
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.samples = 32; sc.cycles.device = 'CPU'
sc.render.resolution_x = 800; sc.render.resolution_y = 800
sc.render.filepath = '/home/hatch/workspace/hecate-suncatcher/preview.png'
bpy.ops.render.render(write_still=True)
print('render done')
