# Ecosystem Health Check

Location: `scripts/ecosystem_health.py` in altair profile
Cron: `altair-ecosystem-health` (0 1 * * *, no_agent=true)
DB table: `llm_trainer.altair.ecosystem_health`

## Checks performed

1. **Gateways** — A2A hub, OpenClaw gateway, Hermes gateway (all must be active)
2. **Pipeline** — completed/failed tasks in 24h, failure rate, stale tasks >24h
3. **Grading quality** — pattern match rate, tier distribution, total graded
4. **Disk** — root partition usage
5. **Training** — active training processes

## Metrics recorded

Each run INSERTs into `altair.ecosystem_health`:
- gateways_ok, pipeline_completed, pipeline_failed
- stale_tasks, pattern_match_rate, grading_total
- disk_use_pct, issues_found

## Improvement suggestions

Auto-generates prioritized suggestions:
- pattern_match_rate < 10% → "Add more MARKET_VALUES patterns"
- failure_rate > 10% → "Check error logs, rate limits, DB connections"
- stale_tasks > 100 → "Run task cleanup"
- gateways down → "Restart gateway, check logs"
- disk > 90% → "Clean logs, checkpoints, cache"
