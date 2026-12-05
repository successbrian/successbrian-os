---
name: postgres-trigger-rollup-pattern
title: PostgreSQL trigger-based rollup updates
description: Auto-update parent rollup columns via triggers
version: 1.0.0
author: Altair
license: MIT
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# postgres-trigger-rollup-pattern

Auto-updating computed rollup columns (progress_pct, task_count, active_task_count) in parent tables from child table changes via PostgreSQL triggers.

## Template

```sql
CREATE OR REPLACE FUNCTION update_parent_rollups()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  UPDATE parent_table p SET
    rollup_pct = (SELECT COALESCE(AVG(child_col), 0) FROM child_table c WHERE c.parent_id = p.id),
    row_count = (SELECT COUNT(*) FROM child_table c WHERE c.parent_id = p.id)
  WHERE p.id = COALESCE(NEW.parent_id, OLD.parent_id);
  RETURN COALESCE(NEW, OLD);
END; $$;

CREATE TRIGGER trg_child_rollup_parent
  AFTER INSERT OR UPDATE OF parent_id, child_col ON child_table
  FOR EACH ROW EXECUTE FUNCTION update_parent_rollups();
```

## Pitfalls

- CHECK constraints: Verify before inserting. Extensions require DROP + RECREATE.
- Duplicate triggers: Always DROP IF EXISTS before CREATE.
- Column mismatches: Check parent schema BEFORE writing function. Goals has initiative_id, NOT project_id.
- Permission denied: Some tables may not grant INSERT. Use `GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO user;`

## Phase 3 Rollup Chain (sbostasks)

Goal rollups: ACTIVE. Project rollups: DISABLED — goals has no project_id. Initiative rollups: DISABLED.
