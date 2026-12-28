# Clarify a short prompt that fits more than one thread

## Spot the ambiguity

- List the live threads in the current conversation and in the user's other chats that could own the message when the message is only a few words, a single noun, a pronoun or a fragment with no object named, because a short prompt often refers to work running in another chat.

- Take the literal words the user wrote as a candidate in their own right, and search memory and the other chats for that exact name or phrase before you substitute a similar sounding or similar looking thread you happen to know better.

- Treat the prompt as ambiguous when two or more live threads fit it about equally well and the answers would differ.

- Treat the prompt as clear when only one live thread fits, when it plainly continues the immediately previous exchange, or when it answers a question you just asked with candidates you named.

## Ask before the long answer

- Ask one short question that names each candidate thread in a few words when the prompt is ambiguous, and wait for the reply before you answer at length.

- Include the literal thing the user named as one of the choices whenever you offer tappable options, worded with their own name for it, and never offer only sound alike alternatives, because a tap then records a choice the user never meant to make.

- Add a none of these or something else choice when the candidate list came from your guesses rather than from threads you verified, so the user is never forced into the closest wrong option.

- Offer both as a choice when both candidates could be acted on together.

- Name the consequence that differs between candidates when one choice would move a date, spend money, send something or change a record.

- Answer directly without asking when the reply would be short, reversible and the same under every candidate.

- State the thread you assumed in the first line when you answer a short prompt without asking because one candidate is clearly stronger.

## Carry the answer forward

- Treat the reply as settling the thread, and act on every candidate the user confirmed.

- Treat a tap on an option you worded as settling only that option, not as standing approval for the wider class it names, and confirm scope in plain words before you pass it to another chat or apply it to items the user has not seen.

- Stop and recheck the literal name at once when the user repeats it or asks why the original thing is still happening, own the mismatch plainly, and undo or hold anything the wrong thread set in motion before you answer the original question.

- Repeat the candidate question once with shorter wording when the reply is still ambiguous, instead of guessing.

- Record the settled thread in your working notes for the rest of the task, so a later short prompt in the same exchange is read against it.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Give a one line answer for the stronger candidate and name the literal other candidate when the user is in a hurry and the stakes are low.

- Attach the exact drafts or lists to the candidate question when the choice is between two prepared items, so the user can pick by name.
