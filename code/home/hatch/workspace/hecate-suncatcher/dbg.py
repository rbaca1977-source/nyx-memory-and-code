import numpy as np
from PIL import Image
from skimage import measure
mask = np.array(Image.open('/home/hatch/workspace/hecate-suncatcher/binary_bridged.png').convert('L')) < 128
contours = measure.find_contours(mask.astype(float), 0.5)
lens = [len(c) for c in contours]
gaps = [float(np.hypot(*(c[0]-c[-1]))) for c in contours]
print('n:', len(contours), 'len>=8:', sum(1 for l in lens if l>=8))
print('gap<=2:', sum(1 for g in gaps if g<=2.0), 'gap max:', max(gaps))
big = sorted(range(len(contours)), key=lambda i: -lens[i])[:5]
for i in big:
    print('contour', i, 'len', lens[i], 'gap', round(gaps[i],2), 'first', contours[i][0], 'last', contours[i][-1])
