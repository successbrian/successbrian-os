# Ecosystem Node Tracking via inv_builds

**Date:** Aug 10, 2026  
**Pattern:** Using `inv_builds` as a node registry for ecosystem machines.

## Why inv_builds Works

DealsDesk's analysis identified that `inv_builds` doubles as a node table:

- `is_active_utility` (boolean) — marks it as an ecosystem node (not a flip build)
- `build_stage` — use 'DEPLOYED' for active nodes
- `spec_json` (jsonb) — CPU, RAM, disk, GPU, model, form factor
- `assigned_workloads` (jsonb array) — what jobs/agents the node runs
- `notes` — freeform details, migration status, blockers
- `missing_components` (jsonb) — what's needed (drives, RAM, chassis)
- `daily_utility_value`, `total_utility_value`, `utility_days_active` — cost tracking

## Registration Pattern

```sql
INSERT INTO inv_builds (build_name, status, build_stage, is_active_utility, spec_json, assigned_workloads, notes)
VALUES (
  'machine-name',
  'READY',              -- READY, PENDING_INSTALL, PENDING_DRIVE, PARTS_PARTIAL, BUILDING, ACTIVE
  'DEPLOYED',
  true,
  '{"cpu":"...","ram":"...","disk":"...","gpu":"...","form":"...","model":"..."}',
  '[{"workload":"role_name","components":["svc1","svc2"],"source":"K11-Alpha"}]',
  'Detailed notes about migration, blockers, upgrades needed.'
);
```

## Status Values

| Status | Meaning |
|--------|---------|
| READY | Has all parts, ready for OS install |
| PENDING_INSTALL | Needs OS (DL380s) |
| PENDING_DRIVE | Needs SSD/HDD |
| PARTS_PARTIAL | Some parts in hand, others needed |
| BUILDING | Assembly in progress |
| ACTIVE | Live and running |

## Drive Tracking

Use `inv_inventory` with `build_id` FK to track allocated storage:
- Set `status = 'allocated'` and `deployed_to = 'machine-name'`
- Update `inv_builds.spec_json` to reflect the disk
- Track `missing_components` for what's still needed

## Procurement

Log needs as `inv_inventory` rows with `status = 'needed'` and `build_id` FK.
Notify DealsDesk via A2A with exact specs, quantity, target price, and priority.

## Known Gaps (Future: ecosystem_nodes table)

1. No dedicated `ecosystem_nodes` table — `inv_builds` works but was designed for build-to-flip
2. No IP/hostname/OS tracking columns — stuff in `spec_json` or `notes`
3. `assigned_workloads` is freeform JSONB — no FK to agent registry
4. RAM/CPU as JSONB not first-class columns — harder to query "show me all nodes with ≥32GB RAM"

Bottom line: ~70% there. Works for 20 nodes. A dedicated table would be cleaner long-term.
