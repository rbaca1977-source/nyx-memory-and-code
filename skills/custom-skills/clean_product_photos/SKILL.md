# Check product photos against the approved look

Use this skill whenever a product photo is about to be used in a listing, an ad, a social post, a story or a website photo, and whenever a batch of edited or themed versions is about to be built from product photos. It covers real photos of products the user sells and the source pool any edit is built from. The good edited version is the version the user approved as clean and detailed, without glare or reflection light shine, and matching the look of the reference photos the user approved for the set.

## Audit the source pool before any batch

- Confirm which set is the approved source pool before you gather, zip or edit anything, especially when several versions of the same products exist, such as originals and edited sets with different backgrounds.

- Treat the folder the user named or linked as the source pool, and do not substitute a similar folder already on hand when the named pool is reachable.

- Read every source photo in the pool before a batch edit, and mark each one cleared, held or secondary, checking sharpness, glare, shine and focus on the product itself rather than the background.

- Hold a source that is out of focus or glare washed even when a themed background would hide the setting, because the product in the output inherits the source flaws.

- Record what each source actually shows during the audit, including duplicates, collages, misnamed files and parts or underside views, and treat those as secondary rather than hero sources.

- Name the whole assembled product when a product also has parts photos, and build the main version from the assembled view with the whole product in frame unless the user asks for the parts view.

- Report the cleared count and every hold with its reason before the batch starts, and build only from cleared sources.

- Treat approval of a few samples as approval of the direction only, and never let it clear the rest of the source pool or carry a finished claim for the batch.

- Check the finished batch against the cleared source list, and name any output built from a held source as a flaw yourself before the user has to find it.

## Match the approved reference look

- Ground the standard in reference photos the user approved for the set before you build or schedule a set, and name what they show, such as colour saturation and warmth, sharp paint detail, backdrop and base, and natural product edges.

- Read a reference photo and each candidate with `muse.read` in the same comparison pass, and fail a candidate that reads washed out, flat or desaturated next to the reference even when it has no glare.

- Check the final creative rather than only the source photo, because background removal, enhancement, compression and cropping can shift colour, add cutout halos or oversharpen detail after the source passed.

- Rebuild a failed creative from a photo that meets the reference standard with crop and resize only and colours untouched, unless the user approved a colour edit, and re-check the rebuilt file before it is scheduled.

- Audit the whole batch against the reference before scheduling a sequence, and report how many passed, which products failed and which products have no matching good photo yet.

- Ask the user to name a photo when similar products could be confused, instead of guessing which product it shows and building a creative under the wrong name.

- Treat the whole set as suspect when the user says the images in use look wrong, and audit every image in the set rather than answering from the one example they saw.

- Keep the cleared and held list from the source audit with the batch, so a held photo is not presented again as ready.

## Check each photo before you use it

- Read each product photo with `muse.read` before you post, list or schedule it, and check the whole frame for glare, shine, reflection streaks, blur and poor detail.

- Treat a bright hotspot, a light streak across the product or a washed out patch as glare, and treat the photo as not ready until that area is fixed or replaced.

- Distinguish glare from an intentional finish, such as iridescent paint, by checking whether the shine moves with the light or follows the product shape, and ask the user when you cannot tell.

- Check the product itself for clean detail, sharp edges and true colour, and flag any photo where the product looks dull, dirty or hard to read.

- Check each photo on its own, and never let one clean photo carry a clean claim for another photo in the same listing, ad or batch.

## Use the good edited version

- Use the good edited version from the approved pool rather than the original when the user asked for edited photos.

- Compare the edited version against the original with `muse.read`, and check that the edit removed the shine without changing the product colour, shape or detail.

- When a scheduled creative fails the check, hold it, tell the user which photo failed and how it differs from the reference or where the shine sits, and offer a fixed version or a replacement photo before the slot passes.

- When no clean version that matches the reference exists, say so plainly, and do not present the photo as clean, detailed or ready.

## Available connectors

- [Instagram](/opt/hatch/connectors/instagram/CONNECTOR.md) for publishing and scheduling product posts.

- [Facebook](/opt/hatch/connectors/facebook_cli/CONNECTOR.md) for Page posts and ads using product photos.

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Ask the user for a fresh photo taken without direct light when the only version has glare across the product.

- Offer a different angle of the same product when the front view keeps catching the light.

- Use the product's best clean photo across surfaces rather than a different weak photo for each surface.
