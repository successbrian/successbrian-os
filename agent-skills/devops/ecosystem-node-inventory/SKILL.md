---
name: ecosystem-node-inventory
description: Register hardware nodes in inv_builds with specs/workloads.
version: 1.0.0
tags: [infrastructure, inventory, nodes, hardware]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Ecosystem Node Inventory

Register, track, and manage ecosystem hardware nodes in `inv_builds`. Every machine gets a row with `is_active_utility=true`.

## Registering a Node

```sql
INSERT INTO inv_builds (build_name, status, build_stage, is_active_utility, spec_json, assigned_workloads, notes)
VALUES (
  'machine-name',
  'READY',              -- READY, PENDING_DRIVE, PENDING_INSTALL, PARTS_PARTIAL, SOURCING, BUILDING, ACTIVE
  'DEPLOYED',
  true,
  '{"cpu":"...","ram":"...","disk":"...","gpu":"...","form":"...","model":"..."}',
  '[{"workload":"role","components":["svc1"],"source":"K11-Alpha"}]',
  'Freeform notes.'
);
```

## Key Columns

| Column | Purpose |
|--------|---------|
| `status` | READY, PENDING_DRIVE, PENDING_INSTALL, PARTS_PARTIAL, SOURCING, BUILDING, ACTIVE |
| `build_stage` | Always 'DEPLOYED' for ecosystem nodes (avoids BOM triggers) |
| `is_active_utility` | true = ecosystem node |
| `spec_json` | CPU, RAM, disk, GPU, form, model |
| `assigned_workloads` | JSONB array: `[{"workload":"name","components":[],"source":"K11-Alpha","target":"2026-08-31"}]` |
| `missing_components` | JSONB array of needed parts |
| `notes` | Migration context, upgrade plans, networking details |

## Owned vs not-owned (status semantics)

`status` encodes ownership — do NOT conflate planning with ownership:
- **Owned hardware** (you physically have the box): `READY`, `PENDING_DRIVE`, `PENDING_INSTALL`, `PARTS_PARTIAL`, `BUILDING`, `ACTIVE`.
- **NOT owned** (wishlist / planned purchase): `SOURCING`. A `SOURCING` row is something you are *thinking about buying*, not a machine you have.

When answering "what drives does server X need" or counting the fleet, read `status` first and exclude `SOURCING` rows from "owned." Bug that bit us live: reported a `dl380-gen10` `SOURCING` row as owned hardware — Brian corrected "we do not own a Gen10 system."

**Related ownership bug (Sep 2026):** rows with `status='planning'` (the EPYC 4U/Tower/RTX wishlist builds) were ALSO found tagged `is_active_utility=true`, so they polluted the "owned" count. `is_active_utility=true` must only ever be set on hardware Brian *physically owns*. Planning/wishlist rows should be `is_active_utility=false` (or absent) regardless of status. Before quoting a fleet count, filter `is_active_utility = true AND status NOT IN ('SOURCING','planning')`.

## spec_json is ASPIRATIONAL — verify before quoting (Sep 2026)

`spec_json->>'ram'` (and `->>'disk'`) records a **target/aspirational** config, not necessarily what's physically installed. Bug that bit us live: the 3 `hp-prodesk` rows all read `"ram": "64GB DDR4 (2x32GB)"`, but Brian corrected "I don't have 3 64GB systems, they might be 8GB" — someone had logged the desired spec, not reality. NEVER quote `spec_json->>'ram'` as fact. Treat it as unverified: confirm against the physical box (`free -h`, `dmidecode`) or ask Brian before stating a RAM/disk count in a recommendation. When Brian supplies actual eBay-purchase specs, overwrite the aspirational value with the true as-shipped value and note the correction.

## Special Workload Sources

**Node Zero** is a VPS orchestrator (IP: `100.118.196.66`, Tailscale) running A2A hub (port 18087), n8n, SearXNG (port 8888). It appears as a workload `source` in `inv_builds.assigned_workloads` — e.g., `precision-3620` has a `commerce_scrapers` workload with `"source": "Node-Zero"`. Node Zero does **not** store YouTube enrichment data (that's in `ecosystem_central` + `people_unified` on K11-Alpha).

## Disk Allocation

Always update `spec_json->>'disk'` when allocating drives:
```sql
UPDATE inv_inventory SET status = 'allocated', build_id = <id>, deployed_to = '<name>' WHERE id = <drive_id>;
UPDATE inv_builds SET spec_json = jsonb_set(spec_json, '{disk}', '"256GB SSD (from inventory)"') WHERE build_name = '<name>';
```

## Workload Updates

Append to existing workloads:
```sql
UPDATE inv_builds 
SET assigned_workloads = assigned_workloads || '[{"workload":"new_role"}]'::jsonb
WHERE build_name = '<name>';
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

## CRITICAL NODE ASSIGNMENT RULES (User-Enforced)

**READ THESE BEFORE REGISTERING OR PLANNING ANY NODE:**

| Node | Role | NEVER Assign |
|------|------|--------------|
| **Aoostar24-680M-A / Aoostar24-680M-B** | AI Inference ONLY (penny 8k/32k) | NO agents, NO gateways, NO cron |
| **K11-Alpha / K11-Bravo** | AI Inference ONLY (Ollama cognitive) | NO agents, NO gateways, NO cron |
| **Precision 3620** | dealsdesk gateway ONLY | Other agents |
| **DL380 Cluster** | Agent Host (control plane + workers + PostgreSQL) | Inference workloads |
| **F2** | Cognitive Inference (Ollama) | Agents |

**VIOLATION = USER FRUSTRATION.** These rules were corrected 5+ times in one session.

## Query Inventory BEFORE Answering Hardware Questions (User-Enforced)

Brian's top frustration (corrected Sep 2026): Altair asked "which CPU?" for the X79 builds when the answer — **Xeon E5-2650 v2, 16 in inventory** — was already sitting in `inv_builds.spec_json->>'cpu'`. Never ask Brian for a hardware fact the inventory already holds. Pull it first:

```sql
SELECT id, build_name, status, build_stage, spec_json->>'cpu' AS cpu, spec_json->>'ram' AS ram, spec_json->>'model' AS model, spec_json->>'form' AS form
FROM inv_builds ORDER BY id;
-- components jsonb also holds per-board detail (cpu, ram, gpu, motherboard, case, psu)
```

### Fleet anchors (verified, do not re-derive)
- **X79 fleet** = 4× Supermicro X9DR3-F (dual-socket LGA 2011, C606, **DDR3**), CPUs = **Xeon E5-2650 v2** (16 in inventory). Xeon E5 → **registered DDR3 (RDIMM/LRDIMM) supported**, so 32GB DDR3 RDIMM sticks are the correct RAM path (already the plan in `inv_inventory` notes). A consumer i7 on LGA 2011 would NOT support registered memory — the CPU family is what decides 32GB vs 16GB feasibility.
- `public.builds` is NOT ecosystem builds — it's marketplace flip-listing tiers. Ecosystem nodes/builds live in `inv_builds`.

## Verification

```sql
SELECT build_name, status, spec_json->>'cpu' as cpu, spec_json->>'ram' as ram, 
       spec_json->>'disk' as disk, assigned_workloads->0->>'workload' as role
FROM inv_builds WHERE is_active_utility = true ORDER BY id;
```
