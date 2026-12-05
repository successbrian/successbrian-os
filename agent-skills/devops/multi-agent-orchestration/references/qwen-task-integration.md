# Agent-to-Agent Search Queue Pattern

## Overview
Any Hermes agent can submit search requests to a shared queue. A daemon processes them continuously, storing results for downstream LLM processing.

## Shared Queue Interface

Script: `/home/successbrian/searxng-pipeline/searxng_queue.py`

```python
# From any agent's Python script:
sys.path.insert(0, "/home/successbrian/searxng-pipeline")
from searxng_queue import submit_search

queue_id = submit_search(
    agent_id="oliabo-edina",
    query='"Edina MN" "network marketing" site:linkedin.com',
    priority=8,
    context={"city": "Edina", "source": "scout"}
)
```

## Queue Schema

```sql
searxng_search_queue:
  id          SERIAL PRIMARY KEY
  agent_id    TEXT NOT NULL      -- Who submitted
  query       TEXT NOT NULL      -- Search query string
  priority    INTEGER (1-10)     -- Higher = faster processing
  submitted_at TIMESTAMP          -- Auto NOW()
  status      TEXT DEFAULT 'pending'  -- pending/done/failed/processing
  context     JSONB              -- Extra metadata
  result_count INTEGER DEFAULT 0 -- How many results
  processed_at TIMESTAMP
```

## Daemon Architecture

Two screen sessions manage the pipeline:

### Collector (searxng-daemon)
- Polls `searxng_search_queue` every 45 seconds
- Max 3 queries per cycle (rate-limited)
- Writes raw results to `searxng_raw` table
- Updates queue status: pending → done/failed

### Processor (searxng-proc)
- Polls `searxng_raw` every 10 seconds
- Max 5 items per cycle
- Qwen 2.5 triage → routing

## Status Lifecycle (searxng_raw)

```
pending → [Qwen 2.5 triage]
            ├── routed_to_36  (multi-name results → Qwen 3.6 full extraction)
            ├── done          (single-name, extracted to people.people)
            ├── failed        (triage error / parse failure)
            ├── cancelled     (manually cancelled)
            ├── triage_skip   (not a person/business)
            └── bridged_to_tasks (routed_to_36 item moved to people.tasks)
```

Routed items (routed_to_36 status) are consumed by `bridge_routed_to_tasks.py`:

Script: `/home/successbrian/.hermes/scripts/bridge_routed_to_tasks.py`

This script:
1. Selects `searxng_raw` rows WHERE `status = 'routed_to_36'`
2. Creates a `people.tasks` entry with `task_type='qwen3.6_task'` and priority 8
3. Marks the raw item as `bridged_to_tasks` to prevent double-processing

Task schema insert:
```sql
INSERT INTO people.tasks (person_id, task_type, notes, prompt_data, priority, status)
VALUES (1, 'qwen3.6_task', 'Process routed_36 item #<raw_id>: <query>', 
        '{"raw_id": "<raw_id>", "prompt": "<raw_json>"}'::jsonb, 8, 'pending');
```

The pending `qwen3.6_task` queue is consumed by a daemon that processes them with Qwen 3.6 for full extraction.

## Monitoring

```bash
# Full pipeline status
python3 /home/successbrian/searxng-pipeline/status.py

# Quick status counts
psql people_unified -c "SELECT status, COUNT(*) FROM searxng_raw GROUP BY status ORDER BY status"
psql people_unified -c "SELECT status, COUNT(*) FROM searxng_search_queue GROUP BY status ORDER BY status"
psql people_unified -c "SELECT task_type, status, COUNT(*) FROM people.tasks GROUP BY task_type, status"

# Bridge dry-run (check what would be bridged)
psql people_unified -c "SELECT id, query, collected_at FROM searxng_raw WHERE status='routed_to_36' ORDER BY collected_at"

# Watch collector
screen -r searxng-daemon

# Watch processor
screen -r searxng-proc
```

## Common Pipeline States

| State | Meaning | Action |
|---|---|---|
| search_queue pending = 0 | No new queries submitted | Normal if no active prospecting |
| search_queue done > pending | Pipeline draining successfully | Normal |
| searxng_raw pending > 0 | Results waiting for triage | Processor may be behind — check screen sessions |
| searxng_raw routed_to_36 > 0 | Items ready for bridge | Run bridge script or check daemon |
| people.tasks qwen3.6_task pending backlog growing | Bridge moving items but daemon consuming slower | Scale Qwen 3.6 daemon or poll interval |
| All queues empty or stalled | Pipeline is idle upstream | Seed search queue or check agent submitters |

## Integration Points

- **MSV Pipeline**: Uses same pattern, processes pending_maigret people
- **Holehe Pipeline**: Same structure, watches for people with emails
- **Social Scrapers**: Read from people.tasks WHERE task_type IN ('msv_lookup', 'vera_enrich')

## References
- `searxng-correction-system.md` — Teacher-Student correction feedback loop
- `qwen_autopilot_template.py` — Template for Qwen-based automation scripts
