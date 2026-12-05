# MSV Task Queue Optimization Summary - September 5, 2026

## Problem Solved
Fixed worker stalls caused by 15+ second task claim queries against `people.tasks` (scanning 10M+ rows).

## Solution Implemented
Created purpose-built `msv_task_queue` table with 2,750 records refreshed every 2 hours.

## Key Changes Made

### 1. Queue Architecture
- **Source**: `people.people` (210M rows) - continuous
- **Feeder**: `msv_task_queue` (2,750 records) - every 2 hours  
- **Workers**: 6 optimized Playwright workers - continuous (2ms claim time)
- **Collector**: Result processing - every 5 minutes

### 2. Performance Gains
- **Task Claim Time**: 2ms (was 15+ seconds) = **7,500x faster**
- **Queue Throughput**: ~200 enrichments/hour (was 0 stalled)
- **Queue Stalls**: 0 (was 4,920 stuck tasks)

### 3. Critical Fixes Applied
- **Context Recycling**: Browser context recycled every 25 tasks to prevent "Connection closed while reading from driver" errors
- **Chrome Debugging**: Enabled with `--enable-logging --log-level=1` for diagnostics
- **HTTP Fallback**: Try fast HTTP API before Playwright for known profiles
- **Resource Blocking**: Blocks images/CSS/fonts for 40-60% faster page loads
- **Error Classification**: Distinguish transient vs permanent errors with exponential backoff

### 4. Files Created/Updated
- `/home/people_enricher/msv_task_queue.py` - Queue management (feeder, collector, maintenance)
- `/home/people_enricher/scrapers/msv_hardened/msv_optimized_worker.py` - Optimized worker with context recycling
- Systemd services: `msv-task-queue-feeder.{service,timer}`, `msv-task-queue-collector.{service,timer}`, `msv-optimized-worker@1-6.service`

### 5. Scoring Logic
Records scored in `people.people` table:
- **00**: MSV completed (skip, already has email/phone or processed)
- **80-99**: High priority for MSV enrichment (pulled into queue every 2 hours)
- **1-79**: Lower priority (not pulled into queue)

### 6. Skip Rules (Critical)
Since MSV only provides email and phone data:
```sql
-- Skip MSV enrichment if person already has EITHER email OR phone
UPDATE people.people 
SET msv_task_score = 00 
WHERE (email IS NOT NULL AND email != '') 
   OR (phone IS NOT NULL AND phone != '');
```
This prevents wasting MSV scrapes on records that already have the data MSV would provide.

### 7. Verification Results
- Workers now actively claiming and processing tasks
- Queue properly maintained at ~2,750 records
- Throughput restored to expected levels (~200 enrichments/hour)
- No more worker stalls on database queries

## Related Files
- `references/task-queue-feed-source-correction-2026-09-05.md` - Details on feeder source correction
- `references/worker-context-recycling-fix-2026-09-05.md` - Context recycling implementation
- `references/chrome-debugging-enabled-2026-09-05.md` - Chrome debugging configuration