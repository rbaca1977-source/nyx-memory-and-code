import bpy, os
from mathutils import Vector

BASE = os.path.expanduser("~/workspace/goals/customer-drone-propeller-hub-replication/files/")
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
bpy.ops.preferences.addon_enable(module='io_mesh_stl')
before = set(bpy.data.objects)
bpy.ops.import_mesh.stl(filepath=BASE + "e99d-genblade-hook-CCW-v4.stl")
obj = [o for o in bpy.data.objects if o not in before][0]

def count_hits(x, y):
    origin = Vector((x, y, -6.0))
    direction = Vector((0, 0, 1.0))
    hits = 0
    for _ in range(12):
        ok, loc, nrm, idx = obj.ray_cast(origin, direction)
        if not ok:
            break
        hits += 1
        origin = loc + direction * 0.01
    return hits

tests = [
    ("bore center (0, 9)", 0.0, 9.0, 0),
    ("bore far wall inside (0, 10.0)", 0.0, 10.0, 0),
    ("mouth slot (0, 7.0)", 0.0, 7.0, 0),
    ("ring material left (-2.2, 9)", -2.2, 9.0, 2),
    ("neck material (0, 13)", 0.0, 13.0, 2),
    ("airfoil material (0, 30)", 0.0, 30.0, 2),
]
for label, x, y, expected in tests:
    h = count_hits(x, y)
    print("RAY %s: hits=%d expected=%d %s" % (label, h, expected, "OK" if h == expected else "MISMATCH"))
