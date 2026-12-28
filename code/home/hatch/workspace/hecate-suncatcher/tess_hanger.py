import json, numpy as np
from mapbox_earcut import triangulate_float64
from PIL import Image

regions = json.load(open('/home/hatch/workspace/hecate-suncatcher/polygons_hanger.json'))
assert len(regions) == 1
reg = regions[0]

def ring_area(r):
    x = [p[0] for p in r]; y = [p[1] for p in r]
    return 0.5 * abs(sum(x[i]*y[i-1] - x[i-1]*y[i] for i in range(len(r))))
outer_area = ring_area(reg['outer'])
hole_area = sum(ring_area(h) for h in reg['holes'])
print('union area px^2:', round(outer_area - hole_area))
mask = np.array(Image.open('/home/hatch/workspace/hecate-suncatcher/binary_thin_hanger.png').convert('L')) < 128
print('pixel black area:', int(mask.sum()))

def _ra(r):
    x = [p[0] for p in r]; y = [p[1] for p in r]
    return 0.5 * abs(sum(x[i]*y[i-1] - x[i-1]*y[i] for i in range(len(r))))
def _diag(r):
    x = [p[0] for p in r]; y = [p[1] for p in r]
    return ((max(x)-min(x))**2 + (max(y)-min(y))**2) ** 0.5
kept_holes = [h for h in reg['holes'] if _ra(h) >= 2.0 and _diag(h) >= 1.5]
print('holes kept:', len(kept_holes), 'of', len(reg['holes']))
verts, rings_idx, ends = [], [], []
rings_all = [reg['outer']] + kept_holes
for r in rings_all:
    idx = []
    for (x, y) in r:
        idx.append(len(verts)); verts.append([x, y])
    rings_idx.append(idx); ends.append(len(verts))
v = np.array(verts, dtype=np.float64)
tris = triangulate_float64(v, np.array(ends, dtype=np.uint32))
tris = tris.reshape(-1, 3).tolist()
print('verts:', len(verts), 'tris:', len(tris), 'holes:', len(reg['holes']))
json.dump({'verts': verts, 'tris': tris, 'rings': rings_idx},
          open('/home/hatch/workspace/hecate-suncatcher/mesh2d_hanger.json', 'w'))
print('saved mesh2d_hanger.json')
