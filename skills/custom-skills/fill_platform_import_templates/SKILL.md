# Fill a platform import template

Use this skill when the user asks you to fill a platform import template, such as a product, catalog or listing CSV, or when an import file you made is rejected by the receiving platform.

## Get the contract before you fill anything

- Start from the template file the platform itself supplies, and read its header row, sample rows and any field documentation the user or the platform provides before you write data rows.

- Treat a blank field in a sample row as a sample choice rather than proof the field is optional, and check the field documentation for which columns are required.

- Ask the user for destination values only they can see, such as the exact store page slug, account name or destination collection, instead of guessing a plausible word for that column.

- Confirm where required values belong when rows repeat, such as a destination slug on the first row of each product and blank on its variant rows, and follow the documented row rule rather than filling every row the same way.

- Check what must already exist on the receiving side before import, such as categories, collections, tax rates or locations, and tell the user to create those first or name the manual pass the import will leave behind.

- Keep values the user has not set blank and name them as blanks, instead of inventing weights, dimensions, prices or identifiers to make the file look complete.

## Preserve the template format

- Preserve the template encoding, delimiter, quoting and line endings in the filled file, and compare those format traits and the header row against the template before you send it.

- Keep the header row and column order exactly as the template has them, and remove sample rows only when the documentation says to remove them.

- Check every URL column row by row, including destination slugs and image URLs, and confirm each value is either a documented valid form or truly empty with no stray characters.

- Count products, variant rows and total rows from the filled file itself, and spot check prices and other carried values against the source the user named as the authority.

- Name the file as filled and ready to try, never as imported or complete, because only the receiving platform accepting the upload proves the import worked.

## Diagnose a rejection from evidence

- Ask for the exact error text or a screenshot of the error line when the platform rejects the file, and read which rows and columns it names before you change anything.

- Label a diagnosis as a guess until the platform documentation, the template or a successful upload proves it, and never present a plausible cause as the found culprit.

- Read the field documentation for the named column before you rebuild, especially when the error mentions a URL, because a required destination slug and a malformed image URL produce similar wording.

- Change the documented problem and keep the rest of the file identical, then verify the changed column, the row counts and the template format before you send the next version.

- Stop guessing after a second rejection on the same error and get the documentation or the exact destination value from the user, rather than sending another version built on a new theory.

- Report the outcome in the platform terms once it lands, including what imported, what errored into a manual pass such as unassigned categories, and which version succeeded.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Ask the user to import a small test file with one product first when the catalog is large, so a contract error costs one row instead of the whole set.

- Keep a short note of the destination values and format choices that made an import land, so the next import for that platform starts from the working version.
