# Audit a domain transfer and its DNS

## Confirm which move is actually happening

- Distinguish connecting a domain to a new site from transferring its registration to a new provider, and confirm which one the user intended before treating either as settled.

- Name what each move carries and what it leaves behind, including site content, products or services tied to the domain, and any window to decline or cancel the transfer.

- Confirm which site or account the domain will land on when the user has more than one trial or site with the new provider, and check whether it can be moved between their own sites later.

- Put the decline deadline, the old service expiry and the expected completion in one short timeline, so the checks with a deadline come first.

## Compare the destination list against the live source

- Treat screenshots of the new provider's staged record list as the destination side only, never as proof that everything carried over.

- Query the domain's live public DNS records before asking the user to screenshot the old provider record list, and check the current nameservers first so you know which provider the live answers still come from.

- Compare record by record on type, host name, value, priority and TTL, covering A, AAAA, CNAME, MX, TXT, CAA and SRV records where they exist.

- Follow every reference inside a record to the record it points at, such as an SPF include or redirect target, because a copied root record breaks when the name it points to was not copied.

- Probe the names public DNS cannot list for you, including the DMARC name, the DKIM selector names for the mail provider in use, and any verification or sender authentication subdomains the copied records imply.

- Say plainly that public DNS cannot enumerate every subdomain, and ask for the old provider export or screenshots only for the names a live query cannot settle, rather than sending the user through the whole list in chunks.

- Never call the staged list a clean sweep or say every record that matters carried over until the live source comparison and the probed names are both done.

## Report the gaps as copy ready records

- List each missing or differing record with its exact type, host name, value and TTL, ready to paste into the new provider's panel, and say in plain words what breaks without it.

- Separate records that break mail or the site from records that only affect deliverability or verification, so the user knows which ones cannot wait for the transfer to complete.

- Name the records you checked and found absent on the live side as well, so a missing DMARC or DKIM record is a checked fact rather than an unasked question.

- Save the compared lists and the missing records in the move plan file the user already has, so the snapshot survives even if the old provider list becomes unreachable.

- Ask for a screenshot or a fresh query after the user adds a record, and verify the added record in the destination panel before calling the email or site side safe.

- Recheck the live records after the transfer completes and the nameservers flip, because a record added to the staged list still has to answer from the new provider.

## Verify the live site, not just the domain

- Keep the landing states separate in every report, whether registration transferred, the domain is connected to the intended site and set as primary, public DNS answers from the new provider, the security certificate is issued, the site availability is public, and the live page actually serves the built site.

- Read the full body text of the public address before calling a site published, up or live, and require the expected navigation, store or page content in it. A coming soon, parked or placeholder page can carry the business name in its title, so a title, a status code, a paid plan or correct looking settings never prove the built site is answering.

- Name which state is blocking when the placeholder still answers, whether that is a missing connection to the site, DNS still pointing at the old provider, propagation, or the certificate, and give the last checked page content and time rather than a promise about when it will flip.

- Recheck the public address body after each fix and report the site live only when the built content itself is what a visitor gets.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Export the old provider zone file when it offers one, and diff it against the staged list, when the domain has many subdomains a live query cannot enumerate.

- Lower TTLs ahead of a planned nameserver change when the user controls the old zone, so a wrong record can be corrected in minutes rather than hours.

- Keep the old site and mail working until the new site is presentable, and sequence the domain landing after the homepage and shop basics rather than before them.
