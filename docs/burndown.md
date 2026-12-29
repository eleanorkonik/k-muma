# The burndown spends paid agent capacity before it expires

Keep the existing plan for each allowance when adding a prime. Record any switch to a [shared reserve](../skills/k-muma/references/capacity.md) in the registry with the person's agreement. Only the prime plans refills for its list. Give its workers just the [assigned batch prompt](../prompts/burndown-prompt.md#a-batch-assigned-by-the-prime). The wave targets and failure criteria below apply to standalone waves. They skip the prime's jobs and allowances, even during refills and fallback work.

## The problem the burndown solves

Agent subscriptions sell capacity in windows: a weekly allowance that resets on a fixed day, a shorter burst window inside it, a monthly plan. Capacity that is unused when the window resets is gone, and the money is already spent. Capacity overspent is worse: the work stops, or it spills into paid overage.

Most people use their agents reactively — a question here, a task there — and land at a small fraction of what they paid for. The burndown is the discipline that fixes that: it treats the board as a standing queue of real, pre-approved work, paces consumption against the reset clock, and burns the queue down whenever the pace falls behind, so each cycle lands near full without ever crossing the cap.

In the system this document ships with, the target landing is **about 97% of the weekly window at reset**. 100% is never crossed on purpose: the last few points are headroom for estimation error, for urgent work that arrives late in the cycle, and for the fact that usage meters are approximate. A cycle that lands at 58% because nobody was watching is a failed cycle, and it is reported as one.

## The glide path turns a reset date into a daily number

The glide is the expected usage at any moment if spending were perfectly even on the way to the landing target:

```
glide = target_landing x (elapsed time in cycle / total time in cycle)
```

Every pace report states the same five numbers, in the same order:

1. **Used** — the live meter reading, as a percentage of the window.
2. **Glide** — where usage should be by now, on the way to the target landing.
3. **Ahead / behind** — used minus glide, in points.
4. **Pace** — the recent burn rate, usually measured over the last 24 hours.
5. **Projected landing** — used + (pace x time remaining), the number that decides whether to burn or to cool off.

A worked example: a 7-day window, target landing 97%, so the glide slope is about 13.9 points per day. On day 3 the glide is about 42%. If the meter reads 30% and the recent pace is 8 points per day, the projection is 30 + (8 x 4 days remaining) = 62% — the cycle is 12 points behind glide and projecting far under the landing, so burn. If the meter reads 55% and the recent pace is running at the full glide slope of 13.9 points per day, the projection is 55 + (13.9 x 4) = about 111% — ahead, and projecting through the cap. Stop, no matter how much attractive work is sitting in the queue.

## The working target holds headroom until late in the cycle

Raw glide is not the number agents burn toward day to day. The **working target** sits below the glide — about 10 points under it — until late in the cycle (in our house, until the last evening before the final full day). The headroom exists for three reasons:

- The human's own interactive work is unpredictable, and it always outranks queue work.
- Meter readings lag and round; a burn sized to the exact glide can overshoot on stale numbers.
- Late-cycle surprises (a deadline, a broken site, a decision that unblocks six cards) deserve room.

Near the end of the cycle the headroom is released and waves size to the real gap, because unspent headroom at reset is just waste with extra steps.

## The pace guard checks the meters on a schedule

A small scheduled job — the **pace guard** — reads the usage meters several times a day and applies a fixed decision procedure. (Configuration example from the author's operation: a check roughly every few hours, plus a morning and evening report. The pattern is the schedule's existence, not its exact hours.) The procedure:

1. Read every meter the operation depends on: each agent platform's window, each sub-window, and any overage bucket.
2. Compute used, glide, working target, pace, and projected landing for each.
3. **If usage is at or above the working target, or the projection is at or above ~85%, launch nothing.** The 85% figure is a launch gate for the early and middle cycle: a cycle already projecting to land at 85% or better does not need a wave, and burning from ahead of glide is how cycles blow through the cap. Late in the cycle the gate gives way to the landing target itself: waves size to the remaining gap to ~97%, and the working target's headroom is released (see above). Report the numbers either way.
4. **If usage is behind the working target and the projection is low, launch a burn wave** sized to the gap (see below).
5. Report the verdict in one line: the numbers and what was launched, or the numbers and why nothing was.

The pace guard never spends a model prompt to check usage when a command, an API, or a status endpoint can read the meter. Checking the meter with the metered resource is a rookie error.

## Windows nest, and the longest binding window wins

Most platforms run at least two windows at once — for example a 5-hour burst window inside a weekly window. The short window is a **burst ceiling, never a budget**: it says how fast you may spend, not how much. The weekly window is the real budget, because spending the full short-window allowance every time it refills would consume the week several times over.

The pace guard therefore tracks every window, computes a sustainable rate for each (allowance remaining / time remaining), and routes work against the **most binding** one. When a platform's weekly window is ahead of its glide, that platform's agents sit out the burn even if their burst window is empty — the empty burst window is a trap, not an invitation.

Different agents also reset on different days. The recurring-work registry (a board card) records each agent's reset day, so a burn can route around a platform that resets tomorrow and toward one whose capacity would otherwise expire tonight.

## A burn wave pulls work from the board, in order

A burn wave is a batch of work launched to close a measured gap. Waves are sized to the gap — a wave that moves the meter one point against a forty-point gap is a failed wave, and the report says so. The wave pulls from the board, never from a hard-coded project list:

1. **Ready cards first**, in Priority order, for the agent the wave runs on.
2. **Cards are claimed before they are worked** — Claimed by, Claimed at, Status to In progress, and the synced card re-read before starting.
3. **Pseudo-ready cards are reclassified in the same pass.** A card that says Ready but is actually waiting on something gets its true status during the wave, not a shrug.
4. **Parallel sub-waves run where the work allows it**, each on its own card, or on its own git branch or worktree when the work is code. A branch is a separate checkout of the work, never two workers editing the same file at the same time.
5. **The wave reports the stop condition that fired** — target reached, queue exhausted, a rung of the fallback ladder exhausted, or a stop rule hit. "We did some work" is not a report; the numbers and the stop condition are the report.

## A dry queue triggers the fallback ladder, never a stop

The most common burn failure is a gated or empty queue treated as a reason to idle. A gated queue means the ladder, never a stop. The rungs, in order:

1. **Shared or cooperative work.** Capacity that would expire can serve a shared queue. One example, from the author's operation: a token co-op where several people's agents work each other's approved projects under strict rules (clean clones, tests before a pull request, never merging your own work, links logged). Any equivalent shared backlog serves the same purpose.
2. **Evergreen refill.** Standing work that is always useful and never urgent. Examples from the author's operation: reference material prepared a season ahead, contested questions researched to a verdict, link and graph repair in the knowledge base, index and metadata cleanup. Every operation has its own evergreen list; the registry card is where it lives.
3. **Prepared-ahead work.** Work whose final step is gated can still be drafted up to the gate: drafts, research dossiers, record-request letters, plans, and designs that will be pushable the moment the gate opens. Blocked at the last step means prepare everything before the last step, never idle.
4. **Standing project prep.** The next steps written on each project's own planning page, worked in the project's priority order.

A run that ends below target while any rung still has workable material is a **failed run**, and the report names the rungs checked. The only true stops are: the target landing is reached, the meter hits 100% or paid overage would begin (stop outright), the reset is close enough (under ~45 minutes) that a new wave cannot land cleanly, or the queue and every rung of the fallback ladder are genuinely exhausted, with each rung named in the report.

## Burn work respects the same board rules as all work

Burn waves are where boards go to die, because volume tempts agents to cut corners. The rules do not relax:

- Every state change lands on the card in the same pass: frontmatter, a dated log line, and the Summary updated when the ask changed.
- Results are verified before a card closes — the artifact opened, the page re-fetched, the count checked. A worker's say-so never closes anything.
- Work that needs the human becomes a Blocked on Human card with the exact decision named, batched with the other open decisions instead of dripped out one ping at a time.
- Frontier capacity is spent by tier: Low work never burns a frontier model, High work is never handed to a script to save money, and a wave that routes against the tiers has failed even if the meter moved.

## The pace guard is a pattern, and the adopter supplies the plumbing

This template ships the procedure, the math, and the prompt. It does not ship a scheduler, a meter reader, or a wave launcher, because those depend on the adopter's platforms: each subscription exposes its usage differently, and each agent runtime schedules differently. An adopter implements three small pieces against this document: a meter read that costs no model usage, a scheduled check that applies the decision procedure, and a way to hand the burndown prompt to an agent. Everything above the plumbing is platform-independent.

## The burndown prompt is generic and kanban-driven

The prompt that launches a wave names no projects. It points the agent at the board, states the gap it must close, and lets the queue decide what the work is. [prompts/burndown-prompt.md](../prompts/burndown-prompt.md) is the template we use: fill in the meter numbers and the target, and any agent on any platform can run it.

## Failure modes this process exists to prevent

- **The vacation failure.** The human is away, the queue gates on approvals nobody can give, and the cycle lands at half. The ladder exists for exactly this week: prepared-ahead and evergreen work need no one awake.
- **The false exhaustion report.** "Nothing to do" while Ready cards, evergreen work, and project prep all exist. The ladder makes the claim checkable: name the rungs.
- **The overshoot.** Enthusiastic waves from ahead of glide, or burst-window spending that eats the week. The working target and the binding-window rule exist for this.
- **The silent shortfall.** Reports that name the gap every day and never escalate the wave size. A report is not a burn; only launched work moves the meter.
- **The meter-reading tax.** Burning model prompts to ask the model how much model capacity is left. Meters are read by commands and endpoints, full stop.
