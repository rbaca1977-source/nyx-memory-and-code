import bpy, bmesh, json

D = json.load(open('/home/hatch/workspace/hecate-suncatcher/mesh2d_hanger.json'))
verts2d, tris, rings = D['verts'], D['tris'], D['rings']
xs = [v[0] for v in verts2d]; ys = [v[1] for v in verts2d]
cx, cy = (min(xs)+max(xs))/2, (min(ys)+max(ys))/2
S = 0.200 / 1254.0
T = 0.00635

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.preferences.addon_enable(module='io_mesh_stl')

verts = []
for (x, y) in verts2d:
    verts.append(((x-cx)*S, -(y-cy)*S, 0.0))
n = len(verts)
for (x, y) in verts2d:
    verts.append(((x-cx)*S, -(y-cy)*S, T))

faces = []
for (a, b, c) in tris:            # top (offset n)
    faces.append((a+n, b+n, c+n))
for (a, b, c) in tris:            # bottom
    faces.append((a, c, b))
for ring in rings:                # walls
    m = len(ring)
    for i in range(m):
        a = ring[i]; b = ring[(i+1) % m]
        faces.append((a, b, b+n, a+n))

me = bpy.data.meshes.new('suncatcher')
me.from_pydata(verts, [], faces)
me.update()
obj = bpy.data.objects.new('HecateSuncatcher', me)
bpy.context.scene.collection.objects.link(obj)
bpy.context.view_layer.objects.active = obj
obj.select_set(True)

bm = bmesh.new(); bm.from_mesh(me)
vol = bm.calc_volume()
print('signed volume m^3:', vol)
if vol < 0:
    bmesh.ops.reverse_faces(bm, faces=list(bm.faces))
    bm.to_mesh(me); bm.from_mesh(me)
    print('flipped; volume now:', bm.calc_volume())
nonman = sum(1 for e in bm.edges if not e.is_manifold)
print('non-manifold edges:', nonman)
seen = set(); shells = 0; fset = set(bm.faces)
while fset:
    shells += 1; stack = [fset.pop()]
    while stack:
        f = stack.pop()
        for e in f.edges:
            for lf in e.link_faces:
                if lf in fset: fset.remove(lf); stack.append(lf)
print('shells:', shells)
bm.free()
print('dims (m):', tuple(round(d, 5) for d in obj.dimensions))

bpy.ops.export_mesh.stl(filepath='/home/hatch/workspace/hecate-suncatcher/hecate_suncatcher_200mm_thin_hanger.stl',
                        global_scale=1000.0, use_mesh_modifiers=True, ascii=False)
print('STL exported')

mat = bpy.data.materials.new('frame'); mat.diffuse_color = (0.07, 0.07, 0.08, 1)
me.materials.append(mat)
cam_data = bpy.data.cameras.new('cam'); cam_data.type = 'ORTHO'; cam_data.ortho_scale = 0.23
cam = bpy.data.objects.new('cam', cam_data); cam.location = (0, 0, 0.3)
bpy.context.scene.collection.objects.link(cam); bpy.context.scene.camera = cam
sun_data = bpy.data.lights.new('sun', 'SUN'); sun_data.energy = 3
sun = bpy.data.objects.new('sun', sun_data); sun.location = (0.05, 0.05, 0.2); sun.rotation_euler = (0.3, 0.2, 0)
bpy.context.scene.collection.objects.link(sun)
w = bpy.data.worlds.new('w'); w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (0.95, 0.95, 0.95, 1)
bpy.context.scene.world = w
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.samples = 32; sc.cycles.device = 'CPU'
sc.render.resolution_x = 800; sc.render.resolution_y = 800
sc.render.filepath = '/home/hatch/workspace/hecate-suncatcher/preview_hanger.png'
bpy.ops.render.render(write_still=True)
print('render done')
