import numpy as np
from PIL import Image
from skimage import measure
exec(open('/home/hatch/workspace/hecate-suncatcher/marching.py').read().split('solids, holes')[0].split("print('raw contours:'")[0])
contours = measure.find_contours(mask.astype(float), 0.5)
n_len = n_gap = n_dp = 0
for c in contours:
    if len(c) < 8: n_len += 1; continue
    if np.hypot(*(c[0] - c[-1])) > 2.0: n_gap += 1; continue
    ring_yx = [(float(y), float(x)) for y, x in c[:-1]]
    ring = [[x, y] for (y, x) in ring_yx]
    ring = dp(ring + [ring[0]], 0.5)[:-1]
    if len(ring) < 3: n_dp += 1; continue
print('filtered: len', n_len, 'gap', n_gap, 'dp', n_dp, 'passed', len(contours)-n_len-n_gap-n_dp)
