import bpy, bmesh
MM=0.001
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
def bake(o):
    bpy.context.view_layer.objects.active=o
    bpy.ops.object.transform_apply(location=True, scale=True, rotation=True)
    return o
def box(name,sx,sy,sz,x,y,z):
    bpy.ops.mesh.primitive_cube_add(location=(x,y,z))
    o=bpy.context.active_object; o.name=name; o.scale=(sx/2,sy/2,sz/2)
    return bake(o)
def sphere(name,r,x,y,z):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,segments=24,ring_count=12,location=(x,y,z))
    o=bpy.context.active_object; o.name=name
    return bake(o)
def zmin(o):
    return round(min(v.co.z for v in o.data.vertices)*1000,2)
slab=box("slab",47.8*MM,47.8*MM,5*MM,0,0,5.5*MM)
plug=box("plug",45*MM,45*MM,4*MM,0,0,1.5*MM)
nubs=[sphere("nub",1.1*MM,sx*22.6*MM,yy,1.5*MM) for sx in (-1,1) for yy in (-12*MM,12*MM)]
print("plug zmin", zmin(plug), "slab zmin", zmin(slab))
bpy.ops.object.select_all(action='DESELECT')
for o in [slab,plug]+nubs: o.select_set(True)
bpy.context.view_layer.objects.active=slab
bpy.ops.object.join()
t=bpy.context.active_object
print("joined zmin", zmin(t))
m=t.modifiers.new(name="r",type='REMESH'); m.mode='VOXEL'; m.voxel_size=0.4*MM
bpy.context.view_layer.objects.active=t
bpy.ops.object.modifier_apply(modifier=m.name)
print("remeshed zmin", zmin(t), "zmax", round(max(v.co.z for v in t.data.vertices)*1000,2))
