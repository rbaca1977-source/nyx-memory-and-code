import json, numpy as np, cv2
from PIL import Image
import pyclipper

mask = np.array(Image.open('/home/hatch/workspace/hecate-suncatcher/binary_thin_hanger.png').convert('L'))
binary = (mask < 128).astype(np.uint8) * 255
contours, hierarchy = cv2.findContours(binary, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
hier = hierarchy[0]
regions = []
for i, cnt in enumerate(contours):
    if hier[i][3] == -1:
        regions.append({'outer': [[float(p[0][0]), float(p[0][1])] for p in cnt], 'holes': [], '_idx': i})
by_idx = {r['_idx']: r for r in regions}
for i, cnt in enumerate(contours):
    parent = hier[i][3]
    if parent != -1 and parent in by_idx:
        by_idx[parent]['holes'].append([[float(p[0][0]), float(p[0][1])] for p in cnt])
for r in regions: del r['_idx']
print('regions:', len(regions), 'holes:', sum(len(r['holes']) for r in regions))

def ring_area(r):
    x = [p[0] for p in r]; y = [p[1] for p in r]
    return 0.5 * abs(sum(x[i]*y[i-1] - x[i-1]*y[i] for i in range(len(r))))
def total_area(regs):
    return sum(ring_area(r['outer']) - sum(ring_area(h) for h in r['holes']) for r in regs)
print('raw contour area:', round(total_area(regions)), '=', round(100*total_area(regions)/567332,1), '%')

S = 100
def offset_regions(regs, delta_px):
    out = []
    for r in regs:
        paths = [[(int(round(x*S)), int(round(y*S))) for x, y in r['outer']]] + \
                [[(int(round(x*S)), int(round(y*S))) for x, y in h] for h in r['holes']]
        po = pyclipper.PyclipperOffset(2.0, 0.25*S)
        po.AddPaths(paths, pyclipper.JT_ROUND, pyclipper.ET_CLOSEDPOLYGON)
        tree = po.Execute2(delta_px*S)
        def walk(node, reg=None):
            for child in node.Childs:
                contour = [[x/S, y/S] for x, y in child.Contour]
                if child.IsHole:
                    reg['holes'].append(contour); walk(child, reg)
                else:
                    nr = {'outer': contour, 'holes': []}; out.append(nr); walk(child, nr)
        walk(tree)
    return out

for delta in (0.42,):
    test = offset_regions(regions, delta)
    a = total_area(test)
    print(f'delta {delta}: regions {len(test)} holes {sum(len(r["holes"]) for r in test)} area {round(a)} = {round(100*a/567332,1)}%')
    if a > total_area(regions):
        best, best_delta = test, delta
print('chosen delta:', best_delta)

def dp(pts, tol):
    if len(pts) < 4: return pts
    P = np.array(pts + [pts[0]])
    keep = np.zeros(len(P), bool); keep[0] = keep[-1] = True
    m = int(np.argmax(np.hypot(*(P - P[0]).T))); keep[m] = True
    stack = [(0, m), (m, len(P)-1)]
    while stack:
        a, b = stack.pop()
        if b - a < 2: continue
        ab = P[b] - P[a]; L = np.hypot(*ab)
        if L == 0: continue
        seg = P[a+1:b] - P[a]
        d = np.abs(ab[0]*seg[:,1] - ab[1]*seg[:,0]) / L
        j = int(np.argmax(d))
        if d[j] > tol:
            keep[a+1+j] = True; stack.append((a, a+1+j)); stack.append((a+1+j, b))
    out = [list(P[k]) for k in range(len(P)-1) if keep[k]]
    return out if len(out) >= 3 else pts

final = []
for r in best:
    final.append({'outer': dp(r['outer'], 0.35),
                  'holes': [h2 for h in r['holes'] if len(dp(h, 0.35)) >= 3 for h2 in [dp(h, 0.35)]]})
a = total_area(final)
print('final area:', round(a), '=', round(100*a/567332,1), '%  outer pts:', len(final[0]['outer']),
      ' total pts:', sum(len(r['outer']) + sum(len(h) for h in r['holes']) for r in final))
json.dump(final, open('/home/hatch/workspace/hecate-suncatcher/polygons_hanger.json', 'w'))
print('saved polygons_hanger.json')
