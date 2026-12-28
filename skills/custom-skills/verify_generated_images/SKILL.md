# Verify generated and edited images and video edits

## Name the change and the preserved parts

- Write down each change the user asked for in the latest message before you edit or generate.

- Name the exact region or feature each change belongs to, check it against any correction the user just gave, and treat a change to the wrong region as a failed edit however different the image looks.

- List the parts, colours, background, format and details the user said to leave alone or keep from earlier turns in the same task.

- List the elements the user wants removed as their own list, separate from the changes to add and the parts to preserve.

- Treat words such as remove, replace, cleaner, clear out or instead of as a removal request, and name every visible item in that region that the request covers, even when the user did not name each item.

- Inventory every surface the removed element touches before you edit, including background and edge surfaces such as a roofline, branches, fences, walls and distant ground. A weather or season removal covers every surface that element sits on.

- Write a replacement as two checks, the old element absent and the new element present in its place.

## Choose deterministic processing when fidelity matters

- Use deterministic processing of the user's own photo for greyscale conversion, contrast and detail enhancement, cropping and resizing when no structural change is requested, instead of a generative redraw that reinterprets the subject.

- Ask for real reference photos when the user says to match their model and the only source is an unconfirmed render or single image, and claim a match only against the reference used.

- Inventory the distinguishing features in the reference before any generative pass, such as which animals appear, headwear, and where appendages or creatures sit, because those are what a redraw quietly replaces.

- Name the reinterpretation risk when a structural change such as enlarging a feature forces a generative edit, check the output against the distinguishing feature inventory, and present it as awaiting the user verdict rather than faithful to the model.

- Crop the before and after images at the same coordinates and enlarge the crop for a small localised change such as swapping, mirroring or moving a hand or other small part, and compare a named orientation marker in the crop before you claim the change landed.

- Treat the edit as unchanged when the enlarged crop shows no visible difference, switch to a deterministic pixel edit such as mirroring or cloning the part in place, and name any seam or shape flaw the pixel edit leaves.

- Change only the hands or parts the user named, and check each similar part on its own before you mirror it, because a correct grip beside a wrong lowered hand does not need the same flip.

- Check a mirrored or pasted part at full frame as well as in the crop, tracing where it joins body, cuff, drapery or fur and whether light and shadow flow, and fail any visible seam, step or pasted look.

## Fix a body connection in the smallest patch

- Start from the last accepted image and edit only the junction patches with a masked local edit when the request is a narrow connection fix, instead of a full redraw that can reinterpret every neighbouring detail.

- Inventory the small detailed neighbours inside and beside each patch before you edit, such as faces, skulls, hands, fruit or jewellery, name each one, and keep each one outside the mask wherever the junction allows.

- Trace the whole body from head to base in the output at normal size and in an enlarged crop, and pass the junction only when the outline, width and texture or scale direction continue through it as one body.

- Fail the junction when the part lands on top of its body like a separate piece laid over it, when underside texture meets back texture, or when a seam or step shows where the two parts meet, even when the head now sits in the requested place.

- Crop compare every named neighbour at the same coordinates before and after, and claim a neighbour preserved only when that comparison shows it unchanged, not because the main preserved list still looks right at a glance.

- Verify the area outside the mask is unchanged when the method allows a pixel comparison, and say plainly when it does not, so a preserved claim rests on a check and not on the mask intention.

- Present an anatomical connection for the user verdict with the full image and the junction crop, and do not declare it fixed from your own crop check alone, because whether a body reads as growing out of itself is the judgement the user is making.

- Name it plainly when a masked patch still echoes the old anatomy and the part settles onto the body instead of growing out of it, and offer the model stage or another method instead of running the same patch again.

## Trace a wrapped or coiled creature end to end

- Name the feature the user asked the creature to perform, such as wrapping around the object or appearing as the whole animal, and carry it as a preserved feature through every redo. A simplification that removes that feature is a design change, not a fix, so present it beside an option that keeps the feature and name what the simpler version gives up.

- Trace the body from tail tip to head before presenting it, following every crossing, which segment passes in front, where it goes behind the object, and how the width tapers. Fail a path that doubles back without a natural turn, dives across the front disconnected from the segment before it, or ends in a second unexplained body.

- Check a request for a realistic creature against the body itself, not only the head. Fail an even spiral of uniform tube, repeated plate like scales or neat rings presented as a loose organic drape, and name that trade off plainly when a clean traceable path only lands as sculptural rings.

- Check any stopper, topper or finial as one clean readable shape on its own, and fail a tangled knot of loops even when the main body passes, because the eye reads the top as its own element.

- Hold finish, colour and whether the host object is solid or openwork steady during a creature redo, and flag any drift there beside the creature result.

## Apply a pin map without declaring the view settled

- Ask for a pin map before painting a whole set when material or colour per part cannot be read from the photos, instead of guessing from shape and correcting view by view.

- Treat each numbered pin list as the authority for that view and that pass only, read it back pin by pin against the output, and check the unpinned areas stayed as they were, because a generative edit often flips a neighbouring region nobody pinned.

- Name any area that changed beyond the pins when you present the pass, and ask whether to keep or restore it rather than folding the overshoot into the result.

- Present the pass as the latest pin map applied and awaiting the user verdict, and never call a view or a set settled, locked in or final from your own pin check, because the next pin list from the user supersedes that status.

- Carry the confirmed mapping into other views as a starting read only, expecting each view to need its own pins.

## Audit the visible text before making derivatives

- Transcribe every visible word in each version, including taglines, side panels and small text, and check the spelling letter by letter against the words the user approved.

- Check that transcription against the latest direction for the whole task, because a change in neighbouring copy, such as dropping process talk or a product claim, also covers text already in the image.

- Flag a preserved phrase that contradicts the new direction even when nobody asked to change that phrase, and treat a name or logo as exempt only when the user said it stays.

- Hold derivatives such as animated loops, GIFs, platform resizes and upload packages until the text audit passes or the user confirms the flagged phrase, so a correction does not force every derivative to be remade.

- Rebuild every derivative from the corrected still after a text correction, name the superseded versions plainly, and check the corrected words in the derivative itself, including a frame from an animated version, before presenting the set.

## Compare the before and after images

- Read the original or last accepted version and the edited output with `muse.read` before presenting, and check each requested change is visible at a glance at normal viewing size.

- Sweep the output zone by zone against the surface inventory, foreground, background, top edge and corners, confirming every removal list element is absent behind, under and around anything new. Checking the main subject alone does not clear the frame.

- Hold derivative packages, such as converted, renamed or zipped upload copies, until each image passes that sweep, and rebuild the package and name the superseded copy after a correction.

- Treat the output as not done when a removed element is still visible, a change is barely visible, missing or replaced by a different change, a preserved part no longer matches, or the output echoes the reference with none of the changes. Never present the reference itself as the result.

- Check and label each output separately when you present more than one version, and never let one passing image carry a claim for another.

## Match a set of images element by element

- List every element that must match across the set before you edit, such as subject, center position, size, edge effects, colours and background, then read every image with `muse.read` in one comparison pass. A spot check of part of a set never carries a claim for the whole set, and any unchecked image is named.

- Check each listed element in each image, mark it matching or not matching, and treat the set as not matched when any element differs in presence, position, size, colour or strength.

- Check that a change of shape or aspect ratio recomposes the scene for the new shape and does not stretch or squash the subject.

- Check that front elements stay in front, behind elements stay behind, and nothing the user asked to see or keep is hidden or cropped out by the new shape.

## Keep repeated figures distinct

- Inventory every repeated figure from left to right before you edit, naming the pose of each figure in plain words and marking the poses the user said to keep as locked.

- Carry the locked poses, the distinctness of the other poses and any silhouette or base boundary into every generation instruction in words, even for a narrow pass on a different figure, because a regeneration can quietly change a figure outside the named region.

- Assign a repaired or newly limbed figure a pose that differs from both neighbours before you generate, and never let the editor default to copying a neighbour pose with crossed arms or clasped hands to make the figure look tidy.

- Compare the pose inventory figure by figure after the edit, and treat the output as not done when two figures share a pose the user did not ask to match, when a locked pose changed, or when hands cross a silhouette or base boundary the user set for printability.

- Restart from the last version whose poses were distinct when a pass homogenizes the figures or drops a locked pose, instead of editing the homogenized output again.

- Name matching poses as a flaw when you present the result, and never call a homogenized pass the cleanest version or offer to file it as the reference.

## Derive a new view from reference images

- Inventory each reference view separately, naming which elements are visible, on which side, and which that view hides. Treat every placement in a view with no same view reference as invented, ask for a screenshot or photo of that view when the user has the model in hand and exact layout matters, and present any view generated without one as a provisional guess with the invented placements named.

- Ground the next pass in the user's same view reference when they supply one, comparing where each element enters, exits and ends, and treat it as a correction, not confirmation.

- List what should and should not appear in the target view, naming front only elements such as faces, eyes, muzzles, front emblems and front props before a back view, and fail the result when any shows. An animal seen from behind shows the back of its head and body, never its face.

- Compare the generated view against the reference for that same view first, and use the other references only for the structure they reveal, never as permission to copy their visible elements into this view.

- Carry every removal and structural constraint from earlier turns in the task into the new generation instruction in words, because regenerating a new view can reintroduce an element the user already had removed.

- Trace a hollow interior from its walls to the base and fail any horizontal surface spanning the cavity as a floor, however thin or shadowed. Claim a stated wall thickness only when a rim or opening edge actually shows it.

## Keep a two piece seam at its real parting line

- Locate the parting line from the separated and assembled originals before painting, and name its landmarks in each view, such as where the top seats into a base tray or on a plate footprint and which steps, stumps or entrance it passes behind.

- Carry that exact seam location and every preserved opening, such as windows and the entrance, into each generation instruction, build each angle from its own original, and build an enclosure or themed derivative only from the angle the user named, such as the front shot only.

- Compare the seam position side by side with the original for that view, and fail any invented crack across the body, groove around a base plate edge, seam through the entrance or painted out window. A visible crease in the wrong place is a failure, not a pass.

- Name where the seam sits against its landmarks when you present the set and leave the verdict to the user, instead of claiming the crease reads clearly from its presence alone.

## Audit a multi-view set before presenting it

- Prefer the source over generation when the user supplied renders, photos or a turnaround video that already show the target views, by extracting or enhancing those frames first and generating only a view the source does not show.

- Verify each generated view against the original source for that same view, and never treat another generated view as the authority, because matching the sides to a generated front that is itself wrong propagates its error through the whole set.

- Build or read a labeled contact sheet of the full set side by side before presenting it or calling it ready for a model generator, instead of checking each view alone in sequence.

- Inventory each view on the contact sheet, covering separable head and feature counts, appendage pose and orientation including which edge carries bone or claw and which way membranes drape, aspect ratio, base and props.

- Treat the set as not consistent when the same appendage changes pose or shape between views beyond what perspective explains, when a feature count differs without an occlusion reason, or when one view has a different aspect ratio from the rest.

- Re-audit the whole set against the source when the user corrects one view, because the reference view the others were matched to may itself be wrong.

- Stop regenerating a view after the second user correction on the same element in the set, switch to a source frame or render enhancement for that view, and present the replacement as awaiting the user verdict rather than verified or fixed.

## Sample the background treatment before a video batch

- List the layers of an approved video template separately before you batch it, such as opening and closing cards, wording, overlay effects, music and background treatment, and treat approval of one layer as approval of that layer only.

- State the background treatment in plain words before the batch starts, naming whether each clip keeps its raw setting with a colour grade and overlay or gets a different full background behind the product, because those are different results and a themed grade is not a themed background.

- Check the template you will actually run against the words you used to offer the batch, and stop to reconcile them when the offer promised full themed backgrounds and the template only grades the raw footage.

- Show one finished clip, or a frame from one, that makes the background treatment unmistakable, and get the user verdict on that treatment before you render or upload the rest of the batch.

- Frame check the first finished clip of the batch against the agreed background treatment, and stop the batch at the first mismatch instead of finishing the set and reporting the count.

- Keep finished, uploaded as draft, held and not built counts separate when a batch stops, and name what the user liked and what missed in their own terms so a later sample keeps the approved layers and changes only the missed one.

## Redo the edit instead of claiming success

- Redo with a stronger change when the first attempt barely moved the image, including stronger glare removal, sharpening or colour work, and regenerate from scratch when the output echoes the reference.

- Restart from the last accepted version, changing one region at a time, when repeated edits keep anchoring to the same image or add elements around items that should be gone, naming the removal list in the new instruction.

- Count corrections on the same element or dimension, stop repeating the same generative edit after the second one, tell the user plainly what still did not change, and switch to assembling the result from the accepted source art with deterministic processing or ask for the source file or a new direction.

- Say so and retry or ask for direction when the tool returns no new file, rather than presenting the reference or the before image as the result.

## Present the result honestly

- Use words such as done, new, updated or cleaned up for an image or a video only when its own change, removal, preservation and background treatment checks all pass.

- Name each removed element you checked as absent and each replacement you checked as present when you present a removal or replacement edit.

- Use words such as matched or fixed for a set or a body connection only when every listed element passes its check and, for a connection, the user has given their verdict on the junction.

- Use words such as settled, locked in or final for a view or set only when the user said so, and report your own status as the latest correction applied and awaiting their verdict.

- Name each element checked, any failing element, what changed and what stayed the same, keep before and new images distinct, and state plainly when a constraint could not be met and what differs.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Generate without a reference photo when the reference keeps pulling the output back to the original image.

- Ask the user for a short text description of the changes when the reference alone does not explain what should differ.

- Offer one clear variation at a time when the user is iterating visually, so each new image can be checked against the last one.

- Show the before and after images side by side when the change is subtle or a removal must be checked at a glance.

- Assemble a matching set from one accepted source image when repeated generative edits keep drifting apart.
