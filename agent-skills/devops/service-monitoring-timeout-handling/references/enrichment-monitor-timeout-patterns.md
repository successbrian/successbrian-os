# Enrichment Service Monitor — Timeout Patterns

## Service Inventory (Sep 16 2026)

49 services monitored by `enrichment-service-monitor`:

| Service Pattern | Count | Start Time | Notes |
|----------------|-------|-----------|-------|
| `vera_enricher` | 1 | ~2s | Idle-by-design check via `people.tasks` (task_type='vera_enrich') |
| `enrichment-monolith` | 1 | ~2s | 5-min cycle coordinator |
| `gemini-enrichment` | 1 | ~2s | qwen2.5 task extraction |
| `msv-worker@N` | 10 | ~2s | MSV enrichment workers |
| `verified-msv-scraper@N` | 8 | ~28-30s | Playwright/Chromium init — heaviest service |
| `msv-scraper@N` | 20 | ~28-30s | Playwright/Chromium init — crash-loop risk (Sep 5) |
| `msv-firefox@N` | 8 | ~28-30s | Firefox variant, HOME must be owned by user |
| `wildcard-worker@N` | 8 | ~2s | BBB enrichment/pricing |

**Total when all healthy**: monitor completes in ~3-4 seconds (zero restarts).
**Worst case** (all 28 MSV scrapers down): ~140 seconds (within 300s cron timeout).

## Key Design Decisions

### Vera-enricher idle-by-design check
The monitor does NOT restart `vera_enricher` when both conditions are true:
1. `systemctl is-active vera_enricher` returns non-active
2. `SELECT COUNT(*) FROM people.tasks WHERE task_type='vera_enrich' AND status='pending'` returns 0

This prevents false restarts when the worker exits cleanly after draining its queue (e.g., "Queue exhausted" message). Vera enricher is a seeder — it runs, enriches a batch, and exits. The 5-minute timer ensures it gets re-checked; when new tasks arrive, it will be restarted.

**Historical bug (Sep 5)**: Query used `task_type IN ('vera_enrich', 'vera')`. The `'vera'` type doesn't exist, and including it prevented PostgreSQL from using the `idx_tasks_pending_vera` partial index on the 10.2M-row `people.tasks` table. Under high load (load 51+), the 5s statement timeout was hit consistently, returning -1 (unknown). The monitor then treated this as "no pending tasks" and skipped restarts for 24+ hours. **Fix**: query only `task_type='vera_enrich'` — returns in 103ms using the partial index.

### Per-service sleep timing
- Restart sleep: 3s (was 10s before Sep 5)
- Settle sleep: 2s (was 15s before Sep 5)
- Per-service total: ~5s (was ~25s)
- 28 services × 5s = 140s (was 336s — exceeded 300s cron timeout)

### Orphan Process Detection Gap
The monitor checks `systemctl is-active` for service status, NOT `pgrep`. If a service is started outside systemd (cron, manual invocation), the monitor will see it as inactive even if a process is running. This creates a duplicate process scenario.

**When this happened (Sep 16 2026)**: An operator manually restarted `vera_enricher` after the monitor correctly skipped it (no pending tasks). This created an orphan process (PID 49131) with different CLI parameters (`--max-queries 4 --sleep 300`) than the systemd unit (`--max-queries 10 --sleep 60`). The systemd-managed process (PID 10770) was also running, creating two competing instances.

**Resolution**: Kill orphan processes manually, then re-run the monitor.

**Prevention**: Use `scripts/check_services.sh` (in this skill's support directory) which checks both systemctl status AND pgrep for orphan processes.

## Timer Configuration

- Timer: `enrichment-service-monitor.timer`
- Schedule: `OnCalendar=*:0/5:00` (every 5 minutes)
- Persistent: true (catches up after downtime)
- Service: `enrichment-service-monitor.service` (oneshot, runs with `--once`)
- Next trigger check: `systemctl list-timers --all | grep enrichment-service-monitor`
