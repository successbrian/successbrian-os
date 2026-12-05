# Sep 4 2026 — Pre-run Attribution Gap

## Symptom
Pre-run script output shows reactions were executed (HUP sends, diagnostic checks
ran, escalation suppressions noted) but `production_alerts` on the **production**
database still shows these alerts as `acknowledged=false`.

## Root Cause
The pre-run script ran against the **default/local database** (`ECOSYSTEM_HOST=127.0.0.1`,
`ECOSYSTEM_USER=postgres`, `ECOSYSTEM_PASS=sombalance`) instead of the production DB at
`100.118.53.47`. Local OS-level actions (pgrep, kill -HUP) succeed regardless of which
database the script connects to, but DB operations (`mark_alert_acknowledged`,
`escalate_to_brian` outbox INSERT) land in the wrong database and are invisible on production.

## Detection Recipe
```sql
-- On PRODUCTION database (100.118.53.47, successbrian):
SELECT id, pipeline_name, metric_name, acknowledged, triggered_at
FROM production_alerts
WHERE resolved = false AND acknowledged = false
ORDER BY triggered_at DESC;

-- If the pre-run claimed to react to alerts but they're still unacknowledged here,
-- the pre-run ran against the wrong DB.
```

## Remedy
1. Do NOT blindly re-run the script — the local HUP sends already fired.
2. Verify live process state directly (pgrep, ps aux).
3. Check production `successbrian_outbox` for any escalations in last 6h:
   ```sql
   SELECT id, LEFT(message_text, 100), created_at
   FROM successbrian_outbox
   WHERE agent='altair' AND priority=1
     AND created_at > NOW() - INTERVAL '6 hours'
   ORDER BY created_at;
   ```
4. If a fix is still needed and the process is genuinely stuck, execute the fix MANUALLY
   on the correct production DB — do not re-run the full script (it would HUP the same
   process again).

## Sep 4 2026 Session Facts
- **Script location**: `~/.hermes/scripts/production_reactions.py` (EXISTS, 23055 bytes,
  timestamp Sep 3 06:39). Also `alert_resolution.py` + `alert_resolution_cron.py` exist
  in `/home/successbrian/scripts/` as a newer alternative.
- **Credentials for production DB**: `ECOSYSTEM_HOST=100.118.53.47`,
  `ECOSYSTEM_USER=successbrian`, `ECOSYSTEM_PASS='Succe55Brian!2026'`
- **Outreach queue error column**: named `error` (NOT `error_message`).
- **402 outreach errors**: 261 from `cross-database references are not implemented`
  (outreach_sender.py updates `lead_scraper.public.emails` from a `ecosystem_central`
  connection — see `references/sep04-outreach-sender-crossdb-fix.md`).
- **Vera verification**: PID 15851 running vera_enricher.py, 14 completions in last
  hour, pending=0 in people.tasks → healthy-idle, do NOT restart.
- **DeepSeek balance**: negative ($-0.35) @ 17:14 — separate escalation posted to
  successbrian_outbox by monitoring process (not production_reactions.py).
