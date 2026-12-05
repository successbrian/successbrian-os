# Velocity Events Staleness — Verification Notes

## The Staleness Check Gotcha (Sep 18, 2026)

When writing Python scripts to verify velocity_events staleness, a common pattern is:
```python
# WRONG — this will NEVER match
if "days" in str(max_timestamp_output):
    print("Stale!")
```

This fails because `SELECT MAX(timestamp) FROM velocity_events` returns timestamps like `2026-07-08 00:00:00-05`, NOT strings containing "days" or "stale".

**Correct approach:**
```python
query = "SELECT stream, EXTRACT(EPOCH FROM age(NOW(), MAX(timestamp)))/86400 as days_stale FROM velocity_events GROUP BY stream;"
# Then compare days_stale numerically: if days <= 30 → not stale
```

## Velocity Events Current State (Sep 18, 2026)

All 4 streams are 69-72 days stale (complete data halt since July 8-11):
- training: 72d (last: 2026-07-08)
- content: 70d (last: 2026-07-10)
- real_estate: 69d (last: 2026-07-11)
- affiliate: 69d (last: 2026-07-11)

Threshold: 30 days. All streams exceed by 2x+.

## Cross-System Correlation

When velocity_events is stale, also check monitoring_system_health, pipeline_throughput, and pipeline_health. If ALL three are also stale/stalling, escalate via A2A immediately.

See `scripts/pipeline-health-verify.py` for the automated cross-system check.
