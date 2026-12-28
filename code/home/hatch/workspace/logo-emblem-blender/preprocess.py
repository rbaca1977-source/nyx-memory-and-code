#!/usr/bin/env python3
"""Preprocess Rachel's greyscale logo emblem into height/mask/distance grids
for the Blender relief build. Outputs .npy grids + meta.json + previews."""
import json
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

SRC = "/home/hatch/workspace/user/media_library/image/media-generation-logo-banner-flames-grey-0-b11cbd3a-79b3-4af2-a63f-d5ec12cce999.webp"
OUT = "/home/hatch/workspace/logo-emblem-blender"
WIDTH_MM = 200.0
GRID_W = 640

# ---------- load + luminance ----------
im = Image.open(SRC).convert("L")
im = im.filter(ImageFilter.GaussianBlur(1.2))          # tame AI-art noise
L = np.asarray(im).astype(np.float32) / 255.0

# ---------- crop to emblem bbox ----------
mask_full = L > 0.05
rows = np.where(mask_full.any(axis=1))[0]
cols = np.where(mask_full.any(axis=0))[0]
m = 40
r0, r1 = max(0, rows.min() - m), min(L.shape[0], rows.max() + m)
c0, c1 = max(0, cols.min() - m), min(L.shape[1], cols.max() + m)
L = L[r0:r1, c0:c1]
print(f"crop rows {r0}:{r1} cols {c0}:{c1} -> {L.shape}")

# ---------- normalised height ----------
h = np.clip((L - 0.03) / 0.94, 0.0, 1.0)

# ---------- downsample to build grid ----------
crop_h, crop_w = h.shape
grid_w = GRID_W
grid_h = int(round(grid_w * crop_h / crop_w))
cell_mm = WIDTH_MM / grid_w
height_mm_total = grid_h * cell_mm
himg = Image.fromarray((h * 255).astype(np.uint8)).resize((grid_w, grid_h), Image.LANCZOS)
himg = himg.filter(ImageFilter.GaussianBlur(0.7))
hg = np.asarray(himg).astype(np.float32) / 255.0
print(f"grid {grid_w}x{grid_h} cell {cell_mm:.3f} mm  emblem {WIDTH_MM:.1f} x {height_mm_total:.1f} mm")

# ---------- silhouette mask ----------
mask = hg > 0.055
mask = ndimage.binary_closing(mask, iterations=2)
mask = ndimage.binary_opening(mask, iterations=1)
lab, n = ndimage.label(mask)
if n > 1:
    sizes = ndimage.sum(mask, lab, range(1, n + 1))
    keep = np.zeros_like(mask)
    kept = []
    for i, s in enumerate(sizes, start=1):
        if s >= 200:                       # drop specks only
            keep |= lab == i
            kept.append(int(s))
    print(f"components: {n}, kept {len(kept)} sizes {sorted(kept, reverse=True)[:8]}")
    mask = keep
else:
    print("components: 1")

# fill small interior pinholes (dark texture spots in the artwork) so they
# become panel-level surface instead of pierced pinholes; genuine openings
# (gear centre, scroll gaps) are far larger and stay open
inv = ~mask
lab_i, ni = ndimage.label(inv)
border_labels = set(np.unique(np.concatenate([lab_i[0, :], lab_i[-1, :], lab_i[:, 0], lab_i[:, -1]])))
sizes_i = ndimage.sum(inv, lab_i, range(1, ni + 1))
filled = 0
for i, s in enumerate(sizes_i, start=1):
    if i not in border_labels and s < 400:
        mask |= lab_i == i
        filled += 1
print(f"filled {filled} small interior pinholes")

# signed distance to silhouette edge (mm): + inside, - outside
dist_in = ndimage.distance_transform_edt(mask) * cell_mm
dist_out = ndimage.distance_transform_edt(~mask) * cell_mm
signed = np.where(mask, dist_in, -dist_out)

# rescale so the emblem silhouette (mask + rim) is exactly WIDTH_MM wide:
# the crop included a margin, so the grid width is wider than the emblem
prov_domain = signed > -1.2
dc = np.where(prov_domain.any(axis=0))[0]
scale = (WIDTH_MM / (dc.max() - dc.min() + 1)) / cell_mm
dist_in *= scale
dist_out *= scale
signed *= scale
cell_mm *= scale
print(f"rescale x{scale:.4f}: final cell {cell_mm:.4f} mm")

# ---------- build domain: mask + 1.2 mm rim ----------
RIM = 1.2
domain = signed > -RIM

def smoothstep(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3 - 2 * x)

# taper: 0 at outer rim edge -> 1 at 2.2 mm inside the silhouette
taper = smoothstep((signed + RIM) / (RIM + 2.2))

# ---------- FRONT surface (same for both variants), mm, front = + ----------
BASE = 6.0        # base plate thickness under the relief field
RELIEF = 5.5      # extra height at brightest points
EDGE_Z = 2.4      # front height at the silhouette rim
full = BASE + hg * RELIEF
zfront = EDGE_Z + (full - EDGE_Z) * taper
zfront = np.where(domain, zfront, 0.0).astype(np.float32)

# ---------- FLAT BACK ----------
zback_flat = np.zeros_like(zfront)

# ---------- FULL BACK: silhouette-following dome + ghost relief + keyhole ----------
DOME = 16.5
dmax = float(dist_in.max())
print(f"max dist_in {dmax:.1f} mm at {np.unravel_index(np.argmax(dist_in), dist_in.shape)}")
# smooth the distance field first: a raw EDT has sharp medial-axis ridges
# that show up as polygonal facets in the dome
dist_s = ndimage.gaussian_filter(dist_in, 8.0)
dome = DOME * np.clip(dist_s / (0.9 * dmax), 0, 1) ** 0.65   # 0 at rim -> DOME at deepest core
ghost = hg * 1.2                                    # faint mirrored emblem impression
zback_full = -(dome + ghost) * taper

# keyhole hanging recess: take the most solid spot in the upper-central back
Hh, Ww = mask.shape
sub = dist_in[int(Hh * 0.10):int(Hh * 0.45), int(Ww * 0.44):int(Ww * 0.56)]
sr, sc = np.unravel_index(np.argmax(sub), sub.shape)
cand = (float(sub[sr, sc]), int(sr + int(Hh * 0.10)), int(sc + int(Ww * 0.44)))
print(f"upper-central max dist_in {cand[0]:.1f} mm at grid {cand[1]}, {cand[2]}")
best = cand if cand[0] >= 7.0 else None
keyhole_info = None
if best is not None:
    _, kr, kc = best
    yy, xx = np.mgrid[0:Hh, 0:Ww]
    px = (xx - kc) * cell_mm                        # mm, +right
    py = (yy - kr) * cell_mm                        # mm, +down (image rows)
    d_circ = np.hypot(px, py) - 6.5                 # 13 mm round recess
    # slot: 4 mm wide, from circle centre up 10 mm (image-up = -py)
    d_slot = np.maximum(np.abs(px) - 2.0, np.maximum(-(py + 10.0), py))
    d_shape = np.minimum(d_circ, d_slot)
    w = smoothstep(-d_shape / 1.2 + 0.5)            # 1 well inside, 0 outside
    zback_full = zback_full - 1.8 * w * taper
    keyhole_info = {"row": int(kr), "col": int(kc), "dist_in_mm": float(best[0])}
    print("keyhole at grid", kr, kc, "dist_in", best[0])
else:
    print("WARNING: no solid spot found for keyhole")

# smooth the full-back surface (dome + ghost + keyhole) inside the domain;
# wider pass this time so the dome reads as cast-smooth, not faceted
zback_full = np.where(domain, ndimage.gaussian_filter(zback_full, 3.0), 0.0)

# ---------- save ----------
np.save(f"{OUT}/height.npy", hg.astype(np.float32))
np.save(f"{OUT}/domain.npy", domain)
np.save(f"{OUT}/zfront.npy", zfront)
np.save(f"{OUT}/zback_flat.npy", zback_flat)
np.save(f"{OUT}/zback_full.npy", zback_full.astype(np.float32))
_dr = np.where(domain.any(axis=1))[0]
meta = {
    "grid_w": int(grid_w), "grid_h": int(grid_h), "cell_mm": float(cell_mm),
    "width_mm": WIDTH_MM, "height_mm": float((_dr.max() - _dr.min() + 1) * cell_mm),
    "base_mm": BASE, "relief_mm": RELIEF, "dome_mm": DOME,
    "keyhole": keyhole_info,
    "domain_cells": int(domain.sum()),
}
json.dump(meta, open(f"{OUT}/meta.json", "w"), indent=2)
Image.fromarray((hg * 255).astype(np.uint8)).save(f"{OUT}/preview_height.png")
Image.fromarray((domain * 255).astype(np.uint8)).save(f"{OUT}/preview_domain.png")
zb = zback_full
Image.fromarray(((zb - zb.min()) / (zb.max() - zb.min() + 1e-9) * 255).astype(np.uint8)).save(f"{OUT}/preview_zback_full.png")
print(json.dumps(meta, indent=2))
print("front z range", float(zfront[domain].min()), float(zfront[domain].max()))
print("fullback z range", float(zback_full[domain].min()), float(zback_full[domain].max()))
