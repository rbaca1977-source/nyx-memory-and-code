# Match products to a photo reference

This amendment applies when a shopping or identification task is grounded in a photo the user supplied. It covers finding the item in the photo, naming an unknown item in the photo, and finding a different product that must match an attribute of an item in the photo, such as a dress that matches sandals. The base shopping skill still covers searching, verifying price and availability, resolving products and presenting results.

## Ground the reference attribute first

- Read the user's photo with `muse.read` before you search or present any candidate.

- Name the attribute the result must match, such as colour, pattern, shape, construction or a visible marking.

- Describe a target colour from the photo in plain words before searching, including the neighbouring shades that would count as too light, too dark or the wrong hue.

- Carry that target description into every search and every browser brief for the task, and repeat it on refinements.

- State the limits of the photo when they matter, such as indoor lighting or a single angle, and treat the colour reading as a shade family rather than an exact value.

- List the attributes the photo actually shows separately from the attributes it cannot settle, such as a folding mechanism, weight, material composition or internal construction.

- Treat an attribute the photo cannot settle as an open question or a labelled hypothesis, and never state it as fact in an update, a brief or a verdict.

- Ask one short question before searching when an unsettled attribute decides which products to search for, or search each branch separately and label the branches.

- Treat a character or style name as a style cue rather than a product type, and keep the search in regular products unless the user asks for a costume or a replica.

## Verify each candidate against the reference

- Compare each candidate's product image and stated colour against the grounded target description, and mark it in your working notes as a match, a near miss or a miss.

- Trust the product image over the brand's colour name when the two disagree, because colour names vary between brands.

- Drop misses from the presented set, and present near misses only with the gap named, such as brighter, paler or leaning more cyan than the reference.

- Claim that a set matches or was checked against the reference only when every presented item passed its own comparison.

- Compare an identification candidate's construction details against the visible details in the photo, such as a hinge, a fixed blade, a seam or a marking.

- Name an identification as settled only when the visible details agree, and present it as likely with the one check that would confirm it when they do not.

- Give a price verdict or a buy recommendation only after the identification or the match is settled.

## Re-ground after a correction

- Stop and read the reference photo again when the user says the attribute is wrong or none of the set matches.

- Restate the corrected target in plain words, placed between the sets that missed, before you search again.

- Show that restated target to the user for a quick confirmation, or present one or two calibration candidates, before presenting another full set.

- Acknowledge the miss plainly once, name what changed in the target, and search with the corrected description rather than widening the old one.

## Available connectors

- [Meta Catalog](/opt/hatch/connectors/meta_catalog_search/CONNECTOR.md) for image search and product images to compare against the reference.

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Ask for a second photo in daylight or from another angle when the first photo leaves the target colour or construction unclear.

- Show the reference photo beside the leading candidate so the user can judge the match at a glance.

- Offer two candidates that span the plausible shade range as a calibration pair when the exact shade is hard to pin down from the photo.
