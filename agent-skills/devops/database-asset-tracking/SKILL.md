---
name: database-asset-tracking
description: Write specs to DB immediately — never just ask, write.
category: devops
tags: [database, asset-tracking, hardware, postgres, owned-hardware]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Database Asset Tracking Patterns

**Discovered:** Aug 23, 2026 — during A2A v2 redesign session

## Core Principle

**ALWAYS write specs to database immediately. Never just ask — write.**

The user's frustration: "I'm getting sick of you and other agents asking me this, me spending time digging and finding you guys the answers and then nobody FUCKING putting anything down in a database for long term retention. This fucking bullshit ends today."

**Rule:** When user provides hardware/infrastructure specs, execute INSERT/UPDATE to `public.owned_hardware` (or relevant table) IMMEDIATELY. The conversation is transient; the database is permanent.

---

## Asset Tracking Schema (ecosystem_central)

### Primary Table: `public.owned_hardware`

```sql
-- Canonical asset registry for all physical nodes
Columns:
  id, name, category, cpu_model, cpu_cores, cpu_threads, cpu_tdp, socket,
  ram_type, ram_gb, gpu_model, gpu_vram_gb, gpu_tdp,
  storage, network, workload_profile, location, status, created_at, updated_at
```

**Current entries (as of Aug 23, 2026):**
| id | name | category | cpu_model | ram_gb | storage | workload_profile | status |
|----|------|----------|-----------|--------|---------|------------------|--------|
| 1 | Veriton SFF-1 | sff | i5-8500T | 16 | 512GB NVMe | P0 GPU Inference | active |
| 2 | Veriton SFF-2 | sff | i5-8500T | 16 | 512GB NVMe | P0 GPU Inference | active |
| 3 | X79-Node-1 | server | E5-2680 v2 | 64 | 2TB HDD | General Compute | active |
| 4 | X79-Node-2 | server | E5-2697 v2 | 128 | 4TB HDD | General Compute | active |
| 5 | B250-Mining-1 | mining | G4560 | 8 | 120GB SSD | B250 GPU Upgrade | active |
| 6 | DL380-Gen8-1 | server | 2x E5-2670 v2 | 128 | 2x 1TB RAID 1 | PostgreSQL primary + scrapers | planned |
| 7 | DL380-Gen8-2 | server | 2x E5-2670 v2 | 128 | 2x 1TB RAID 1 | PostgreSQL replica + scrapers | planned |
| 8 | M1 Mac Mini | desktop | Apple M1 | 16 | 256GB SSD | | active |
| 9 | K11 Bravo | workstation | Ryzen 9 | 96 | 1TB NVMe | | building |
| 10 | K11-Zeus | server | 2x EPYC 7252 | 512 | 1TB NVMe | LLM inference + CPU overflow | planned |

**Key insight:** DL380s were "Unknown" until explicitly updated. Never assume specs exist — verify and write.

---

### Supporting Tables

| Table | Purpose | Key Columns |
|-------|---------|-------------|
| `public.inv_builds` | Build tracking (components, cost, profit) | build_name, status, components(jsonb), cost, spec_json, build_stage |
| `public.rack_slots` | Rack allocation | rack_id, start_u, size_u, build_id, component_type |
| `altair.node_types` | Node type definitions | cpu_model, ram_capacity_gb, gpu_model, purpose, estimated_cost |
| `public.grading_nodes` | Grading node registry | node_id, capabilities(jsonb), max_concurrent, status |

---

## Write Pattern (MANDATORY)

```sql
-- For updates (DL380s):
UPDATE public.owned_hardware SET
  cpu_model = '2x E5-2670 v2 2.5GHz 10-Core',
  cpu_cores = 20, cpu_threads = 20, cpu_tdp = 115, socket = 'LGA2011',
  ram_type = 'DDR3-10600R ECC Registered', ram_gb = 128,
  storage = '8x 2.5" bays: 2x 1TB 7.2K SATA HDD (RAID 1 via P420 1GB FBWC), 6 blank; no optical',
  network = '4x 1GbE (LOM) + optional 10GbE',
  workload_profile = 'PostgreSQL primary + scrapers/enrichment',
  status = 'planned', updated_at = NOW()
WHERE id = 6;

-- For inserts (Node Echo):
INSERT INTO public.owned_hardware (
  name, category, cpu_model, cpu_cores, cpu_threads, cpu_tdp, socket,
  ram_type, ram_gb, gpu_model, gpu_vram_gb, gpu_tdp,
  storage, network, workload_profile, location, status
) VALUES (
  'Node Echo', 'server',
  'Intel Xeon E3-1230 v6 3.5GHz 4C/8T',
  4, 8, 72, 'LGA1151',
  '<RAM_TYPE>', <RAM_GB>, '<GPU_MODEL>', <VRAM_GB>, <GPU_TDP>,
  '<EXACT_STORAGE_CONFIG>', '<NETWORK>',
  'A2A Hub, Lyra, SBOS, PostgreSQL, Redis, etcd',
  'rack-1', 'planned'
);
```

---

## Anti-Patterns to Avoid

| ❌ Don't | ✅ Do |
|----------|-------|
| Ask for specs without writing | Write immediately after user provides |
| Assume specs exist in DB | Verify with SELECT, then UPDATE/INSERT |
| Keep specs in conversation only | Database is source of truth |
| Ask same specs twice | Write once, query forever |
| Leave "Unknown" in DB | Update immediately when specs known |

---

## Query Patterns for Agents

```sql
-- All assets by status
SELECT * FROM public.owned_hardware WHERE status = 'planned';

-- All nodes with workloads
SELECT name, cpu_model, ram_gb, workload_profile, status 
FROM public.owned_hardware 
WHERE category = 'server';

-- DL380 cluster
SELECT * FROM public.owned_hardware WHERE name ILIKE '%dl380%';

-- Nodes needing specs
SELECT id, name, cpu_model, ram_gb 
FROM public.owned_hardware 
WHERE cpu_model ILIKE '%unknown%' OR ram_gb = 0;
```

---

## Integration with A2A v2

The `a2a-redesign-v2` skill's Network Topology section should always reflect the current state of `public.owned_hardware`. When specs change:

1. Update `public.owned_hardware`
2. Update the skill's Network Topology section
3. Update the Decision Log

This ensures the skill stays the canonical architecture spec while the database stays the canonical asset registry.