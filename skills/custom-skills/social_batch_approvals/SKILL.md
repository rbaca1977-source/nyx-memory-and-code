# Run a batch of social posts, audit scheduler queues and diagnose failed posts

This amendment applies when you publish or schedule a batch of posts where each post needs its own approval, when a third party scheduler or autopilot tool holds the queue, and when a scheduled post has failed and a retry is proposed. The base social publishing skill still covers writing the posts, getting approval for the exact post and verifying publication.

## Work the batch item by item

- List every post in the batch with its date or slot before you start, and keep a running state for each one as pending, scheduled, skipped or unknown.

- Write each item state down as soon as that item finishes, and never leave the only record to a results file written at the end of the run, because an interruption then erases what already landed.

- Present a small group at a time when the batch spans many dates, and confirm the group size with the user when they have not set one.

- Move to the next pending item after each approval, and keep the batch state current as you go.

- Resume an interrupted batch from the pending items once any unknown item is settled, and never restart from the top of the list.

## Probe the approval mechanics before a large batch

- Run or probe the first item before you offer or start a large batch, so you learn whether one approval covers the batch or every post raises its own approval card.

- Tell the user plainly when every post needs its own card, and confirm they will be present to tap cards in sequence before you start, instead of running the batch in the background while they are away.

- Size the group to what the user can approve in one live session, and never promise the whole batch will work through when each item waits on a separate card.

- Treat a batch approval from an earlier run as spent when a new run raises its own cards, and say so before restarting rather than assuming the earlier approval carries over.

## Stop at the first unknown result

- Record an item as unknown when its attempt times out, is interrupted or returns no receipt, and never record it as scheduled or as not scheduled.

- Stop the batch at the first unknown item instead of continuing to later items, because continuing only creates more unknown items to untangle.

- Check the platform scheduled list, or a suite that shows scheduled posts for the account, before any retry of an unknown item, and never retry it blind on the assumption that it probably did not land.

## Skip a declined item and continue

- Treat a decline of one item as a decision about that item only, and record it as skipped.

- Continue with the next pending items in the same session instead of stopping the batch at the decline.

- Leave a skipped item out of later groups, and do not present it for approval again unless the user asks for that item by name or date.

- Ask one short question only when the decline is ambiguous, such as a closed approval prompt with no words from the user, and offer skip or retry as the two choices.

## Audit a third party scheduler queue before its slots

- Open every workspace or brand the scheduler holds before the first slot you are responsible for, because one account can split across workspaces with different products and channels, and never assume nothing is scheduled because you did not schedule it.

- Read each queued post itself, image, caption, platform and slot, and compare it with the version the user approved. An autopilot tool can schedule posts and rewrite captions on its own between checks, so a caption or image that differs from the approved version is unapproved even when the slot looks right.

- Surface any queued post that breaks the user's standard, such as a generated image where a real photo is required, while there is still time to fix or pause it, with the replacement asset ready when you have it.

- Probe whether a scheduled post can be edited in place before you promise a swap. When the tool only offers delete, cancel schedule or change time, cancel and reschedule is a separate step that needs its own approval, and approval to swap the image does not cover unscheduling and recreating the post.

- Before a cancel and reschedule, record the exact slot, platform and caption as they read now, and ask which caption version to keep when the tool changed it. After rescheduling, reopen the post and verify image, caption and slot against that record before you call it done.

## Diagnose a failed post before retrying it

- Read the exact failure error on the post and check the platform rules for media type, visibility and caption or title length before you retry or recreate it, because retrying the same asset in the same format repeats a rule rejection.

- Retry an identical failed post at most once, reload the queue to confirm the state after the retry, and stop retrying that asset unchanged when it returns to failed.

- Treat a change of format or visibility, such as photo to video or public to followers only, as a new choice for the user rather than a repair you can assume, and name what each option gives up.

- Preview any derivative the scheduler offers to make from the user media, such as a video built from a photo or a regenerated image, and verify the preview contains only the user real media with no generated scenes, added text or end card before you swap it in or publish it.

- Stop and report instead of posting when the preview differs from the approved media, and offer a derivative you build deterministically from the real file as one option beside leaving the post parked.

## Report the batch state

- Report scheduled, skipped, unknown and untouched items as separate counts with their dates at the end of each group, and name the scheduled list check as the step that settles any unknown items.

- Name the skipped items once in that report so the user can revive one by asking, and do not prompt for their approval again in the same report.

## Available connectors

- [Instagram](/opt/hatch/connectors/instagram/CONNECTOR.md) for publishing and scheduling the posts in the batch.

- [Facebook](/opt/hatch/connectors/facebook_cli/CONNECTOR.md) for Page drafts, posts and scheduling in the batch.

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Offer to revise a skipped item only when the user asks, and treat the revision as a new item that needs fresh approval.
