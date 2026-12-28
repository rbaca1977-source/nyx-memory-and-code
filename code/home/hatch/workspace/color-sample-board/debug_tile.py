import bpy, bmesh, math, os
MM = 0.001

def clean():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)

def box(name, sx, sy, sz, x, y, z):
    bpy.ops.mesh.primitive_cube_add(location=(x, y, z))
    o = bpy.context.active_object; o.name = name
    o.scale = (sx/2, sy/2, sz/2)
    bpy.ops.object.transform_apply(scale=True)
    return o

def sphere(name, r, x, y, z, scale_z=1.0):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=32, ring_count=16, location=(x, y, z))
    o = bpy.context.active_object; o.name = name
    o.scale = (1, 1, scale_z)
    bpy.ops.object.transform_apply(scale=True)
    return o

def dims(o, tag):
    print("DIMS", tag, [round(d*1000, 1) for d in o.dimensions])

def bool_apply(target, tool, op, tag):
    bpy.context.view_layer.objects.active = target
    m = target.modifiers.new(name="b", type='BOOLEAN')
    m.operation = op; m.solver = 'EXACT'; m.object = tool
    bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.data.objects.remove(tool, do_unlink=True)
    dims(target, tag)

def join_all(objs, name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    o = bpy.context.active_object; o.name = name
    return o

clean()
TILE = 47.8*MM
slab = box("slab", TILE, TILE, 5*MM, 0, 0, 5.5*MM)
plug = box("plug", 45*MM, 45*MM, 4*MM, 0, 0, 1.5*MM)   # z -0.5..3.5 overlaps slab
nubs = []
for sx in (-1, 1):
    for yy in (-12*MM, 12*MM):
        nubs.append(sphere("nub", 1.1*MM, sx*22.6*MM, yy, 1.5*MM))
tile = join_all([slab, plug] + nubs, "tile-base")
dims(tile, "joined")

top = 8*MM
dome = sphere("dome", 8*MM, -13*MM, 12*MM, top - 1*MM, scale_z=0.62)
bool_apply(tile, dome, 'UNION', "dome-union")
plateau = box("plateau", 15*MM, 15*MM, 2.6*MM, -13.5*MM, -13.5*MM, top + 0.8*MM)
bool_apply(tile, plateau, 'UNION', "plateau-union")
for i in range(4):
    rib = box(f"rib{i}", 3*MM, 38*MM, 2.4*MM, (5.5 + i*5.2)*MM, 0, top + 0.7*MM)
    bool_apply(tile, rib, 'UNION', f"rib{i}-union")

cutters = []
for gx in (6.5, 13.5):
    for gy in (-18.5, -11.5):
        cutters.append(("pit", sphere("pit", 2.1*MM, gx*MM, gy*MM, top + 0.4*MM)))
for a in range(8):
    ang = math.radians(a*45)
    cutters.append(("rp", sphere("rp", 1.3*MM, -13*MM + math.cos(ang)*10.5*MM, 12*MM + math.sin(ang)*10.5*MM, top + 0.3*MM)))
cutters.append(("chan", box("chan", 16*MM, 2.4*MM, 2.0*MM, -13.5*MM, -13.5*MM, top + 1.6*MM)))
for tag, c in cutters:
    bool_apply(tile, c, 'DIFFERENCE', f"cut-{tag}")
print("DEBUG DONE")

import numpy as np
vs = np.empty(len(tile.data.vertices)*3)
tile.data.vertices.foreach_get("co", vs)
vs = vs.reshape(-1,3)
print("VERTBBOX min", [round(float(v)*1000,1) for v in vs.min(axis=0)], "max", [round(float(v)*1000,1) for v in vs.max(axis=0)])
