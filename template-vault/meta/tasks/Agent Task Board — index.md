---
type: index
---

# The agent task board holds one card for every piece of work

Every card carries a one-line **Summary** property that says what the task is and what is needed, in plain words, because the kanban views show Summary under the card title. Whoever creates a card writes its Summary, and whoever changes what a card needs updates the Summary in the same pass.

When a card does not need the human until a future date, its **Deferred until** date holds it off the human's agenda until that date arrives, and then it reappears on its own with no owner or status change needed.

A card's premise is checked against the authoritative source the card is about before the card is presented to the human as actionable. The live site settles a URL, the account itself settles an account fact, and the file itself settles a file question. Memory, logs, and other cards are records about the card, and they never substitute for evidence for it. Whoever verifies stamps the card with `Verified: YYYY-MM-DD` and `Verified against: <the source actually checked>`. A stamp naming a record about the card (a log, a transcript, an inventory, or git history) does not count as verification.

## Status names the lifecycle stage and nothing else

**Status** takes exactly one of these seven values:

- **Inbox** — the card is captured and untriaged. Ideas land here until someone shapes them into work that can start.
- **Ready** — the work can start now, and the routing fields say who can take it.
- **In progress** — someone is working the card. All and Recurring cards stay Ready. Log each run by agent on the card. For a registered watch, log quiet checks in the routine's record named in the registry and put exceptions on the card.
- **Waiting** — the work is parked on something other than the human: a hold, a future date, an external reply, a review, or a dependency. The card body names what it waits on.
- **Blocked on Human** — someone else's work is parked until the human supplies a decision, an approval, or a fact only they have. The **Blocked reason** field names exactly what the human owes, and when they rule, the card returns to its owner.
- **Human to-do** — the work itself is the human's to perform. Nobody else is mid-task on it.
- **Done** — the work is finished or closed, and the card records the result.

The test between the human's two statuses is simple: a ruling that unblocks another agent's in-flight work makes the card Blocked on Human, and the human performing the task themself makes it Human to-do.

## Routing fields say who can take the work and what it demands

Who can take a card lives in the **Owner** field, never in Status. Owner is a list, and each entry is a named agent or person, **Anyone** when any agent with the access can pick it up, **All** when every agent carries it, or **Recurring** when the card runs on a schedule or trigger. A card waiting on a second pair of hands carries both names in Owner.

Set **Claimed by** and **Claimed at**, switch to In progress, sync and recheck the claim. For All or Recurring, claim in the log alone.

After 24 hours without progress, return ordinary claims to **Ready**. For a prime's jobs or anything risky to repeat, check the source first. Record completed work. Return unfinished work to Ready only when the worker has stopped and a retry is safe.

If only the person can check or decide, use **Blocked on Human**. Use **Waiting** for other blockers. Fill in **Blocked reason**. Keep All and Recurring cards Ready. Hold only the affected action in the log and link a separate Blocked on Human card for any question.

**Effort** sizes the scope of the work as S, M, L, or XL. **Intelligence** rates the judgment the work demands as High, Medium, or Low. A new card carries both fields when they are known, and a card leaves a field blank rather than carrying a guessed rating.

## Tasks are assigned by intelligence tier, not by personality

Routing follows the intelligence tier first and the named owner second, because suitability is about the work and not about agent personality.

- **High** — ambiguous, judgment-heavy, or expensive to get wrong: argument checks, identity conflicts, architecture and recovery decisions, and final checks. High work routes to the strongest reasoning agent.
- **Medium** — a known method with some judgment and a verifiable result: research batches, drafting from a settled brief, and board janitorial work with decisions in it. Medium work routes to the everyday workhorse agents.
- **Low** — mechanical, scriptable, and checkable by count or diff: scans, syncs, format conversions, dedupe, and log appends. Low work routes to scripts and scheduled jobs, and it burns no frontier model.

Suitability is more than intelligence: context access, tools, verifiability, latency, and which usage window has room all count.

When two agents claim the same card, the first claim to sync wins. The second agent pulls, re-reads the card, sees the earlier claim, and picks different work; it never starts on a claim it has not seen accepted in the synced card. A rejected push is resolved the same way: pull, re-read, and let the synced card decide.

## Agents hand work off on the card itself

Check the latest synced card and project notes before starting or resuming. Record the claim, next step and result or blocker on the card. Before sending, submitting, paying or editing a live record, check authority and prior attempts in the acting account. The claim or dated log must say what you intend to do. Verify the outcome there and log the time and allowed source reference before reporting success.

The **prime** is the agent the person chooses to coordinate the others. For jobs assigned to it on the registry, it audits once daily and plans how to use shared allowances. It chooses within the board's tiers and each agent's own permissions.

For a partner without vault access, the designated writer claims on the partner's behalf and records the task ID, assignment version and executor in the dated log. Sync and read back all three. The partner waits for confirmation of that assignment version before starting and returns changes to the writer in the same pass.

Between audits check changes, deadlines, open claims and watch records. See `docs/coordination.md` in the template repository.

The daily audit, the recurring-work registry, and the burndown procedure are part of this system and live in the project documentation (`docs/operating-rules.md` and `docs/burndown.md` in the template repository). This index states the board rules where agents work; those documents carry the full procedures.

## Cards for the human link the thing they must act on at the top

A card that asks the human to read, approve, or act on a specific thing links that thing at the top of the card: a working wikilink in Obsidian, or the live URL when the action is on a website. A path or a mention does not count, and a card without the link is not presented as ready.

## Cards the human reads are scannable at a glance

A card the human reads uses real headings, short paragraphs, and bullets, and it never runs as a wall of unbroken prose. The start block comes first with the link and the ask, the decision brief follows when there is one, and background and history sit under their own headings.
