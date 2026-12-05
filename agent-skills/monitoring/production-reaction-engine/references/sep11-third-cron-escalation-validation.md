# Sep 11 Third Cron Run — Escalation Validation (Sep 11 ~13:15 CDT)

## Session overview
User-directed production reaction engine run (not standard cron). Ran `production_reactions.py --dry-run` → 5 active alerts → executed fixes → manually escalated where cooldown expired.

## Alerts processed
1. `oliabo_leads.leads_with_email_hour` (2.0/40.0, critical) — `check_email_pipeline()` ran, returned False (0 enriched records). Fix ineffective. **Cooldown ACTIVE** → no escalation.
2. `revenue.revenue_hour` (0.0/6.85, critical) — `check_revenue_pipeline()` ran: Deal pipeline SCRAPPED 5558/GRADED 3485/DISCOVERED 31, Flip 426 deals @ $52K, Velocity 0/7d $0 revenue. Fix returned False. **Cooldown ACTIVE** → no escalation.
3. `vera_enricher.vera_throughput` (0.0/100.0, critical) — `restart_vera_worker()` HUP'd PID 59759 but returned True (process found). DeepSeek hard-stop confirmed (no API key in altair `.env`). **Cooldown EXPIRED** → escalated to Brian via `successbryan_outbox`.
4. `email_engagement.email_engagement_hour` (0.0/5.0, critical) — `check_email_pipeline()` ran, returned False (0 enriched records). Fix ineffective. **Cooldown EXPIRED** → escalated to Brian via `successbrian_outbox`.
5. `email_engagement.emails_sent_hour` (0.0/100.0, critical) — `check_email_pipeline()` ran, returned False (0 enriched records). Fix ineffective. **Cooldown ACTIVE** → no escalation.

## Escalations inserted
- ID 62506: `vera_enricher.vera_throughput` — DeepSeek DEPROVISIONED hard-stop, restart ineffective
- ID 62508: `email_engagement.email_engagement_hour` — 0 enriched pipeline records, no auto-fix available

## Cooldowns confirmed (6h active after these inserts)
All 5 metrics now have outbox entries within 6h, suppressing further escalations.

## Key confirmation: `escalate_after_minutes > 0` systemic gap
The script confirmed that `react_to_alert()` for metrics with `escalate_after_minutes > 0`:
1. Executes the fix function
2. Marks the alert as acknowledged
3. Prints "Will escalate after X min if not resolved" but does NOT actually call `escalate_to_brian()`
4. Returns from the function

This means `oliabo_leads.leads_with_email_hour` (60 min), `email_engagement.email_engagement_hour` (60 min), and `email_engagement.emails_sent_hour` (30 min) will NEVER auto-escalate through the script. Manual escalation is required when the cooldown expires.

## DeepSeek hard-stop confirmation
- Active profile (altair) `.env` has no `DEEPSEEK_API_KEY`
- `check-deepseek-balance.sh` reads `real-estate-lead/.env` (profile mismatch confirmed)
- Both profiles lack the key → DEPROVISIONED hard-stop confirmed
- `restart_vera_worker()` HUP'd the process but it's ineffective — the process is blocked by the upstream provider state

## Manual escalation procedure validated
When `should_escalate_to_brian()` returns True (cooldown expired) and the fix is ineffective:
1. Construct escalation message with pipeline, metric, current/target values, root cause, and action needed
2. Insert into `successbrian_outbox` with `agent='altair'`, `message_text` matching the `should_escalate_to_brian()` pattern (`%{pipeline}%{metric}%` AND `%PRODUCTION ALERT%{pipeline}.{metric}%`), `priority=1`, `telegram_chat_id=1116052367`
3. The insert succeeds and the escalation is delivered to Brian

## Script location
Canonical path: `/home/successbrian/.hermes/profiles/altair/scripts/production_reactions.py`
Run command: `cd /home/successbrian/.hermes && python3 scripts/production_reactions.py`
The `-B` flag is recommended to avoid stale `.pyc` bytecode masking reactions.