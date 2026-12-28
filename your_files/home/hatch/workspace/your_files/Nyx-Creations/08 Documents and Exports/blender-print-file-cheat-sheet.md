# Blender cheat sheet — A & R print files

Made Dec 21, 2026. One page for the moves that come up on sculpt-style
pieces (bowls, figures, hides). Add to it as new ones come up.

## Decimate — make a heavy file lighter

1. **Duplicate first** (Shift+D, or save a copy of the file). Applying a
   modifier is permanent.
2. Select the object → Properties panel → **wrench icon** (Modifiers) →
   **Add Modifier → Decimate**.
3. Mode **Collapse** for sculpts. Drag **Ratio** down: 1.0 = untouched,
   0.5 = half the faces, 0.1 = a tenth.
4. Go in steps (0.7 → 0.5 → 0.3), watching the silhouette and fine detail
   — eyes, teeth, thin walls, sharp edges go first. Stop before they melt.
5. Tick **Triangulate** (STLs are triangles anyway).
6. Dropdown arrow on the modifier → **Apply**.

**Rough targets:** most detailed prints slice happily at ~200k–500k
triangles. Smooth/simple shapes need far fewer. If Bambu Studio is
struggling to open or slice it, it's too heavy; if detail looks faceted
in the slicer preview, you went too far.

**Other modes:** Planar = flat/hard-surface pieces (Tony's mold-style
work). Un-Subdivide = only for evenly subdivided meshes; skip it on sculpts.

## If Decimate makes a mess — Remesh first

Very heavy or uneven sculpt meshes decimate unevenly. Instead:
**Add Modifier → Remesh → Voxel**, set a voxel size (smaller = more
detail kept, heavier file), Apply, *then* Decimate. Remesh rebuilds the
surface clean and even; Decimate then reduces it smoothly.
Warning: Remesh closes holes and can fill fine gaps — check hollow
hides and openings after.

## Before exporting any STL

- [ ] **Apply transforms:** Object Mode → Ctrl+A → All Transforms
      (so scale/rotation are baked in, not guessed by the slicer)
- [ ] **Check size in mm:** N panel → Item → Dimensions. Confirm it's
      the real-world size you intend to print.
- [ ] **Normals:** Edit Mode → select all (A) → Shift+N
      (recalculate outside). Inside-out faces slice wrong.
- [ ] **Non-manifold check:** Edit Mode → Select → Select All by Trait →
      **Non Manifold**. Anything highlighted = holes or broken edges.
      Fix, or undo the Decimate and use a gentler ratio.
- [ ] **Thin walls:** zoom the thinnest parts. Decimate/Remesh can thin
      or seal walls that need to stay open (hides, bowls).
- [ ] **Export:** select only the piece → File → Export → STL,
      tick **Selection Only**. Check the file opens at the right size
      in Bambu Studio before calling it print-ready.

## Quick keys worth keeping

| Keys | Does |
|---|---|
| Shift+D | Duplicate object |
| Ctrl+A | Apply transforms menu |
| Tab | Object ↔ Edit Mode |
| A / Alt+A | Select all / none (Edit Mode) |
| Shift+N | Recalculate normals outside |
| N | Side panel (dimensions live here) |
| Ctrl+Z | Undo — your best friend after an Apply |
