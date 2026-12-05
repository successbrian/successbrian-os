# SearXNG Pipeline Status Report - 2026-06-27 14:50

## Pipeline Summary

| Table | Status | Count |
|-------|--------|-------|
| searxng_raw.pending | ⚠️ CRITICAL | 20,740 |
| searxng_raw.routed_to_36 | ⚠️ BACKLOG | 261 |
| searxng_raw.done | OK | 5,386 |
| searxng_search_queue.pending | EMPTY | 0 |

## Running Services

- **searxng-worker.service** (systemd): Active - collecting results
- **qwen_task_daemon.py**: Active - processing tasks
- **searxng_processor_daemon.py** (PID 57943): Active - processing raw entries
- **searxng_worker.py** (PID 56503 + 57943): Active - searching pending queries

## Training Progress

| Metric | Value |
|--------|-------|
| Current Step | 435/709 |
| Epoch | 0.614 |
| Loss | 0.645 (converging) |
| Training Rate | ~1 step/hour (CPU) |

## Bottlenecks Detected

1. **QUEUE_EMPTY_WHILE_RAW_BACKLOG** - searxng_search_queue is empty but searxng_raw has 20k+ pending
2. **EXTRACTION_BACKLOG_HIGH** - 261 items waiting for Qwen 3.6 extraction  
3. **RAW_PENDING_CRITICAL** - 20,740 raw entries pending triage

## Recommendations (from status report)

1. Clear raw backlog: Migrate 20k+ searxng_raw entries to people.tasks for processing
2. Increase processor capacity: Bump MAX_PER_CYCLE from 5 to 20, MAX_WORKERS from 2 to 8
3. Fix bridge filter: Change to accept snippet>30 chars (currently rejects all due to raw_content length)
4. Decommission old path: Once backlog cleared, stop old processor to avoid confusion