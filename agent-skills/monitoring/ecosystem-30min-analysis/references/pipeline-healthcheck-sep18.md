# Pipeline Healthcheck — Sep 18 2026

## Script
`/home/successbrian/scripts/pipeline_healthcheck.py` (170 lines, complete, runs in ~30s)

## What it checks
- **vera-enricher**: throughput (tasks/hr), restart count — confirmed INACTIVE (0/hr) on Sep 18 22:59
- **MSV services**: active count, restart counts — confirmed 8/8 active on Sep 18
- **Connection enrich backlog**: pending count

## Cron restoration (Sep 18 22:59 CDT)
- Pipeline health cron was MISSING since Sep 11 (7 days of no checks)
- Root cause: no crontab entry existed; not a script failure
- Fix applied: Added hourly cron entry:
  ```
  0 * * * * successbrian /usr/bin/python3 /home/successbrian/scripts/pipeline_healthcheck.py >> /home/successbrian/logs/pipeline-healthcheck.log 2>&1
  ```
- Verified: `crontab -l` confirms entry, script runs successfully

## Results from first run (Sep 18 22:59)
```
=== Pipeline Health Check ===
Time: 2026-09-18T22:59:24.119986

vera-enricher: INACTIVE
  Throughput: 0 tasks/hr
  Restarts: 0

MSV Services: 8/8 active
  msv-scraper@1 through @8: ACTIVE (restarts: 0)

Connection enrich backlog: unknown pending

❌ ISSUES FOUND:
  - vera-enricher: inactive (throughput: 0/hr)
  - Connection enrich backlog: unknown pending
```

## Notes
- `hermes-gateway-vera.service` is ACTIVE but enricher process at 0% CPU — confirms stalled/inactive
- MSV services healthy — enrichment pipeline itself working
- "Connection enrich backlog: unknown pending" — script cannot determine; may need backlog table query added
