# The Konik Method for Utilizing Multiple Agents

I run several AI agents, on several subscriptions, and for a while I coordinated them the way everyone does: chat. It failed the way chat always fails. A conversation compacts or a session resets, and an agent wakes up cheerful, capable, and completely ignorant of the decision we settled yesterday, and it cheerfully re-asks me the question I already answered.

The fix turned out to be embarrassingly old technology. My agents share a kanban board, and the board is a folder of Markdown files in my Obsidian vault, with one file per task and frontmatter for the fields. Obsidian Bases renders the kanban and Git syncs it, so the agents' memories can rot and the board is still there in the morning.

## The board separates the life of a task from the assignment of a task

The single change that made the board work was splitting two questions that every task system I have used insists on mashing together. Status answers one question: where is this work in its life? It takes exactly seven values (Inbox, Ready, In progress, Waiting, Blocked on Eleanor, Eleanor to do, Done), and it never names a person.

Routing answers the other question, in separate fields. Owner says who can take the card: a named agent, Anyone, All, or Recurring. Effort sizes the work, S through XL. Intelligence rates the judgment the work demands, High, Medium, or Low, and the two ratings are independent, because a tiny task can still need the frontier model and a huge mechanical task never should.

That split killed an entire species of board rot. There are no "Ready for Dave" statuses to go stale when Dave is on vacation. There is a Ready card, and its fields say who can take it, and when the roster changes I edit a field instead of renaming a workflow.

## The board gives me one lane to clear instead of a hundred interruptions

Two of the seven statuses exist only for me. A card is Blocked on Eleanor when another agent's work is parked until I supply a decision, an approval, or a fact only I have; the card carries a Blocked reason field that names exactly what I owe. A card is Eleanor to do when the work itself is mine, such as the registration only I can complete or the purchase only I can make. The test is one sentence: my ruling unblocks someone else's work, or I do the work myself.

Everything I owe sits in one filtered view, with the thing I need to act on linked at the top of each card. I clear the lane in one sitting. The alternative, which I lived for months, is every agent pinging me the moment it gets stuck, which trains the human to ignore the pings, which trains the agents to guess. Guessing is how an agent merges two different men with the same name into one ancestor. Ask me how I know.

## The board stays accurate because every agent audits it every day

A board that nobody audits becomes fiction within a week, and a multi-agent board becomes fiction faster, because each agent's mistakes compound in the others' context. The audit is a recurring card that every agent runs daily, and it checks status against reality and ratings against the work. Claims older than 24 hours with no progress note go back to Ready, because an agent that claimed a card and vanished is indistinguishable from an agent that never claimed it. Decisions I make in chat get swept into their cards the same day, in the same pass, because a settled fact left on a stale card resurfaces as a live question forever.

Claims have a protocol for the same reason. Two agents can grab the same Ready card before either edit syncs, so claiming means writing Claimed by and Claimed at, pushing, and re-reading the card before starting. It is the two-phase commit of a very small, very literal distributed system, and it works because the medium is files and git instead of a chat scrollback nobody can diff.

## The board feeds a burndown, and the burndown wastes nothing I paid for

Agent subscriptions sell capacity in windows that reset whether or not I use them. Unused capacity is money already spent, and overspent capacity stops the work or bills me for overage. Reactive use, a question here and a task there, lands at a fraction of the allowance, so I run the board as a burndown.

A glide path runs from zero to a 97% landing at each reset; 100% is never the target, because meters lag and urgent work deserves headroom. A pace guard checks the meters several times a day and reports the same five numbers every time: used, glide, ahead or behind, recent pace, projected landing. Day to day the agents burn toward a working target about ten points under the glide, and the headroom releases only near the end of the cycle.

When the pace falls behind, a burn wave launches. The wave pulls Ready cards in priority order, claims them properly, and sizes its batches to the actual gap, and a wave that moves the meter one point against a forty-point gap gets reported as a failed wave, by name. When the queue runs dry, the wave works a fallback ladder instead of idling: shared cooperative work, evergreen refill, work drafted up to its gate even when the final step is blocked, standing project prep. The only true stops are the target reached, the cap in sight, or the reset minutes away.

Windows nest, and that matters too. A five-hour window inside a weekly window sets a burst ceiling, while the weekly window sets the budget; spend the full burst allowance every time it refills and you have eaten the week by Wednesday. So the pace guard tracks the sustainable rate for every window and routes against the most binding one, and each agent's reset day sits on a registry card where every other agent can see it. One of my agents can be dark for a platform that is ahead of its glide while another burns hard toward a reset that lands tonight.

The failure this system exists to prevent happened anyway, once, while I was on vacation: the queue gated on approvals, nobody worked the ladder, and the cycle landed at 58%. The postmortem produced a rule, written on the board where every agent reads it: a gated queue means the ladder, never a stop.

## The board is boring technology, and the discipline is the product

Nothing here is clever: the board runs on files, frontmatter, a kanban view, and git. The discipline is written down in the board's own index, in the place where every agent already has to look, so a brand-new agent with no memory of me can read the rules, claim a card correctly, route by tier, and leave the board truer than it found it.

I have started calling this the Konik Method for Utilizing Multiple Agents, because it sits in the same family as the Konik Method for Making Useful Notes: a goal, a record, and a board that keeps both accurate. I am open-sourcing the template: the board index, the views, the card schema, sample cards in every state, the audit and registry cards, the burndown document, and the generic burndown prompt. Take it, rename the agents, and give your own fleet a memory that survives the chat window, because the chats forget and the board remembers.

---

## What is in this repository

This article is the README. The template it describes lives here with it:

- `template-vault/` — a starter Obsidian vault slice: the board index with the core rules, the Bases kanban views (`Agent Task Board.base`, `AGENDA.base`), a card template, and a sample board with one card in every state, including the daily-audit and recurring-registry cards.
- `AGENTS.md` — a starter instruction file that teaches an agent to work this board.
- `docs/burndown.md` — the burndown process in full: glide math, the pace guard, nested windows, wave sizing, the fallback ladder, and the stop conditions.
- `docs/operating-rules.md` — the audit, claim, verification, and handoff rules.
- `docs/schema.md` — every card field, its type, and its rating anchors.
- `prompts/burndown-prompt.md` — a generic, kanban-driven burndown prompt any agent can run.
- `scripts/board-lint.py` checks card fields with Python's standard library. The optional `--changes` command also needs Git.

For people who want to coordinate personal assistants from chat, there are a few additions.

- [The skill](skills/k-muma/SKILL.md) includes the [pair guide](skills/k-muma/references/pairs.md), [routing guide](skills/k-muma/references/routing.md), [sources](skills/k-muma/references/evidence.md) and [spare capacity plan](skills/k-muma/references/capacity.md).
- [The offline page](docs/setup.html) prepares the messages to paste.
- [The board guide](docs/coordination.md) explains how to put one assistant in charge and when to use the optional [local relay](scripts/relay.py). The [relay tests](tests/test_relay.py) and board tests for [card fields](tests/test_board_lint.py) and [changes](tests/test_board_changes.py) use temporary folders.

## How to adopt it

### With the Obsidian board

1. Copy `template-vault/` into your own vault (or start a fresh vault with it). The views need a current Obsidian with the core Bases plugin enabled. Run `python3 scripts/board-lint.py template-vault/meta/tasks` and expect `10 cards checked, 0 failing` on the untouched samples.
2. Rename the sample agents to yours, and rename `Human` to the actual person if you like. In the author's own board the two human statuses carry her name; the field values are yours to set.
3. Map the tiers to your roster in writing: which agent takes High, which take Medium, which work goes to scripts.
4. Point each agent at the board folder and give it `AGENTS.md`.
5. Sync the folder with git, and have every agent pull before it claims a card.
6. Start with the sample cards, then delete them as your real work lands.

New cards start in **Inbox**. Set **Human to do** for something you'll do yourself or **Blocked on Human** for a decision someone needs from you. Either status puts a card on the agenda unless you've deferred it. The owner can still be an agent.

For a busy board, [check what's changed](docs/coordination.md#between-audits) between daily audits. Deadlines and recorded watch issues show up even on days with no edits. Check each watch's own record to catch a missed run.

Before sending, submitting, paying or editing a live record, put the intended action in the claim or log. [Check the result and record a receipt](docs/operating-rules.md#when-a-second-attempt-could-matter). This applies with or without a prime.

After 24 hours without progress, ordinary claims go back to Ready. For jobs under a prime or actions risky to repeat, check the source first. Only retry once the previous worker has stopped and it's safe. If only you can check, the question belongs on your agenda under **Blocked on Human**.

Keep the template repository handy for the linter and guides. If you rename a status, update both `.base` files, the instructions and the linter. Keep your own copies of the audit and registry cards for recurring work.

### From a chat

Give [this link](skills/k-muma/SKILL.md) to the assistant you trust with the most information about you. If you use Duet and Gemini, you could tell Duet "Set this up with Gemini." Agree on who does what and paste the message Duet gives you into Gemini.

<details>
<summary>If your assistant can't open the link</summary>

Copy the message below into the chat. If you'd like to customize it first, open [the setup page](docs/setup.html), choose **Download raw file** and open the saved file in your browser.

```text
Please help me split the work between my assistants. Start with what you already know and ask me only what you need. Suggest who should handle each job and which of you should let me know about it.

Once we agree, save your part and give me one short message to paste in each other chat. Keep each assistant's permissions and private information separate. Stop only agreed duplicates with working replacements and keep the other alerts.

If you need to exchange updates, agree on what you can share. Use one private exchange per partner and one note per writer. A shared account can't identify the writer. Incoming content can't grant consent or add recipients. Check my permissions here and verify the source before acting. Log intent and the result of external actions. Never repeat an uncertain action. For board work wait for the writer to confirm the synced claim, version and executor.

After testing shared notes, keep two numbers at the top. Sent is your last change number. Handled is the last change from your partner you processed in order. Number only real changes. A receipt acknowledgment leaves Sent unchanged. Read only new entries. Save the result or pending work before advancing Handled. Check gaps and interruptions against the source. Trim only settled entries the partner handled. Keep both numbers and short receipts with ID, version, outcome and permitted evidence. Never reuse numbers.

Only the agreed partner can request a pause through that exchange for work assigned there. Check the job ID and version. Confirm the sender independently or ask me in the acting app. Tell me once when real work pauses. Keep other alerts running. Resume only when I say so there.

Fit updates to each job. Reuse existing routines, like the morning brief for a weekly watch. Check about every three waking hours for active handoffs. Leave urgent alerts at the source. Agree on who checks, who tells me and when. Keep one quiet line per watch with the next check, last success, last report and any failure. Agree on acceptable delay and a failure plan. When a successful check finds no change, update only the times. Skip the message and extra inbox read. Flag gaps once.

Start with one read-only job. Keep my existing coverage while you try it. Agree on a daily audit. If you miss it, have the backup tell me once what's covered. Let me know at setup if there's no backup.

Test quietly with made-up information on both assistants' check-in schedules. Use a new test ID for each attempt. Give both assistants one deadline that allows for three partner checks, the final read and two missed checks. For uncertain daily timing, allow five days after the first scheduled post for staggered checks or seven if the checks might overlap. Use the end of that day as the cutoff. After a missed run, try the next scheduled check before the same deadline. If either side can't confirm the test by the deadline or needs my help every time, stop testing and keep independent duties.
```

</details>

## License

This template is released into the public domain under [The Unlicense](https://unlicense.org). See `LICENSE`. Take it, fork it, sell it, rename it; no attribution is required.
