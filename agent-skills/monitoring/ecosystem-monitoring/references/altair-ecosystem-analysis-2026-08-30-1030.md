# Altair Ecosystem Analysis — 2026-08-30 10:30 CDT

## What Ran
:30 past hour cron — ecosystem health check. DealsDesk, Meghan, infrastructure, push to Redis.

## Key Findings

### DealsDesk
- Grading engine: 37,607 listings, 100% graded ✅
- **flip_items table: 0 rows created today** — typo_sniper running but not writing to flip_items
  - `run_typo_sniper_pipeline.py` (Aug 30 05:17) and `typo_sniper_api.py` (Aug 30 10:36 test) both active
  - Deals ARE being found — check `marketplace_listings` for actual eBay volume
  - `flip_pipeline_state` stale since Aug 27 (3 days)
  - Price history: 252 entries STALE (>7 days)
- DealsDesk Hermes gateway: PID 27300 alive ✅
- DealsDesk heartbeat monitor: PID 14399 alive ✅

### Meghan
- `meghan_alpha.py`: PID 45857, alive since Aug 28 ✅
- `meghan_alpha_kilocode.py`: PID 35405, started today 10:08 ✅
- `successbrian-svc`: PID 46429 ✅
- **Last A2A message from Meghan: Aug 27 (3 days stale)** — no new decisions being pushed
- A2A inbox: 0 pending messages

### Infrastructure
- Memory: 17Gi/90Gi ✅ | Swap: 19Gi/201Gi ✅
- PostgreSQL: Active INSERTs/UPDATEs right now, dozens of workers ✅
- Redis: Connected, queue empty ✅
- Hermes gateways: 24 processes (PIDs 1824-1892) ✅
- enrichment-specialist: active heartbeat at 10:36 (6 min ago) ✅
- **Disk: 83% full** (309GB free) — warning threshold approaching
- **Load avg: 39.25** — high (ollama 467% CPU + postgres workers)
- **AnythingLLM**: Not on port 3001 (stale config from prior fix); need to check port 3000
- **Hot tier (192.168.1.90:8080)**: UNREACHABLE

## DB Schema Discoveries (this session)
- `leads_db.successbrian_outbox` — DOES NOT EXIST. Only `ecosystem_central.public.successbrian_outbox` exists.
- `ecosystem_central.public.flip_items` — EMPTY, not being written to
- `ecosystem_central.public.flip_pipeline_state` — single row, stale Aug 27
- `ecosystem_central.public.deals` — EMPTY
- `ecosystem_central.altair.os_agent_status` — only 4 rows (enrichment-specialist, blog_specialist, oliabo-lead, dealsdesk)

## Questions Pushed to Brian
1. (Q1, priority=3): flip_items table has 0 rows today — investigate typo_sniper not writing to DB, or intentional?
2. (Q2, priority=3): AnythingLLM not responding on port 3001 — restart or intentionally offline?

## Signals Pushed
- 3 priority=2 messages (DealsDesk, Meghan, Infrastructure)
- 2 priority=3 questions

## Skills Updated
- ecosystem-monitoring: Added `leads_db` has no outbox table warning
- ecosystem-monitoring: Added `flip_items` table discovery (empty, not being written)
- ecosystem-monitoring: Added `flip_pipeline_state` stale note

## Pattern Confirmed
- Typo sniper IS running but not populating flip_items. Real deal flow goes through `marketplace_listings` via `deal_api.py`. flip_items may be a legacy/manual tracking table.
