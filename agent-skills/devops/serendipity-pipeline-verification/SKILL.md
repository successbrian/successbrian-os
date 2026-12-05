---
name: serendipity-pipeline-verification
description: Verify serendipity pipeline health, find orphaned captures.
version: 1.0.0
author: Altair
license: MIT
platforms: [linux]
tags: [serendipity, pipeline, verification, orphan-detection]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Serendipity Pipeline Verification

Verify the health of the serendipity mini-dig pipeline: captures → digs → rounds → integration. Detect orphaned, stuck, or degraded pipeline state.

## When to Use This

- After any serendipity dig run to verify integration completed
- During ecosystem health checks when pipeline state is unclear
- When cron reports 0 pipeline tasks for extended periods
- When `ecosystem_integration.py process` returns all zeros suspiciously
- When the loaded `serendipity-mini-dig` skill reports no new activity

## Pipeline Flow

```
serendipity_captures         mini_deep_digs            mini_deep_dig_rounds
┌───────────────────┐        ┌───────────────────┐       ┌───────────────────┐
│ captured (new)    │───────▶│ pending           │──────▶│ round 1..N        │
│    ↓               │        │ started           │       │                   │
│ queued (scheduler)│        │ completed         │       │                   │
│    ↓               │        └───────────────────┘       └───────────────────┘
│ digging (runner)  │
│    ↓               │
│ completed         │  ← MUST have matching dig row
└───────────────────┘
```

**Critical**: Scheduler only picks up `status='captured'`. Captures in any other status with no matching dig are **orphaned** and invisible.

## Key Verification Queries

### 1. Orphaned Captures (CRITICAL)
Captures marked completed with no mini_deep_dig ever created. The #1 pipeline failure mode discovered Sep 17 2026 — 2 orphaned captures found (IDs 7, 8) with priority 6-7 that never triggered digs.

```sql
SELECT sc.id, sc.side_finding_title, sc.status, sc.priority,
       sc.source_research_id, sc.created_at, sc.completed_at,
       mdd.id as dig_id, mdd.status as dig_status
FROM altair.serendipity_captures sc
LEFT JOIN altair.mini_deep_digs mdd ON mdd.capture_id = sc.id
WHERE mdd.id IS NULL
ORDER BY sc.created_at DESC;
```

**Root cause**: Captures marked 'completed' without going through `captured → queued → digging` flow. Scheduler filter is `WHERE status = 'captured' AND priority >= {min_priority}` — orphans at any other status are invisible to the scheduler.

**Resolution**: For priority ≥ 6: insert missing `mini_deep_digs` records, then run `ecosystem_integration.py process`. For priority 4-5: flag for manual review. See `references/orphan-resolution-procedure.md`.

### 2. Status Distribution (health snapshot)
```sql
SELECT status, count(*) FROM altair.serendipity_captures GROUP BY status;
SELECT status, count(*) FROM altair.mini_deep_digs GROUP BY status;
```
Healthy: all captures 'completed' or 'captured' (pending scheduler work). No 'queued'/'digging' persisting >1 hour. All digs 'completed' means scheduler ran to completion.

### 3. Integration Verification
```sql
-- Digs ready for integration (completed in last 24h)
SELECT count(*) FROM altair.mini_deep_digs mdd
JOIN altair.serendipity_captures sc ON mdd.capture_id = sc.id
WHERE mdd.status = 'completed'
  AND mdd.completed_at > NOW() - INTERVAL '24 hours';

-- Dedup check (what integration.py skips)
SELECT count(*) FROM altair.knowledge_bridge
WHERE body::text LIKE '%"dig_id": <DIG_ID>%'
  AND (subject LIKE 'serendipity_intel_%' OR subject LIKE 'Serendipity Dig Completed%');
```

### 4. Round Distribution (dig quality)
```sql
SELECT round_number, count(*) FROM altair.mini_deep_dig_rounds
GROUP BY round_number ORDER BY round_number;
```
Healthy: most digs get rounds 1-2 (shallow); high-priority get 3-4 (deep). All rounds=2 means no deep dig cycles.

## Common Failure Modes

| Symptom | Cause | Resolution |
|---------|-------|------------|
| Orphaned captures (no dig) | Capture marked 'completed' before scheduler ran | Insert missing digs, run integration |
| Scheduler "No pending captures" | All captures completed or none in priority range | Check extractor output; verify cron |
| Integration returns 0 | All digs already integrated | Normal on repeat runs; check skipped count |
| Digs older than 24h never integrated | `ecosystem_integration.py process` filters `completed_at > NOW() - INTERVAL '24 hours'`. Digs completed >24h ago are PERMANENTLY invisible — no catch-up, no retry. See `references/integration-catchup-procedure.md` in `serendipity-integration-catchup` | Run catch-up query, manually create pipeline tasks + knowledge bridge broadcasts |
| Dig stuck 'pending' | Runner failed to start | Check subprocess timeout (120s), model |
| All captures 'captured' (stale) | Scheduler cron not firing | Check crontab, lock file, DB connectivity |

## Pipeline State Tables

- `altair.serendipity_captures` — side-findings extracted from research
- `altair.mini_deep_digs` — dig sessions (up to 4 rounds each)
- `altair.mini_deep_dig_rounds` — individual round records with findings
- `altair.research_insights` — stored findings cross-linked to entities
- `public.tasks` — pipeline tasks from integration (serendipity_intel type)
- `altair.knowledge_bridge` — fleet broadcasts (serendipity_intel_*, integration_summary)

## Cron Jobs

- `serendipity_scheduler.py` — hourly (DEEP mode at :00 every 4h, SHALLOW hourly)
- `ecosystem_integration.py process` — every 30 minutes
- `serendipity_extractor.py` — every 4 hours at :15 (SearXNG side-finding extraction)

## Related Skills

- `ecosystem-health-scan` — broader ecosystem assessment; includes a Serendipity Pipeline Diagnosis section
- `serendipity-mini-dig` — the dig execution workflow; this skill verifies its output
- `knowledge-lookup` — for cross-referencing findings in second_brain
