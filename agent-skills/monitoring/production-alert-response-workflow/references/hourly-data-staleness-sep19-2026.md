# Hourly Data Staleness — Meta-Problem During Freeze (Sep 19 2026)

## Problem
When production_hourly stops receiving new buckets, the ecosystem enters a tracking freeze that persists independently of alert cooldowns. All alerts can be acknowledged=true, resolved=false, all in 6h cooldown, and the result is [SILENT] — yet no new hourly data arrives, so metrics shown are stale and fixes cannot be verified.

## Sep 19 2026 Evidence
- Latest bucket: 15:00 CDT (recorded 15:08) — 4h+ stale at 19:20 CDT
- Queried 16:00, 17:00, 18:00 buckets: zero rows
- All processes running (MSV scrapers, MSV worker, Vera, Holehe, Oliabo)
- All 1047 alerts acknowledged+unresolved, all in cooldown
- Dry-run: No active alerts to react to
- SILENT was correct but ecosystem was untracked for 4+ hours

## Diagnostic Query
SELECT EXTRACT(EPOCH FROM (NOW() - max(hour_bucket)))/3600 AS bucket_age_hours FROM production_hourly;
-- If >2h: production tracking is frozen regardless of alert status

## Impact
- Even when cooldowns expire and escalations fire, stale hourly data means you cannot verify fix effectiveness
- Process liveness does not equal data flow (all processes were running, no data flowing)
- DeepSeek hard-stop (Sep 19: API 401) is the primary driver — when enrichment is blocked, no new pipeline data generates