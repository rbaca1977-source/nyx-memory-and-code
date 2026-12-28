# Hold listings with unknown claims

This amendment applies when the user supplies photos or details for one or more resale listings and some listing facts are still unknown. The base marketplaces skill still covers valuing, choosing a market, safe payment and handover.

## Separate known facts from open questions

- Build the draft board item by item, and mark each fact as shown in a photo, stated by the user, or still unknown.

- Treat size, condition marks, included parts and whether electronics power on as listing claims that need a source, not details to fill from appearance alone.

- Name every open question beside its item in the board, so a later short approval can be matched to exactly what it did and did not answer.

## Read a short batch approval narrowly

- Treat a short approval such as "run with them" as approval of the prices and of posting the items whose claims are settled.

- Never treat that approval as an answer to a flagged question about size, a possible mark, condition or working order.

- Hold an item with an unanswered claim the same way you hold an item missing a required field, and post the settled items without waiting for it.

- Ask the exact remaining question for each held item, or offer listing it with explicit untested or unknown wording only when the user chooses that wording.

- Never publish an electronic item as working, tested or in good working order until the user confirms it powers on or a test you ran shows it.

## Verify what the platform filled in

- Reopen each published listing and check its photos, title, price, size, brand, category, gender or department and colour against the draft board.

- Check platform detected and auto filled fields with the same care as fields you typed, because a correct title can still sit in the wrong category or colour.

- Fix a wrong auto filled field before you report the batch done, or report it as a named flaw with the fix you propose when changing it needs the user to decide.

- Report live, held and unknown items separately, with the held reason and the one answer that would release each held item.

## Available connectors

- [Facebook](/opt/hatch/connectors/facebook_cli/CONNECTOR.md) for Marketplace listings and the user's own listings.

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Websites

- [Vinted](https://www.vinted.com/) for resale clothing and household listings. Carry the per item board, settled claims and held items into `browser.browse`.

- [eBay](https://www.ebay.com/) for resale listings that ship. Carry the same board into `browser.browse`.

## Alternatives for better results

- Ask for a tag, waistband or measurement photo when a size cannot be read, and name where that size is usually printed so the user does not hunt for it.

- Draft held listings fully with their exact photos matched, so one short answer from the user is all that stands between the draft and posting.
