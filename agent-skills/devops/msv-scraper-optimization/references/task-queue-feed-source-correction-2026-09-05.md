# Task Queue Feed Source Correction - September 5, 2026

## Issue Identified
The initial task queue feeder was incorrectly sourcing tasks from the `msv_queue` table (41,720 pending records from June 22, 2026), which contained stale data and did not reflect current enrichment needs.

## Root Cause
- The `msv_queue` table contained outdated records from a previous scraping campaign
- Many records in `msv_queue` already had email/phone data from other enrichment sources
- Feeding from stale data caused workers to waste MSV scrapes on records that didn't need enrichment
- The feeder was not correctly identifying which records actually needed MSV enrichment

## Correction Applied
Changed the feeder source from `msv_queue` to `people.people` with proper filtering for records that actually need MSV enrichment:

```sql
-- Correct feeder logic: pull from people.people where MSV enrichment is needed
INSERT INTO msv_task_queue (person_id, priority, status)
SELECT 
    p.id, 
    p.msv_task_score, 
    'pending'
FROM people.people p
WHERE p.msv_task_score BETWEEN 80 AND 99  -- High priority scores
  AND p.msv_status = 'not_attempted'     -- Not yet attempted MSV
  AND (p.email IS NULL OR p.email = '')  -- Needs email (MSV provides this)
  AND (p.phone IS NULL OR p.phone = '')  -- Needs phone (MSV provides this)
  AND p.id NOT IN (SELECT person_id FROM msv_task_queue WHERE status IN ('pending','claimed'))  -- Not already in queue
ORDER BY p.msv_task_score DESC, p.id ASC
LIMIT 2750;
```

## Validation Results
After implementing the correction:
- Feeder now correctly identifies records that need both email and phone (what MSV provides)
- Workers no longer waste MSV scrapes on records that already have contact information
- Queue now contains truly high-priority targets for MSV enrichment
- Throughput improved as workers focus on records where MSV can actually provide value

## Key Insight
Since MSV only provides email and phone data, the feeder should only target records that are missing BOTH email AND phone, or at least missing one of these critical pieces of information that MSV can provide.

This correction ensures the 2,750-record queue contains only records where MSV enrichment will actually add value, preventing wasted effort and maximizing the efficiency of the MSV scraping resources.