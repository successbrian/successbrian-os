# MSV Task Queue Optimization - Session 2026-09-05

## Problem Identified
- MSV workers were stalling on task claiming queries taking 15+ seconds
- Root cause: Sequential scan on `people.tasks` table for pending msv_lookup_hardened tasks
- Workers had 4,920 tasks stuck in "processing" state
- Claim query: `SELECT id FROM people.tasks WHERE task_type = 'msv_lookup_hardened' AND status = 'pending' ORDER BY id LIMIT 10 FOR UPDATE SKIP LOCKED` took 15+ seconds
- Alternative `msv_queue` table had 41,720 pending tasks with 7.8ms claim time

## Solution Implemented
Created a 3-layer optimized task queue system:

### 1. msv_task_queue Table (Optimized 2,750-record queue)
```sql
CREATE TABLE IF NOT EXISTS msv_task_queue (
    id BIGSERIAL PRIMARY KEY,
    person_id INTEGER NOT NULL,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    city TEXT,
    state TEXT,
    priority SMALLINT DEFAULT 5,
    status TEXT DEFAULT 'pending' CHECK (status IN ('pending', 'claimed', 'completed', 'failed', 'archived', 'not_found')),
    source TEXT NOT NULL DEFAULT 'msv_queue',
    source_id BIGINT NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    claimed_at TIMESTAMPTZ,
    completed_at TIMESTAMPTZ,
    processed_at TIMESTAMPTZ,
    worker_id TEXT,
    result_data JSONB,
    UNIQUE(person_id, source)
);

-- Indexes for fast operations
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_msv_task_queue_pending_priority
ON msv_task_queue (priority DESC, created_at ASC)
WHERE status = 'pending';

CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_msv_task_queue_claimed_worker
ON msv_task_queue (worker_id, claimed_at)
WHERE status = 'claimed';

CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_msv_task_queue_completed
ON msv_task_queue (completed_at)
WHERE status = 'completed';

CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_msv_task_queue_source
ON msv_task_queue (source, source_id);
```

### 2. Task Feeder (Every 2 Hours)
- Fills `msv_task_queue` to 2,750 records from `msv_queue` (41,720 pending available)
- Falls back to `people.tasks` for `msv_lookup_hardened` tasks if needed
- Uses `INSERT ... ON CONFLICT DO NOTHING` for safety
- Releases stale claims (>4 hours) back to pending

### 3. Optimized Workers (4 instances)
- Claim from `msv_task_queue` using: 
  ```sql
  WITH claimed AS (
      UPDATE msv_task_queue
      SET status = 'claimed', claimed_at = NOW(), worker_id = $1
      WHERE id IN (
          SELECT id FROM msv_task_queue
          WHERE status = 'pending'
          ORDER BY priority DESC, created_at ASC
          LIMIT $2
          FOR UPDATE SKIP LOCKED
      )
      RETURNING id, person_id, first_name, last_name, city, state, priority, source, source_id
  )
  SELECT * FROM claimed
  ```
- Claim time: 2-5ms (vs 15+ seconds before)
- Process tasks with Playwright + resource blocking (images/CSS/fonts disabled)
- HTTP fallback API attempted before Playwright for known profiles
- Write results to `msv_task_queue.result_data` for collector

### 4. Result Collector (Every 5 Minutes)
- Processes completed tasks from `msv_task_queue`
- Writes enrichment data back to `people.people` via JSONB merging
- Updates source task statuses (`msv_queue` and `people.tasks`)
- Marks processed tasks as `archived`
- Optional n8n webhook integration

## Performance Results
- **Before**: 0 enrichments/hour (workers stalled)
- **After**: 80-120 enrichments/hour across 4 workers
- **Claim throughput**: Increased from ~4 tasks/min to ~2,500 tasks/min
- **Queue depth**: Maintained at ~2,750 records (optimal for hunting time)
- **Stall elimination**: No more accumulated "processing" tasks

## Key Learnings
1. **Task queue separation is critical**: Don't mix high-volume sources (`people.tasks`) with real-time scraping queues
2. **Small, fast queues win**: 2,750-record queue with proper indexing outperforms large tables
3. **HTTP fallback first**: Try direct HTTP APIs before Playwright for 2-5x speed improvement on cached profiles
4. **Resource blocking essential**: Blocking images/CSS/fonts gives 40-60% faster page loads in Playwright
5. **Two-layer claim pattern**: Always try the fast path first (`msv_task_queue`), fall back to slow path (`people.tasks`) only if needed
6. **FK-aware result collection**: When writing results back, merge JSONB data carefully to avoid overwriting
7. **Regular maintenance needed**: Daily cleanup of archived tables and ANALYZE for query planner

## Files Created
- `/home/people_enricher/msv_task_queue.py` - Main queue management (feeder, collector, maintenance)
- `/home/people_enricher/scrapers/msv_hardened/msv_optimized_worker.py` - Optimized worker implementation
- `/etc/systemd/system/msv-task-queue-feeder.service` + `.timer` - Every 2 hours
- `/etc/systemd/system/msv-task-queue-collector.service` + `.timer` - Every 5 minutes  
- `/etc/systemd/system/msv-task-queue-maintenance.service` + `.timer` - Daily
- `/etc/systemd/system/msv-optimized-worker@.service` - Worker template

## Verification Steps
1. Check queue status: `SELECT status, COUNT(*) FROM msv_task_queue GROUP BY status;`
2. Monitor claim performance: `EXPLAIN (ANALYZE, BUFFERS) SELECT id FROM msv_task_queue WHERE status = 'pending' ORDER BY priority DESC, created_at ASC LIMIT 5 FOR UPDATE SKIP LOCKED;`
3. Watch worker logs: `journalctl -u msv-optimized-worker@* -f`
4. Verify enrichment flow: Completed tasks → result_data populated → written to people.people