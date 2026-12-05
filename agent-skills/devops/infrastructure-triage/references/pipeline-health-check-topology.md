# Pipeline Health Check — Cross-Database Topology

**Last updated**: 2026-09-18

Monitoring data for the SuccessBrianOS ecosystem spans multiple databases. A pipeline health check MUST query across databases, not just one.

## Database Map for Health Checks

| Database | Tables | Purpose |
|----------|--------|---------|
| altair | public.monitoring_system_health, public.second_brain, public.knowledge_bridge, public.system_health_checks | Operational logging, knowledge, health check records |
| ecosystem_central | public.production_hourly, public.pipeline_throughput, public.pipeline_health, public.velocity_events, public.monitoring_system_health, public.system_health_checks | Production metrics, pipeline data, velocity events |

## Standard Health Check Query Pattern

1. Velocity aggregator: cd /home/successbrian && python3 velocity_aggregator.py --daily
2. Production hourly: psql -h /var/run/postgresql -U successbrian -d ecosystem_central -c "SELECT * FROM production_hourly ORDER BY hour_bucket DESC LIMIT 24;"
3. Pipeline throughput: psql -h /var/run/postgresql -U successbrian -d ecosystem_central -c "SELECT * FROM pipeline_throughput ORDER BY snapshot_at DESC LIMIT 10;"
4. Pipeline health: psql -h /var/run/postgresql -U successbrian -d ecosystem_central -c "SELECT * FROM pipeline_health ORDER BY check_time DESC LIMIT 10;"
5. Velocity events: psql -h /var/run/postgresql -U successbrian -d ecosystem_central -c "SELECT stream, COUNT(*), MAX(timestamp), MIN(timestamp) FROM velocity_events GROUP BY stream;"
6. Monitoring health (altair): psql -h /var/run/postgresql -U successbrian -d altair -c "SELECT * FROM public.monitoring_system_health ORDER BY checked_at DESC LIMIT 10;"
7. Process checks: ps aux | grep -E 'vera_enricher|thatsthem' | grep -v grep

## Column Name Pitfalls

Table column names in monitoring tables often differ from conventional names. Always \d <table> before querying:

- production_hourly: hour_bucket (not hour)
- pipeline_throughput: snapshot_at (not checked_at)
- pipeline_health: check_time (not checked_at)
- velocity_events: timestamp (not event_at)
- system_health_checks (ecosystem): created_at (not checked_at)
- monitoring_system_health (altair): checked_at (not last_check)

## Process Supervision

Vera enricher and thatsthem scrapers frequently run as manual processes without systemd. Check BOTH ps aux AND systemctl is-active <service> — they may disagree.

## Staleness Thresholds

- Monitoring entries: >30min stale
- Velocity events: >30 days stale (CRITICAL)
- Pipeline health: >6 hours stale (CRITICAL)
- Production hourly: latest hour bucket >90min since hour end
