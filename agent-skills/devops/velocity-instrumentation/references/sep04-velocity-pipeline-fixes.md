# Sep 4, 2026 — Velocity Pipeline Crisis Fixes

## Root Cause

**Two-layer cron bug with script name mismatch.** The 4 velocity cron jobs in `jobs.json` referenced script filenames that don't exist:

| Job | Wrong `script` field (doesn't exist) | Correct script |
|-----|--------------------------------------|----------------|
| `velocity-daily-update` | `velocity_daily_update.py` | `velocity_aggregator.py --daily` |
| `velocity-weekly-aggregation` | `velocity_weekly_aggregation.py` | `velocity_aggregator.py --weekly` |
| `velocity-telegram-alerts` | `velocity_telegram_both.py` | `velocity_telegram.py --both` |
| `velocity-daily-alerts` | `velocity_telegram_alerts.py` | `velocity_telegram.py --alerts` |

Layer 1 (scheduler): jobs showed `last_status: ok` with recent `last_run_at`.
Layer 2 (execution): scripts not found — AI agents dispatched but couldn't locate the file.

## velocity_events Fixture Status

- **25 rows**, ALL from `2026-07-19 00:02–00:17`, `agent_source = meghan-assist-1`
- `max(timestamp) = 2026-07-11`, `max(created_at) = 2026-07-19` — **48 days stale**
- No agent imports `velocity_emitter` → no live events ever written
- `production_tracker.py` was reading this fixture as "live revenue" → reported `$14,067` all-time revenue

## Fixes Applied (Sep 4, 2026)

### 1. jobs.json — Script references corrected
Updated `script` field + `prompt` for all 5 affected jobs (4 velocity + pipeline-healthcheck):
- velocity jobs → `velocity_aggregator.py` / `velocity_telegram.py` with correct flags in prompt
- pipeline-healthcheck → `velocity_aggregator.py` + self-contained health check prompt

### 2. production_tracker.py — Revenue query fixed
`collect_revenue()` changed from querying `velocity_events` to UNION ALL across:
- `public.flip_sales.sale_price WHERE sold_at > NOW() - INTERVAL '1 hour'`
- `public.sales_orders.total WHERE payment_status ILIKE '%paid%' AND created_at > NOW() - INTERVAL '1 hour'`
- `public.content_revenue.amount WHERE received_at > NOW() - INTERVAL '1 hour'`

Added staleness sanity check: if `velocity_events` older than 30 days, log WARNING.

**Verified result**: `revenue_total` changed from `$14,067` (fixture) → `$180` (real, from all-time flip_sales + sales_orders + content_revenue).

Ad-hoc verification script: 11/11 checks passed (source analysis + runtime + DB check).

### 3. production-tracker-daily — Model pinning fixed
Job was `last_status: error` with `RuntimeError: Skipped to prevent unintended spend: model 'minimax/m3:free' -> 'kilo-auto/free'`. Pinned to `kilo-auto/free` provider `kilocode`.

## What Still Needs Doing

1. **Agent adoption of velocity_emitter.py** — None of the 5 revenue stream agents import the emitter library. velocity_events will remain empty until:
   - DealsDesk: emit in grading engine + flip logic
   - Oliabo-lead: emit in lead pipeline (enter/buyer/closing)
   - Meghan-assist-1: emit in affiliate campaign pipeline
   - Blog Specialist: emit in content pipeline
   - Lyra: emit in training inference pipeline

2. **monitoring_pipeline_metrics** — Last updated Aug 13 (22 days stale). Populated by `pipeline_improver` system, not velocity_aggregator. Needs separate investigation.

3. **velocity_dashboard.py** — Listed in skill's `provides` but missing from `/home/successbrian/`. Create or remove from skill manifest.

## References
- `references/adoption-gap-aug2026.md` (existing) — adoption gap details
- `references/bug-fixes-and-completion.md` (existing) — Jul 19 completion report
- `references/aug31-velocity-events-fixture.md` (existing, in production-metrics-verification) — fixture detection + fix pattern
- `references/sep04-velocity-pipeline-fixes.md` (this file) — Sep 4 crisis fixes
