---
name: qwen-task-integration
description: Agent-to-agent search queue pattern and SearXNG pipeline for local LLM processing
version: 1.1.0
author: Altair / SuccessBrianOS
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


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
- Qwen 2.5 triage → routing by name count

## Qwen Triage Rules

Processor uses Qwen 2.5 for fast binary/triage questions (5s polling loop):
1. "Is this PERSON or BUSINESS? Answer: person/business/unclear"
2. "How many PERSON NAMES are mentioned? Answer: <number>"
3. Extract if person=True and names≥1

**Routing (searxng_raw status lifecycle):**
- `names == 1` → Qwen 2.5 extracts → status `done` (inserted to people.people)
- `names >= 2` → status `routed_to_36` (needs Qwen 3.6 full extraction)
- No names → `triage_skip` or `triage_skipped`

**Bridge (routed_to_36 → tasks):** Script: `/home/successbrian/.hermes/scripts/bridge_routed_to_tasks.py` — the ACTIVE copy (the cron `bridge-routed-to-tasks` job runs from workdir `/home/successbrian/.hermes/scripts`). The `/home/successbrian/searxng-pipeline/bridge_routed_to_tasks.py` copy is STALE (writes the wrong `queued_to_tasks` status, no duplicate detection, subprocess-psql peer-auth risk). See `searxng-qwen-pipeline/references/bridge-script-location-divergence-aug-22-2026.md`. **Correction note:** an earlier version of this skill claimed the `.hermes/scripts` path was stale — that was backwards.
- Selects `searxng_raw WHERE status='routed_to_36'`
- Inserts `people.tasks` with `task_type='qwen3.6_task'` and priority 8
- Marks raw item status `bridged_to_tasks`
- A separate daemon consumes `qwen3.6_task` items for Qwen 3.6 extraction

**⚠️ Parked qwen3.6_task = INTENTIONAL (Kilo gateway block, since Aug 2026).** If you see `qwen3.6_task` items sitting `pending` in people.tasks (e.g. 19 items since Aug 3), DO NOT "recover", force-run, or re-bridge them. Kilo gateway (:11436) blocks qwen3.6 — the error BODY has changed shape over time: originally `HTTP 402 Payment Required` (upstream credits exhausted), then (Aug 13 12:10 config rewrite by `model-selector.py`) `Model 'qwen3.6-batch:35b-a3b-q4_K_M' is not allowed because it is not a free model` (model dropped from the gateway allowlist). Either way the combined daemon (`/home/agents/workspace/qwen_task_daemon.py`) would claim them and mark them fake `done` errors → REAL LEAD DATA LOSS. `/home/agents/workspace/qwen25_only_daemon.py` deliberately claims ONLY `qwen2.5_task` via local Ollama (:11434) and never touches qwen3.6_task. `pipeline-healthcheck.timer` watchdog stays conservative on ANY error body ("gateway unknown body, staying conservative") and only relaunches the combined daemon when the gateway BODY returns healthy for the configured model — so a model dropped from the allowlist keeps the daemon down even after credits are restored. Until the gateway accepts the configured model: leave parked tasks `pending`, report the blocker, and never run `recover_orphaned_tasks.py` against them. Full diagnostics live in the `searxng-qwen-pipeline` skill (`references/kilo-gateway-402-stall-aug-2026.md`, `references/kilo-gateway-402-stall-aug-05-2026.md`, `references/kilo-gateway-error-signature-change-aug-14-2026.md`) — that skill is the canonical home for this pipeline's operational history.

See `references/qwen-task-integration.md` for full pipeline details, monitoring commands, and common state tables.

## Correction System

`corrections.py` reads `searxng_corrections` table for real-time improvements:

```python
from corrections import Corrections
corrections = Corrections()  # Loads unapplied corrections

# Filter before extraction
if corrections.is_false_person(content):
    skip_extraction()

# Correct names after extraction
corrected = corrections.correct_name(bad_name)
```

See `references/searxng-correction-system.md` for full pattern.

## Monitoring

```bash
# Full pipeline status
python3 /home/successbrian/searxng-pipeline/status.py

# Quick status counts
psql people_unified -c "SELECT status, COUNT(*) FROM searxng_raw GROUP BY status ORDER BY status"
psql people_unified -c "SELECT status, COUNT(*) FROM searxng_search_queue GROUP BY status ORDER BY status"
psql people_unified -c "SELECT task_type, status, COUNT(*) FROM people.tasks GROUP BY task_type, status ORDER BY task_type"

# Bridge dry-run (check what would be bridged)
psql people_unified -c "SELECT id, query, collected_at FROM searxng_raw WHERE status='routed_to_36' ORDER BY collected_at"

# Watch daemons
screen -r searxng-daemon
screen -r searxng-proc
```

See `references/qwen-task-integration.md` for the full status lifecycle diagram and common pipeline state table.

## Integration Points

- **MSV Pipeline**: Uses same pattern, processes pending_maigret people
- **Holehe Pipeline**: Same structure, watches for people with emails
- **Social Scrapers**: Read from people.tasks WHERE task_type IN ('msv_lookup', 'vera_enrich')

## References
- `references/searxng-correction-system.md` — Teacher-Student correction feedback loop
- `references/qwen-task-integration.md` — Full pipeline lifecycle, monitoring, bridge details
- `templates/qwen_autopilot_template.py` — Template for Qwen-based automation scripts
- `templates/qwen_task_puller.py` — Template for pulling qwen tasks from people.tasks