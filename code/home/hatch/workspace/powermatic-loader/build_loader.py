import bpy, math
from mathutils import Vector

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.preferences.addon_enable(module='io_mesh_stl')

def box(name, x0,x1,y0,y1,z0,z1):
    bpy.ops.mesh.primitive_cube_add(size=1)
    o=bpy.context.active_object; o.name=name
    o.dimensions=((x1-x0),(y1-y0),(z1-z0))
    o.location=((x0+x1)/2,(y0+y1)/2,(z0+z1)/2)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return o

def cyl_x(name, cx0,cx1, cy,cz, r):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=(cx1-cx0), vertices=48)
    o=bpy.context.active_object; o.name=name
    o.rotation_euler=(0, math.radians(90), 0)
    o.location=((cx0+cx1)/2, cy, cz)
    bpy.context.view_layer.objects.active=o
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=False)
    # bake rotation into mesh
    o.rotation_euler=(0,0,0)
    return o

def cut(target, tool):
    bpy.context.view_layer.objects.active=target
    m=target.modifiers.new('c','BOOLEAN'); m.operation='DIFFERENCE'; m.solver='EXACT'
    m.object=tool
    bpy.ops.object.modifier_apply(modifier='c')
    bpy.data.objects.remove(tool, do_unlink=True)

def join_all(objs, name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active=objs[0]
    bpy.ops.object.join()
    o=bpy.context.active_object; o.name=name
    return o

CL=0.0635  # nozzle/tube centerline height (2.5")

# ---------- STAND ----------
body = box('body', -0.085,0.090, -0.012,0.012, 0.0,0.165)
base = box('base', -0.085,0.090, -0.035,0.035, -0.006,0.001)
stand = join_all([body,base],'stand')
# voxel fuse into one shell
m=stand.modifiers.new('v','REMESH'); m.mode='VOXEL'; m.voxel_size=0.0015
bpy.context.view_layer.objects.active=stand
bpy.ops.object.modifier_apply(modifier='v')
# magazine channel (tube stack well)
cut(stand, box('ch', -0.052,0.052, -0.0046,0.0046, 0.0555,0.170))
# slideway for shuttle
cut(stand, box('sw', -0.086,0.052, -0.0047,0.0047, 0.0555,0.0635))
# exit tunnel above trough
cut(stand, box('ex', 0.052,0.091, -0.0046,0.0046, 0.0635,0.170))
# trough half-round (full cyl cut, lower half bites, upper half is open tunnel)
cut(stand, cyl_x('tr', 0.052,0.091, 0.0,CL, 0.00475))
# escapement bridge (blocks 2nd tube at exit, above lead tube)
bridge = box('bridge', 0.030,0.052, -0.0046,0.0046, 0.0680,0.165)
stand = join_all([stand,bridge],'stand')

# ---------- SHUTTLE ----------
sh = box('shuttle', -0.120,0.052, -0.0045,0.0045, 0.0555,0.0635)
cut(sh, cyl_x('gr', -0.048,0.053, 0.0,CL, 0.00475))
bpy.ops.mesh.primitive_cylinder_add(radius=0.008, depth=0.012, vertices=32)
knob=bpy.context.active_object; knob.name='knob'
knob.location=(-0.112,0,0.0635+0.006)
sh = join_all([sh,knob],'shuttle')

# ---------- export ----------
import os
out='/home/hatch/workspace/powermatic-loader/'
for o,name in [(stand,'powermatic3_tube_loader_stand'),(sh,'powermatic3_tube_loader_shuttle')]:
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
    bpy.context.view_layer.objects.active=o
    bpy.ops.export_mesh.stl(filepath=out+name+'.stl', use_selection=True, global_scale=1000.0)
    print('EXPORTED', name, o.dimensions)

# ---------- preview render ----------
stand.location=(0,0,0); sh.location=(0,0,0)
# materials
def mat(name, rgb):
    m=bpy.data.materials.new(name); m.use_nodes=True
    m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*rgb,1)
    return m
stand.data.materials.append(mat('dark',(0.08,0.08,0.10)))
sh.data.materials.append(mat('orange',(0.85,0.35,0.05)))
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('cam',cam)
bpy.context.scene.collection.objects.link(co)
co.location=(0.28,-0.30,0.22)
co.rotation_euler=(math.radians(62),0,math.radians(43))
bpy.context.scene.camera=co
sun=bpy.data.lights.new('s','SUN'); sun.energy=3
so=bpy.data.objects.new('sun',sun); bpy.context.scene.collection.objects.link(so)
so.rotation_euler=(math.radians(45),0,math.radians(30))
w=bpy.data.worlds.new('W') if not bpy.data.worlds else bpy.data.worlds[0]; bpy.context.scene.world=w; w.use_nodes=True
w.node_tree.nodes['Background'].inputs['Color'].default_value=(0.03,0.03,0.04,1)
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=32
sc.render.resolution_x=900; sc.render.resolution_y=700
sc.render.filepath=out+'preview.png'
bpy.ops.render.render(write_still=True)
print('DONE')
