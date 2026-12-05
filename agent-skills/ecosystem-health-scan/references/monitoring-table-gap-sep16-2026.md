# Monitoring Table Gap — Sep 16 2026

## Status
Checked against `altair` database at 18:29 CDT Sep 16 2026.

| Table | Exists in altair? | Notes |
|-------|-------------------|-------|
| monitoring_system_health | ✅ YES (just created) | Was missing before this check; manually created |
| production_hourly | ❌ NO | Does not exist in altair; likely in ecosystem_central |
| pipeline_throughput | ❌ NO | Does not exist in altair; likely in ecosystem_central |
| pipeline_health | ❌ NO | Does not exist in altair; likely in ecosystem_central |
| velocity_events | ❌ NO | Does not exist in altair; likely in ecosystem_central |

## Key Finding
`velocity_aggregator.py` connects to `ecosystem_central` database. Monitoring tables documented in `references/pipeline-health-check-queries.md` are expected in `ecosystem_central`, NOT `altair`. When running health checks from altair, these tables return "relation does not exist."

## Action Required
- Verify which database holds the production monitoring tables
- Create monitoring tables in altair if cross-database visibility needed
- Update reference docs to specify target database per table
