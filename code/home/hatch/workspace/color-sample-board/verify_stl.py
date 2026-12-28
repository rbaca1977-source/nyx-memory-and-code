import bpy, bmesh, os
import addon_utils
addon_utils.enable("io_mesh_stl", default_set=True)
for f in ("tile.stl", "board.stl"):
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
    bpy.ops.import_mesh.stl(filepath=os.path.join(os.path.expanduser("~/workspace/color-sample-board"), f))
    o = bpy.context.active_object
    bm = bmesh.new(); bm.from_mesh(o.data)
    nonman = sum(1 for e in bm.edges if len(e.link_faces) != 2)
    seen=set(); shells=0
    for v in bm.verts:
        if v.index in seen: continue
        shells+=1; stack=[v]; seen.add(v.index)
        while stack:
            cur=stack.pop()
            for e in cur.link_edges:
                ov=e.other_vert(cur)
                if ov.index not in seen: seen.add(ov.index); stack.append(ov)
    print("STLCHECK", f, "dims_mm=", [round(d,1) for d in o.dimensions], "nonmanifold=", nonman, "shells=", shells)
    bm.free()
