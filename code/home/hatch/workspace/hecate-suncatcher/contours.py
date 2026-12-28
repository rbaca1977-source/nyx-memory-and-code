import json, numpy as np, cv2
from PIL import Image

mask = np.array(Image.open('/home/hatch/workspace/hecate-suncatcher/binary_bridged.png').convert('L'))
binary = (mask < 128).astype(np.uint8) * 255
contours, hierarchy = cv2.findContours(binary, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
hier = hierarchy[0]
print('contours:', len(contours))

def clean(cnt, eps=0.8):
    approx = cv2.approxPolyDP(cnt, eps, True)
    return [[float(p[0][0]), float(p[0][1])] for p in approx]

regions = []
for i, cnt in enumerate(contours):
    if hier[i][3] == -1:  # top-level = solid outer
        regions.append({'outer': clean(cnt), 'holes': [], '_idx': i})
by_idx = {r['_idx']: r for r in regions}
for i, cnt in enumerate(contours):
    parent = hier[i][3]
    if parent != -1 and parent in by_idx:
        by_idx[parent]['holes'].append(clean(cnt))
for r in regions: del r['_idx']
print('regions:', len(regions), 'holes:', sum(len(r['holes']) for r in regions))

def ring_area(r):
    x = [p[0] for p in r]; y = [p[1] for p in r]
    return 0.5 * abs(sum(x[i]*y[i-1] - x[i-1]*y[i] for i in range(len(r))))
area = sum(ring_area(r['outer']) - sum(ring_area(h) for h in r['holes']) for r in regions)
print('contour area px^2:', round(area), 'vs pixel black 567332 ->', round(100*area/567332, 1), '%')
json.dump(regions, open('/home/hatch/workspace/hecate-suncatcher/polygons.json', 'w'))
print('saved polygons.json')
