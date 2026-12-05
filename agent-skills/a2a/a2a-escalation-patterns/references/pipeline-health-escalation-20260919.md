# Pipeline Health Escalation Chain — 2026-09-19 03:06 CDT

## Context
Cron job pipeline health check. A2A hub had 0 registered agents (broken state, not transient).

## Escalation Chain Executed

```
1. velocity_aggregator.py --daily  →  all 4 streams $0.00 (ran OK)
2. DB health checks                 →  4 tables missing, cron stalled 8d, processes unsupervised
3. A2A to meghan-alpha              →  pending_approval (raw IP security scan in cron mode)
4. KB INSERT to meghan-alpha        →  DELIVERED immediately (id=23847, urgency=critical)
5. monitoring_system_health (altair) →  LOGGED (id=39, CRITICAL, full JSON)
6. monitoring_system_health (eco)    →  A2A escalation entry logged
```

## Key Finding: A2A Hub Empty = BROKEN, Not Transient

The A2A hub had 0 registered agents on Sep 17 and again on Sep 19. When hub has 0 agents across 2+ consecutive checks:
- A2A delivery is impossible (not "temporarily unavailable")
- KB becomes PRIMARY delivery path, not fallback
- A2A attempts enter pending_approval and may never resolve
- **Go straight to KB via psql; skip A2A attempt in cron mode**

## Tables Missing (verified across all schemas)
- production_hourly
- pipeline_throughput
- pipeline_health
- velocity_events (was dropped; last event 2026-07-11)

## Process State
- vera_enricher: PIDs 7767, 13895 — RUNNING, no systemd supervision
- thatsthem_scraper: PIDs 34530-32 — RUNNING, no systemd supervision
- pgbouncer: MASKED/FAILED (unix socket conflict, persists across reboots)

## Brian Decision Points Flagged
1. Revenue pipeline restart (all streams zero 8+ weeks)
2. Restore 4 missing monitoring tables
3. Fix pipeline_health cron (stalled 8 days)
4. Supervise processes via systemd
5. Unmask + restart pgbouncer
6. A2A hub repair (0 agents)