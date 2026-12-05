# Honest Autonomous Goal-Progression Worker

Class-level pattern for a cron/periodic worker that advances `public.goals.progress_pct`
**only with verified, honest signals** — never fakes progress. Built and verified live
against `ecosystem_central` (2026-09-15, `scripts/goal_progression.py`). ~1800 goals, most
idle at `progress_pct = 0`.

## Core honesty rules (non-negotiable)

1. **Only advance goals still at `progress_pct = 0`.** A goal with ANY non-zero progress
   reflects prior human/agent judgment — a plain script must NEVER override it (don't inflate
   a thoughtful 83% to 95% from a crude task count).
2. **Monotonic only.** Bump up only; guard with `WHERE COALESCE(progress_pct,0) < new_pct`.
   Never decrease; idempotent (re-run changes nothing once reality is reflected).
3. **Cap task-derived progress below 100.** "All tracked tasks done" ≠ "goal formally
   verified complete." Reflect **95%** max for the task path; the final close is agent/Brian
   judgment. (100% while `status='active'` is a misleading overstatement.)
4. **Never touch `status`/`title`/`description`/`priority`/`notes`.** Only `progress_pct` +
   `updated_at`. Autonomy boundary: Brian controls goal state, the worker only reflects work.
5. **Log every advancement** to `altair.scratchpad` (category `goal_progression`, `note` JSONB
   with goal_id, old/new pct, basis, and the raw per-item evidence).

## Two verified automatable paths

* **Metric-driven** (gold standard — real measurement): if a goal has `goal_metrics` rows with
  a runnable `measurement_query`, actually execute the query (read-only) against its
  `measurement_db`, write real `current_value` + `attainment_pct` + `status='measured'` +
  `last_measured` back to `goal_metrics`, then reflect the average attainment into the goal.
  Validate the query: single `SELECT`, no `;`, no DML/DDL keywords; run on a read-only session
  with a statement timeout.
* **Task-completion** (reconcile, not "new work"): reflect **95%** ONLY when the ENTIRE
  non-cancelled task list is `done` — `done_count >= 2 AND done_count == (non-cancelled
  count)` (i.e. zero `active`/`pending` left). Do NOT reflect partial completion (e.g. 2/5
  done with 3 still active) — that's "in flight", skip as "needs agent judgment".

## Skip honestly (log reason, don't fake)

* Partial/in-flight tasks, single-task goals, zero-task goals → "needs agent judgment".
* Duplicate-title goals → see dedup-guard pitfall below (can't update at all).
* Already >0% → "not auto-overriding".

## Selection: rank "advanceable now" first (prevents starvation)

Naive `priority DESC, progress ASC, id ASC` ordering lets ~112 non-automatable critical goals
(alert goals, dupes) permanently starve the 42+ high goals the worker *can* advance. Fix:
order by an `advanceable` CASE first (automatable AND `progress_pct = 0` AND no duplicate
title), THEN priority (critical < high), THEN progress asc, THEN id. This keeps the worker
making continuous progress across both priority bands.

```sql
-- "advanceable" = metric-goal OR (all tasks done) , AND idle at 0, AND unique title
CASE WHEN
  (EXISTS (SELECT 1 FROM goal_metrics m WHERE m.goal_id = g.id AND btrim(m.measurement_query) <> '')
   OR ((SELECT count(*) FROM sbostasks t WHERE t.goal_id=g.id AND t.status='done') >= 2
       AND (SELECT count(*) FROM sbostasks t WHERE t.goal_id=g.id AND t.status<>'cancelled')
         = (SELECT count(*) FROM sbostasks t WHERE t.goal_id=g.id AND t.status='done')))
  AND COALESCE(g.progress_pct,0) = 0
  AND NOT EXISTS (SELECT 1 FROM goals g2 WHERE lower(g2.title)=lower(g.title) AND g2.id<>g.id)
THEN 0 ELSE 1 END
```

## Pitfalls hit live

* **`goal_dedup_guard` trigger blocks ANY UPDATE on a duplicate-title goal.** It is
  `BEFORE INSERT OR UPDATE` and re-runs the exact case-insensitive title match on every
  update — so even `UPDATE goals SET progress_pct=95` raises
  `DUPLICATE GOAL "…" already exists as id N` when another goal shares the title. ~112+
  such goals exist (e.g. `CEO Alert: Goal Debt` ×14, `Enrichment alignment:
  enrichment-specialist <-> X` ×many). Pre-check
  `SELECT 1 FROM goals WHERE lower(title)=lower(%s) AND id<>%s` and skip; and wrap every
  per-goal write in try/except + `conn.rollback()` so one bad row can't crash the batch.
* **`RealDictRow` is dict-keyed, not tuple-keyed.** With `RealDictCursor`,
  `row[0]` raises `KeyError: 0`. Grab a scalar with `next(iter(row.values()))` or
  `row["colname"]`. (Metric queries return `count(*)` → column name is `count`.)
* **Per-goal commit + rollback.** Each goal commits independently; a mid-run exception only
  loses the current goal (already-committed ones are safe), but only if you rollback before
  continuing on the same connection.

## Verification recipe (ad-hoc, read-only)

`python3 -m py_compile` → run `--dry-run` (exit 0, prints "summary:") → confirm idempotency
("0 advanced" on re-run means the worker is caught up) → spot-check final `progress_pct`
values + `status` still `active` + "no mass-update" (count of goals with recent `updated_at`
is small). Script ships with `--top N`, `--dry-run`, `--goal ID` flags; cron suggestion is
every 30 min (write the crontab line to a `.cron` file, do NOT auto-register).
