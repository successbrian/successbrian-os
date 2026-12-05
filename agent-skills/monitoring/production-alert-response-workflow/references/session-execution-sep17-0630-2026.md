# Sep 17 2026 06:30 CDT — Production Reaction Engine Run (Cron Session)

## Context

Cron job with no user present. Initial state: Vera enricher was DEAD (inactive since 04:13 CDT, killed by HUP, systemd `Restart=no`). Ran `production_reactions.py --dry-run` which returned "No active alerts to react to" — 0 rows with `resolved=false AND acknowledged=false`. However, `production_hourly` showed 5 metrics with `alert_triggered=true` and values below target.

## Dry-Run Result

```
No active alerts to react to.
```

All existing alerts in `production_alerts` had `acknowledged=true`, which is why the script reported no active alerts even though `production_hourly` showed problems.

## Live DB Verification (production_hourly, latest bucket 06:00 CDT)

| Pipeline | Metric | Value/Target | Severity |
|----------|--------|-------------|----------|
| revenue | revenue_hour | 0.0 / 6.85 | critical |
| vera_enricher | vera_throughput | 0.0 / 100.0 | critical |
| email_engagement | email_engagement_hour | 0.0 / 5.0 | critical |
| oliabo_leads | leads_produced_hour | 12.0 / 45.0 | warning |
| oliabo_leads | leads_with_email_hour | 12.0 / 40.0 | warning |

## Fixes Executed

### 1. vera_enricher.vera_throughput — systemctl restart ✅

- **Action**: `sudo systemctl restart vera_enricher.service`
- **Result**: Service active with new PIDs (32099, 53443). Two vera_enricher processes running.
- **Subsequent observation**: Both processes ran 5 cycles (batch #1-#5), each cycle found `no_pending_vera_tasks`, then exited gracefully: "Queue exhausted after 5 cycles, exiting gracefully"
- **Service status after exit**: `systemctl is-active vera_enricher` returned `inactive (dead)` — service stayed dead because `Restart=no` prevents systemd from replacing the process after graceful exit.

### 2. Cascade impact verification

- Vera throughput resumed briefly (2 processes active) but returned to 0 after 5 cycles
- Email enrichment: 0 enriched records (upstream Vera block confirmed)
- Email engagement: 0 opens+clicks (0 enriched → 0 engagement)
- Revenue: velocity_events = 0 (7d), deal_pipeline has data but no conversions
- **Root cause**: 0 pending vera_enrich tasks in the upstream pipeline — task creation is the real problem, not the worker itself

## Key New Insights

### Vera Worker Finite Exit Pattern

The Vera enricher worker exits after exactly 5 cycles when the task queue is empty, using its built-in `--seed-limit 50 --batch 5 --max-queries 10 --sleep 60` configuration:

- `--batch 5` = process up to 5 tasks per cycle
- `--max-queries 10` = exit after 10 total queries (2 batches × 5 cycles = exit)
- After 5 cycles with 0 pending tasks, the worker prints: "Queue exhausted after 5 cycles, exiting gracefully"
- With systemd `Restart=no`, the service remains `inactive (dead)` after graceful exit — `systemctl restart` is required to bring it back up

### Worker Idle vs Stuck — Confirmed

- **Idle**: 0 pending tasks in `people.tasks WHERE task_type='vera_enrich'` — worker has no work; restart would be futile until upstream task creation resumes
- **Stuck**: Process running but not progressing (different symptom; not observed this session)
- Fix: Address upstream task creation, not just worker restart

### systemctl Restart vs HUP — Confirmed Resolution

This session confirmed the Sep 17 04:13 finding: `restart_vera_worker()` function's HUP approach is insufficient when `Restart=no`. The correct fix is `systemctl restart vera_enricher.service`, which brings up new PIDs but only for 5 cycles when the queue is empty.

## Fixes NOT Executed (Manual Override Required)

| Metric | Current | Target | Auto-Fix | Status |
|--------|---------|--------|----------|--------|
| revenue.revenue_hour | 0.0 | 6.85 | check_revenue_pipeline | Already within 6h cooldown (escalated Sep 17 04:13) |
| oliabo_leads.leads_produced_hour | 12.0 | 45.0 | check_oliabo_scrapers | 12 entries/hr — active but below target |
| oliabo_leads.leads_with_email_hour | 12.0 | 40.0 | check_email_pipeline | 0 enriched records — pipeline stalled |
| email_engagement.email_engagement_hour | 0.0 | 5.0 | check_email_pipeline | 0 enriched records — pipeline stalled |

## Verification Queries Used

```sql
-- Check vera_enrich worker cycle behavior
SELECT count(*) FROM people.tasks WHERE task_type='vera_enrich' AND status='pending';

-- Check service state after restart
systemctl is-active vera_enricher;
systemctl status vera_enricher --no-pager | head -10;

-- Check worker exit pattern (after 5 cycles)
journalctl -u vera_enricher --since "20 minutes ago" --no-pager | grep -i "exhausted\|gracefully\|cycle"
```

## Lessons Learned

1. **Vera worker finite exit** — The worker is designed to exit after 5 empty cycles. Combined with `Restart=no`, this means `systemctl restart` only provides temporary relief — the underlying upstream task creation problem must be addressed for sustained throughput.

2. **Restart ≠ Fix** — `systemctl restart vera_enricher.service` successfully brings the worker back up, but if the queue is empty (0 pending tasks), the worker will exit again after 5 cycles. The fix is not the restart itself but whatever triggers new vera_enrich tasks.

3. **Cascade confirmation** — Vera 0 → Email enrichment 0 → Email engagement 0 → Revenue velocity_events 0. The cascade order is: fix Vera first, then monitor downstream recovery (which depends on upstream task creation).

4. **dry-run alert dedup** — When `production_reactions.py --dry-run` returns "No active alerts", it means `production_alerts` has 0 rows with `resolved=false AND acknowledged=false`. Alerts may still be live but acknowledged (ACK+UNRESOLVED). Always cross-check `production_hourly` for the definitive list of active problems.

5. **Worker idle ≠ stuck** — At 0 throughput with 0 pending tasks, the Vera worker is healthy but idle. The correct response is to diagnose and fix upstream task creation, not to restart the worker.