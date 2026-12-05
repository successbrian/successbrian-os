# MSV Production Check Fix - Aug 30 2026

## Problem
The SBOS Autonomous Monitor's `msv_production` health check was querying the wrong table:
- **Incorrect**: `gamma_fleet.msv_queue` (dead since Jun 22 2026)
- **Correct**: `people.people.msv_date` (active enrichment path)

## Impact
- Monitor reported `msv_production` as CRITICAL (<200/hr) even though actual MSV enrichment was healthy
- The gamma_fleet pipeline had been dead since June 22, 2026
- Actual MSV enrichment flowed through the `people_enricher` system writing to `people.people.msv_date`
- Created false alarms and wasted investigation time

## Root Cause
The health check was legacy code that hadn't been updated when the MSV enrichment pipeline migrated from the gamma_fleet system to the people_enricher system.

## Fix Applied
Updated the `msv_production` health check in `/home/successbrian/sbos_monitor.py` to:
1. Query `people.people` table for rows where `msv_date` is not null and within last hour
2. Count these as active MSV enrichments
3. Added clear documentation about the dead gamma_fleet pipeline

## Verification
After the fix:
- `msv_production` health check returned HEALTHY (showing 4,503 enrichments/24h)
- Matched actual throughput from people_enricher system
- No more false critical alerts

## Files Modified
- `/home/successbrian/sbos_monitor.py` - Updated msv_production check logic
- `devops/sbos-autonomous-monitor/SKILL.md` - Updated documentation

## Lesson Learned
Always verify that health checks are monitoring the active data path, not legacy/dead systems. When pipelines migrate, health checks must be updated accordingly.