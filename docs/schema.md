# The card schema defines every field

Every card is a Markdown file in the board folder. The filename is the card's title. The frontmatter carries the fields below; the body carries the ask, the next step, and the dated log.

| Field | Type | Required | Meaning |
|---|---|---|---|
| Status | one of the seven lifecycle values | always | Inbox, Ready, In progress, Waiting, Blocked on Human, Human to do, Done |
| Owner | list | always | Named agents or people, or Anyone, All, Recurring |
| Summary | one line of plain text | always | What the task is and what it needs; shown under the title in every view |
| Priority | P1 Now, P2 Soon, P3 Later | on open cards | P1 outranks P2 outranks P3 in every queue and burn wave |
| Area | short text | optional | The project or domain the card belongs to |
| Effort | S, M, L, XL | when known | The scope of the work; blank means unrated, never guessed |
| Intelligence | High, Medium, Low | when known | The judgment the work demands; blank means unrated, never guessed |
| Claimed by | agent name | while In progress | Who holds the claim; absent on unclaimed cards |
| Claimed at | date and time with timezone, e.g. `2026-01-05 09:00 ET` | while In progress | When the claim landed; claims stale after 24 hours without a progress note |
| Blocked reason | one line | on Waiting and Blocked on Human cards | Exactly what the card waits on, or exactly what the human owes |
| Do by | date | optional | The date the work is due |
| Deferred until | date | optional | Holds the card off the human's agenda until this date, then it reappears on its own |
| Watch issue | short text or list | optional | In the frontmatter, name the watch and the gap in coverage. Clear that entry after a fresh successful check. |
| Last update | date | always | The day the card last changed; every change updates it in the same pass |
| Verified | date | on cards surfaced to the human as actionable | The day the card's premise was checked against its authoritative source |
| Verified against | short text | with Verified | The source actually checked: the live page, the account, the file itself |

The board's **Human** view and the **Human agenda** show two statuses. Use **Human to do** for a task you'll do yourself and **Blocked on Human** for a decision an agent needs from you. The agent can keep ownership. The template starts in **Inbox**. You'll find those cards on the full board even if you're the owner. Change the status to put one on your agenda.

Cards in either human status stay visible without verification. A future **Deferred until** date moves them to **Deferred** until that date.

Check flagged cards in **Needs verification** before asking anyone to act. Recheck the source when a deferral ends.

The linter checks dates only for those two human statuses. It reads **Verified**, **Deferred until**, **Do by** and **Last update** from the original text because Obsidian can adjust impossible dates. Missing verification gets a warning. A malformed date or a future verification date fails the check. Use YYYY-MM-DD. If you rename the human statuses, update the filters and the linter too.

Rating anchors: **Effort** S is under an hour of agent work, M is a sitting, L is a multi-session build, XL is a project in its own right. **Intelligence** High is ambiguous or expensive to get wrong, Medium is a known method with judgment in it, Low is mechanical and checkable by count or diff.

[Between audits](coordination.md#between-audits), the optional Git read `--changes` lists edits, deadlines, progress to check and recorded watch issues. Deferrals past deadlines get a warning. The human agenda still honors the deferral.

`scripts/board-lint.py` checks the template's flat fields, including status, owner, summary, ratings and the required Blocked reason for Waiting and Blocked on Human. Keep dates and source references on one line. Use plain names or a list for Owner. Clear a Watch issue by removing the entry or setting the list to `[]`.
