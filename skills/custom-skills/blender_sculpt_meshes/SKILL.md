# Blender meshes, printable builds and STL checks

## Check the mesh type before editing an existing mesh

- Ask how the model was made before you give mesh-editing steps, and name whether it is a clean modeled mesh or a sculpt mesh.

- Treat a bowl or decor piece from an AI generator such as Hi3D as a sculpt mesh unless the user says it was modeled cleanly in Blender.

- Treat a sculpt mesh as one continuous surface with no separate interior faces to select, so do not offer face selection as the starting step for it.

- Ask the user to check the mesh in Edit Mode when the origin is unclear, and wait for that answer before giving a method that depends on the mesh type.

- Say plainly when a method only works on a clean modeled mesh, and name the mesh type it needs before you describe its steps.

## Use Boolean methods for sculpt meshes

- Build a removable insert for a sculpt bowl as a separate plug shape rather than by selecting interior faces.

- Size the plug from the bowl opening and depth, and shrink it slightly inward so it fits with clearance.

- Cut the plug with a Boolean Difference modifier using Exact solver settings when you need a hollow insert with an open top.

- Add a small lip at the top edge when the insert needs to sit in the bowl without falling through.

- Test the fit with a thin ring slice at the bowl opening before printing the full insert.

- Check that the plug is watertight before printing, and use Make Manifold or Voxel Remesh when it is not.

## Fix holes on a sculpt mesh

- Start hole repair by checking the mesh with the 3D Print Toolbox for non-manifold edges and holes.

- Merge duplicate vertices with Merge by Distance before you try to fill a hole, because doubled vertices keep a fill from closing.

- Fill small holes with Fill Holes, and rebuild a larger damaged area with Voxel Remesh when filling leaves a ragged patch.

- Run Make Manifold after filling, and recheck the mesh before you present the repair as ready to print.

- Name which holes you could not close from the mesh alone, and ask the user whether to rebuild that area rather than claiming the mesh is fixed.

## Scope the detail level before a scripted build

- State the detail limit in plain words before you build from a detailed reference, because a scripted build places and fuses shapes by code and gives structure, layout, hard surface parts, relief motifs and continuous tubes, not brush sculpted detail.

- Name the specific elements that will stay simplified in this build, such as faces, drapery folds, fur, scale texture or flowing hair, and name what the user would still sculpt over by hand.

- Offer the real routes before the build when detail or likeness is the point of the request, a layout base to sculpt over, a procedural pass with displacement and shaped strands that reads richer but still not hand sculpted, or an image to 3D tool for a detailed sculpt mesh with any credit spend named and waiting on the user to say go.

- Get the user to pick between those routes when a request to create a detailed piece in Blender leaves the expected fidelity unclear, instead of starting a long build on the assumption that a base will satisfy them.

- Keep structural verification and likeness separate in the delivery, because watertight, correct size and one piece construction say nothing about whether the render carries the reference detail.

- Label the method on every deliverable at delivery, image concept, heightmap or trace relief from the artwork the user supplied, or scripted layout base, and say in one line why its detail level differs from the other kinds, because an upfront limit for one build does not explain a detailed picture sitting beside a plain model in the same conversation. Repeat the label when several pieces are presented together.

- Compare the render element by element against the reference and flag any element that reads as the wrong creature or object, or appears to emerge from a prop it should sit behind or beside, before the user has to find it.

## Verify a scripted build before calling it printable

- State the intended finished size in millimeters before you build, and model or export with that unit in mind rather than assuming the scene unit survives export.

- Read the exported file itself back after export, and check its bounding box in millimeters against the intended size before you send it.

- Treat a bounding box near a fraction of a unit as a scale error, because a model built in meters and read as millimeters imports a thousand times too small.

- Count the separate shells in the exported mesh, and say plainly when it is many intersecting pieces rather than one fused mesh.

- Check the mesh for manifold and watertight state from the file, and call it print ready only when size, shell count and manifold state all pass, plus assembly and motion for a functional build.

- Render the build from the front and at least one side or angle, and check contact details such as a figure seated on a surface for a visible gap before you present it.

- Name what did not land in the delivery message itself, such as a hovering element or unfused shells, and offer the fusion or seating pass as a choice rather than folding it into a print ready claim.

## Check assembly and motion in a functional build

- Trace each moving part through its full travel before you send the files, and check that channels, slots and stops let it move the whole way without binding or falling out.

- Check that a stop can actually be assembled when the parts print separately, because a stop trapped inside a closed channel may never be insertable, and put the stop where the user can reach it when assembly order demands it.

- Follow the path of whatever the mechanism feeds, such as tubes rolling down a slope into a groove, and check that slopes run toward the feed point and walls or baffles do not wall the supply off from it.

- Place catch trays and outlets under the point where the finished item actually drops, and confirm that point from the layout the user described rather than the preview composition.

- Render cross sections or top and side views that show the inside of the mechanism, and check clearances and slope direction from those views and the model numbers rather than the outside preview look.

- Render a close up of each small functional feature, such as a hook, clip, bore or snap mouth, at a scale where it fills the frame, and check that it protrudes clear of the root or neck, its opening and bore are visible, and it has not been swallowed or fused into the neighbouring geometry. Send that close up with the whole part preview.

- Treat the user not seeing a claimed feature in the preview as a failed verification. Inspect the feature geometry numbers, such as its extent beyond the root and the width of its opening, and rebuild or re render before claiming the feature is in.

- Name the fit test points that only a print can settle, such as slope angle, baffle gap and hook clearance, and keep them separate from geometry you can verify before sending.

## Check an STL file before repair or listing

- Count shared edges exactly from the file vertices, without rounding vertices together or merging them within a tolerance, and record the counting method and any tolerance you used beside the result.

- Cross-check a small defect count with a second exact count before you tell the user a file needs cleaning or repair, because rounding vertices together can create false non-manifold edges in a clean file.

- Report boundary, non-manifold, degenerate and duplicate faces as separate counts, and name the shell count with the size of each shell so an intentional separate piece is not confused with a stray fragment.

- Keep the original file untouched and write any repair to a separate copy, then recheck the copy for dimensions, volume, shell count and every defect count before you present it.

- Name the defects that remain in a repaired copy and never call it clean or listing ready while any count is above zero, however small the remaining edges are.

- Correct a defect report promptly and plainly when a recheck shows the checker was wrong, before the user spends time cleaning a file that was already clean, and update every draft that carried the wrong count or size.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Offer a test print of a small ring or slice when the full insert is large, so fit can be checked cheaply before the whole piece prints.

- Suggest rebuilding a heavily damaged sculpt area as a clean plug or base shape when repeated hole fills keep failing.

- Ask for a screenshot of the mesh in Edit Mode when the user cannot describe its structure, so the mesh type can be judged from the wireframe.

- Route a detailed reference through an image to 3D tool, with the credit spend named first, when the user wants sculpted faces, folds and texture rather than a layout base to finish by hand.
