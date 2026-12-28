import struct, sys, os

def parse(path):
    with open(path, 'rb') as f:
        data = f.read()
    n = struct.unpack('<I', data[80:84])[0]
    xs, ys, zs = [], [], []
    vol = 0.0
    off = 84
    for i in range(n):
        vals = struct.unpack('<12fH', data[off:off+50])
        p = [(vals[3], vals[4], vals[5]), (vals[6], vals[7], vals[8]), (vals[9], vals[10], vals[11])]
        for (x, y, z) in p:
            xs.append(x); ys.append(y); zs.append(z)
        (x1, y1, z1), (x2, y2, z2), (x3, y3, z3) = p
        vol += (x1*(y2*z3 - z2*y3) - y1*(x2*z3 - z2*x3) + z1*(x2*y3 - y2*x3)) / 6.0
        off += 50
    print("%s: tris=%d  bbox X %.2f..%.2f (%.2f)  Y %.2f..%.2f (%.2f)  Z %.2f..%.2f (%.2f)  signed_vol=%.1f mm3" % (
        os.path.basename(path), n,
        min(xs), max(xs), max(xs)-min(xs),
        min(ys), max(ys), max(ys)-min(ys),
        min(zs), max(zs), max(zs)-min(zs), vol))

base = os.path.expanduser("~/workspace/goals/customer-drone-propeller-hub-replication/files/")
for name in ("e99d-genblade-hook-CCW-v2.stl", "e99d-genblade-hook-CW-v2.stl",
             "e99d-hub-v2.stl", "e99d-prop-assembly-v2.stl"):
    p = base + name
    if os.path.exists(p):
        parse(p)
    else:
        print(name, "MISSING")
