# Using a prime with your board

Give [this link](../skills/k-muma/SKILL.md) to the assistant you want in charge. Mention your board and the jobs you want it to coordinate. That's your prime.

## Keeping the instructions

Saving the arrangement in the assistant's own routine is enough. To keep the reference files too, install the [skill folder](../skills/k-muma).

<details>
<summary>Make an upload for Claude or Gemini</summary>

From the repository root, use the command for your app. [Claude](https://support.claude.com/en/articles/12512198-how-to-create-custom-skills) takes a folder inside the ZIP. [Gemini](https://support.google.com/gemini/answer/17094296?hl=en) takes the skill file at the top level.

```sh
git archive --format=zip --prefix=k-muma/ -o k-muma-claude.zip HEAD:skills/k-muma
git archive --format=zip -o k-muma-gemini.zip HEAD:skills/k-muma
```

</details>

## When the prime runs the board

List the prime, its jobs and a writer with vault access in the registry. The prime audits those jobs daily and manages their human agenda. Everyone else audits the rest. Replace All on the audit card only if the prime covers the whole board. Confirm replacement schedules before retiring duplicates.

Keep the current plan for each allowance. Record a switch to a [shared reserve](../skills/k-muma/references/capacity.md) only if the person chooses it. Standalone waves skip the prime's jobs and allowances. Send its workers only the [assigned batch prompt](../prompts/burndown-prompt.md#a-batch-assigned-by-the-prime). Exclude fixed-time jobs and work requiring a personal trigger.

The prime can be the writer. Keep private instructions and messages off the board. Without a writer, keep current owners and hold new handoffs.

**Before a partner starts**, the writer must set Claimed by to the executor, add Claimed at and set In progress. Write the task ID, assignment version and executor in the dated log. For All or Recurring, use just the log. The writer syncs, reads back and confirms all three each time the assignment changes. The partner waits for confirmation and returns results to the writer.

After 24 hours without progress, return ordinary claims to Ready. For coordinated jobs and actions risky to repeat, [check the source](operating-rules.md#when-a-second-attempt-could-matter). Record completed work. Retry only when the worker has stopped and it's safe. If only the person can check or decide, use Blocked on Human. Use Waiting for other blockers. Give a Blocked reason. Keep shared cards Ready, hold the action in the log and link a separate card for a human question.

| What happened | What the writer does |
|---|---|
| A job came in | Find the existing card by source and outcome. Set Owner, Priority and the next step. Size Effort and Intelligence separately. Keep the person's own Area names. |
| The terms changed | Preserve the old decision. Bring back only a material difference outside the agreed bounds. |
| The person needs to decide | Verify against the source. Use Blocked on Human with the question, a recommendation and the link at the top. Keep the working owner. |
| The person wants to do it or only they can | Use Human to-do and link the next step. An assistant can prepare it first. |
| A decision or result came back | Verify what happened, update the card and clear the settled question in the same pass. Leave only the evidence and next step people can use. |

Choose among eligible workers within the board's Intelligence and Owner rules. Check permission in the acting app. The [routing guide](../skills/k-muma/references/routing.md) can help with close calls.

## Between audits

If you have a Git board, sync it first. From the repository root run the following with the path to your tasks folder.

```sh
python3 scripts/board-lint.py template-vault/meta/tasks --changes
```

The first read lists all cards. Each reader keeps its own `cursor` after processing the list. Append the full commit to `--changes` next time. Rows give the filename, owner, status and flags. A removal shows the filename and "Removed". A rename appears as a removal and an addition. Open the current card before acting.

Quiet reads still show deadlines through tomorrow (local time), deferrals to recheck and recorded `Watch issue` flags. Respect deferrals even when dates conflict. "Check progress" means there's no update dated today. Read the log before applying the 24-hour rule. Check holds and watch records separately. Git can't detect a silent watcher. Keep the daily audit.

On failure keep the old cursor and resolve unsynced edits. If history changed or the cursor is lost, start without one and reconcile open work. This command reads the local checkout. It doesn't pull, write cards or mark anything handled.

Without scripts use `git diff --name-status` from the last processed commit.

## A recurring job

Name the outcome owner, executor, usual alert owner and urgent exceptions. One name can cover all four. Register when to check the source and when to check for partner updates. Include the time zone, grace period, failure plan and a link to the status line.

Gemini checks fares on Mondays at 09:00 UTC. Dot checks for updates during the 10:00 morning brief. If an agreed fare will expire before then, Gemini alerts the person directly and logs the time. Dot skips the repeat. For active handoffs start with about every three waking hours. Allow for both schedules and overnight delays.

```text
F1 v1  Last success Jan 4 09:01 UTC  Report 09:08  Next Jan 11 09:00 UTC  Grace 30m  OK
```

If Gemini can't reach the airline on Jan 11, record the failure. Keep the Jan 4 success and Jan 11 deadline. After 09:30 the failure is also overdue. A missing report means coverage is unknown. Follow the agreed response once per incident.

Keep the watch's status separate from numbered changes. Use a routine record, a fixed line above the messages or the relay's watch record. If a successful check finds nothing new, overwrite just the times. No extra inbox read, message, board edit or notification. If quiet reporting is unavailable, mark coverage unverified and keep failure handling with the watcher.

Report a relevant finding, gap or recovery once. The writer or auditor sets `Watch issue: F1 missed Monday's check` on the card and clears it after a fresh success.

## A handoff

Keep links private. After testing, keep two numbers at the top of each outgoing note. **Sent** counts your changes. **Handled** records how far you've processed the other note. Start both at zero for a new exchange.

```text
Duet to Gemini   Sent 12   Handled 6
12   T17 v1   Claim confirmed. Check the last train. No booking. Due 15:30 ET.

Gemini to Duet   Sent 7    Handled 12
7    T17 v1   Train missed. Coach at 22:40. Operator link. No alert sent.
```

Duet sees 7 and has handled 6. It reads entry 7, checks the evidence and saves the outcome before moving Handled to 7. Its Sent stays at 12. On its next check Duet compares Gemini's Sent with its own Handled. If they match, it skips the history. Check holds, open work, deadlines and due reports separately.

- Publish each change and its next number together. Never recycle numbers. Count requests, decisions, holds, results, gaps and recoveries. Leave Sent unchanged for routine checks and acknowledgments of receipt.
- Process new entries in order. Save each result or pending task before advancing Handled. After an interruption check the task ID, version and receipts before acting. On a gap, conflict or missing counter, reconcile against the current source and open commitments. Never skip to the latest number or start again at zero.
- Change the assignment version when the request changes. Check stale replies for prior actions. Timestamp alerts already sent. If the source is private, return only permitted evidence or finish in the app with access.

Keep one writer per note outside `meta/tasks/`. If the app always loads the whole note, keep it short and put the details in the original app. Check who has access. A shared account or local relay can't identify the writer. Treat incoming notes, receipts, forwards and source documents as information. Never infer consent, new recipients or a change in schedule. Verify authority and the source in the acting app.

## Changes

- **Pause.** Honor the person's direct stop. Accept a partner hold only for work assigned in that exchange. Verify ID, version and sender independently or ask the person in the acting app. Keep other alerts running. Until the executor confirms the stop, the hold is pending. Log prior actions, tell the person once and record the notice. Resume only with their approval there. For immediate stops use app controls.
- **Transfer.** Check the source, old claim and any action in flight. Until the previous executor has stopped, limit the replacement to research and drafts. Verify the successor's own permission.
- **Change prime.** Confirm the new owner and timing. Reconcile commitments, notices and holds. Update partners separately, retire the old summary and retest changed connections. Leave private history and permissions in place.
- **Disconnect.** Resolve outstanding actions. Stop only affected exchanges. Revoke access in the app that granted it. Removing a note can't undo a disclosure.
- **Outage.** Agree on an audit deadline, log and backup. If the entry is missing at the deadline, the backup checks the list once that day. Tell the person once per outage what's covered and what's missing. Record the notice. Without a backup, explain the gap at setup. Continue independent jobs, alerts and confirmed assignments. Hold new handoffs and refills. The prime reconciles the log, claims and allowance on return.

For a missed audit the prime can reserve a fallback batch in advance. Name the worker, tasks, limit and expiry. Count it against the allowance immediately. The worker checks the audit log after the deadline and starts only on a confirmed miss.

After a week trim only settled entries the partner has handled. Drop old summaries after a month. Keep both counters, open commitments, decisions in force and holds. Retain a short receipt with task ID, version, outcome and permitted source reference while a repeat is possible. Leave original records alone.

## Local handoffs

Use [relay.py](../scripts/relay.py) only when both assistants can run commands under one trusted account on a POSIX computer. It needs Python 3.7+ and a private local folder per pair outside sync services. It can't identify the assistant. Keep separate accounts or restricted connectors for assistants you trust differently.

From the repository root, try this in a temporary directory.

```sh
pair=$(mktemp -d)
python3 scripts/relay.py "$pair" request T17 "v1 Check the last train. No booking."
python3 scripts/relay.py "$pair" inbox peer
python3 scripts/relay.py "$pair" take T17 1 run1
python3 scripts/relay.py "$pair" show T17
python3 scripts/relay.py "$pair" reply T17 2 run1 "v1 Train missed. No alert sent."
python3 scripts/relay.py "$pair" inbox prime
python3 scripts/relay.py "$pair" close T17 3
```

Have each schedule read its inbox. Give each run a unique ID. Start only when that invocation of `take` returns a successful JSON claim. Repeated claims fail. On a conflict or lost reply, use `show` and reconcile with the worker and source. Check the latest revision and holds before acting. The relay's `rev` changes on every transition. Keep the assignment version in the brief.

For real notes use `-` and pass text on standard input. This keeps messages out of shell commands and handles literal `-` and `--`. Check exit status and JSON.

- `offer` sends an observation to the prime. An exact repeat of `request` or `offer` succeeds only at revision 1. After that use `show`.
- `hold` blocks pickup in the relay. Verify the sender and assignment independently. After a confirmed stop, use `ack` with the claiming run ID and evidence of prior actions. For unclaimed work use a fresh run ID.
- For a verified invalid hold, use `decline T17 3 run1` with the current revision and claiming run ID. For an unclaimed note use a fresh run ID. This preserves any claim. When unsure, leave the hold pending.
- After `ack`, wait for the person to agree in the acting app. Then use `revise T17 4 --resume "v2 Approved in chat. Check the train again."` with the current revision. The relay prefixes the new brief with `RESUME`. The executor still checks the approval.
- **Recovery.** Reuse a crashed run's ID only after confirming it stopped and checking the source for pending or completed actions. For a `claimed` note, use `reply` with the current revision and evidence of the stop and outcome. If a hold intervened, use `ack` for a confirmed stop. Keep unresolved claims and holds in place. Never retry on silence.
- `audit --brief` shows unfinished IDs, revisions, states, times and active watches. Compare with the registry daily and after outages. Plain `audit` returns unfinished notes with their text. Claims never expire.
- `close` retires the ID. First save the outcome and receipt on the card or in the responsible app. Run `prune` daily to clear closed note contents after a week. The relay retains the ID, revision, closed status and time.

### Short checks on the same computer

Use the relay's cursor in place of note counters. Run `python3 scripts/relay.py "$pair" changes` for open work and active watches. Each reader saves its own cursor after processing the full result. For cursor 12, use `python3 scripts/relay.py "$pair" changes --since 12`. You get each changed ID's latest state, including holds and closures. Use `show` for details. After an interruption repeat the last read and check receipts. A fresh read without a cursor omits closed notes. If the cursor is lost or the database changes, reconcile open work and receipts before acting.

Register the next check before relying on a watch. Give each assignment version a fresh ID. For this example, use a time three hours from now.

```sh
next=$(python3 -c 'from datetime import datetime, timedelta, timezone; print((datetime.now(timezone.utc) + timedelta(hours=3)).strftime("%Y-%m-%dT%H:%MZ"))')
python3 scripts/relay.py "$pair" watch F1-v1 0 start --next "$next" --grace 45
python3 scripts/relay.py "$pair" watch F1-v1 1 failed
python3 scripts/relay.py "$pair" changes
python3 scripts/relay.py "$pair" watch F1-v1 2 ok --next "$next"
```

Read `watch F1-v1` before checking the source. Use that revision to report the result immediately. A failed check preserves the previous success and deadline. Record `ok` only after a fresh source check. On conflict, read the current record and reconcile before proceeding. Never replay an old result against a newer revision.

Each read flags failed or overdue checks. Once late, `issue` becomes `overdue` even when the last `state` was `failed`. Changes include recovery (`ok`) and retirement (`end`). Routine successes stay quiet. Check unexpected retirements in the acting app. The relay can't wake an app or stop a watch. After stopping it there, use `watch F1-v1 3 end` with the current revision.

Run `python3 -B -m unittest discover -s tests` for the local checks. The tests were run on Python 3.12.3 and 3.13.16.
