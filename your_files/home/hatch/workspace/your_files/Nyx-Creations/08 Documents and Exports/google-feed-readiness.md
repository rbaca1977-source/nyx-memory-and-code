# Google product feed — readiness check
Prepared Tue Dec 22, 2026, after the blanket-hide control was not found in Merchant Center. Nothing has been connected or changed.

## The route is Squarespace's built-in sync, not a hand-built feed
Squarespace syncs physical products automatically to Google Merchant Center (Core, Plus, Advanced, Commerce Basic/Advanced plans). Requirements per Squarespace Help (updated Sep 9, 2026): physical products, a shipping option added in Squarespace, and a non-multi-client Merchant Center account.
Source: https://support.squarespace.com/hc/en-us/articles/12131658984717-Display-your-products-in-Google-Shopping

Two limits that change the choice:
- **You can't sync only specific products.** All physical products sync; which ones display is then chosen inside Merchant Center. So the 3 hidden products (Predator Figurine, Gothic Dragon Bonsai, Skeletal Dragon & Ruined Castle) would need checking/excluding in Merchant Center if they come across.
- **Approval is not instant.** Squarespace says Google can take 3–5 business days or several weeks depending on listing type. Starting before Jan 14 does not guarantee the correct versions replace the 5 stale GoDaddy finds before the auto-add date. The Jan 13 recheck is still needed either way.

## Catalog audit (import data on file, 28 products / 99 rows)
- 25 visible, 3 hidden (listed above).
- Every product has a title, description, and price in the import data; no "3D printed" process talk found in titles/descriptions.
- **Image URLs were blank in the import for all 28** — photos added live in Squarespace since then are not reflected in this file, so live photo coverage still needs a check before syncing. Google requires an image per product.
- **Weights were blank in the import** — relevant because the site's shipping is USPS/FedEx calculated; calculated rates need weights/box sizes. A shipping option must exist in Squarespace before the sync can connect.
- Merchant Center account setup was 5 of 6 tasks complete on Dec 22; the missing task was the **returns policy**.

## Before connecting, in order
1. Site published on a Core-or-higher plan, domain ar3dcustoms.com flipped/verified (transfer decline window ends Dec 24).
2. Confirm every visible product has its photo live in Squarespace.
3. Confirm a working shipping option (weights entered, or a flat option) — Rachel/Tony supply weights; do not guess them.
4. Add the returns policy in Merchant Center, matching the site policy (damage photo within 7 days, repair/replace; no custom returns unless damaged/wrong).
5. Connect via Squarespace Google Shopping panel → Set up Google Merchant Center → sign in as a.r.customs.3d@gmail.com → Connect.
6. After sync, in Merchant Center: exclude Predator / Dragon Bonsai / Skeletal Dragon & Castle if they synced, and confirm the 5 stale GoDaddy versions are superseded or excluded.
7. Keep the Jan 13, 2027 recheck regardless — compare Google's list before the Jan 14 auto-add.

## Bottom line
The feed route is real and puts Rachel's correct titles/prices/copy in control, but it is a site-readiness project (photos, shipping weights, returns policy, domain flip), not a same-day switch, and it does not remove the need for the Jan 13 check. Waiting for Jan 13 remains the lower-effort route; connecting the sync is worth doing when the Squarespace store itself is finished, whether or not it beats Jan 14.
