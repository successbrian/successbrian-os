# fix_registry Table Gap — Sep 15-16 2026

## Problem
`fix_registry` table does NOT exist in ANY database on the K11-Alpha cluster: altair, leads_db, ecosystem_central — all return "relation does not exist".

## Impact
- Lyra pipeline monitor crashes on health check referencing this table
- Mavity Watchdog flagged Lyra as down at 2026-09-15 21:45 CDT due to this crash
- Lyra service is currently ACTIVE (running) but the health check error persists

## Origin
Mavity Watchdog A2A alert at 2026-09-15 21:45:39 CDT: "Lyra was down. Heartbeat stale." Followed by: "Lyra 15-min health check crashed: relation 'fix_registry' does not exist"

## Current Status (verified 2026-09-16 21:47 CDT)
- Lyra-pipeline-monitor.service: ACTIVE/RUNNING
- Lyra was operational at crash time (auto-fixing MSV scrapers, routing issues)
- fix_registry table absent from ALL databases checked
- No A2A alert currently in ~/.a2a-alert

## Resolution Options
1. Create the table — needs schema definition and Brian's approval
2. Update Lyra config — remove fix_registry reference from health check
3. Create a stub/empty table — minimal schema to prevent crash
4. Leave as-is — Lyra runs fine without it (evidence: service active)

## Verification SQL
SELECT datname FROM pg_database; — then for each: \c <dbname>; SELECT * FROM fix_registry;

## Notes
This table may have existed in a previous deployment and was dropped during migration. Lyra's health check config should handle its absence gracefully. Do NOT create without confirming schema requirements.