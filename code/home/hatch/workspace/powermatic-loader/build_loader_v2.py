import bpy, math
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.preferences.addon_enable(module='io_mesh_stl')

def box(name, x0,x1,y0,y1,z0,z1, rot_x=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1)
    o=bpy.context.active_object; o.name=name
    o.dimensions=((x1-x0),(y1-y0),(z1-z0))
    o.location=((x0+x1)/2,(y0+y1)/2,(z0+z1)/2)
    if rot_x: o.rotation_euler=(math.radians(rot_x),0,0)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if rot_x:
        bpy.context.view_layer.objects.active=o
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    return o

def cyl_x(name, x0,x1, cy,cz, r, verts=48):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=(x1-x0), vertices=verts)
    o=bpy.context.active_object; o.name=name
    o.rotation_euler=(0, math.radians(90), 0)
    o.location=((x0+x1)/2, cy, cz)
    bpy.context.view_layer.objects.active=o
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    return o

def cut(t, tool):
    bpy.context.view_layer.objects.active=t
    m=t.modifiers.new('c','BOOLEAN'); m.operation='DIFFERENCE'; m.solver='EXACT'; m.object=tool
    bpy.ops.object.modifier_apply(modifier='c')
    bpy.data.objects.remove(tool, do_unlink=True)

def join_all(objs, name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active=objs[0]
    bpy.ops.object.join()
    o=bpy.context.active_object; o.name=name
    return o

CL=0.0635; GY=-0.030  # groove center Y

# ---------- TRAY UNIT ----------
base = box('base', -0.060,0.100, -0.050,0.050, 0.0,0.006)
ped  = box('ped',  -0.055,0.045, -0.042,0.042, 0.006,0.058)
tray = box('tray', -0.057,0.057, -0.044,0.044, 0.058,0.112)
arm  = box('arm',   0.057,0.100, -0.036,-0.024, 0.058,0.0635)
unit = join_all([base,ped,tray,arm],'unit')
m=unit.modifiers.new('v','REMESH'); m.mode='VOXEL'; m.voxel_size=0.0015
bpy.context.view_layer.objects.active=unit
bpy.ops.object.modifier_apply(modifier='v')
# interior well
cut(unit, box('well', -0.052,0.052, -0.039,0.039, 0.066,0.113))
# exit window in right wall at groove
cut(unit, box('win', 0.050,0.058, -0.035,-0.025, 0.058,0.0685))
# groove inside tray + along arm
cut(unit, cyl_x('grv', -0.052,0.101, GY,CL, 0.00475))
# pusher slot in left wall
cut(unit, box('slot', -0.058,-0.050, -0.0345,-0.0255, 0.058,0.071))
# sloped floor plate (added solid inside well)
slope = box('slope', -0.052,0.052, -0.026,0.0395, 0.0645,0.0675, rot_x=0)
# rotate slope around X axis at its front edge: approximate with location tweak
slope.rotation_euler=(math.radians(-19),0,0)
slope.location=(0, 0.0065, 0.0765)
bpy.context.view_layer.objects.active=slope
bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
unit = join_all([unit,slope],'unit')
# escapement lip rail above groove (front edge of slope zone)
lip = box('lip', -0.052,0.052, -0.0245,-0.0225, 0.072,0.112)
unit = join_all([unit,lip],'unit')

# ---------- PUSHER ----------
rod = box('rod', -0.125,0.048, GY-0.003,GY+0.003, 0.0590,0.0630)
face = box('face', 0.042,0.048, GY-0.0045,GY+0.0045, 0.0585,0.0705)
bpy.ops.mesh.primitive_cylinder_add(radius=0.009, depth=0.014, vertices=32)
knob=bpy.context.active_object; knob.name='knob'; knob.location=(-0.118,GY,0.070)
pusher = join_all([rod,face,knob],'pusher')

# ---------- LID ----------
lid = box('lid', -0.058,0.058, -0.045,0.045, 0.112,0.115)
bpy.ops.mesh.primitive_cylinder_add(radius=0.007, depth=0.008, vertices=24)
tab=bpy.context.active_object; tab.name='tab'; tab.location=(0,-0.048,0.1135)
lid = join_all([lid,tab],'lid')

out='/home/hatch/workspace/powermatic-loader/'
for o,name in [(unit,'powermatic3_loader_v2_tray'),(pusher,'powermatic3_loader_v2_pusher'),(lid,'powermatic3_loader_v2_lid')]:
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
    bpy.context.view_layer.objects.active=o
    bpy.ops.export_mesh.stl(filepath=out+name+'.stl', use_selection=True, global_scale=1000.0)
    print('EXPORTED', name, tuple(round(d,3) for d in o.dimensions))

# ---------- preview-only tubes ----------
def mat(name, rgb):
    mm=bpy.data.materials.new(name); mm.use_nodes=True
    mm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*rgb,1)
    return mm
unit.data.materials.append(mat('dark',(0.09,0.09,0.11)))
pusher.data.materials.append(mat('orange',(0.85,0.35,0.05)))
lid.hide_render=True
tubes=[]
import random
random.seed(7)
for i in range(14):
    t=cyl_x('tube', -0.050,0.050, 0,0, 0.004, 24)
    layer=i//5; k=i%5
    t.location=(0, -0.010+k*0.0095, 0.0855+layer*0.0075)
    t.data.materials.append(mat('paper',(0.92,0.90,0.85)))
    tubes.append(t)
one=cyl_x('tube1', -0.050,0.050, 0,0, 0.004, 24)
one.location=(0,GY,CL); one.data.materials.append(mat('paper',(0.92,0.90,0.85)))
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('cam',cam)
bpy.context.scene.collection.objects.link(co)
co.location=(0.24,-0.26,0.24); co.rotation_euler=(math.radians(58),0,math.radians(41))
bpy.context.scene.camera=co
sun=bpy.data.lights.new('s','SUN'); sun.energy=3.5
so=bpy.data.objects.new('sun',sun); bpy.context.scene.collection.objects.link(so)
so.rotation_euler=(math.radians(45),0,math.radians(30))
w=bpy.data.worlds.new('W') if not bpy.data.worlds else bpy.data.worlds[0]
bpy.context.scene.world=w; w.use_nodes=True
w.node_tree.nodes['Background'].inputs['Color'].default_value=(0.03,0.03,0.04,1)
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=32
sc.render.resolution_x=950; sc.render.resolution_y=750
sc.render.filepath=out+'preview_v2.png'
bpy.ops.render.render(write_still=True)
print('DONE')
