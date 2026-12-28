import numpy as np
from PIL import Image
from scipy import ndimage
im = Image.open('/home/hatch/workspace/hecate-suncatcher/binary.png').convert('L')
mask = np.array(im) < 128
lab, n = ndimage.label(mask, structure=np.ones((3,3)))
sizes = ndimage.sum(mask, lab, range(1, n+1))
order = np.argsort(sizes)[::-1]
print('components:', n)
for i, idx in enumerate(order[:15]):
    ys, xs = np.where(lab == idx+1)
    print(f'#{i+1} px={int(sizes[idx])} bbox x{xs.min()}-{xs.max()} y{ys.min()}-{ys.max()} center=({xs.mean():.0f},{ys.mean():.0f})')
