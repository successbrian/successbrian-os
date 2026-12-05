---
name: ecosystem-schema-migration
description: "Unified 13-table ecosystem schema migration."
author: Altair
version: 1.0.0
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Ecosystem Schema Migration

Unified 13-table ecosystem schema consolidating compute, content, revenue, ops, intel, and agent coordination into single `ecosystem` schema.

## Trigger
- Initial migration from fragmented schemas (pm, altair, calendar, public)
- Schema version upgrades
- New table additions to unified ecosystem

## Schema Overview (13 Tables)

| Table | Purpose | Source |
|-------|---------|--------|
| `projects` | Unified projects (compute, content, revenue, ops, intel) | pm.compute_projects, pm.revenue_projects, altair.content_ideas, public.action_items, public.brian_decisions |
| `tasks` | Actionable work items | pm.project_hardware_requirements, public.action_items |
| `assets` | Hardware, content, domains, facilities | pm.hardware_inventory |
| `monthly_budget` | Budget tracking with carry-forward | pm.monthly_budget |
| `spend` | Actual purchases/expenses | pm.monthly_spend |
| `revenue` | Actual income tracking | (new) |
| `facilities` | Physical locations | (new) |
| `racks` | Physical rack planning | pm.rack_layout |
| `rack_units` | U-space assignments | pm.rack_units |
| `agent_activity` | Huddles, decisions, knowledge | public.knowledge_bridge, public.agent_dreams, public.brian_decisions |
| `calendar_blocks` | Brian's schedule blocks | calendar.blocks |
| `content_items` | Content pipeline | altair.content_ideas |
| `intel_targets` | MLM/crypto/scam tracking | altair.mlm_companies |

## Migration Scripts
- Schema creation: `/home/agents/workspace/scripts/create_ecosystem_schema.sql`
- Data migration: `/home/agents/workspace/scripts/migrate_to_ecosystem_fixed.sql`

## Key Views
- `v_monthly_budget_summary` — Budget with carry-forward rollups
- `v_compute_project_costs` — Project estimated vs actual costs
- `v_revenue_pipeline` — Revenue project pipeline

## Migration Verification (All Passed)
- 17 projects (11 compute + 6 revenue)
- 4 assets (2× DL380 Gen8, 2× K11 Alpha)
- 68 tasks (38 hardware purchases + 30 action items)
- 15 content items
- 937 intel targets
- 18 calendar blocks
- 77 agent activity records
- 4 facilities, 12 racks

## Migration Order
1. Create `ecosystem` schema
2. Create all 13 tables with indexes/triggers
3. Migrate `pm.compute_projects` → `projects` (compute)
4. Migrate `pm.revenue_projects` → `projects` (revenue)
5. Migrate `pm.monthly_budget` → `monthly_budget`
6. Migrate `pm.hardware_inventory` → `assets`
7. Migrate `pm.project_hardware_requirements` → `tasks`
8. Migrate `pm.monthly_spend` → `spend`
9. Migrate `pm.revenue_projects` → `projects` (revenue)
10. Create facilities & racks from `pm.rack_layout`
9. Migrate `altair.content_ideas` → `content_items`
10. Migrate `altair.mlm_companies` → `intel_targets`
11. Migrate `calendar.blocks` → `calendar_blocks`
12. Migrate `public.action_items` → `tasks`
13. Migrate `public.knowledge_bridge` → `agent_activity`
14. Migrate `public.agent_dreams` → `agent_activity`
14. Migrate `public.brian_decisions` → `agent_activity` + `projects`

## Permissions
```sql
GRANT USAGE ON SCHEMA ecosystem TO successbrian;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA ecosystem TO successbrian;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA ecosystem TO successbrian;
ALTER DEFAULT PRIVILEGES IN SCHEMA ecosystem GRANT ALL ON TABLES TO successbrian;
ALTER DEFAULT PRIVILEGES IN SCHEMA ecosystem GRANT ALL ON SEQUENCES TO successbrian;
```

## Migration Gotchas (Aug 30, 2026 — altair.question_engine bridge)

**The Gap:** Cron jobs and skills were still writing to `altair.question_engine` (local DB) while `question_loop.py` only reads `ecosystem_central.public.questions` (fleet DB). Questions accumulated in the dead table for 10 days without being routed.

**Root Cause:** Schema migration created the target table (`public.questions`) but the write-side scripts weren't updated. Always verify:
- ✅ Target table exists with correct schema
- ✅ **ALL** writers (cron prompts, skills, reference docs) updated to new host/db/credentials
- ✅ Old table dropped or renamed to catch stragglers
- ✅ Backfill/migration script runs for existing rows

**Lesson:** A "migration complete" claim means nothing until the last INSERT statement points at the new table.

## Related Skills
- `daily-reconciliation` — Uses monthly_budget table
- `anythingllm-ecosystem-integration` — Queries projects, tasks, budget
- `ecosystem-orchestration` — Higher-level orchestration