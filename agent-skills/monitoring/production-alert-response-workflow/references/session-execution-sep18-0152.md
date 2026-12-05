# Sep 18 01:52 CDT — Mixed-State Production Reactions (Unacknowledged + In-Cooldown)

## Context

`production_reactions.py` ran at 01:52 CDT Sep 18 against a mixed state in `production_alerts`:
- **3 unacknowledged** revenue alerts (triggered 01:45): deals_sold_24h (id 2225), flip_deals_24h (id 2224), revenue_day (id 2223)
- **13+ acknowledged** alerts (triggered 01:35-01:37): revenue_hour, vera_throughput, email metrics, oliabo metrics

The unacknowledged alerts were genuine new triggers (10 minutes old). The acknowledged ones were in 6h cooldown from 00:32-01:37 escalations.

## What Happened

1. **Dry-run** (pre-run): 3 alerts surfaced — all revenue (revenue_day, flip_deals_24h, deals_sold_24h)
2. **Script execution**: Ran `check_revenue_pipeline` for all 3 unacknowledged alerts. Diagnostics confirmed: deal_pipeline SCRAPPED:5561/GRADED:3490/DISCOVERED:32, flip_pipeline 426 deals/$52212 potential, velocity_events 0 in 7 days (last Jul 11), 0 sold/settled.
3. **Acknowledgment**: All 3 alerts marked `acknowledged=true`.
4. **Escalation suppression**: Script printed "Suppressing duplicate escalation" for all 3 — outbox 65699-65701 confirmed from 01:45 (within 6h cooldown).
5. **Result**: Alerts moved from (unacknowledged, unresolved) → (acknowledged, unresolved). Revenue still $0 but no duplicate escalation sent.

## Root Cause

Revenue cascade is dead:
- Vera systemd INACTIVE since 06:41 (9+ hours dead at time of session)
- 0 pending `vera_enrich` tasks in pipeline.tasks (idle, not stuck)
- MSV throughput healthy at 1,197/hr — data IS being written to people.people.msv_date
- MSV → Vera → velocity_events chain broken: Vera never processes MSV data, so velocity_events stays empty, revenue stays $0
- **Action needed from Brian**: `sudo systemctl restart vera_enricher.service` (NOT HUP — systemd is dead)

## Key Takeaway for Future Sessions

Mixed-state (unacknowledged + acknowledged-in-cooldown) is **NOT** [SILENT]. The unacknowledged alerts represent real work items the script can process. Only run [SILENT] when ALL production_alerts rows are acknowledged=true AND resolved=false AND no cooldown has expired AND no restart-type fix target is actionable.

**Verification query for mixed-state detection:**
```sql
SELECT id, pipeline_name, metric_name, acknowledged, resolved, triggered_at
FROM production_alerts
WHERE resolved = false AND triggered_at > NOW() - INTERVAL '1 hour'
ORDER BY triggered_at DESC;
```
If rows return with `acknowledged = false` → actionable session, not [SILENT].

**Confirming no duplicate escalation:**
```sql
SELECT id, left(message_text, 80) FROM successbrian_outbox
WHERE message_text LIKE '%PRODUCTION ALERT%' AND created_at > NOW() - INTERVAL '6 hours'
ORDER BY created_at DESC;
```