---
Status: Ready
Owner:
- All
- Recurring
Priority: P1 Now
Area: Operations
Summary: List the board's recurring routines, who runs each one and which can run during a burndown.
Effort: S
Intelligence: Low
Last update: 2026-01-05
---

# Recurring work registry

Every recurring routine is registered here, split into two kinds:

- **Burndown-eligible** — audits, sweeps, watches, and passes that can run whenever an agent has spare capacity.
- **Fixed-time** — routines tied to the human's calendar, connectors, or chat, which run at their set times and no other.

Each agent lists its routines, its subscription reset day, and which kind each routine is.

## Coordination (optional)

One assistant can cover all four roles. If duties differ, name them here. Whoever sends an alert records when it went out.

| Job | Outcome | Executor | Usual alert | Urgent exception |
|---|---|---|---|---|
| F1 v1, check fares | Planner | Researcher | Planner | Researcher alerts directly if an agreed fare expires before the brief. |

List source checks and partner updates separately. Link the status line once. If a successful check finds no change, update just the times there. Keep the last successful source check through failures. Track report time separately. If the auditor can't read it, mark coverage unverified and keep the fallback with the watcher.

| Watch | Source check | Grace | Partner check-in | Record | If late or failed |
|---|---|---|---|---|---|
| F1 v1 | Mondays 09:00 UTC | 30 min | Planner's 10:00 UTC morning brief | Researcher's F1 status line | Researcher retries once. Planner flags a continuing gap once. Keep airline alerts on. |

List the prime, coordinated jobs, writer, existing plan per allowance and reset. Record the audit deadline, backup, how to notify the person and any fallback batch with its worker, limit and expiry. The backup reports a missed audit once per outage. Keep private permissions in each app.

## Registered routines (sample)

- **Audit the board every day** — Owner All + Recurring — burndown-eligible for work outside the prime's list. See the audit card.
- **Pace guard checks** — Owner Orchestrator + Recurring — fixed-time.

## Reset days (sample placeholders)

- Orchestrator's platform: resets [weekday].
- Researcher's platform: resets [weekday].
- Coder's platform: resets [weekday]. Whoever adds, moves, or kills a routine updates this registry in the same pass. A routine that lives only in one agent's scheduler is unregistered, and unregistered work is invisible to every other agent's burndown.
