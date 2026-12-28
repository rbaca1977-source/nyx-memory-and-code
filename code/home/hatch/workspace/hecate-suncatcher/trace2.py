import vtracer
cfg = vtracer.Config.bw()
vtracer.convert_file('/home/hatch/workspace/hecate-suncatcher/binary_bridged.png',
                     '/home/hatch/workspace/hecate-suncatcher/design.svg', cfg)
svg = open('/home/hatch/workspace/hecate-suncatcher/design.svg').read()
print('svg bytes:', len(svg), 'paths:', svg.count('<path'))
