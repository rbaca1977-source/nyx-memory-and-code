import bpy, bmesh, math
from mathutils import Vector

# ---------- clean scene ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.preferences.addon_enable(module='io_mesh_stl')

MM = 0.001  # model in meters

def check_mesh(obj, label):
    me = obj.data
    bm = bmesh.new(); bm.from_mesh(me)
    nonman = [e for e in bm.edges if len(e.link_faces) != 2]
    dims = tuple(round(d*1000, 2) for d in obj.dimensions)
    print(f"CHECK {label}: verts={len(bm.verts)} nonmanifold_edges={len(nonman)} dims_mm={dims}")
    bm.free()
    return len(nonman)

def boolean_cut(obj, cutter, label):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True); bpy.context.view_layer.objects.active = obj
    mod = obj.modifiers.new(name='cut', type='BOOLEAN')
    mod.operation = 'DIFFERENCE'; mod.solver = 'EXACT'
    mod.object = cutter
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(cutter, do_unlink=True)
    check_mesh(obj, label)

def make_cylinder(name, radius_mm, depth_mm, loc_mm):
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=radius_mm*MM, depth=depth_mm*MM,
                                        location=tuple(v*MM for v in loc_mm))
    ob = bpy.context.active_object; ob.name = name
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return ob

def join_objects(objs, name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    ob = bpy.context.active_object; ob.name = name
    return ob

def voxel_remesh(obj, voxel_mm):
    bpy.context.view_layer.objects.active = obj
    obj.data.remesh_voxel_size = voxel_mm*MM
    obj.data.use_remesh_preserve_volume = True
    bpy.ops.object.voxel_remesh()

# ================= HUB =================
# Draft dims (mm): bar 24 x 7 x 2.6; end bosses OD 6.5 at x=+-9; pin holes 2.0;
# center barrel OD 6.5, drops to z=-6.0; bore 3.2; top screw hole 2.0.
bar = bpy.ops.mesh.primitive_cube_add(size=1, location=(0,0,0))
bar = bpy.context.active_object; bar.name='bar'
bar.scale = (24*MM, 7*MM, 2.6*MM)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)

bossL = make_cylinder('bossL', 3.25, 3.6, (-9, 0, 0.4))
bossR = make_cylinder('bossR', 3.25, 3.6, ( 9, 0, 0.4))
barrel = make_cylinder('barrel', 3.25, 4.8, (0, 0, -3.6))

hub = join_objects([bar, bossL, bossR, barrel], 'E99D_Hub')
voxel_remesh(hub, 0.35)
check_mesh(hub, 'hub fused')

for x in (-9, 9):
    c = make_cylinder('pinhole', 1.0, 8, (x, 0, 0.4))
    boolean_cut(hub, c, f'hub pin hole x={x}')
c = make_cylinder('bore', 1.6, 6.0, (0, 0, -3.4))
boolean_cut(hub, c, 'hub bore')
c = make_cylinder('screw', 1.0, 4.0, (0, 0, 1.2))
boolean_cut(hub, c, 'hub screw hole')

# ================= BLADE (loft) =================
# x measured from pivot (mm). Blade reaches 52mm from rotation center; pivot sits 11mm out.
SECTIONS = [  # (x, chord, thick, twist_deg)
    (-3.0, 5.5, 2.2, 0.0),
    ( 0.0, 6.0, 2.2, 0.0),
    ( 6.0, 8.0, 1.8, 4.0),
    (12.0, 11.0, 1.3, 12.0),
    (20.0, 12.5, 1.1, 15.0),
    (30.0, 11.5, 1.0, 13.0),
    (40.0, 9.5, 0.9, 11.0),
    (41.5, 7.5, 0.8, 10.0),
]

def build_blade(sign, name):
    verts, faces = [], []
    for (x, chord, thick, tw) in SECTIONS:
        a = math.radians(tw*sign)
        # local section corners: (dy, dz) before twist: LE/TE x thickness box
        corners = [(-chord/2, -thick/2), (chord/2, -thick/2), (chord/2, thick/2), (-chord/2, thick/2)]
        for (dy, dz) in corners:
            ry = dy*math.cos(a) - dz*math.sin(a)
            rz = dy*math.sin(a) + dz*math.cos(a)
            verts.append((x*MM, ry*MM, rz*MM))
    n = len(SECTIONS)
    for i in range(n-1):
        b0, b1 = i*4, (i+1)*4
        for k in range(4):
            k2 = (k+1) % 4
            faces.append((b0+k, b1+k, b1+k2, b0+k2))
    faces.append((3, 2, 1, 0))                       # root cap
    last = (n-1)*4
    faces.append((last+0, last+1, last+2, last+3))   # tip cap
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces); me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    # shift so pivot is at x=11mm from rotation center
    ob.location.x = 11*MM
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.transform_apply(location=True, rotation=False, scale=False)
    ob.select_set(False)
    check_mesh(ob, name)
    # pin hole at pivot: cylinder at x=11mm
    c = make_cylinder('bladepin', 1.05, 6, (11, 0, 0))
    boolean_cut(ob, c, name+' pin hole')
    # EXACT cut cracks the thin loft shell; heal into one shell with a fine voxel remesh
    voxel_remesh(ob, 0.2)
    check_mesh(ob, name+' healed')
    return ob

bladeA = build_blade(+1, 'E99D_Blade_A')
bladeB = build_blade(-1, 'E99D_Blade_B')

# ================= EXPORT =================
import os
OUT = os.path.expanduser('~/workspace/goals/customer-drone-propeller-hub-replication/files')
os.makedirs(OUT, exist_ok=True)

def export_stl(obj, fname):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True); bpy.context.view_layer.objects.active = obj
    path = os.path.join(OUT, fname)
    bpy.ops.export_mesh.stl(filepath=path, use_selection=True, global_scale=1000.0)
    print('EXPORTED', path)

export_stl(hub, 'e99d-hub-v1.stl')
export_stl(bladeA, 'e99d-blade-A-v1.stl')
export_stl(bladeB, 'e99d-blade-B-v1.stl')

# assembly (reference only): hub + A blade at +X, B blade mirrored at -X
asm_hub = hub.copy(); asm_hub.data = hub.data.copy(); asm_hub.name='asm_hub'
bpy.context.collection.objects.link(asm_hub)
def place_blade(src, name, rotz_deg):
    o = src.copy(); o.data = src.data.copy(); o.name = name
    bpy.context.collection.objects.link(o)
    o.rotation_euler = (0, 0, math.radians(rotz_deg))
    return o
ba = place_blade(bladeA, 'asm_bA', 0)
bb = place_blade(bladeB, 'asm_bB', 180)
asm = join_objects([asm_hub, ba, bb], 'E99D_Assembly')
check_mesh(asm, 'assembly (overlapping shells expected)')
export_stl(asm, 'e99d-prop-assembly-v1.stl')

print('BUILD DONE')
