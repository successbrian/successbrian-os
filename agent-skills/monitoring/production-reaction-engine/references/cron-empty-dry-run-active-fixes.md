# Cron Empty Dry-Run — Active Fix Pattern

**Problem**: When `production_reactions.py --dry-run` returns "No active alerts to react to." in cron context, ALL production_alerts are `acknowledged=true, resolved=false` (in 6h cooldown). The `run_reactions()` function only processes `resolved=false AND acknowledged=false` alerts, so it does nothing — leaving persistent problems unaddressed.

**Solution**: In cron mode (no user present), use `--fix-*` flags to actively check and fix problems the dry-run skipped:

```bash
# Check/fix specific systems when dry-run is empty but problems persist:
python3 production_reactions.py --fix-vera      # restart vera_enrich workers
python3 production_reactions.py --fix-msv       # restart msv_scraper + msv_worker
python3 production_reactions.py --fix-revenue   # diagnose revenue (deal_pipeline, flip_pipeline_deals, velocity_events)
python3 production_reactions.py --fix-oliabo    # check oliabo scrapers
python3 production_reactions.py --fix-holehe    # restart holehe
python3 production_reactions.py --alerts        # see all alerts + reactions (dry-run diagnostic)
```

**Why**: `--fix-*` flags bypass the acknowledged/cooldown filter. They execute the action function directly (fixes + diagnostics). **CRITICAL**: --fix-* flags do NOT mark alerts as acknowledged and do NOT trigger escalation — they only execute the function and return. If cooldowns are expired on critical pipelines where fixes were ineffective, manual escalation is required (see `references/escalation-bypass-pattern.md`).

**Verify after fixes**: Query production_hourly for current values:
```sql
SELECT pipeline_name, metric_name, metric_value, alert_triggered
FROM production_hourly
WHERE hour_bucket = (SELECT MAX(hour_bucket) FROM production_hourly)
  AND pipeline_name IN ('revenue','vera_enricher','email_engagement','msv_pipeline','oliabo_leads');
```

**Observed patterns**:
- Vera: 2 processes running but throughput=0 for 19+ hours — HUP ineffective, stuck/idle
- MSV: HUP gives partial improvement (e.g., 621→738/1250) but stays below target
- Revenue: velocity_events 0 for 2+ months (since July 11) — systemic, Brian decision needed
- Email: 269 emails added/hr but 0 sent — pipeline broken at sending stage

**Holehe pitfall**: `--fix-holehe` may return exit code -1 with empty output when no holehe process is running AND systemd restart fails. When this happens, verify holehe state manually (`pgrep holehe`, `systemctl status holehe`) before reporting success. Exit -1 ≠ fixed.

**Escalation**: --fix-* flags don't trigger escalation. For critical pipelines with expired cooldowns and confirmed-failed fixes, manually escalate via `references/escalation-bypass-pattern.md`. Respect the 6h cooldown for the next 6h window after manual escalation.

## KEY DIFFERENCE FROM SE12 AND EARLIER RUNS:

- **Holehe**: First documented non-functional run with exit -1 (previously empty/no-match only)
- **DeepSeek**: Balance restored to $48.70 (was deprovisioned Sep 18-19)
- **MSV**: Throughput 1040 (below target but trending higher; no alert trigger yet)
- **Oliabo**: 12/hr (lower than earlier Sep 19 runs but higher than earlier week)
- **No new escalations triggered** — all 6 critical pipelines have active cooldowns (1 escalation each within 6h)
