# Two-Layer Cron Bug Pattern (Sep 1 2026)

## What it is
A cron job appears healthy from the scheduler layer but its actual work never executes because of a failure in the followup/execution layer.

## Two failure modes
1. **Scheduler dead, gateway healthy**: The cron scheduler process is dead or paused despite the Hermes gateway being up and API keys being valid. `last_run_at` for affected jobs stays stale (e.g., since Jun 15).
2. **Followup job queries wrong table**: The cron job runs successfully but its SQL query targets the wrong table/column, so it reports zero or stale data even though the real pipeline is healthy.

## Detection recipe
```bash
# Layer 1: check scheduler health
hermes cron list --profile <profile>
# Look for jobs with very old last_run_at timestamps

# Layer 2: check what the job actually queries
# If it's a metric-population cron, inspect its SQL against production tables
# Compare metric value in production_hourly vs direct table count
```

## Real example
`dead-mlm` profile: scheduler showed healthy gateway + valid keys, but `last_run_at` was stale since Jun 15. The job was dead at the scheduler layer despite looking alive.

`lead_scraper.email_events` vs `people.email_tracking`: a followup job queried `lead_scraper.email_events` when the actual data lived in `people.email_tracking`. The job ran fine; it was just reading from the wrong place.

## Fix hierarchy
1. Resume/restart the scheduler if Layer 1 is dead
2. Patch the SQL/query path if Layer 2 targets the wrong source
3. Verify with a direct table query before trusting the metric again
