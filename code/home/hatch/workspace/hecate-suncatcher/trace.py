import numpy as np
from PIL import Image
import vtracer, re

SRC = '/home/hatch/workspace/hecate-suncatcher/source.png'
im = Image.open(SRC).convert('RGBA')
bg = Image.new('RGBA', im.size, (255,255,255,255))
im = Image.alpha_composite(bg, im).convert('L')
a = np.array(im)
mask = a < 160  # True = black line
print('black fraction:', mask.mean().round(4))

# dilate black by 1px (8-neighbourhood) for printable wall weight
d = mask.copy()
for dy in (-1,0,1):
    for dx in (-1,0,1):
        d |= np.roll(np.roll(mask, dy, axis=0), dx, axis=1)
# undo wrap-around edges
d[0,:]=mask[0,:]; d[-1,:]=mask[-1,:]; d[:,0]=mask[:,0]; d[:,-1]=mask[:,-1]
print('black fraction after dilate:', d.mean().round(4))

out = np.where(d, 0, 255).astype(np.uint8)
Image.fromarray(out, 'L').convert('RGB').save('/home/hatch/workspace/hecate-suncatcher/binary.png')

vtracer.convert_file(
    '/home/hatch/workspace/hecate-suncatcher/binary.png',
    '/home/hatch/workspace/hecate-suncatcher/design.svg',
    colormode='binary',
    mode='spline',
    filter_speckle=10,
    corner_threshold=60,
    length_threshold=4.0,
    splice_threshold=45,
    path_precision=2,
)
svg = open('/home/hatch/workspace/hecate-suncatcher/design.svg').read()
print('svg bytes:', len(svg), 'paths:', svg.count('<path'))
