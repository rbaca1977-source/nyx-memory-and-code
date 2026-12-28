# Keep email drafts copy clean

This amendment applies whenever you draft an email for the user to approve, copy or send, and whenever a draft changes after it was first shown. The base email skill still covers mailbox choice, finding the thread, recipients and the sending connector approval rules.

## Present one assembled draft

- Put every internal note, link request, status line and question before the draft, so nothing meant for the user sits after the signature where a copy can carry it along.

- Show the draft as one complete copyable block that ends at the signature, with no placeholders, bracketed link markers or to-do lines inside it.

- Reissue the whole draft after any correction to its framing, facts, recipients, links or attachments, rather than showing only the changed paragraph and saying the rest stays as it was.

- Treat an earlier draft as superseded once the user changes what it should say or which files it should carry, and never assemble a send from pieces of different draft versions.

## Check links and attachments against the latest decision

- Match every link and attachment in the final draft to the exact version the user approved, checking the file name or destination against the checked copy rather than trusting that a link with the right label points at the right version.

- Stop and ask when the latest decision and the draft disagree, such as a hold on sending, a swap to a different edit or file, or a correction the draft does not yet carry.

- Verify any claim the draft makes about its attachments, such as names checked or a file being the final version, against the actual linked file before the draft goes out.

## Confirm the exact final version

- Show the exact final draft, with its real links in place, and get the user's approval on that version before sending, even when an earlier version was already approved.

- Read the assembled draft once as the recipient would, checking for stray internal lines, a doubled signature, leftover placeholders and links that land in the wrong place.

- Report after sending which version went out, naming the links or attachments it carried, so a wrong-version send is caught the same day rather than from the recipient reply.

## Available connectors

- [Gmail](/opt/hatch/connectors/gmail/CONNECTOR.md) for searching threads, saving drafts and sending with approval.

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Save the final version as a real draft in the mail app when the connector supports drafts, so the user approves and sends the same object you checked.

- List the links and attachments separately above the draft with the version each one points at, when several similar files are in play.
