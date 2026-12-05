# Enrichment Monitoring Architecture - September 2026

## Key Distinction: Scrapers vs Processors

Enrichment monitoring requires understanding two distinct layers:

### Layer 1: Task Generation (Scrapers)
Services that CREATE enrichment tasks in the database:
- `vera_enricher.service` - Creates vera_enrich tasks (task processor, not just scraper)
- `enrichment-monolith.service` - Generates holehe_enrich tasks every 5 minutes
- `msv-worker@*.service` - MSV scrapers that create msv_lookup tasks in ecosystem_central
- `msv-scraper@*.service` - MSV scrapers that create msv_lookup tasks
- `msv-firefox@*.service` - MSV Firefox scrapers that create msv_lookup tasks
- `verified-msv-scraper@*.service` - Verified MSV scrapers that create verified msv_lookup tasks

### Layer 2: Task Processing (Workers)
Services that CONSUME tasks from people_unified.people.tasks:
- `vera_enricher.py` (via vera_enricher.service) - Processes vera_enrich tasks
- `holehe_turbo.py` (multiple instances) - Processes holehe_enrich tasks
- `enrichment_worker.py` - Processes msv_enrich, maigret_enrich, and fallback tasks including verified_msv_enrich

## What the Enrichment Service Monitor Actually Monitors

The enrichment-service-monitor skill/document tracks **Layer 1 services**:
- vera_enricher.service (task generator/processor)
- enrichment-monolith.service (task generator for holehe)
- MSV scraper services (task generators for lookup tasks)

It does **NOT** monitor the actual enrichment worker processors that consume tasks from people_unified.people.tasks.

## Monitoring the Actual Enrichment Processors

To monitor enrichment health comprehensively, you must monitor both layers:

### 1. Task Generation Health (What enrichment-service-monitor covers)
- Are scraper/task generator services running?
- Are they generating tasks at expected rates?
- Use: `systemctl is-active <service>` + task queue growth metrics

### 2. Task Processing Health (What enrichment-service-monitor misses)
- Are enrichment worker processors running and consuming tasks?
- Are they making progress on the backlog?
- Use: Worker health audit pattern (see enrichment-pipeline-diagnostics skill)

## Observed State - September 2-4, 2026

During routine monitoring, the following state was observed:

### Task Generation (Generator Services)
- vera_enricher.service: **inactive** (normal - exits when queue empty)
  - Pending vera_enrich tasks: 0
  - Status: Sleeping, no work to do
- enrichment-monolith.service: **active**
  - Pending holehe_enrich tasks: 423,554
  - Recently completed cycle 716 (67.4s runtime)
- msv-worker@1,2,3.service: **active**
  - Combined pending msv_enrich tasks: ~42K
  - All three workers running
- MSV scraper services: **active**
  - Actively generating msv_lookup tasks

### Task Processing (Worker Enrichment)
- vera_enricher.py: **running** (PID 51122, sleeping)
  - Processing vera_enrich tasks when available
- holehe_turbo.py: **3 instances running**
  - Processing holehe_enrich tasks at ~310/hour
- enrichment_worker.py: **1 instance running**
  - Processing msv_enrich (~101/hour), maigret_enrich (~137/hour)
  - Fallback handler for other task types

### Task Backlogs (people_unified.people.tasks)
- holehe_enrich: 423,227 pending (~57 days at current rate)
- msv_enrich: 95,976 pending (~40 days at current rate)
- maigret_enrich: 46,912 pending (~14 days at current rate)
- verified_msv_enrich: 1,533,955 pending (~∞ - stalled)
- vera_enrich: 0 pending (no backlog)

## Critical Insights

1. **vera_enricher.service inactivity is normal**: It's designed to exit when its task queue is empty. Monitoring should only restart it if inactive AND there are pending vera_enrich tasks.

2. **Active services with backlogs are not failed**: enrichment-monolith and msv-worker services showing as active with large backlogs indicate a **processing bottleneck**, not service failure. Restarting these services would not resolve the underlying issue.

3. **The real enrichment processing capacity is insufficient**: Current worker throughput:
   - holehe: ~310/hour (needs ~10x increase to clear backlog in weeks)
   - msv_enrich: ~101/hour (needs ~10x increase)
   - maigret_enrich: ~137/hour (needs ~3x increase)
   - verified_msv_enrich: ~0/hour (stalled - requires diagnostic)

4. **verified_msv_enrich stall requires specific diagnosis**: These tasks appear to lack email or query data in prompt_data, causing the enrichment_worker.py fallback handler to fail them immediately.

## Recommended Monitoring Approach

For comprehensive enrichment health monitoring:

### Layer 1 (Task Generators) - Use enrichment-service-monitor patterns
- Monitor vera_enricher.service, enrichment-monolith.service, MSV scrapers
- Alert only when: inactive AND pending tasks > 0
- Do NOT alert on active services with backlogs (indicates processing issue)

### Layer 2 (Task Processors) - Use enrichment-pipeline-diagnostics patterns
- Run worker health audit: match enrichment worker processes to task completions
- Check throughput trends: completed tasks per hour over time
- Monitor backlogs: pending tasks by type in people_unified.people.tasks
- Diagnose stalls: examine prompt_data for stuck task types (like verified_msv_enrich)

### Key Diagnostic Queries
```sql
-- Check task processing health (worker audit)
SELECT 
  COALESCE(NULLIF(worker_id,''), 'no_worker') as worker,
  COUNT(*) as total,
  COUNT(*) FILTER (WHERE status IN ('done','completed')) as done,
  ROUND(100.0 * COUNT(*) FILTER (WHERE status IN ('done','completed')) / NULLIF(COUNT(*), 0), 1) as success_rate
FROM people.tasks
WHERE completed_at >= NOW() - INTERVAL '1 hour'
  AND task_type IN ('holehe_enrich', 'msv_enrich', 'maigret_enrich', 'verified_msv_enrich')
GROUP BY worker_id
ORDER BY done DESC;

-- Check backlogs by task type
SELECT 
  task_type,
  COUNT(*) as pending_count
FROM people.tasks
WHERE status = 'pending'
  AND (assigned_to IS NULL OR assigned_to = '')
  AND (worker_id IS NULL OR worker_id = '')
  AND task_type IN ('holehe_enrich', 'msv_enrich', 'maigret_enrich', 'verified_msv_enrich', 'vera_enrich')
GROUP BY task_type
ORDER BY pending_count DESC;

-- Check recent throughput
SELECT 
  task_type,
  DATE(completed_at) as day,
  COUNT(*) as completed
FROM people.tasks
WHERE status IN ('done', 'completed')
  AND completed_at >= NOW() - INTERVAL '24 hours'
  AND task_type IN ('holehe_enrich', 'msv_enrich', 'maigret_enrich', 'verified_msv_enrich')
GROUP BY task_type, DATE(completed_at)
ORDER BY task_type, day DESC;
```

## Relationship to Other Skills

This monitoring architecture complements:
- **enrichment-service-monitor**: Monitors task generator services
- **enrichment-pipeline-diagnostics**: Provides worker health audit and throughput analysis
- **msv-enrichment-diagnostics**: Specialized MSV pipeline troubleshooting
- **production-monitoring-resilience**: General production monitoring patterns

Together, these skills provide complete visibility from task generation through processing to completion.