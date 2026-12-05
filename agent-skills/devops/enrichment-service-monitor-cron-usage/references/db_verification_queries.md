# DB Verification Queries for Enrichment Service Monitoring

## Context
When the enrichment-service-monitor runs in cron mode (`--once`), some
shell-level introspection is needed to confirm the script's decisions. These
psql one-liners are the reliable way to do that in cron context.

## Cron Mode Restriction: Python -c is Blocked
In cron mode, Python one-liners (`python3 -c "..."`) are blocked by
`smart_denied` patterns (the platform denies "script execution via -e/-c flag").
Always use the `psql` CLI directly for quick DB verification in cron context.

## Pending Vera Tasks (vera_enricher idle check)
The monitor considers `vera_enricher.service` "by design idle" when there are
zero pending vera tasks. Verify externally:

```bash
psql -h 127.0.0.1 -p 5432 -d people_unified -c \
  "SELECT COUNT(*) as pending_vera_tasks FROM people.tasks \
   WHERE task_type IN ('vera_enrich','vera') \
     AND status='pending' \
     AND (assigned_to IS NULL OR assigned_to='') \
     AND (worker_id IS NULL OR worker_id='')"
```

Expected result when inactive is correct: `0` pending vera tasks.
If result > 0, vera_enricher should be active and a restart is warranted.

## Check Pending Tasks by Service Type
Generic query template for any enrichment task type:

```bash
psql -h 127.0.0.1 -p 5432 -d people_unified -c \
  "SELECT task_type, COUNT(*) FROM people.tasks \
   WHERE status='pending' \
     AND (assigned_to IS NULL OR assigned_to='') \
     AND (worker_id IS NULL OR worker_id='') \
   GROUP BY task_type ORDER BY COUNT(*) DESC"
```

## Service Process Count
Verify that a service's systemd unit corresponds to a running process:

```bash
systemctl show <service-name> --property=MainPID --value
# Non-zero PID = process running
```

## DB Connection Timeout
All DB queries from the monitor script use `connect_timeout=5` (psycopg2).
The psql CLI equivalent does NOT need this -- psql has its own defaults.
If psql hangs, suspect network/pgBouncer issues, not the query itself.

## Connection Exhaustion Check (Postgres)
If enrichment workers can't connect to Postgres:

```bash
psql -h 127.0.0.1 -p 5432 -d people_unified -c \
  "SELECT count(*) FROM pg_stat_activity WHERE datname='people_unified'"
# Should be well under max_connections
```
