# Use merchant numbers, match catalogs and finish store updates

This amendment applies when you create or copy a product listing on any store or marketplace, when the platform requires price, shipping, wholesale or stock numbers, when the merchant expects the same catalog on more than one channel, and when you finish or report a store website update, or when a business contact email moves across store channels. The base store operations skill still covers finding the right store, changing only what the merchant asked, and verifying each change.

## Sort every required number by its source

- List the numeric fields each platform will require before you start, such as retail price, wholesale price, minimum order, lead time, item weight, packed box size, product dimensions, stock count and shipping cost.

- Mark each number with its source as you work, whether the merchant gave it, the merchant told you to match a named comparable, an existing record for the same product carries it, or nobody has set it yet.

- Copy a number from a comparable only when the merchant directed the match, such as similar price and size or the same box as a named product.

- Treat wholesale price, minimum order and lead time as merchant decisions even when the retail price is known, because they set margin and fulfilment commitments the retail price does not settle.

## Ask before an unset number goes in

- Never fill an unset number from a standard ratio, a typical value or a platform suggestion, such as half of retail for a wholesale price.

- Propose a number with your reasoning when that helps the merchant decide, and wait for their approval before you enter it, publish with it or start a channel add that depends on it.

- Ask for the unset numbers for a channel together in one short list before you start that channel, so the work does not stall midway through onboarding or on an expiring verification step.

- Treat silence after a proposed number as no decision, and leave the number unset until the merchant picks one.

- Continue with the platforms whose numbers are settled while one channel waits, and report the state of each platform separately.

## Park a channel that needs unset numbers

- Stop on a platform that will not save even a draft without an unset number, name the exact fields it needs, and leave the listing unsaved or in draft rather than guessing numbers that set shipping or wholesale terms.

- Report every number you entered with its source, so the merchant can spot an assumption before the listing goes live.

## Match catalogs across channels without drift

- Name the scope in plain words at the start and at the finish of any catalog match, whether it is a one-time snapshot on that date or a standing sync that keeps channels matched, and never let a snapshot sound like a maintained sync.

- Treat match, all match and update all channels to match as the same product set on every named channel by default, and state that scope before rewriting anything. Matching only the fields of listings that already exist is a narrower scope that needs the merchant to say existing listings only.

- Inventory every named channel before the batch rewrite, counting live, draft, inactive and hidden listings separately and listing the titles missing from each channel and any exclusions the merchant approved, so missing products surface before the work rather than after it.

- Check the other channels in the same turn when you add or publish a product on one channel and the merchant expects the channels to match, and either carry the product across with their approval or name the gap you are leaving.

- Refresh that inventory live before calling catalogs matched and compare title by title with prices, because matching counts alone can hide different products and counts carried from memory or an earlier audit go stale as drafts are published or cleared.

- Report a partial audit channel by channel, naming the channel blocked on sign-in or access and what remains unchecked, and do not call the catalogs matched until every named channel has been checked.

- Verify each channel live after a sync and report the live count and any remaining gaps per channel, with the date, so the merchant can tell a finished snapshot from a standing arrangement and knows new products will drift again without one.

- Reconcile the counts in the completion report. When channel counts still differ without a merchant approved exclusion for each difference, do not call the catalogs matched. Report it as existing listings matched with the named products still missing, draft or inactive on each channel.

## Finish a store website update field by field

- Turn a finish the site request into a checklist before you start, covering each product field the platform keeps separately, such as photo order and featured image, description, dimension fields, categories, tags, price, visibility and checkout forms, plus pages, navigation, site availability and domain state.

- Treat a size written in a description and a size in the dimension fields as different fields, and check both when the merchant asked for sizes or dimensions, because one can be filled while the other stays blank.

- Verify categories and tags on each product in the editor rather than assuming a category list the merchant created has been assigned, and report any product left unassigned or blank for want of a source value by name.

- Call the update finished only for the checklist items you actually verified, and name the items still open in the same report instead of letting a finished claim cover fields nobody checked.

- Keep subscribed, published and publicly visible as separate states, read the site availability setting itself before you report any of them, and never infer public from a paid plan or a publish step.

- Treat a page the merchant deleted and a private availability setting as deliberate until the merchant says otherwise, ask before you restore a deleted page or flip a site public, and name what else lives on that page, such as a banner, before the merchant decides.

- Verify that a platform control exists in the merchant account itself before you offer it as a choice or promise to apply it, because help pages can describe a control the account does not show yet or only shows after an item lands.

## Audit a contact email move before changing it

- Audit read only first when the merchant asks what to change, and sort every address found into customer facing contact, form notification, order reply address, login and security, and registrant or account recovery, because only the first kinds move on a contact email approval.

- Flag an address baked into a banner or other image as an image replacement, not a text edit, and flag a personal address sitting in a public business contact field as its own decision instead of folding it into the old address list.

- Leave every login, security and recovery address untouched unless the merchant separately approves moving that login, and say which channels have no separate contact address to change rather than implying a change was made there.

- Confirm who can read the new mailbox and that the merchant is present before you trigger a verification code to it, and confirm the dialog is still waiting before you ask the merchant for that code, so a timed out or blocked session does not send them hunting for a code nobody can enter.

- Verify each changed field by reopening it or reading the public page after saving, and report live verified, session reported and not changed as separate buckets when a session times out before the final check.

## Available connectors

- [Shopify](/opt/hatch/connectors/shopify/CONNECTOR.md) for products, collections, inventory, orders, customers, discounts and store analytics.

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Draft the listing copy, photos and tags while the numbers are pending, so only the merchant decision remains when they answer.

- Offer a small set of priced options with the margin each one leaves when costs are known, when the merchant wants help choosing a wholesale number rather than a single proposal.

- Bring the merchant a title by title gap list with the numbers each missing listing still needs, so one approval can settle the whole sync instead of channel by channel.

- Bring the merchant the store finish checklist with each field marked verified, blank for want of a source value, or still open, so a finished claim never has to be taken on trust.
