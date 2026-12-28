import bpy, math
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.preferences.addon_enable(module='io_mesh_stl')

def box(name, x0,x1,y0,y1,z0,z1):
    bpy.ops.mesh.primitive_cube_add(size=1)
    o=bpy.context.active_object; o.name=name
    o.dimensions=((x1-x0),(y1-y0),(z1-z0))
    o.location=((x0+x1)/2,(y0+y1)/2,(z0+z1)/2)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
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

CL=0.0635; GY=0.030   # groove now at the BACK

# ---------- TRAY UNIT ----------
base = box('base', -0.095,0.152, -0.056,0.056, 0.0,0.006)
ped  = box('ped',  -0.055,0.045, -0.042,0.042, 0.006,0.058)
tray = box('tray', -0.057,0.057, -0.047,0.047, 0.058,0.175)
arm  = box('arm',   0.057,0.100, 0.024,0.036, 0.058,0.0635)
leg  = box('leg',   0.084,0.100, 0.024,0.036, 0.006,0.058)
catch= box('catch', 0.060,0.152, -0.054,0.020, 0.006,0.032)
post = box('post', -0.086,-0.078, GY-0.006,GY+0.006, 0.006,0.030)
unit = join_all([base,ped,tray,arm,leg,catch,post],'unit')
print('DBG join1', tuple(round(d,3) for d in unit.dimensions), len(unit.data.polygons))
m=unit.modifiers.new('v','REMESH'); m.mode='VOXEL'; m.voxel_size=0.0015
bpy.context.view_layer.objects.active=unit
bpy.ops.object.modifier_apply(modifier='v')
print('DBG remesh', tuple(round(d,3) for d in unit.dimensions), len(unit.data.polygons))
cut(unit, box('well', -0.052,0.052, -0.041,0.041, 0.066,0.176))
cut(unit, box('win', 0.050,0.058, 0.025,0.035, 0.058,0.0685))
cut(unit, cyl_x('grv', -0.052,0.101, GY,CL, 0.00475))
cut(unit, box('chan', -0.058,0.057, GY-0.005,GY+0.005, 0.053,0.059))
cut(unit, box('cin', 0.065,0.149, -0.050,0.016, 0.012,0.033))
# slope: front high -> back low, tubes roll back into the groove. NO wall/baffle.
slope = box('slope', -0.052,0.052, -0.0415,0.0255, 0.0755,0.0785)
slope.rotation_euler=(math.radians(-19),0,0)
slope.location=(0,-0.008,0.077)
bpy.context.view_layer.objects.active=slope
bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
print('DBG precuts', tuple(round(d,3) for d in unit.dimensions), len(unit.data.polygons))
unit = join_all([unit,slope],'unit')
print('DBG final', tuple(round(d,3) for d in unit.dimensions), len(unit.data.polygons))

# ---------- PUSHER (external stop tab, no internal block) ----------
bar = box('bar', -0.128,-0.048, GY-0.0025,GY+0.0025, 0.0540,0.0585)
finger = box('finger', -0.056,-0.050, GY-0.004,GY+0.004, 0.0585,0.0705)
tab = box('tab', -0.076,-0.070, GY-0.004,GY+0.004, 0.012,0.0545)
bpy.ops.mesh.primitive_cylinder_add(radius=0.009, depth=0.014, vertices=32)
knob=bpy.context.active_object; knob.name='knob'; knob.location=(-0.121,GY,0.0655)
pusher = join_all([bar,finger,tab,knob],'pusher')

# ---------- LID ----------
lid = box('lid', -0.058,0.058, -0.048,0.048, 0.175,0.178)
bpy.ops.mesh.primitive_cylinder_add(radius=0.007, depth=0.008, vertices=24)
ltab=bpy.context.active_object; ltab.name='ltab'; ltab.location=(0,-0.051,0.1765)
lid = join_all([lid,ltab],'lid')

