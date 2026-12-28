# adaptive bezier flattening -> rings, shared by union2d
def flatten_seg(seg, tol=0.15, depth=0):
    p0 = seg.point(0); p3 = seg.point(1)
    pm = seg.point(0.5)
    mid = (p0 + p3) / 2
    if abs(pm - mid) < tol or depth >= 10:
        return [p3]
    left, right = seg.split(0.5)
    return flatten_seg(left, tol, depth+1) + flatten_seg(right, tol, depth+1)

def path_rings(path):
    rings = []
    for s in path.continuous_subpaths():
        pts = []
        for seg in s:
            pts.append(seg.point(0))
            pts.extend(flatten_seg(seg))
        clean = [pts[0]]
        for q in pts[1:]:
            if abs(q.real - clean[-1].real) > 0.01 or abs(q.imag - clean[-1].imag) > 0.01:
                clean.append(q)
        if len(clean) >= 3:
            rings.append([(z.real, z.imag) for z in clean])
    return rings
