# Pipeline Health Audit Checklist

6-check audit for SuccessBrianOS ecosystem health. Run order matters — early checks catch issues that make later ones noisy.

## 1. monitoring_system_health — Stale Entry Check
- Query: `WHERE checked_at < NOW() - INTERVAL '30 minutes' OR checked_at IS NULL`
- Expected: entries within 30 min
- If stale: check cron daemons, insert fresh entry documenting findings

## 2. production_hourly — Recent Data Check
- Verify `MAX(hour_bucket) >= NOW() - INTERVAL '2 hours'`
- Check `WHERE alert_triggered = true AND alert_severity = 'critical'` for active critical alerts
- Common zeros (all-at-zero): revenue_hour, emails_sent_hour, leads_produced_hour, leads_with_email_hour

## 3. pipeline_throughput — Stall Detection
- Check `on_track = false` entries — backlog growing
- Compare `pending_count` delta between recent snapshots — positive delta = growing = stall
- `in_progress_count = 0` with high pending = complete stall
- Check `hourly_actual_last1h` vs `daily_target` rate

## 4. pipeline_health — Cron Job Errors
- Verify entries exist within last 24 hours (cron is running)
- Check `WHERE sources_error > 0` — persistent errors indicate upstream issues
- Daily entries should show `total_new_names >= 50` (target)

## 5. Process Health — Enrichment Workers
- `ps aux | grep -E 'vera_enricher|thatsthem'` — verify PIDs running
- Check CPU usage — single process at 99%+ may indicate stuck/bottleneck
- Note systemd supervision status (none = no crash auto-recovery)

## 6. velocity_events — Staleness Check
- `MAX(timestamp)` should be < 30 days old
- `EXTRACT(EPOCH FROM (NOW() - MAX(timestamp)))/86400` gives days
- Check per-stream breakdown for which streams died
- Check `COUNT(*) FILTER (WHERE timestamp >= NOW() - INTERVAL '30 days')` = 0 = dead

## Escalation
If 3+ checks are critical: post to `altair.knowledge_bridge` (target=meghan-alpha, urgency=critical). Direct A2A hub curl at raw IP (100.118.196.66) may be blocked by security scanner — knowledge_bridge table is reliable fallback.

## Logging
Always INSERT results into `monitoring_system_health` with status and full detail in message field.
