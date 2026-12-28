# BeePrincess E99D — Replacement Hub & Propellers, Draft v1
Built Dec 25, 2026. Separate pieces (hub + Blade A + Blade B), plus an assembled reference file.

## Files
- `e99d-hub-v1.stl` — hub only, 24.5 × 7.0 × 8.2 mm, watertight (0 non-manifold edges)
- `e99d-blade-A-v1.stl` — CW blade, 44.5 × 12.4 × 4.2 mm, watertight
- `e99d-blade-B-v1.stl` — CCW blade (mirror pitch), watertight
- `e99d-prop-assembly-v1.stl` — hub + both blades posed open, reference only (do not print as one piece)
- Assembled prop measures 105 mm tip-to-tip (E99 spec: 106 mm)

## Where the numbers came from
- **From E99 listings/manuals:** prop diameter 106 mm; blade 52 mm center-to-tip; A/B prop pairing
- **From Rachel's photo (hub next to a US quarter, 24.26 mm):** hub bar ≈ 24 mm long
- **Estimates — MUST be checked against the real parts when they arrive:** hub bore Ø3.2 mm, center screw hole Ø2.0 mm, blade pivot pin holes Ø2.0/2.1 mm at ±9 mm from center, barrel OD 6.5 mm, blade chord 12.5→7.5 mm, blade twist 15°→10°

## Printing with a 0.4 mm nozzle
- Hub: fine as-is. Thinnest wall is the barrel at ~1.65 mm; bar is 2.6 mm.
- Blades: print flat, 0.12 mm layers, solid. Thinnest point is the tip at 0.8 mm = 2 perimeters — printable, but no margin.
- Printed holes shrink ~0.2 mm: plan a quick 2 mm / 3.2 mm drill pass, or ask for v2 with holes oversized.
- Optional v2 tweaks on request: blade minimum thickness up to 1.0 mm, holes +0.2 mm.

## Before flight
Balance-check the printed prop and do a slow spin-up test first. Final fit pass happens once the customer's parts are in hand for caliper measurements.

---

# V2 — Hooked blades from Rachel's generated prop (Dec 25, 2026)
Rachel generated a fixed prop (106 mm, chord fraction 0.30) and asked for the real folding hooks added.

- `e99d-genblade-hook-CCW-v2.stl` — her generated blade, cut free of the generator hub, root rebuilt as a C-hook. Airfoil past the root untouched. Watertight, 0 non-manifold edges.
- `e99d-genblade-hook-CW-v2.stl` — mirrored copy for the clockwise motors (print 2 of each hand for a full drone set).
- `e99d-hub-v2.stl` — REPLACES the v1 hub: photo-corrected sandwich design, 21 × 8 mm plates, 2.6 mm gap, Ø2.0 pins at ±9 mm, barrel below (bore Ø3.2 and screw hole Ø2.0 still estimates).
- `e99d-prop-assembly-v2.stl` — hub + 2 CCW hooked blades posed, 106 mm tip-to-tip. Reference only.
- Hook details: bore Ø2.4 (for the Ø2.0 pins, photo-estimated), outer Ø5.8, thickness 2.4, mouth opening toward the rotation center so it clips over the pin and pivots to fold. If a test print is tight or loose on the pin, note the drill bit that fits the real pin and the bore gets resized.
- New photo measurements behind v2: hub length ~21 mm (not 24), blade ~50 mm long, max chord ~13 mm.
- **V2 BLADES SUPERSEDED by v3 (Dec 25):** the v2 neck block covered the hook ring and filled its bore — no working hook. Do not print v2 blades. Hub v2 is unaffected and stays current.

## V3 — corrected hooks (Dec 25, 2026)
- `e99d-genblade-hook-CCW-v3.stl` / `e99d-genblade-hook-CW-v3.stl` — neck now attaches only behind the hook; ring (Ø6.2 outer, Ø2.4 bore) stands clear with a 2.2 mm mouth opening toward the rotation center, wrapping ~270° around the pin. Verified watertight and visually confirmed in close-up renders (`blade-hook-v3-top.png`).
- `e99d-prop-assembly-v3.stl` — hub v2 + v3 blades, 106 mm tip-to-tip.

## V4/V5 — SCRAPPED (Dec 25, 2026)
Two attempts at rounding the hook's inner bore failed verification and were never delivered as good: v4's torus-shaped cutter pinched the bore to Ø1.9 mm mid-way (smaller than the pin); v5's lathe-turned cutter was inverted and barely opened the bore. Both caught by ray-probe measurements through the bore before delivery. Do not print v4/v5 blades.

## V6 — rounded edges, verified (Dec 25, 2026) — CURRENT
- `e99d-hub-v3.stl` — hub with rounded edges: stadium-shaped plates (fully rounded ends), softened plate rims and barrel edge. Same fit dims as hub v2 (21 mm, pins Ø2.0 at ±9 mm, bore Ø3.2, screw Ø2.0 — still photo estimates).
- `e99d-genblade-hook-CCW-v6.stl` / `e99d-genblade-hook-CW-v6.stl` — v3 hook with a flared, rounded bore entry: Ø2.4 pin seat in the middle, flaring to ~Ø3.2 at both faces (cone-cut, softened by the final remesh), mouth corners rounded. Neck thickened to 3.0 mm and moved fully outboard of the hub plates for a stronger root bond.
- Verification: 0 non-manifold edges; ray probes through the bore at 4 positions all pass through clean (v4/v5 failed this same test); close-up render `blade-hook-v6-top.png` shows the round seat at the end of the mouth slot.
- `e99d-prop-assembly-v6.stl` — hub v3 + v6 blades, 106 mm tip-to-tip.
