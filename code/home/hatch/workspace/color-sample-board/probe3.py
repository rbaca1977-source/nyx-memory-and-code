import bpy, math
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
def sphere(name,r,x,y,z,sz=1.0):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,segments=40,ring_count=24,location=(x,y,z))
    o=bpy.context.active_object; o.name=name; o.scale=(1,1,sz)
    return bake(o)
def zr(o):
    zs=[v.co.z for v in o.data.vertices]
    return (round(min(zs)*1000,2), round(max(zs)*1000,2))
def bool_apply(t,tool,op,tag):
    bpy.context.view_layer.objects.active=t
    m=t.modifiers.new(name="b",type='BOOLEAN'); m.operation=op; m.solver='EXACT'; m.object=tool
    bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.data.objects.remove(tool, do_unlink=True)
    print("after", tag, zr(t))
slab=box("slab",47.8*MM,47.8*MM,5*MM,0,0,5.5*MM)
plug=box("plug",45*MM,45*MM,4*MM,0,0,1.5*MM)
nubs=[sphere("nub",1.1*MM,sx*22.6*MM,yy,1.5*MM) for sx in (-1,1) for yy in (-12*MM,12*MM)]
bpy.ops.object.select_all(action='DESELECT')
for o in [slab,plug]+nubs: o.select_set(True)
bpy.context.view_layer.objects.active=slab
bpy.ops.object.join()
tile=bpy.context.active_object
print("joined", zr(tile))
top=8*MM
bool_apply(tile, sphere("dome",8*MM,-13*MM,12*MM,top-1*MM,sz=0.62),'UNION',"dome")
bool_apply(tile, box("plateau",15*MM,15*MM,2.6*MM,-13.5*MM,-13.5*MM,top+0.8*MM),'UNION',"plateau")
for i in range(4):
    bool_apply(tile, box(f"rib{i}",3*MM,38*MM,2.4*MM,(5.5+i*5.2)*MM,0,top+0.7*MM),'UNION',f"rib{i}")
for gx in (6.5,13.5):
    for gy in (-18.5,-11.5):
        bool_apply(tile, sphere("pit",2.1*MM,gx*MM,gy*MM,top+0.4*MM),'DIFFERENCE',f"pit{gx},{gy}")
for a in range(8):
    ang=math.radians(a*45)
    bool_apply(tile, sphere("rp",1.3*MM,-13*MM+math.cos(ang)*10.5*MM,12*MM+math.sin(ang)*10.5*MM,top+0.3*MM),'DIFFERENCE',f"rp{a}")
bool_apply(tile, box("chan",16*MM,2.4*MM,2.0*MM,-13.5*MM,-13.5*MM,top+1.6*MM),'DIFFERENCE',"chan")
m=tile.modifiers.new(name="r",type='REMESH'); m.mode='VOXEL'; m.voxel_size=0.4*MM
bpy.context.view_layer.objects.active=tile
bpy.ops.object.modifier_apply(modifier=m.name)
print("remeshed", zr(tile))
