# Handoff — Rachel's Stored Memory Export
Date: Sat Dec 26, 2026 · Prepared by Nyx (Muse) · Main chat

## Goal
Export everything Nyx has stored about Rachel — saved memories and context learned from past conversations — in a copyable form, preserving Rachel's own words verbatim where possible, especially for instructions and preferences.

Requested format (Rachel's spec, Dec 26, 2026):
- Five categories, in this order: 1) Instructions, 2) Identity, 3) Career, 4) Projects, 5) Preferences
- One entry per line within each category, sorted oldest date first
- Each line formatted: [YYYY-MM-DD] - Entry content ([unknown] when no date is known)
- Entire export wrapped in a single code block
- A completeness statement after the code block: complete set, or more remain

## Decisions
- **Source for this pass: the main standing memory file (~/MEMORY.md) only.** It holds the curated Facts, Preferences, and Commitments. Deeper stores were named as remaining rather than silently folded in.
- **Instructions category restricted to stored memories**, per Rachel's spec — rules from stored memory only, not rules inferred from conversations.
- **The ChatGPT memory summary was excluded.** It is on file (~/workspace/your_files/chatgpt-memory-summary-2026-12-24.md) but describes a different person; Rachel approved treating it as not hers (recorded 2026-11-29 / Dec 24, 2026). Do not merge it into Rachel's memory.
- **Delivered in chat, not as a file.** The export went out as one code block in the main chat on Dec 26, 2026, followed by the completeness statement.
- **Declared NOT complete.** The statement after the code block said plainly that more remains, and listed where.

## Key facts
- Rachel's memory lives in layers:
  - ~/MEMORY.md — curated long-term memory (Facts, Preferences, Commitments, Detail Files index). This is what the Dec 26 export covered.
  - ~/memory/topics/ — deep topic files: a-and-r-3d-customs.md (plus catalog-channels, ads-social, designs, research-organizer detail files), remark-visions.md, va-disability-and-health.md.
  - ~/memory/people/ and ~/memory/groups/ — one file per person/group, with INDEX.md files (70+ people entries).
  - ~/workspace/goals/<goal-slug>/ — goal and tracked-item workspaces with their own files and hidden bookkeeping.
  - Chat transcripts — main chat plus side chats (Remark Visions, Personal, A & R 3D Customs, Aleks/Avyana).
  - Scheduled-job state and run logs (briefings, triage, watches, reminders).
- The export delivered entries across all five categories, drawn from MEMORY.md's Facts, Preferences, and Commitments, with dates taken from the memory entries themselves.
- Sensitive categories present in stored memory include health/VA information and family details (including Avyana). No passwords, verification codes, card numbers, or government ID numbers are stored in memory, and none were exported.
- Memory is actively maintained: entries are corrected in place when Rachel corrects them, and a background pass updates files between conversations (e.g., the Dec 26, 2026 note recording her authorization of the Google Workspace migration to info@ar3dcustoms.com).

## Current status
- **Export v1 delivered** in the main chat, Sat Dec 26, 2026 (~9:14pm Phoenix), in the exact format requested.
- **Completeness: partial, by declaration.** Covered: ~/MEMORY.md standing memory. Not yet exported: topic files, people/group files, goal workspaces, chat transcripts, scheduled-job state.
- No corrections or deletions were requested by Rachel during the export turn.
- This handoff was written at Rachel's request immediately after delivery, with "My stored memory export" chosen as the topic.

## Next steps (Rachel's call — none started)
1. **Full export, pass 2:** export the topic files (A & R, Remark, VA/health) in the same dated-line format.
2. **People & groups export:** export ~/memory/people/ and ~/memory/groups/ entries.
3. **Single downloadable file:** combine the chat export + any further passes into one .md or .docx file in her files for keeping or sharing.
4. **Review & correct:** Rachel flags any entry that is wrong, stale, or shouldn't be kept; Nyx corrects it in place in the source memory, not just in the export.
5. **Forget requests:** anything Rachel asks to forget gets removed from memory and its copies via the forget flow, with the scope shown to her first.

## Open items / watch-outs
- The ChatGPT memory summary (different person) must stay excluded from any future pass — it sits in her files and could be mistaken for hers.
- Dates in memory are a mix of event dates and recorded dates; a pass-2 export should keep that distinction visible.
- Any export shared outside this chat carries health and family details — Rachel decides the audience before it goes anywhere.
