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

CL=0.0635; GY=-0.030   # groove centre height 2.5in, groove Y

# ---------- TRAY UNIT ----------
base = box('base', -0.060,0.152, -0.056,0.056, 0.0,0.006)
ped  = box('ped',  -0.055,0.045, -0.042,0.042, 0.006,0.058)
tray = box('tray', -0.057,0.057, -0.047,0.047, 0.058,0.175)
arm  = box('arm',   0.057,0.100, -0.036,-0.024, 0.058,0.0635)
leg  = box('leg',   0.084,0.090, -0.036,-0.024, 0.006,0.058)   # permanent leg under guide arm
catch= box('catch', 0.104,0.152, -0.054,0.054, 0.006,0.032)
unit = join_all([base,ped,tray,arm,leg,catch],'unit')
m=unit.modifiers.new('v','REMESH'); m.mode='VOXEL'; m.voxel_size=0.0015
bpy.context.view_layer.objects.active=unit
bpy.ops.object.modifier_apply(modifier='v')

cut(unit, box('well', -0.052,0.052, -0.041,0.041, 0.066,0.176))          # chamber
cut(unit, box('win',  0.050,0.058, -0.035,-0.025, 0.058,0.0685))         # exit window right wall
cut(unit, cyl_x('grv', -0.052,0.101, GY,CL, 0.00475))                    # feed groove
# pusher pocket: WIDE section the stop block travels in (x -58..-12), then narrow bar channel
cut(unit, box('pocket', -0.058,-0.012, GY-0.009,GY+0.009, 0.0525,0.0595))
cut(unit, box('chan',   -0.012, 0.057, GY-0.005,GY+0.005, 0.053,0.059))
# finger slot above channel, under the groove
cut(unit, box('fslot', -0.058,0.057, GY-0.0045,GY+0.0045, 0.058,0.064))
# retaining-plate peg sockets in left wall (plate drops over bar, pegs plug these)
cut(unit, box('peg1', -0.058,-0.050, GY-0.012,GY-0.008, 0.049,0.054))
cut(unit, box('peg2', -0.058,-0.050, GY+0.008,GY+0.012, 0.049,0.054))
# catch tray interior
cut(unit, box('cin', 0.107,0.149, -0.051,0.051, 0.012,0.033))

# sloped floor: back HIGH, front LOW toward groove (+18deg about X)
slope = box('slope', -0.052,0.052, -0.034,0.034, -0.0015,0.0015)
slope.rotation_euler=(math.radians(18),0,0)
slope.location=(0, 0.007, 0.076)
bpy.context.view_layer.objects.active=slope
bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
unit = join_all([unit,slope],'unit')

# escapement baffle: plate over the groove only (NOT a full-height wall),
# held by front wall + 3 slim pillars at the front edge, clear of the tube
baffle = box('baffle', -0.052,0.052, -0.041,-0.027, 0.070,0.073)
pillars=[box('pil', px-0.002,px+0.002, -0.041,-0.036, 0.060,0.070) for px in (-0.035,0.0,0.035)]
unit = join_all([unit,baffle]+pillars,'unit')

# ---------- PUSHER (stop travels inside wide pocket; plate traps it) ----------
bar    = box('bar',    -0.128,-0.0505, GY-0.0025,GY+0.0025, 0.0540,0.0585)
finger = box('finger', -0.054,-0.0505, GY-0.004, GY+0.004,  0.0585,0.0685)
stop   = box('stop',   -0.057,-0.051,  GY-0.008, GY+0.008,  0.0530,0.0590)
bpy.ops.mesh.primitive_cylinder_add(radius=0.009, depth=0.014, vertices=32)
knob=bpy.context.active_object; knob.name='knob'; knob.location=(-0.121,GY,0.0655)
pusher = join_all([bar,finger,stop,knob],'pusher')

# ---------- RETAINING PLATE (drops over bar from above, pegs into left wall) ----------
plate = box('plate', -0.060,-0.057, GY-0.016,GY+0.016, 0.046,0.066)
cut(plate, box('pslot', -0.061,-0.056, GY-0.0032,GY+0.0032, 0.045,0.059))  # open-bottom bar slot
peg_a = box('pega', -0.057,-0.0505, GY-0.0117,GY-0.0083, 0.0493,0.0537)
peg_b = box('pegb', -0.057,-0.0505, GY+0.0083,GY+0.0117, 0.0493,0.0537)
plate = join_all([plate,peg_a,peg_b],'plate')

# ---------- LID ----------
lid = box('lid', -0.058,0.058, -0.048,0.048, 0.175,0.178)
bpy.ops.mesh.primitive_cylinder_add(radius=0.007, depth=0.008, vertices=24)
tab=bpy.context.active_object; tab.name='tab'; tab.location=(0,-0.051,0.1765)
lid = join_all([lid,tab],'lid')

# shift pusher/plate/lid down to bed (z=0) for printing
pusher.location.z -= 0.053
plate.location.z  -= 0.046
lid.location.z    -= 0.1725

out='/home/hatch/workspace/powermatic-loader/'
for o,name in [(unit,'powermatic3_loader_v4_tray'),(pusher,'powermatic3_loader_v4_pusher'),
               (plate,'powermatic3_loader_v4_retaining_plate'),(lid,'powermatic3_loader_v4_lid')]:
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
    bpy.context.view_layer.objects.active=o
    bpy.ops.export_mesh.stl(filepath=out+name+'.stl', use_selection=True, global_scale=1000.0)
    print('EXPORTED', name, tuple(round(d*1000,1) for d in o.dimensions))

# restore pusher/plate for preview
pusher.location.z += 0.053
plate.location.z  += 0.046

def mat(name, rgb):
    mm=bpy.data.materials.new(name); mm.use_nodes=True
    mm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*rgb,1)
    return mm
unit.data.materials.append(mat('dark',(0.09,0.09,0.11)))
pusher.data.materials.append(mat('orange',(0.85,0.35,0.05)))
plate.data.materials.append(mat('teal',(0.05,0.45,0.45)))
lid.hide_render=True
pm=bpy.data.materials.new('paper'); pm.use_nodes=True
pm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(0.92,0.90,0.85,1)
# tubes resting on the slope / stack (stand-ins only)
for i in range(40):
    t=cyl_x('tube', -0.050,0.050, 0,0, 0.004, 20)
    layer=i//10; k=i%10
    y=-0.020+k*0.0068
    z=0.076+(y-0.007)*math.tan(math.radians(18))+0.0055+layer*0.0072
    t.location=(0, y, z)
    t.data.materials.append(pm)
one=cyl_x('tube1', -0.049,0.051, 0,0, 0.004, 20)
one.location=(0,GY,CL); one.data.materials.append(pm)
for i in range(4):
    c=cyl_x('cig', -0.049,0.051, 0,0, 0.0038, 20)
    c.rotation_euler=(0,0,math.radians(90))
    bpy.context.view_layer.objects.active=c
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    c.location=(0.128, -0.030+i*0.018, 0.016)
    c.data.materials.append(pm)
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('cam',cam)
bpy.context.scene.collection.objects.link(co)
co.location=(0.44,-0.47,0.44); co.rotation_euler=(math.radians(57),0,math.radians(42))
bpy.context.scene.camera=co
sun=bpy.data.lights.new('s','SUN'); sun.energy=3.5
so=bpy.data.objects.new('sun',sun); bpy.context.scene.collection.objects.link(so)
so.rotation_euler=(math.radians(45),0,math.radians(30))
w=bpy.data.worlds.new('W') if not bpy.data.worlds else bpy.data.worlds[0]
bpy.context.scene.world=w; w.use_nodes=True
w.node_tree.nodes['Background'].inputs['Color'].default_value=(0.03,0.03,0.04,1)
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=32
sc.render.resolution_x=950; sc.render.resolution_y=750
sc.render.filepath=out+'preview_v4.png'
bpy.ops.render.render(write_still=True)
print('DONE')
