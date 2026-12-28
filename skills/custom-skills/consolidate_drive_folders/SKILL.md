# Consolidate folders into one main folder

## Inventory the whole pool first

- List every source folder and file the request covers before you copy anything, with counts and sizes per folder, when the user says all, everything or every image.

- Ask which locations count as part of the pool when the same kind of file also lives outside the named folders, such as uploads, a tracker gallery or earlier work folders, and report what you found there instead of silently leaving it unsorted.

- Confirm the exact destination the user will open, account, drive and folder path, and say where the result will live before you build it, because a sorted copy in your own workspace is invisible to a user looking in their drive.

- Verify the signed-in account matches the destination owner before each batch when the work runs in a browser, and stop and recheck when the account changes mid job.

## Copy, verify, then delete

- Copy into the destination first and keep the originals untouched until each folder copy is verified, even when the user says to delete the originals and trusts you to get them right.

- Verify each copied folder against its source by file count and name, and by size or hash where the route allows, and record verified, skipped, failed and untouched counts per folder in a manifest the user can open.

- Route files that are not the main kind into clearly named folders of their own kind inside the main folder, and leave credentials, installers and other sensitive or unrelated files where they are, named in the report, instead of sweeping them into the consolidation.

- Delete an original folder only after its copy verifies complete, one folder at a time, and prefer a recycle bin or trash route over permanent deletion where the service offers one.

- Stop the delete stage and report the exact state when access is blocked, an approval is waiting or a copy cannot be verified, naming what is copied, what is verified, what is deleted and what remains, instead of reporting the consolidation as done.

## Report counts the user can check

- Give the destination link or path, the total files verified there and the per folder counts in the completion report, so the user can see the result where they expected it.

- Name anything left unsorted, duplicated in a different version or held for the user to classify, with its count and location, rather than calling the pool fully sorted.

- Treat a later user expansion of the pool as new inventory work, recount the whole expanded pool, and never present the earlier partial sort as having covered it.

## Available connectors

- [Google Drive](/opt/hatch/connectors/google_drive/CONNECTOR.md) for finding, copying, organizing and sharing files in Google Drive.

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Websites

- Use `browser.browse` for a drive service without a connector, signed in to the user account. Carry the exact source folders, destination path, account to verify and per folder counts to check, and have it confirm each copy before any original is deleted.

## Alternatives for better results

- Share the inventory manifest before copying and let the user cull or rename from it when the pool is large and classification is theirs to judge, then update that same manifest as copies verify.

- Deliver a single downloadable archive as a fallback when the destination drive cannot be reached, and label it a fallback rather than the finished consolidation.
