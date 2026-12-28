import bpy, bmesh, json
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.preferences.addon_enable(module='io_mesh_stl')
bpy.ops.import_mesh.stl(filepath='/home/hatch/workspace/hecate-suncatcher/hecate_suncatcher_200mm_thin_hanger.stl')
obj = bpy.context.view_layer.objects.active
me = obj.data
bm = bmesh.new(); bm.from_mesh(me)
bad = [e for e in bm.edges if not e.is_manifold]
print('non-manifold edges:', len(bad))
for e in bad:
    pts = [(round(v.co.x,2), round(v.co.y,2), round(v.co.z,2)) for v in e.verts]
    print(' edge', pts, 'link_faces:', len(e.link_faces))
bm.free()
