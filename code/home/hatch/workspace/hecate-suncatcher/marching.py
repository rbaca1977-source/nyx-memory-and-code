import json, numpy as np
from PIL import Image
from skimage import measure

mask = np.array(Image.open('/home/hatch/workspace/hecate-suncatcher/binary_bridged.png').convert('L')) < 128
contours = measure.find_contours(mask.astype(float), 0.5)
print('raw contours:', len(contours))

def topmost_test(ring):
    # ring: (row=y, col=x) points; find topmost (min y), check pixel just inside (below top edge)
    i = int(np.argmin(ring[:, 0]))
    y, x = ring[i]
    xi = int(round(x))
    for dy in (1, 2, 3):
        yi = int(round(y)) + dy
        if 0 <= yi < mask.shape[0]:
            return bool(mask[yi, xi])
    return False

def dp(pts, tol):
    # Douglas-Peucker on closed ring (as open chain with duplicated end)
    if len(pts) < 4: return pts
    keep = np.zeros(len(pts), bool); keep[0] = keep[-1] = True
    P0 = np.array(pts)
    m = int(np.argmax(np.hypot(*(P0 - P0[0]).T)))
    keep[m] = True
    stack = [(0, m), (m, len(pts)-1)]
    P = np.array(pts)
    while stack:
        a, b = stack.pop()
        if b - a < 2: continue
        ab = P[b] - P[a]; L = np.hypot(*ab)
        if L == 0: continue
        seg = P[a+1:b] - P[a]
        d = np.abs(ab[0]*seg[:,1] - ab[1]*seg[:,0]) / L
        j = int(np.argmax(d))
        if d[j] > tol:
            keep[a+1+j] = True
            stack.append((a, a+1+j)); stack.append((a+1+j, b))
    return [pts[k] for k in range(len(pts)) if keep[k]]

solids, holes = [], []
for c in contours:
    if len(c) < 8: continue
    if np.hypot(*(c[0] - c[-1])) > 2.0: continue  # not closed
    ring_yx = [(float(y), float(x)) for y, x in c[:-1]]
    ring = [[x, y] for (y, x) in ring_yx]  # to (x, y)
    ring = dp(ring + [ring[0]], 0.5)[:-1]
    if len(ring) < 3: continue
    (solids if topmost_test(c) else holes).append(ring)

print('solid rings:', len(solids), 'hole rings:', len(holes))
assert len(solids) == 1, 'expected exactly one solid region'
regions = [{'outer': solids[0], 'holes': holes}]
def ring_area(r):
    x = [p[0] for p in r]; y = [p[1] for p in r]
    return 0.5 * abs(sum(x[i]*y[i-1] - x[i-1]*y[i] for i in range(len(r))))
area = ring_area(solids[0]) - sum(ring_area(h) for h in holes)
print('area px^2:', round(area), '-> ', round(100*area/567332, 1), '% of pixel mask')
json.dump(regions, open('/home/hatch/workspace/hecate-suncatcher/polygons.json', 'w'))
print('saved polygons.json, outer pts:', len(solids[0]), 'total hole pts:', sum(len(h) for h in holes))
