# The operating rules keep the board true

The board only works if every agent follows the same small set of rules. These are the rules the template ships with; the board index states them where the agents work, and this file collects the reasoning.

## One card per piece of work, and the card is the record

Every piece of work that outlives a single chat message gets a card. The claim, the exact next step, the results, the blockers, and the receipts go on the card. Chat is where work is discussed; the card is where work is recorded. A task whose facts changed is not done until the card says so.

## State changes land in the same pass

When a situation changes — the human decides something in chat, a check shows what actually ran, a unit of work completes — the matching card is closed or corrected in that same pass, before the reply that reports it is sent. A stale card is not a small error: every downstream surface (the morning report, the agenda, the next agent's burndown) re-derives the stale card as a live ask and nags the human with settled business.

## Claims prevent collisions

Set Claimed by and Claimed at, switch to In progress, sync and re-read the card before starting. For Owner All or Recurring, leave the status Ready and log the run on the card. Record routine watch checks in the record named on the registry. Put gaps and recoveries on the card.

For a partner without vault access, the designated writer records the task ID, assignment version and executor in the dated log, syncs and reads back all three. The partner waits for confirmation before starting.

When two claims collide, the first claim to sync wins. The losing agent pulls, re-reads the card, and takes different work. Nobody starts work on a claim the synced card does not show.

When the human settles a question, record the ruling and return the work to its owner and working status in the same pass. A recurring card owned by a single named agent can sit In progress during a run. Return it to Ready when the run ends.

## Verification beats say-so

A card's premise is checked against the authoritative source before the card is surfaced as actionable, and the checker stamps the card with the date and the source. Work is verified before it is reported: the file is opened, the page is re-fetched, the count is checked. Every worker report ends with receipts — the file paths re-fetched, the tool output quoted, the timeline evidence cited. A report without receipts is an unverified claim and is labeled as one.

### When a second attempt could matter

With or without a prime, check the acting account for permission and prior attempts before sending, submitting, paying or editing a live record. Record the intended action first. A dated claim that already says what you'll do is enough. Verify the result in the original account and log a receipt before reporting completion. Keep sensitive details there. Share only the permitted outcome and reference.

```text
2026-01-05 09:04 UTC   T17 v2   Pending   Submit one registration for the workshop.
2026-01-05 09:05 UTC   T17 v2   Accepted  Organizer's confirmation R482. No payment due.
```

After 24 hours without progress, return ordinary claims to **Ready**. For a prime's jobs or anything risky to repeat, check the source first. Record completed work. Return unfinished work to Ready only when the worker has stopped and a retry is safe. Apply the same safeguard before repeating an action with a missing receipt, including on the next run of a recurring job.

If only the person can check or decide, use **Blocked on Human**. Use **Waiting** for other blockers. Fill in **Blocked reason**. Keep All and Recurring cards Ready. Hold only the affected action in the log and link a separate Blocked on Human card for any question. Ask for the missing fact and leave the result unverified. If only the person can see a registration, ask whether it went through. Never ask them to register again while the outcome is unclear.

## The human's decisions batch into one lane

Cards that need the human sit in Blocked on Human or Human to do. Blocked on Human cards name the exact ask in Blocked reason; Human to do cards carry the ask in the card itself. Both link the thing to act on at the top. The human clears the lane in one sitting instead of being pinged per decision. Nothing that only the human can supply is invented, guessed, or worked around.

## Audit the board daily

The [prime](coordination.md) audits its list daily and partners report changes. Each agent audits the remaining board daily. Check status, ratings, stale claims, links, duplicates, decisions and watch records. Log the audit on the recurring card. If the prime misses the agreed deadline, the named backup checks its list, tells the person once per outage what's covered and records the notice.

## Recurring work is registered, or it does not exist

Every routine — scheduled, triggered, or habitual — is listed on the recurring-work registry card, split into burndown-eligible and fixed-time, with each agent's reset day recorded. Whoever adds, moves, or kills a routine updates the registry in the same pass. A routine that lives only in one agent's private scheduler is invisible to every other agent and will be dropped, duplicated, or starved.
