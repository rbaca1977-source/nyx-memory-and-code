import struct, sys, os
from collections import defaultdict

for path in sys.argv[1:]:
    with open(path, 'rb') as f:
        data = f.read()
    n = struct.unpack('<I', data[80:84])[0]
    xs, ys, zs = [], [], []
    vol = 0.0
    tris = []
    off = 84
    for i in range(n):
        v = struct.unpack('<12fH', data[off:off+50])
        p = [(round(v[3], 3), round(v[4], 3), round(v[5], 3)),
             (round(v[6], 3), round(v[7], 3), round(v[8], 3)),
             (round(v[9], 3), round(v[10], 3), round(v[11], 3))]
        tris.append(p)
        for (x, y, z) in p:
            xs.append(x); ys.append(y); zs.append(z)
        (x1, y1, z1), (x2, y2, z2), (x3, y3, z3) = p
        vol += (x1*(y2*z3 - z2*y3) - y1*(x2*z3 - z2*x3) + z1*(x2*y3 - y2*x3)) / 6.0
        off += 50
    parent = list(range(len(tris)))
    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]; a = parent[a]
        return a
    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb: parent[ra] = rb
    vmap = defaultdict(list)
    for i, tri in enumerate(tris):
        for vtx in tri:
            vmap[vtx].append(i)
    for lst in vmap.values():
        for j in lst[1:]:
            union(lst[0], j)
    shells = len({find(i) for i in range(len(tris))})
    print("%s: tris=%d shells=%d bbox X %.2f Y %.2f Z %.2f vol=%.0f" % (
        os.path.basename(path), n, shells,
        max(xs)-min(xs), max(ys)-min(ys), max(zs)-min(zs), vol))
