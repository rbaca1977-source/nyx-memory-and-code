# Sort dashboard photo galleries

## Map the gallery before moving anything

- Record the required category order from the user or the standing order on file before opening the gallery, and carry that exact order into the `browser.browse` assignment.

- Count the photos and map the current slot ranges by category before the first drag, including which blocks are already intact and must not be touched.

- Work out the target slot range for each category from the counts, so every move has a destination range rather than a vague direction.

- Note any job the user said to skip and any release or delivery step that stays off limits until the user asks for it.

- Treat a previous run log as a snapshot at its own time on a recurring check, and look for work done after that log, such as a later authorised pass the same day, before you classify a gallery from the log state.

## Probe the drag and estimate the work

- Make one probe drag with both the source and target slots fully visible, then reload and read where the photo actually landed.

- Treat the slots moved per drag as a property of this session only, because the same dashboard has moved a photo about nine slots in one pass and about one slot in another.

- Estimate the remaining drags from the misplaced photos, the distance each one has to travel, and the probed slots per drag before promising that a pass will finish.

- Say plainly in the acknowledgement when the estimate runs to hundreds of drags, and offer the user a browser takeover or the next scheduled run before churning the gallery.

- Never promise a verified final order in an acknowledgement or a fresh pass announcement before the probe drag lands.

## Move photos without scrambling them

- Move one photo at a time and wait for any processing overlay to clear before the next drag, because batched drags collide with the overlay and shuffle photos inside their own group.

- Keep both the source and target slots fully visible for every drag, and avoid dragging to the page edge to auto-scroll, which can leave a photo floating uncommitted until a reload.

- Re-read the grid at the current scroll position before each drag and verify the landing slot from the view after it.

- Identify similar looking photos by a unique visible feature and their slot number together, since a block of near identical photos is where internal order gets scrambled unnoticed.

- Protect intact blocks by moving the misplaced groups around them rather than dragging through them.

## Stop early and report the exact state

- Stop when the probed drag distance makes the remaining estimate unreasonable for the session, instead of continuing until the gallery is worse than where it started.

- Reload the gallery before reporting, and report only the slot ranges the reload actually shows.

- Name what is finished, what is grouped but not in final position, and what is still interleaved, with slot ranges for each.

- Name any internal order that got shuffled inside a block during the attempt, even when the block itself stayed together.

- Save the verified slot map where the next pass will find it, so a resumed sort starts from the real state and not from the plan.

- Offer a clear choice between the user taking over the browser to drag by hand and leaving the job for the next scheduled run, and leave the gallery page open when takeover is an option.

- Call a gallery sorted only when a reload shows every category in the required order, and say partial or unfinished plainly when it does not.

- Report a gallery you did not open or re-verify in this check as not re-verified today with its last verified state and when that was verified, and never report it as not sorted from an unchanged photo count or a stale log alone.

- Keep not attempted today, attempted and partial, and verified sorted on an earlier pass as three separate states in the report, because an unchanged count cannot tell them apart.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Ask whether the dashboard has a bulk reorder, keyboard move, or numbered position field before committing to hundreds of drags, and use it when it exists.

- Sort the smallest or nearest to done job first when several jobs are waiting, so at least one gallery finishes clean in the session.

- Hand the user the browser for the long distance block moves while keeping the category map and verification on your side, when hand dragging is faster than the automated drag.
