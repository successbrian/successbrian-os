# Production Tracker → Reactions Workflow (Sep 20 2026)

## When dry-run returns "No active alerts" but problems persist

### Pattern

1. `production_reactions.py --dry-run` queries `production_alerts WHERE resolved = false AND acknowledged = false`. If all alerts are acknowledged (normal after hourly tracker runs), the dry-run returns "No active alerts to react to" — even though production_hourly may still show alert_triggered = true with values below target.

2. **Run production_tracker.py** (hourly metric collector) to collect fresh metrics and insert new unacknowledged rows into production_alerts. This is the gate that creates the alerts the reaction engine iterates.

3. Re-run `production_reactions.py --dry-run` — now alerts should appear if tracker produced new rows.

4. Execute `production_reactions.py` (non-dry-run) to run defined auto-fixes.

### Verification Gates (run in order)

**GATE 1 — Dry-run check**:
```bash
python3 production_reactions.py --dry-run
```
- If output != "No active alerts to react to": proceed to execution
- If output = "No active alerts to react to": proceed to GATE 2

**GATE 2 — Production tracker freshness**:
```bash
python3 /home/successbrian/scripts/production_tracker.py
```
- Collects fresh metrics and writes new alert rows to production_alerts
- Confirm new rows exist: SELECT count(*) FROM production_alerts WHERE triggered_at > NOW() - INTERVAL '5 minutes';

**GATE 3 — Re-check dry-run**:
```bash
python3 production_reactions.py --dry-run
```
- Should now show the newly-fired alerts
- If still empty: all problems may be recovered (alert_triggered = false in latest bucket) -> [SILENT]

**GATE 4 — Live DB verification**:
For each alert shown in dry-run, confirm the problem still exists in production_hourly:
```sql
SELECT pipeline_name, metric_name, metric_value, target_value FROM production_hourly WHERE hour_bucket = (SELECT max(hour_bucket) FROM production_hourly) AND alert_triggered = true AND alert_severity = 'critical' ORDER BY metric_name;
```

**GATE 5 — 6h cooldown check**:
```bash
python3 -c "
import psycopg2
conn = psycopg2.connect(host='/var/run/postgresql', dbname='ecosystem_central', user='successbrian')
ch = conn.cursor()
ch.execute(\"SELECT COUNT(*) FROM successbrian_outbox WHERE agent = 'altair' AND message_text LIKE '%PRODUCTION ALERT%' AND created_at > NOW() - INTERVAL '6 hours'\")
cnt = ch.fetchone()[0]
print(f'6h cooldown entries: {cnt}')
"
```

**GATE 6 — DeepSeek hard-stop check** (if metric is DeepSeek-dependent):
- Test $DEEPSEEK_API_KEY via curl -s -m 10 -H "Authorization: Bearer $KEY" https://api.deepseek.com/user/balance
- HTTP 200 with balance data = valid key (fund if negative balance)
- HTTP 401/403 with authentication_error = key is ROTATED/REVOKED, must provision new key
- If hard-stop active and cooldowns blocked -> execute diagnostic-only functions (check_*) which query ecosystem DBs only, no API calls

### Execution Sequence

When dry-run is empty but production_hourly confirms problems persist:

1. Run production_tracker.py (confirmed: foreground may time out at 120s/300s; background completes in ~20s)
2. Re-run production_reactions.py --dry-run to verify new alerts appeared
3. Execute production_reactions.py (non-dry-run) to run auto-fixes
4. **Skip restart-type fixes for idle workers**: before running restart_vera_worker() or restart_msv_lookup(), verify pending task count:
   SELECT count(*) FROM ecosystem_central.pipeline.tasks WHERE task_type = 'vera_enrich' AND status = 'pending';
   If 0, worker is idle (upstream task creation problem), HUP is futile
5. Report deltas; do not escalate while cooldowns are active

### Sep 20 2026 Session Key Findings

- **Dry-run empty -> tracker fires new alerts -> reactions fire**: Confirmed Sep 20 08:32 CDT. production_reactions.py --dry-run returned "No active alerts" (all 20+ alerts acknowledged=true). Running production_tracker.py fired 6 NEW unacknowledged alerts. Re-running dry-run showed 6 candidate reactions. Executing production_reactions.py processed all 6.
- **HUP kills vera_enricher**: restart_vera_worker() sent HUP to PIDs 21106 and 41509, killing the vera_enricher process. Service went inactive. Required sudo -n systemctl restart vera_enricher.service to recover (plain systemctl start fails with "Interactive authentication required" in cron context). After restart, service active (running), PID 38794, cycling normally.
- **pipeline_healthcheck.py is lagging**: After systemctl restart, health check still showed INACTIVE because throughput metrics hadn't updated on the next cycle. Service was actually running and cycling (confirmed via systemctl status + journalctl showing "no_pending_vera_tasks" and "Sleeping 60s before next cycle"). 
- **velocity_events dead since July 11**: Root cause of $0 revenue. 25 rows total, last entry Jul 11. This is a cascade root cause: Vera 0 throughput -> email enrichment 0 records -> email engagement 0 opens/clicks -> velocity_events 0 revenue.
- **Revenue escalation suppressed by cooldown**: Last revenue.revenue_hour escalation was 05:45 CDT, cooldown until 11:45 CDT. Script correctly suppressed escalation.
- **Email pipeline has 0 enriched records**: check_email_pipeline() returned 0 enriched pipeline records. Both emails_sent_hour and email_engagement_hour are 0 due to this.
- **Oliabo pipeline at 12/hr (target 45)**: 12 entries in last hour, below target but active (not dead).
