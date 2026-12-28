import numpy as np, cairosvg
from PIL import Image
cairosvg.svg2png(url='/home/hatch/workspace/hecate-suncatcher/design.svg',
                 write_to='/home/hatch/workspace/hecate-suncatcher/svg_render.png',
                 output_width=1254, output_height=1254, background_color='white')
r = np.array(Image.open('/home/hatch/workspace/hecate-suncatcher/svg_render.png').convert('L')) < 128
b = np.array(Image.open('/home/hatch/workspace/hecate-suncatcher/binary_bridged.png').convert('L')) < 128
print('svg render black:', int(r.sum()), ' binary black:', int(b.sum()))
print('in binary not svg:', int((b & ~r).sum()), ' in svg not binary:', int((r & ~b).sum()))
# where are the losses? label the difference
from scipy import ndimage
diff = b & ~r
lab, n = ndimage.label(diff, structure=np.ones((3,3)))
sizes = ndimage.sum(diff, lab, range(1, n+1))
order = np.argsort(sizes)[::-1]
print('diff blobs:', n)
for idx in order[:8]:
    ys, xs = np.where(lab == idx+1)
    print(f'  lost blob {int(sizes[idx])}px at x{xs.min()}-{xs.max()} y{ys.min()}-{ys.max()}')
