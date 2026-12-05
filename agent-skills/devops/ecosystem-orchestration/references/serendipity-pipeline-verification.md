# Serendipity Mini-Dig Pipeline — Verification & Orchestration

## TL;DR

The serendipity capture + mini deep-dig pipeline works end-to-end. This document records the
full verification procedure used in September 2026, the cron setup that was **missing** and
subsequently installed, and operational pitfalls discovered during live testing.

## System Overview

The pipeline has four stages, each backed by a dedicated script:

```
[Side-Finding Captured]
        │  serendipity_capture.capture_side_finding()
        ▼
[Capture Queue: altair.serendipity_captures]
        │  serendipity_scheduler.py (cron: 0 * * * *)
        ▼
[Mini Deep-Dig: altair.mini_deep_digs + rounds]
        │  mini_deep_dig_runner.py (per round)
        │  → multi_source_intel.gather_multi_source_intel()
        ▼
[Completed Digs]
        │  ecosystem_integration.py process (cron: 30 * * * *)
        ▼
[Pipeline Tasks + Knowledge Bridge + A2A]
```

## Required Cron Entries (Installed Sep 4, 2026)

These were **not present** before — the scheduler and integration processor had no cron schedule.
Install both in the `successbrian` user crontab:

```bash
# Serendipity Scheduler — every hour at :00
# Mode is determined internally: DEEP at hours 0,4,8,12,16,20; SHALLOW otherwise
# Use flock to prevent overlapping runs (a 4-round deep dig takes ~8 min)
0 * * * * /usr/bin/flock -n /tmp/serendipity_scheduler.lock /usr/bin/python3 /home/successbrian/scripts/serendipity_scheduler.py >> /home/successbrian/logs/serendipity_scheduler.log 2>&1

# Integration Processor — every 30 min at :30
# 30-min buffer ensures all digs scheduled at :00 complete their rounds
30 * * * * /usr/bin/python3 /home/successbrian/scripts/ecosystem_integration.py process >> /home/successbrian/logs/serendipity_integration.log 2>&1
```

**Staggering rule**: Never run the scheduler and integration in the same minute. A 4-round DEEP
dig creates 4 `mini_deep_dig_runner.py` subprocess calls, each with a 120s timeout. Running
them at offset minutes (scheduler :00, integration :30) prevents DB contention and ensures
the integration sees fully-completed digs.

## End-to-End Verification Procedure

### Step 1 — Create a test capture

```python
import sys
sys.path.insert(0, "/home/successbrian/scripts")
from serendipity_capture import capture_side_finding, setup_tables

setup_tables()  # idempotent — creates all 3 tables if missing

cid = capture_side_finding(
    source_research_id="e2e_test:copper_mine_butte",
    source_entity_type="person",
    source_entity_id="test_e2e:001",
    side_finding_title="Abandoned copper-gold mine in Butte, Montana with potential reopening",
    side_finding_summary="While researching Montana LLC filings, discovered references to the abandoned Berkeley Pit copper-gold mine...",
    source_url="https://www.mt.gov/mining/berkeley-pit",
    source_snippet="BERLEX Pit, operated 1955-1982, 1,700ft deep, 23.2B gallons of water...",
    capture_context={"original_query": "Montana LLC filings copper mining", "agent": "e2e_test"},
    priority=8
)
assert cid > 0, f"Capture failed: {cid}"
```

### Step 2 — Run the scheduler

```bash
python3 /home/successbrian/scripts/serendipity_scheduler.py
```

Expected output:
- `MODE=DEEP` (if current hour is 0,4,8,12,16,20) or `SHALLOW` otherwise
- `Found 1 captures to process`
- `Created dig #N for capture #M`
- 4× (or 2× for shallow) `Round N completed for dig #N`
- `Dig #N finalized: <verdict> (<revenue_potential>)`

### Step 3 — Run the integration processor

```bash
python3 /home/successbrian/scripts/ecosystem_integration.py process
```

Expected:
- `Found N completed digs to process`
- `Processing dig #N` (for new, unintegrated digs)
- `Pipeline: 2, Oliabo: 1, DealsDesk: 1` (for mining-topic digs)
- `knowledge_bridge_broadcasts: 1`
- `a2a_notifications: 1`

### Step 4 — Verify in database

```sql
-- Check the dig completed
SELECT id, dig_topic, dig_mode, status, revenue_potential, rounds_completed, rounds_planned
FROM altair.mini_deep_digs WHERE capture_id = <capture_id>;

-- Check pipeline tasks were created
SELECT id, title, assigned_to, priority, worker_type, status, description
FROM public.tasks WHERE description::text LIKE '%\"dig_id\": <dig_id>\"'
ORDER BY created_at DESC;

-- Check knowledge bridge entries
SELECT id, sender, target, subject, urgency, created_at
FROM altair.knowledge_bridge
WHERE body::text LIKE '%\"dig_id\": <dig_id>%'
ORDER BY created_at DESC;

-- Check rounds were stored
SELECT round_number, model_used, key_findings
FROM altair.mini_deep_dig_rounds WHERE dig_id = <dig_id>
ORDER BY round_number;
```

## Database Schema (Actual, with extensions)

The production schema differs slightly from the skill's spec — a `dig_mode` column was added:

```sql
-- mini_deep_digs has an ADDITIONAL column not in the original skill spec:
ALTER TABLE altair.mini_deep_digs ADD COLUMN IF NOT EXISTS dig_mode TEXT;  -- 'deep' | 'shallow'

-- create_dig() inserts dig_mode:
INSERT INTO altair.mini_deep_digs
    (capture_id, dig_topic, status, started_at, rounds_planned, dig_mode)
VALUES (%s, %s, 'active', NOW(), %s, %s)
```

## Integration Processor (`ecosystem_integration.py`)

This 5th script (not listed in the original skill docs) connects completed digs to the broader
ecosystem:

- **Deduplication**: `is_dig_already_integrated()` checks `knowledge_bridge.body` for
  `"dig_id": <id>` JSON to prevent duplicate tasks/broadcasts on re-runs.
- **Pipeline tasks**: Creates tasks in `public.tasks` with `entity_type='serendipity_intel'`.
  Topic keyword routing: mining/land claims → oliabo-lead; GPU/chips/crypto → dealsdesk.
- **Knowledge bridge**: Broadcasts `serendipity_intel_deep` or `serendipity_intel_shallow` to `all`.
- **A2A**: Attempts `message/send` to relevant agents (always meghan-alpha for CEO review).

## Pitfalls & Gotchas

### 1. Revenue assessment false negatives (Sep 2026)

`mini_deep_dig_runner.assess_revenue_potential()` only classifies as `medium`/`high` when
findings text contains BOTH a `$<amount>` pattern AND a deal keyword (`deal`, `option`, `royalty`).

**Example failure**: Berkeley Pit dig found "$23 million output" (1888) but classified as `none`
because "output" is not in the keyword set, and the $23M is historical not a current deal.

**Fix needed**: Broaden keyword set to include `output`, `production`, `value`, `worth`,
`estimated`, `potential`, `acquisition`, `investment`.

### 2. Extractor LLM is a stub

`serendipity_extractor.extract_side_findings_with_llm()` returns `[]` — no automatic side-finding
capture from SearXNG results. All current captures are manually injected. Wire to a model
via A2A (Gemini for classification).

### 3. Rounds return near-identical findings

`multi_source_intel.gather_multi_source_intel()` re-queries the same sources each round without
refining search terms based on previous round findings. All 4 rounds return the same Wikipedia
+ BLM + commodity data. Fix: pass `previous_rounds` context into the source query builder.

### 4. A2A notification param mismatch

`ecosystem_integration.py` sends `recipient` in `message/send` params, but per MEMORY.md the
A2A hub expects `to`. The code counts it as sent even if the hub silently rejects.

### 5. Cron entries not auto-provisioned

The skill's `references/overview.md` documented cron entries that did not exist in the actual
crontab. Always verify cron entries with `crontab -u successbrian -l` before assuming they're scheduled.
