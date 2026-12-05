# Huddle System Health Verification Protocol

Run after every scan+agenda cycle to catch blind spots the tools miss.

## Postgres Connection (CRITICAL — PGPORT mismatch)

Cron exports `PGPORT=6432` (PgBouncer). Postgres listens on 5432. Always specify explicitly:

```bash
PGHOST=127.0.0.1 PGPORT=5432 psql -U successbrian -d ecosystem_central -c "QUERY"
# For altair DB:
PGHOST=127.0.0.1 PGPORT=5432 psql -U successbrian -d altair -c "QUERY"
# Or clear PG vars and use .pgpass:
env -u PGPORT -u PGPASSWORD psql -h 127.0.0.1 -p 5432 -U successbrian -d ecosystem_central
```

## Verification Queries

### 1. Stale Pending Requests (invisible to agenda — >48h window)

```sql
SELECT id, source_agent, request_type, title, priority, status, created_at, updated_at, assigned_huddle_id
FROM public.huddle_requests
WHERE status = 'pending'
ORDER BY created_at DESC;
```

If HIGH/CRITICAL priority items are pending >12h, flag for huddle attention. Items >48h need manual re-creation or escalation.

### 2. A2A Hub Agent Count

```bash
# Hub status — check for empty {"agents":{}} which scan_for_upgrade_potentials does NOT detect
curl -s -X POST "http://100.118.196.66:18087/" -H "Content-Type: application/json" -d '{"jsonrpc":"2.0","method":"agents/list","id":1}'

# Local DB count (should match hub listing)
PGHOST=127.0.0.1 PGPORT=5432 psql -U successbrian -d altair -c "SELECT count(*) FROM a2a_agents;"
```

**Red flag**: Hub returns `{"agents":{}}` but scan found "0 upgrade potentials". The A2A hub check in `scan_for_upgrade_potentials` only flags `"error" in stdout` — an empty agent list passes undetected. See: ecosystem-operations deep dig protocol step 2.

### 3. Huddle Session Quality

```sql
-- Check ALL completed sessions this week for quality
SELECT left_agent, right_agent, topics_count, rounds_total, status, started_at, focus
FROM public.huddle_sessions
WHERE started_at >= DATE_TRUNC('week', NOW()) AND status='completed'
ORDER BY started_at DESC;
```

**Key**: Sessions with `topics_count=0` AND `rounds_total=0` are enrichment-specialist auto-huddles — they do NOT count toward VP minimum cadence. Only sessions where both agents are VPs (in VP_AGENTS list) with `topics_count > 0` count.

### 4. VP Cadence (correct counting)

```sql
-- Count both left AND right agent appearances (pitfall: don't GROUP BY right_agent only)
SELECT agent, COUNT(*) as huddles_this_week
FROM (
    SELECT left_agent AS agent FROM public.huddle_sessions
    WHERE status='completed' AND started_at >= DATE_TRUNC('week', NOW()) AND topics_count > 0
    UNION ALL
    SELECT right_agent AS agent FROM public.huddle_sessions
    WHERE status='completed' AND started_at >= DATE_TRUNC('week', NOW()) AND topics_count > 0
) AS huddles
GROUP BY agent ORDER BY huddles DESC;
```

## Connection Reference

| Parameter | Value |
|-----------|-------|
| DB host | `127.0.0.1` (NOT socket) |
| DB port | `5432` (NOT 6432/PgBouncer for direct queries) |
| DB user | `successbrian` |
| Ecosystem DB | `ecosystem_central` |
| Altair DB | `altair` |
| A2A hub | `http://100.118.196.66:18087` |

## Quick Check Script

```bash
#!/bin/bash
# Post-scan verification — run after huddle_management.py scan + agenda
OUTFILE="/tmp/huddle_verify_$(date +%Y%m%d_%H%M).txt"

echo "=== HUDDLE SYSTEM VERIFICATION ===" >> $OUTFILE
echo "Time: $(date)" >> $OUTFILE

echo "--- 1. A2A Hub Agents ---" >> $OUTFILE
curl -s -X POST "http://100.118.196.66:18087/" -H "Content-Type: application/json" -d '{"jsonrpc":"2.0","method":"agents/list","id":1}' >> $OUTFILE

echo "--- 2. Stale Pending Requests ---" >> $OUTFILE
PGHOST=127.0.0.1 PGPORT=5432 psql -U successbrian -d ecosystem_central -c "SELECT id, title, priority, status, created_at FROM huddle_requests WHERE status='pending' ORDER BY created_at DESC;" >> $OUTFILE

echo "--- 3. Session Quality (this week) ---" >> $OUTFILE
PGHOST=127.0.0.1 PGPORT=5432 psql -U successbrian -d ecosystem_central -c "SELECT left_agent, right_agent, topics_count, rounds_total FROM huddle_sessions WHERE started_at >= DATE_TRUNC('week', NOW()) AND status='completed' ORDER BY started_at DESC;" >> $OUTFILE

echo "--- 4. Agenda Output Check ---" >> $OUTFILE
cat /tmp/huddle_scan_*.txt | grep "Daily Huddle Agenda" -A 50 >> $OUTFILE

echo "Verification complete: $OUTFILE"
```
