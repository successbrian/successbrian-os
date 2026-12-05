# Cycle Execution at Scale — Pipeline Timing & Storage Patterns

## Pipeline Query Timeout at 420K+ Records

The canonical cycle script's pipeline audit queries take >60s on a 420K+ pipeline:

| Query | Timing @ 420K | Notes |
|-------|----------------|-------|
| Pipeline total (fast) | <1s | Simple COUNT on indexed pipeline column |
| Score tier breakdown | ~35-45s | Individual fast queries per tier replace the CASE aggregate |
| Email coverage (COUNT DISTINCT JOIN) | ~45-60s | Slowest — JOIN across pipelines→emails on millions of rows |
| Sent count (EXISTS subquery) | <5s | EXISTS subquery avoids hash join |
| Enrichment status (LIMIT sample) | ~2s per 100K sample | LIMIT subquery avoids full hash join |

**Required timeout:** Always use `timeout=120` or `timeout=180` in `terminal()` when running the cycle script from Hermes cron. The default 60s will kill the script before the email coverage query completes.

## Cycle Log Storage Under Cross-Profile Guard

When a city scout runs under its own Hermes profile (e.g. `oliabo-atlanta`) but the `oliabo-search-cycle` skill's reference directory lives under the `default` profile, the cross-profile write guard blocks writing cycle logs to the shared skill path.

**Workaround pattern:**
```
~/.hermes/profiles/<agent-name>/cycle-logs/search-cycle-YYYY-MM-DD-HHMM.md
```

Create the directory if needed:
```bash
mkdir -p ~/.hermes/profiles/<agent-name>/cycle-logs/
```

Do NOT use `cross_profile=True` unless the user explicitly directs it — the guard exists to prevent accidental contamination of another profile's skill tree.

## Event Discovery During Standard Cycles

During the web-search phase of a standard (heartbeat-only) cycle, the scout may discover new events not yet in `people.events`. When this happens:

1. Flag in the orchestrator report via `event_mentions: <count>` (most scripts set this to `0` by default — update it when you actually find events)
2. List each new event with name, date, and location in the cycle output text
3. Optionally insert into `people.events` if the orchestrator has a standing directive to auto-insert

## Scraper Table vs Pipeline Divergence

When `lead_scraper.oliabo_leads` (city-filtered) grows while the pipeline (`people.pipelines WHERE pipeline='oliabo_city'`) stays flat, scraper rows are accumulating but no pipeline INSERT is running. This is a known divergence pattern — the scraper writers and pipeline linker may be running on different schedules or under different agents. Track the gap across consecutive cycles and report it in cycle summaries.

## Cross-Profile Sources: psql Over Socket Auth

On the host where the agent runs (K11-Alpha), psql works via Unix socket peer authentication:

```bash
psql -U successbrian -d people_unified
# No password needed — socket auth trusts the OS user
```

This bypasses the PGPASSFILE dependency that remote connections require. Use this for local pipeline queries in cycle scripts; use PGPASSFILE only when connecting from a different host.
