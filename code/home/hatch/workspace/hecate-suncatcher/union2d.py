import json
from svgpathtools import parse_path
import xml.etree.ElementTree as ET
import pyclipper

tree_xml = ET.parse('/home/hatch/workspace/hecate-suncatcher/design.svg')
ns = {'s': 'http://www.w3.org/2000/svg'}
paths = [parse_path(el.get('d')) for el in tree_xml.getroot().iter('{http://www.w3.org/2000/svg}path')]
print('path elements:', len(paths))
from flatten import path_rings
rings = []
for p in paths:
    rings.extend(path_rings(p))
print('rings:', len(rings), 'total pts:', sum(len(r) for r in rings))

S = 1000  # clipper int scale per pixel
subj = [[(int(round(x*S)), int(round(y*S))) for (x, y) in r] for r in rings]
pc = pyclipper.Pyclipper()
pc.AddPaths(subj, pyclipper.PT_SUBJECT, True)
tree = pc.Execute2(pyclipper.CT_UNION, pyclipper.PFT_NONZERO, pyclipper.PFT_NONZERO)

regions = []
def walk(node, depth, current=None):
    for child in node.Childs:
        contour = [(x/S, y/S) for (x, y) in child.Contour]
        if child.IsHole:
            current['holes'].append(contour)
            walk(child, depth+1, current)
        else:
            reg = {'outer': contour, 'holes': []}
            regions.append(reg)
            walk(child, depth+1, reg)
walk(tree, 0)
print('solid regions:', len(regions), 'holes total:', sum(len(r['holes']) for r in regions))
for r in regions:
    print(' outer pts:', len(r['outer']), ' holes:', [len(h) for h in r['holes']][:10])
json.dump(regions, open('/home/hatch/workspace/hecate-suncatcher/polygons.json', 'w'))
print('saved polygons.json')
