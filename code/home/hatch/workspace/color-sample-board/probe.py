import bpy
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
MM=0.001
bpy.ops.mesh.primitive_uv_sphere_add(radius=8*MM, segments=32, ring_count=16, location=(-13*MM, 12*MM, 7*MM))
o=bpy.context.active_object
print("SPHERE RAW", [round(d*1000,2) for d in o.dimensions], o.location)
o.scale=(1,1,0.62)
bpy.ops.object.transform_apply(scale=True)
print("SPHERE SCALED", [round(d*1000,2) for d in o.dimensions])
bpy.context.view_layer.update()
print("SPHERE UPDATED", [round(d*1000,2) for d in o.dimensions])
