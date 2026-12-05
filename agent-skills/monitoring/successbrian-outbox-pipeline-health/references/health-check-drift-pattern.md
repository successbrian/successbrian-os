# Health Check Process Name Drift Pattern

## What happened (Sep 16, 2026)
`outbox_freshness_check.py` was checking `pgrep -f telegram_router` — a process name no longer in use. The actual delivery daemon is `successbrian-svc`. Result: FALSE CRITICAL alert every 5 minutes for 3+ days while delivery worked normally.

## Fix applied
- Changed primary pgrep target: `telegram_router` → `successbrian-svc`
- Added `telegram_router` as backward-compatible fallback (in case of future rename)
- Updated alert text and log messages to reference correct daemon name
- File: `/home/successbrian/scripts/outbox_freshness_check.py`

## Detection method
1. Check cron logs for alert text: `grep "telegram_router" /home/successbrian/logs/outbox_freshness_check.log`
2. If alerts say "CRITICAL: telegram_router process NOT running" but `successbrian-svc` is active (via `ps aux | grep successbrian-svc`), this drift is the cause
3. Cross-verify with DB: `SELECT COUNT(*) FROM ecosystem_central.public.successbrian_outbox WHERE telegram_message_id IS NULL AND created_at >= NOW() - INTERVAL '24 hours'` — if 0, delivery is working despite the alert

## Prevention rule
When a health check generates CRITICAL alerts but the system is functionally healthy, the FIRST thing to verify is whether the check itself references a stale resource name (process, port, hostname, DB table). Verify the pgrep/connection target matches a running process before investigating the alert.
