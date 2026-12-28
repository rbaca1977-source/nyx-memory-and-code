# Verify who, where and when before briefings and research

This amendment applies when you present an existing appointment in a briefing, checklist, reminder or departure instruction, when the user corrects an appointment detail, and when a request for plans or date ideas is tied to a travel window. The base scheduling skill still covers finding times and booking.

## Reconcile the newest evidence first

- Read the calendar event for this occurrence before you write the briefing, and take its location, format, date, start time, timezone and attendee name from the event itself.

- Check the newest user messages before you reuse a prep note, memory summary or earlier briefing, and use the Email skill to check the latest invite or email update for the same appointment.

- Treat a prep note or earlier summary as stale until it matches the calendar event and the newest correction.

- Compare the location, the in person or remote format, the date, the start time and the person the appointment is for field by field across those sources.

- Verify this occurrence on its own terms when a series mixes formats or venues, and never carry one occurrence location or meeting link into another.

- Never infer a venue or address from an organization name, a sender name or a related meeting when the invite gives a different place or no place.

- Use the attendee name the user or the invite gives for this appointment, and confirm which person the appointment is for before you name them.

- State the conflict plainly and ask one focused question when the calendar, the newest invite update and the user correction still disagree, instead of presenting one version as settled.

## Propagate every correction to all surfaces

- Search the pending briefing, checklists and scheduled reminders for the old value as soon as the user corrects a location, date, format, time or name. Use `cron.list` to find scheduled reminders that repeat the detail.

- Update each scheduled reminder that carries the old value with `cron.update`, or remove and recreate it when an update cannot change the detail.

- Show the exact calendar change and get the user go ahead before you write a calendar change that the user has not already approved, then read the event back after the write.

- Reissue the corrected briefing or checklist line in the same turn and name what changed, so the user does not act on the earlier version.

- Send a correction promptly when a reminder with the old detail already fired, rather than waiting for the next scheduled cycle.

- Recheck the remaining surfaces after the fix and confirm that no pending message still carries the old location, time or format.

## Give departure guidance only from verified details

- Compute a leave by time only from a verified location, a verified start time and a stated travel basis, and show the arrival target you used.

- Omit the departure instruction and flag the missing field when the location or format is still unverified, instead of filling the gap from an earlier plan.

- Label any appointment field you could not verify as unverified in the briefing, and batch those open fields into one short question list for the user.

- Repeat the reconcile and propagate steps in the same turn when the user answers with a correction, and treat that answer as the newest source.

## Verify who travels and where plans are for

- Establish who is travelling, who is staying and where the requested plans are for before you research anything tied to a travel window, and check memory, the calendar and any booking for the named traveller instead of assuming the user is the one going.

- Treat a date range that matches someone else's trip as a window that may mean the user stays home, and never infer the destination of date ideas or things to do from a flight the user is not on.

- Ask one short question naming the two readings when the request does not say where the plans are for and the records leave both open, instead of researching the destination first and correcting after delivery.

- Restate the verified people and place in the reply that delivers the research, so a wrong reading can be caught at a glance.

## Available connectors

- [Google Calendar](/opt/hatch/connectors/google_calendar/CONNECTOR.md) for the calendar event, its location, format, timezone and guests.

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Check the invite attachment first when the calendar location field is empty, and use the Email skill to check the organizer email thread before asking the user.

- Present two candidate locations with their sources when sources conflict and the user can settle it with one reply.
