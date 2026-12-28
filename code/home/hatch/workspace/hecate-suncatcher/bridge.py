import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
im = Image.open('/home/hatch/workspace/hecate-suncatcher/binary.png').convert('L')
mask = np.array(im) < 128
lab, n = ndimage.label(mask, structure=np.ones((3,3)))
sizes = ndimage.sum(mask, lab, range(1, n+1))
main = np.argmax(sizes) + 1
mainmask = lab == main
# distance from every pixel to nearest main-component pixel
_, inds = ndimage.distance_transform_edt(~mainmask, return_indices=True)
draw = ImageDraw.Draw(im)
for comp in range(1, n+1):
    if comp == main: continue
    ys, xs = np.where(lab == comp)
    cy, cx = ys.mean(), xs.mean()
    # nearest main pixel to centroid
    ny, nx = inds[0][int(cy), int(cx)], inds[1][int(cy), int(cx)]
    dist = ((ny-cy)**2 + (nx-cx)**2) ** 0.5
    print(f'island {comp}: {len(xs)}px centroid=({cx:.0f},{cy:.0f}) nearest web=({nx},{ny}) gap={dist:.1f}px')
    draw.line([cx, cy, nx, ny], fill=0, width=6)
im.save('/home/hatch/workspace/hecate-suncatcher/binary_bridged.png')
# recheck
mask2 = np.array(im) < 128
lab2, n2 = ndimage.label(mask2, structure=np.ones((3,3)))
print('components after bridging:', n2)
