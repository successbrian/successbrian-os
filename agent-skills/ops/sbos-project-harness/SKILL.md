---
name: sbos-project-harness
description: "Run and troubleshoot the SBOS Project Harness (4x/day gates)"
version: 1.2.0
author: Altair / SuccessBrianOS
category: ops
tags: [sbos, project-management, gates, harness, planning]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# SBOS Project Harness Operations

Use when running, interpreting, or troubleshooting the SBOS Project Harness.

## What It Does

The harness (`~/.hermes/scripts/project_harness/harness.py`) runs 4x/day via cron. It:
1. Checks SBOS health (stale critical tasks + systemd failures)
2. Refreshes all 33 money_flow_gates
3. Finds planning-stage projects to advance or escalate
4. Checks stream gates for each project
5. Finds stalled projects (7d no tasks)
6. Creates phase sub-projects for passing streams
7. Pushes report to AnythingLLM workspace 14 + writes HARNESS_STATUS.md

## Running the Harness

```bash
python3 ~/.hermes/scripts/project_harness/harness.py 2>&1
```

Runtime ~1 minute. Exit 0 even on FAIL (warnings printed, not errors).

### Cron Mode Constraints
The harness runs as a cron job by default. In cron context, **`execute_code` is unavailable** — subprocess calls are blocked because cron runs without user approval. All diagnostic queries must use `terminal` with direct `psql`:
```bash
psql -h /var/run/postgresql -U successbrian -d ecosystem_central -c "SELECT ..."
```
Do NOT attempt `execute_code` for any harness diagnostic in cron context. Use `terminal` + `psql` for all DB queries and Python execution. See `references/cron-mode-constraints.md` for details.

## Interpreting Output

| Metric | Healthy | Warning |
|--------|---------|---------|
| SBOS health | PASS | FAIL — check stale critical tasks |
| Gates passed/total | High % | 3/33 means revenue pipeline dead |
| Planning projects | N (varies) | 0 means pipeline gap |
| Stalled projects | 0 | >0 means orphaned projects |
| Actions taken | N | 0 with FAIL = systemic blockers |

### Key Diagnostic Pattern
When harness reports **0 planning projects AND 0 actions with SBOS health FAIL**, the system has systemic blockers — not a pipeline gap. Check (in order):

1. **Schema drift check FIRST** — Run both `SELECT COUNT(*) FROM tasks` AND `SELECT COUNT(*) FROM canonical_tasks` for stale critical tasks. If they differ, the health check is undercounting. See Failure Mode #0 above.
2. Stale critical tasks: `SELECT COUNT(*) FROM tasks WHERE priority='critical' AND status IN ('pending','in_progress') AND created_at < NOW() - INTERVAL '48 hours'` on **ecosystem_central**
3. Project status distribution: `SELECT status, count(*) FROM projects GROUP BY status` on **ecosystem_central**
4. Gate snapshot: `SELECT gate_key, status, current_value, threshold FROM money_flow_gates` on **ecosystem_central**

## Common Failure Modes

### 1. AnythingLLM push fails: "no such table: workspace_documents"

**Root cause**: `/home/successbrian/anything-llm/storage/anythingllm.db` is 0 bytes (empty/uninitialized). The workspace_documents table never got created.

**Check**: `ls -la /home/successbrian/anything-llm/storage/anythingllm.db` — if size is 0, DB is uninitialized.

**Impact**: Harness still writes HARNESS_STATUS.md and JSON report to disk, but AnythingLLM push is silently skipped (warn-only).

**Fix**: Initialize AnythingLLM DB (run workspace setup or re-sync documents).

### 2. SBOS health gate OPEN (stale critical tasks)

**Root cause**: Critical tasks pending/in_progress for >48h. Usually from incident waves.

**Check**: Query tasks table on ecosystem_central — see reference file for the diagnostic query and triage list.

**Fix**: Triage top 5 oldest stale tasks first. Many are dead-letter candidates for closure.

### 3. Zero planning projects

**Root cause**: All projects have moved past planning stage (active/pending/completed) or none exist.

**Check**: `SELECT status, count(*) FROM projects GROUP BY status` on **ecosystem_central**.

**Fix**: Not necessarily a failure — review project distribution. If most are "active" but stuck, consider re-planning oldest ones.

**⚠️ COLLAPSE vs GAP**: If planning projects DROP from a non-zero count to zero across consecutive runs (e.g., 34→0), this is worse than a static zero — it's a pipeline collapse happening alongside stagnation. The system was creating projects before and stopped. Escalate immediately with the count change context. Static zero (same count across many runs) is a gap; dropping to zero is a collapse. See references/harness-collapse-check.md.

### 4. Schema drift: tasks vs canonical_tasks

**Root cause**: `check_sbos_health()` reads stale critical tasks from the `tasks` table (ecosystem_central), but `create_task()` writes new tasks to `canonical_tasks`. These are different tables.

**Impact**: The stale-task health check NEVER sees newly created tasks. A harness run can create 10 new tasks and still report the same stale count. This masks real progress and can cause false stagnation declarations.

**⚠️ CONFIRMED ACTIVE (verified 2026-09-18 through 2026-09-19)**: tasks table shows 32-34 stale critical tasks (fluctuates — tasks completing and new ones being created), canonical_tasks consistently 0. The drift is real and live — harness health checks undercount by 32-34+ tasks. Counts are dynamic, not static — verify live before citing. Any stagnation declaration based solely on `tasks` table may be overstating stagnation (or underreporting new task creation).

**Check**: Run both `SELECT COUNT(*) FROM tasks WHERE priority='critical' AND status IN ('pending','in_progress') AND created_at < NOW() - INTERVAL '48 hours'` AND `SELECT COUNT(*) FROM canonical_tasks WHERE priority='critical' AND status IN ('pending','in_progress') AND created_at < NOW() - INTERVAL '48 hours'` — compare counts.

**Fix**: Brian must decide: query `canonical_tasks` too in the health check, or accept `tasks` as canonical. Until decided, treat FAIL+stagnation declarations with skepticism — actual new tasks may be invisible to the check. Do NOT assume either is correct without Brian's confirmation.

### 5. Stagnation — identical results across consecutive runs

**Root cause**: When 2+ consecutive harness runs produce identical key metrics (same SBOS health FAIL, same stale task count, same gates passed, same planning project count, same actions taken), individual task fixes are not happening organically. The system has a systemic organizational blocker — not a technical one that will self-resolve.

**Detection**: Compare current run results against the previous run. If ALL of these are unchanged: stale critical task count, gates passed/total, planning project count, actions taken — it's stagnation. See `references/harness-stagnation-check.md` for the comparison query. **Also check `references/harness-collapse-check.md`** — if planning project count DROPPED (not just static), it's a collapse, which is worse than stagnation and needs escalation even if other metrics haven't fully stabilized.

**Check**: Pull the last two HARNESS_STATUS.md entries from `/home/agents/workspace/plans/HARNESS_STATUS.md` and diff the key metrics. Also check `public.second_brain` for the previous run's write-back.

**Impact**: Stagnation means Brian's priorities are not being executed. The stale tasks are likely blocked on decisions Brian needs to make (funds, authorization, scope) or on dependencies that require his go-ahead. The harness cannot unblock these alone.

**Fix**: Do NOT keep re-running the harness hoping for progress. Escalate to Brian with a specific prioritization ask: which of the N stale critical tasks should be tackled first, and what decision/action Brian needs to take each. Present top 5 oldest with the specific blocker for each. See Triage Protocol step 5 for the write-back format.

## Output Files

| File | Purpose |
|------|------|
| `/home/agents/workspace/plans/HARNESS_STATUS.md` | Plan doc (appended each run) — **GROWS UNBOUNDED** (10125+ lines as of Sep 18). No rotation or pruning in current code. Monitor file size; archive old entries if unwieldy. |
| `/home/successbrian/anything-llm/storage/documents/custom-documents/project-harness-YYYYMMDD-HHMMSS.json` | JSON report |
| `money_flow_gates` table | Gate data on ecosystem_central |
| `scripts/verify-escalation-readiness.sh` | One-shot escalation readiness check — runs all diagnostic queries (stale tasks, schema drift, project status, gates, AnythingLLM DB) in a single invocation. Run when harness reports FAIL to confirm escalation criteria. |

## Triage Protocol (when harness reports FAIL)

1. Check SBOS health gate — stale critical tasks are #1 blocker
2. Check AnythingLLM DB file size — empty DB masks real push status
3. Check gate distribution — all zeros means revenue pipeline dead
4. Check planning project count — zero means pipeline gap or full transition
5. **Check for collapse** — did planning projects DROP from N→0? If yes, escalate immediately with count change context. See `references/harness-collapse-check.md`.
6. **If FAIL + 0 actions + 0 planning: ESCALATE** — see Complete FAIL Escalation Protocol above. Do NOT continue diagnosing.
7. Write findings to second_brain with tags: harness, sbos-health, triage

## Complete FAIL Escalation Protocol

When harness reports **SBOS health FAIL + 0 actions + 0 planning projects**: STOP autonomous diagnosis. The system needs Brian's decision, not more querying.

### Steps (in order)
1. Run the 3 diagnostic queries in `references/harness-diagnostic-queries.md` (or use `scripts/verify-escalation-readiness.sh` for a one-shot combined check)
2. Write findings to `public.second_brain` — use schema in `references/escalation-writeback-schemas.md` (columns: topic, category, content, tags as text[], session_id — NOT title/note)
3. Write escalation to `public.knowledge_bridge` — uses `source_agent`/`target_agent` columns, passes `target_agent='all'`. No tags column — embed tags in JSON message. See schema reference.
4. Write to `public.agent_dreams` — uses `agent`/`training_topic`/`content`/`key_findings`/`metadata` columns (NOT session_id/dream_data). See schema reference.
5. Present to Brian: **top 5 oldest stale critical tasks, each with task ID, days stalled, what decision/action Brian needs, and estimated impact**. One ask, not a wall of analysis.

### What counts as systemic (escalate, don't keep diagnosing)
- 30+ stale critical tasks all pending >48h
- All revenue/compliance/milestone gates at 0%
- Actions taken = 0 (your own session took none)
- All 3 failure modes (tasks/gates/projects) bad simultaneously

**DO NOT loop on diagnostics.** Each consecutive run with identical metrics = stagnation. Query once, write up, escalate.

**Escalation frequency threshold**: After 3+ consecutive identical FAIL runs, the escalation itself is the action item. Present to Brian with explicit frequency context (e.g., "4th FAIL in 12 hours") and a single prioritization ask — which stale tasks to tackle first, and whether to resolve schema drift now. Do NOT re-run diagnostics hoping for different results.

## References

- `references/harness-diagnostic-queries.md` — SQL queries for each failure mode (NOTE: the escalation protocol references this, NOT harness-fail-diagnostic-queries.md)
- `references/schema-drift-20260918.md` — Verified schema drift record (tasks=32 vs canonical_tasks=0, 2026-09-18)
- `references/harness-state-2026-09-16.md` — Session-specific diagnostic snapshot (Sep 16)
- `references/harness-stagnation-2026-09-17.md` — Stagnation case study (Sep 16-17 identical runs)
- `references/harness-stagnation-check.md` — Query to compare consecutive harness runs
- `references/harness-collapse-check.md` — Detect planning project count collapse (N→0)
- `references/escalation-writeback-schemas.md` — Actual column names for second_brain, knowledge_bridge, agent_dreams inserts
- `references/escalation-validation-20260918.md` — Validation record: all 3 escalation INSERT patterns verified live on 2026-09-18
- `references/cron-mode-constraints.md` — Tool constraints when harness runs in cron mode (execute_code blocked, terminal+psql required)

## Cron Integration

Runs at 8am, 12pm, 4pm, 9pm CT. Output auto-delivered to user.
