# Sep 1 2026 Production Reaction Verification

## Session context
Cron-triggered production reaction engine run on 2026-09-01 ~06:10 CDT. Pre-run script reported 6 alerts; script executed cleanly with exit_code=0.

## Verified process states post-reaction

### MSV workers
Script reported signaling ~45 PIDs. Live verification showed:
- 12 `msv_scraper.py --id=1..12` processes alive (PIDs 46651-48274), all running ~1825s (~30min)
- 1 `msv_scraper_firefox.py --id=2` alive (PID 22559), running ~363s (~6min)
- The script's HUP targets included many PIDs (10085, 10268, 2149, 5277, 5461, 6058, 6469, 6737, 7212-7420, 9932) that were **not found** in the live process table after signaling. These were stale cached PIDs from a prior pgrep cycle.
- **Finding**: The reaction script sends HUPs to a cached PID list. Stale PIDs silently fail but do not block the run. Workers that survived are the ones still processing.

### Vera worker
Script reported: `Sent HUP to PID 15113`
Live check: `ps -p 15113` → **PID not found**
Actual vera_enricher: PID 23653, command `/home/people_enricher/scrapers/vera/vera_enricher.py --seed-limit 50 --batch 5 --max-queries 10 --sleep 60`, started 06:07 (3 min before script ran).
- **Finding**: The script signaled a stale PID. The actual worker was already a fresh process. No action needed; systemd or the worker's own respawn logic kept it alive.

### Oliabo gateways
- `oliabo-lead` gateway (21923), `oliabo-edina` (365), `oliabo-duluth` (25045), `oliabo-mankato` (25046), `oliabo-rochester` (25049), `oliabo-worthington` (25050), `oliabo-chicago` (38995), `oliabo-nashville` (38996), `oliabo-atlanta` (39022) all alive.
- Lead production healthy: 232 leads/hr in `people_unified.people`, 195/hr in `lead_scraper.oliabo_leads`.

### Holehe
- PID 8615: `holehe_turbo.py` running
- PID 26017: vera-profile holehe task (`holehe ccrowe@mindspring.com`, 88% CPU)
- PID 53412: `holehe_task_generator.py` running

## DB schema corrections discovered
- `production_alerts`: no `age_minutes` column; compute `NOW() - triggered_at` manually.
- `production_targets`: no `current_value`/`target_value`; uses `target_hourly`, `target_daily`, `warning_threshold`, `critical_threshold`.
- `production_hourly`: no `value_hour`/`value_day`; uses `metric_value`, `target_value`, `alert_triggered`, `alert_severity`.
- `successbrian_outbox`: no `subject`/`body`; single `message_text` column.

## Escalation state
- `oliabo_signups.personal_signups_hourly` → dedup held (existing outbox entry)
- `revenue.revenue_hour` → dedup held (existing outbox entry)
- `oliabo_signups.personal_signups_daily` / `monthly` → still showing 0 but not escalated this cycle (may have been in prior cycles)

## Recommendations
1. Add post-signal PID verification to `production_reactions.py` so stale PID targets are logged as "stale, skipped" rather than "Sent HUP".
2. Consider switching vera_enricher from `Restart=always` to `oneshot + timer` to reduce restart churn (214 restarts observed in prior cycle).
3. Confirm `msv_scraper_firefox` workers are intentional and not runaway spawns — they appeared at 05:51-05:53 with no clear cron trigger.
