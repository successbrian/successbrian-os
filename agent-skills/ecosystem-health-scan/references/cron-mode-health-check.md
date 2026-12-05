# Cron-Mode Health Check — Confirmed Procedure

Verified procedure for running ecosystem health checks as a cron job (no user present). Confirmed working Sep 17 2026.

## Check Sequence
1. Run velocity_aggregator.py --daily to refresh metrics
2. Query monitoring_system_health in altair DB for stale entries (>30min)
3. Verify table existence before querying production_hourly/pipeline_throughput/pipeline_health/velocity_events (they are in ecosystem_central, NOT altair)
4. Check process health: ps aux | grep -E 'vera_enricher|thatsthem' + check elapsed time vs CPU
5. Check staleness: monitoring_system_health entries, velocity_events freshness
6. Log results: INSERT into monitoring_system_health in altair

## A2A Alert (Cron Mode)
Write JSON to ~/.a2a-alert when no user is present. Read ~/A2A-INBOX.md and clear both files after delivery.

## Sep 17 2026 Findings
- velocity_aggregator: All 4 streams at zero (revenue DEAD)
- monitoring_system_health: 6 new entries; 8 prior stale (>6h)
- production_hourly/pipeline_throughput/pipeline_health/velocity_events: Missing from altair, in ecosystem_central
- vera_enricher: Systemd inactive, PID 56529 running
- thatsthem scrapers: 3 stale (PIDs 15862/40001/40112, 5-9 days)
- A2A alert written to ~/.a2a-alert, delivered to meghan-alpha

## Related
- ecosystem-health-scan SKILL.md Technical Pipeline Health Check section
- references/table-existence-pre-flight.md
- references/stale-process-detection.md