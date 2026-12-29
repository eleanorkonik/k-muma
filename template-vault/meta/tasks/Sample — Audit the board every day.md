---
Status: Ready
Owner:
- All
- Recurring
Priority: P1 Now
Area: Operations
Summary: Check daily for stale claims, wrong statuses and decisions that never reached their cards. The prime does this when designated.
Effort: M
Intelligence: Medium
Last update: 2026-01-05
---

# Audit the board every day

## The audit checks every open card

- Review **Needs verification** in AGENDA and run the board linter. Check flagged dates and sources before asking the human to act.
- Compare the latest report and successful source check in each watch's registered record with its deadline and grace period. Missing evidence means unknown coverage. Follow the failure plan. Set **Watch issue** on the card for a gap and clear it after a fresh success. An audit alone proves nothing about the source.
- Status matches reality.
- Owner, Priority, Summary, Effort, and Intelligence match the work.
- After 24 hours without progress, return ordinary claims to **Ready**. For a prime's jobs or anything risky to repeat, check the source first. Record completed work. Return unfinished work to Ready only when the worker has stopped and a retry is safe.
- If only the person can check or decide, use **Blocked on Human**. Use **Waiting** for other blockers. Fill in **Blocked reason**. Keep All and Recurring cards Ready. Hold only the affected action in the log and link a separate Blocked on Human card for any question.
- Blocked reason names a real blocker and a real holder.
- Links, commits, and live pages the card cites still check out.
- Decisions the human made in chat are swept into their cards the same day.

## Log

The prime logs one daily audit for its list. Others audit the rest. If the entry is missing at the agreed time, the named backup checks the list once and records any gaps. Tell the person once per outage which checks were missed and what's covered. Check the log first to avoid a second notice. The card stays Ready.
