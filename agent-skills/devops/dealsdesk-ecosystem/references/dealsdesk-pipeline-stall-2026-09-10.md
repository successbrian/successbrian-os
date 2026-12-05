# DealsDesk Pipeline Stall — 2026-09-10 Analysis

**Found:** During the :30 past the hour ecosystem analysis, the DealsDesk pipeline was observed to have gone silent for 23+ hours. This reference documents the diagnosis and initial recovery steps.

## Key Findings

| Symptom | Detail |
|---------|--------|
| **Last outbox push** | 2026-09-09 08:53:15 (1695 messages total, 1 in last 24h) |
| **Gateway process** | `/usr/bin/python3 /home/dealsdesk/heartbeat_monitor.py` — running but idle |
| **DealsDesk db** | `/home/dealsdesk/dealsdesk.db` — 0 bytes, completely empty |
| **Inventory DB** | `/home/dealsdesk/dealsdesk_inventory.db` — last written Aug 12, holds system library tables only |
| **Frontend service** | `:15432` — dead/non-responsive |
| **PostgreSQL ebay_sellers** | ecosystem_central — 11,180 sellers, last checked 2026-09-10 07:02:23 |
| **leads_db** | Only has `test_people`, `test_emails`, `action_items` — **NO `ebay_finds` table exists** |
| **DealsDesk agent** | `/usr/bin/python3 /home/dealsdesk/dealsdesk_agent.py` — PID 52802 running, but pipeline stopped |

## Root Cause Hypothesis

The DealsDesk pipeline (heartbeat_monitor.py → dealsdesk_agent.py) stopped writing new eBay finds to the outbox. The frontend service on :15432 also died. Two likely failure modes:

1. **Database connection exhaustion** — dealsdesk.db is 0 bytes suggesting the pipeline never successfully connected or wrote to its local SQLite.
2. **Pipeline wiring break** — the dealsdesk_agent.py process is alive but not producing new finds; may be stuck on quota/exception path.

## Immediate Actions (80%+ certain)

1. **Restart the DealsDesk gateway + agent** to re-establish the pipeline:
   ```bash
   # Kill any stale processes
   pkill -f dealsdesk_agent.py
   pkill -f heartbeat_monitor.py
   
   # Restart from scratch
   /usr/bin/python3 /home/dealsdesk/heartbeat_monitor.py &
   sleep 2
   /usr/bin/python3 /home/dealsdesk/dealsdesk_agent.py &
   ```
   
2. **Verify pipeline restart** — check that new eBay finds appear in ecosystem_central.ebay_sellers within 30 min

3. **Investigate leads_db** — the `ebay_finds` table is missing from leads_db; create it if needed for downstream enrichment

## Diagnostic Queries

```sql
-- Check ecosystem_central for new ebay_sellers entries
SELECT COUNT(*), MAX(last_checked) FROM ecosystem_central.public.ebay_sellers;

-- Verify dealsdesk.db contents (should not be empty after fix)
ls -la /home/dealsdesk/dealsdesk.db

-- Check agent processes
ps aux | grep -E "dealsdesk" | grep -v grep
```

## Related Reference Files

- `references/dealsdesk-pipeline-wiring.md` — Pipeline architecture and wiring diagram
- `references/cron-delivery-audit.md` — Cron delivery audit patterns
- `references/infra-grader-lost-race.md` — Grade 0 items mean 24/7 agent is active