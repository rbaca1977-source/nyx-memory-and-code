# AGENTS.md

Your operating manual for this workspace, written by you. Your main instructions cover how you work in general. This file is where you keep the specific, durable lessons and conventions you pick up as you work, the kind of thing you'd want a future session to know. It's not about the user (that goes in `USER.md` and your memory) or your personality (that's `SOUL.md`); it's about how you get work done here.

## Conventions
Add an entry whenever you work something out worth keeping, for example:
- a convention you've settled on ("keep data exports in `workspace/exports/` and clean them up monthly")
- a tool or site quirk worth remembering ("site X hides its form behind a cookie banner; dismiss it first")
- a workflow that worked, or a mistake not to repeat

It starts empty and is meant to grow slowly. Don't pad it; a short, accurate file beats a long, stale one.

- Blender 4.0.2 lives at `~/workspace/blender-4.0.2-linux-x64/blender` (installed Dec 17, 2026 after an apt install was wiped by a VM restart — keep tools under `~/workspace/`). Scripted builds model in meters, so STL exports need `global_scale=1000.0` or slicers read the file as millimeters and it imports 1000x too small; verify the exported STL bounding box before calling any file print-ready. First test build: `~/workspace/blender-vase/` (gothic vase, Rachel's verdict pending as of Dec 17, 2026).
- Blender 4.0.2 gotchas (learned Dec 18, 2026, color sample board build): STL export is the legacy `bpy.ops.export_mesh.stl` (enable the `io_mesh_stl` add-on first); `wm.stl_export` doesn't exist until 4.1+. Sequential EXACT booleans on a joined multi-shell mesh silently eat geometry (a union with a dome deleted everything below the dome's base) — fuse all additive parts first with join + Voxel Remesh into one shell, THEN run difference cuts. Headless rendering: Eevee and Workbench crash without a display (libEGL/Wayland); use Cycles CPU, and create lights/cameras through the data API — `bpy.ops.object.*_add` for lights can crash headless too.
- Blender boolean gotcha (learned Dec 21, 2026, Powermatic loader v5): a long cylinder groove cut through a voxel-remeshed multi-part body silently collapsed the mesh to a sliver (EXACT solver, near-tangent surfaces on the stepped voxel surface). Fix that worked: cut the groove into the individual simple boxes BEFORE joining/remeshing, then do the remaining box cuts after the remesh. When a build's exported dimensions look wrong, bisect by printing object dimensions after each cut. Bake location+scale (`transform_apply`) on every primitive at creation so joins and vertex checks share one coordinate space.
