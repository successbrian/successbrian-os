---
name: issue-ticket-lifecycle
description: Use when filing, triaging, or closing altair.issues tickets.
tags: [ticket, issue, governance, second-brain, postgres, trigger, sbos]
category: devops
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Issue / Trouble-Ticket Lifecycle

## What this is

`altair.issues` (in `ecosystem_central`) is the canonical trouble-ticket log.
Brian refers to it as "our trouble ticket log." This skill covers filing,
triaging, and closing tickets — plus the automatic lesson harvest that fires on
closure.

## Schema (verified live)

```sql
\d altair.issues
```

Key columns:
- `issue_id` varchar(20) — UNIQUE, human-facing, format `I-0NN` (e.g. `I-026`).
- `title`, `description`, `resolution` (text).
- `priority` — CHECK constrained to `T1`/`T2`/`T3`/`T4`.
- `status` — CHECK constrained to `open`/`in_progress`/`blocked_brian`/`resolved`/`closed`/`wont_fix` (default `open`).
- `owner`, `source_huddle`, `revenue_impact`, `tier_label`.
- `brian_decision_needed`, `brian_question`, `brian_answer`.
- `created_at`/`updated_at`/`resolved_at` (default `now()`).

Related: `altair.action_items` and `brian_decisions` FK-reference `issues.issue_id`.

## Filing a ticket

1. Find the next `issue_id` — `SELECT max(issue_id) FROM altair.issues;` and
   increment the numeric part (e.g. last `I-025` → next `I-026`). Do NOT guess.
2. Map severity to `priority`: revenue-blocking / money leaking = `T1`; broken
   infra = `T1`/`T2`; degraded-but-working = `T3`; cosmetic = `T4`.
3. Put the EVIDENCE in `description` — live numbers, log lines, exact counts.
   A ticket with a vague description is not actionable.
4. Write the INSERT with `BEGIN; ... COMMIT;` (or a `-f` SQL file) so a partial
   failure rolls back cleanly.

Example:
```sql
INSERT INTO altair.issues (issue_id, title, description, priority, status, owner)
VALUES ('I-026', 'X is broken', 'Evidence: ...', 'T1', 'open', 'Altair');
```

## Closing a ticket

When a ticket is fixed, `UPDATE ... SET status='resolved', resolution='<THE
LESSON>', resolved_at=now(), updated_at=now() WHERE issue_id=...;`.

**CRITICAL: put the actual learning in `resolution`, not "done".** The closure
trigger harvests `resolution` into the second brain — an empty resolution yields
no lesson, so the insight is lost. Write what you learned and what fixed it.

## Closure → second-brain lesson harvest (automatic)

A trigger (`trg_issue_closure_harvest`) fires `AFTER UPDATE` on `altair.issues`
and writes the resolution to `altair.second_brain` whenever a ticket transitions
INTO `resolved`/`closed`/`wont_fix`. Every closure path (manual psql,
fix-registry, future scripts) harvests automatically — no agent has to remember.

Harvested entry shape:
- `category='lesson'`, `confidence='high'`, `verification='ticket_resolution'`
- `source='ticket:<issue_id>'`, `topic='ticket-resolution-<issue_id>'`
- 90-day expiry, tags `{ticket, lesson, <issue_id>, <priority>}`
- One lesson per ticket (dedup-guarded).

Full trigger SQL + verification recipe + pitfalls: see
`references/closure-harvest-trigger.md`.

## Pitfalls

- **Never guess `issue_id`** — a wrong guess collides with the UNIQUE constraint
  mid-transaction. Read `max(issue_id)` first.
- **`priority` is T1-T4, not critical/high/medium/low.** Using the SBOS-goal
  priority vocabulary here violates the CHECK constraint and fails the INSERT.
- **`resolution` is the lesson.** Closing with `status='resolved'` but an empty
  `resolution` silently produces no second-brain entry (trigger skips empty).
- **Verifying the trigger via `psql -t -A`:** `prosrc` is multi-line; a naive
  `[0]` slice grabs only `DECLARE` and makes guard assertions falsely fail. Join
  all lines (`string_agg(prosrc, E'\n')`) before asserting.
- **`wont_fix` with no resolution → no lesson** (correct behavior, not a bug).
  If a `wont_fix` still carries a learnable reason, write it in `resolution`.
