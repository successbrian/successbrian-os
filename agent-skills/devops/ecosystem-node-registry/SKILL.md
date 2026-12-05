---
name: ecosystem-node-registry
description: Track nodes and workload migrations via inv_builds DB.
version: 1.0.0
tags: [infrastructure, migration, inventory, nodes]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Ecosystem Node Registry

## Trigger
Use when: planning machine migrations, evacuating workloads from a node, assigning roles to new hardware, tracking deployed ecosystem machines, or allocating inventory to builds.

**Hardware receipt pattern:** When Brian sends specs for a new machine, immediately: (1) INSERT into inv_builds with the spec, (2) suggest a workload based on CPU/RAM/disk, (3) check inventory for spare drives if missing. Never just acknowledge the specs — register and assign.

## Source of Truth

Ecosystem nodes are tracked in **`ecosystem_central.public.inv_builds`** using these columns:

| Column | Value | Purpose |
|--------|-------|---------|
| `build_stage` | `DEPLOYED` | Marks as operational, not a build-in-progress |
| `is_active_utility` | `true` | Distinguishes from flip/for-sale builds |
| `spec_json` | JSONB | `{cpu, ram, disk, gpu, model, form}` |
| `assigned_workloads` | JSONB array | `[{workload, components[], source, target}]` |
| `status` | lifecycle | `PENDING_DRIVE` → `PENDING_INSTALL` → `READY` → `ACTIVE` |

SSDs tracked in **`ecosystem_central.public.inv_inventory`**. Allocation links via `build_id` and `deployed_to`.

## Quick Queries

```sql
-- All ecosystem nodes with primary workload
SELECT id, build_name, status, spec_json->>'cpu' as cpu, spec_json->>'ram' as ram,
       assigned_workloads->0->>'workload' as primary_workload
FROM inv_builds WHERE is_active_utility = true ORDER BY id;

-- Available 128GB drives
SELECT id, notes, status FROM inv_inventory 
WHERE status = 'available' AND (notes ILIKE '%128GB%ssd%' OR notes ILIKE '%128GB%nvme%');

-- Allocate drive to node
UPDATE inv_inventory SET status = 'allocated', build_id = <id>, 
  deployed_to = '<name>' WHERE id = <inventory_id>;
```

## CRITICAL NODE ASSIGNMENT RULES (User-Enforced)

**READ THESE BEFORE ANY NODE PLANNING:**

| Node | Role | NEVER Assign |
|------|------|--------------|
| **Aoostar MACO #1/2** | AI Inference ONLY (Ollama penny/cognitive) | NO agents, NO gateways, NO cron |
| **K11-Alpha / K11-Bravo** | AI Inference ONLY (Ollama cognitive) | NO agents, NO gateways, NO cron |
| **Precision 3620** | dealsdesk gateway ONLY | Other agents |
| **DL380 Cluster** | Agent Host (control plane + workers + PostgreSQL) | Inference workloads |
| **F2** | Cognitive Inference (Ollama) | Agents |

**VIOLATION = USER FRUSTRATION.** These rules were corrected 5+ times in one session.

---

## READ DB FIRST WORKFLOW (Mandatory)

Before ANY node discussion or agent placement:

1. **Query `inv_builds`** — `SELECT * FROM inv_builds WHERE is_active_utility=true;`
2. **Query `assigned_workloads`** — See what's already assigned
3. **Query AnythingLLM** — Check workspace assignments
4. **THEN speak** — Never assume, verify from source

---

## Node Registration Template

```sql
INSERT INTO inv_builds (build_name, status, build_stage, is_active_utility, spec_json, assigned_workloads, notes)
VALUES (
  '<name>', 'PENDING_DRIVE', 'DEPLOYED', true,
  '{"cpu":"<cpu>","ram":"<ram>","disk":"<disk>","gpu":"<gpu>","form":"<form>","model":"<model>"}',
  '[{"workload":"<role>","components":["<svc1>"]}]',
  '<notes>'
);
```

## Node Naming Convention (Established Aug 2026)

**Pattern:** `<Platform><RAM_GB>-<GPU>-<Letter>`

| Example | Meaning |
|---------|---------|
| `Aoostar24-680M-A` | Aoostar, 24 GB RAM, Radeon 680M, Node A (primary 8k) |
| `Aoostar24-680M-B` | Aoostar, 24 GB RAM, Radeon 680M, Node B (hybrid 8k/32k) |
| `Aoostar32-780M-A` | Aoostar, 32 GB RAM, Radeon 780M, Node A |
| `DL380-256-P440-A` | DL380, 256 GB RAM, P440 controller, Node A |

**Rules:**
- Platform: `Aoostar`, `DL380`, `DL360`, `Precision`, `K11`, `F2`
- RAM: Total system RAM in GB
- GPU: iGPU model (680M, 780M) or controller (P440, P840) for storage nodes
- Letter: A, B, C... for multiple identical nodes
- **Use in `build_name` column** — enables grep/sort/filter by platform/capability

## Evacuation Pattern

1. **Audit** — `systemctl`, `crontab -l`, `ps aux` — catalog everything running
2. **Categorize** — inference, database, agents, enrichment, scrapers, infrastructure
3. **Match** — assign workloads to nodes with sufficient CPU/RAM
4. **Register** — INSERT destination nodes with `assigned_workloads` pointing to source
5. **Allocate** — assign drives from `inv_inventory` to destination builds
6. **Execute** — database first (blocker), then services, then agents
7. **Update** — source node status updated, destinations marked ACTIVE

## Drive Inventory (Aug 10, 2026)

| Type | Qty | IDs | Status |
|------|-----|-----|--------|
| 128GB M.2 SATA III | 11 | 50-64 | 6 allocated, 5 available |
| 120GB SATA III SSD | 3 | 353-355 | all available (spares) |
| 256GB SSD | 2 | 356-357 | allocated to hp-prodesk-1, hp-prodesk-2 |
| 340GB SSD | 2 | 358-359 | allocated to optiplex-5050-3, hp-prodesk-3 |
| 1TB HDD | 1 | 352 | allocated to dl380-1 (supplemental) |

Total: 19 drives. 5 remaining available (3x 120GB + 2x 128GB M.2).

## SBOS Goal Integration

Link builds to goals/tasks:

```sql
-- Create goal
INSERT INTO goals (title, description, status, priority, source, created_by)
VALUES ('Goal title', 'Description', 'active', 'critical', 'altair', 'altair');

-- Create task (must use existing worker_type)
INSERT INTO tasks (title, entity_type, entity_id, status, priority, worker_type, created_by, due_date)
SELECT 'Task title', 'goal', g.id, 'pending', 'high', 'altair', 'altair', '2026-08-31'
FROM goals g WHERE g.title LIKE 'Goal title%' LIMIT 1;
```

- `worker_type` must exist in `delegation_worker_types` (add if missing: needs `display_name`)
- `tasks` link via `entity_type`/`entity_id`, not `goal_id` FK
- `goals` has no `target_date` — use `tasks.due_date`

## K11 Hardware Reality Check

K11-Alpha and K11-Bravo have **AMD Radeon 780M integrated graphics** (Phoenix3), NOT discrete NVIDIA GPUs. `ollama ps` shows 100% CPU — no GPU acceleration. Do not assume or claim RTX 3060 or any discrete GPU on K11 nodes. Verify with `lspci | grep -i vga` and `ollama ps` before making hardware claims.

## DL380 Gen8 Drive Bays

DL380p Gen8 has **8x 2.5" SFF bays** (2 populated with 1TB HDD, 6 blanks). P420i controller with 1GB cache supports SAS + SATA in all bays.

Redis (server, bridge, inbox-a2a-bridge) stopped, disabled, all unit files removed Aug 10, 2026. All agent messaging is pure A2A via hub at `100.118.196.66:18087`. Never provision Redis on new nodes.

## Pitfalls

- **inv_builds serves dual purpose** — flip builds AND ecosystem nodes. Filter `is_active_utility=true`.
- **spec_json is freeform** — always include `cpu, ram, disk, gpu, model, form`.
- **spec_json RAM/disk DRIFTS to aspirational values (Sep 12 2026)** — `inv_builds` listed the three `hp-prodesk-*` boxes as "64GB DDR4 (2x32GB)" when the actual eBay-purchased units are 8GB. The RAM/disk fields get written with a TARGET/aspirational config, not what's physically installed. NEVER trust `spec_json->>'ram'` or `spec_json->>'disk'` as ground truth — record as-purchased specs from the eBay listing, and if the real install differs, flag it in `notes` ("actual RAM unverified, run free -h") rather than overwriting. Brian corrected this directly: "i don't have 3 64GB systems, they might be 8GB systems."
- **PARTS vs BUILT (Sep 12 2026)** — `node-echo` was tagged as a built machine with 64GB RAM + 128GB NVMe, but it is a bare CPU + motherboard (Xeon E3-1230V6 + X11SSL-F) not yet assembled. A parts-only row must be `status='PARTS_PARTIAL'` with `spec_json->>'ram' = 'UNASSIGNED - not installed'` and a notes line "do not count as a usable machine." Do not infer "built" from a spec_json that lists a target build.
- **PLANNING/SOURCING rows wrongly tagged owned** — EPYC towers, RTX builds, and `dl380-gen10` all carried `is_active_utility=true` while `status` was `planning` or `SOURCING`. Owned == `is_active_utility=true` AND a physical status (`READY`/`PENDING_*`/`ACTIVE`/`PARTS_PARTIAL`/`BUILDING`). `planning`/`SOURCING` rows are wishlist, NOT owned — set `is_active_utility=false`. When counting "what do we own," exclude those.
- **assigned_workloads is JSONB** — keep component names matching systemd unit names.
- **8GB RAM machines** — lightweight only. 16GB min for enrichment or multi-gateway.
- **No markdown trackers** — the database IS the registry.
- **Never provision Redis** — purged Aug 2026. Pure A2A.
- **M.2 SATA vs NVMe** — same form factor, different protocols. Verify slot compatibility BEFORE allocating. Our 128GB inventory drives (IDs 50-64) are M.2 SATA III — not NVMe. Z240 SFF and OptiPlex 5050 SFF M.2 slots accept SATA protocol (confirmed Aug 10, 2026).

## References

- `references/k11-alpha-evacuation-aug2026.md` — Full evacuation plan, 19-node inventory
- `references/node-zero-ssh-access.md` — SSH credentials and connection pattern for Node-Zero (srv1485029)
- `references/content-pipeline-build-plan.md` — Content strategy pipeline architecture (Sep 2026)
- `references/dl380-arc-b70-deployment.md` — Intel Arc Pro B70 deployment on DL380 Gen8: power budget, BIOS, drivers, monitoring, thermal limits
