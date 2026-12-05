# DealsDesk Data Staleness Diagnostic

**Discovered**: 2026-09-17. Key pattern for detecting when DealsDesk agent runs but core data isn't refreshing.

## The Problem

DealsDesk agent processes were running (heartbeat_monitor PID 4061, dealsdesk_agent.py PID 10174, deal_api.py PID 56239), daily price sync succeeded, and outbox was active (14 msgs/24h all delivered) — yet core inventory data was **26 days stale** (last update: 2026-08-16).

## Staleness Check

```sql
-- Check inventory freshness
SELECT MAX(updated_at) FROM ecosystem_central.public.dealsdesk_simple_inventory;
SELECT MAX(updated_at) FROM ecosystem_central.public.dealsdesk_simple_builds;

-- Check CRM freshness (no created_at — use last_contact)
SELECT MAX(last_contact) FROM ecosystem_central.public.dealsdeskcrm;

-- Price history IS being written (sync at 12:00 on Sep 17)
-- But inventory/builds are NOT — sync writes to price_history only
```

## Key Insight

DealsDesk `sync_price_history_from_listings` runs every 6 hours and writes to `price_history` successfully, but does NOT update `dealsdesk_simple_inventory` or `dealsdesk_simple_builds`. The inventory pipeline is disconnected from the sync pipeline. This means DealsDesk can report fresh prices while having stale inventory/build data.

## Quick Health Check

```bash
# 1. Are processes running?
ps aux | grep dealsdesk_agent.py | grep -v grep
ps aux | grep deal_api.py | grep -v grep

# 2. Is outbox flowing?
psql -h /var/run/postgresql -U successbrian -d ecosystem_central -t -A -c \
  "SELECT COUNT(*) FROM public.successbrian_outbox WHERE agent='dealsdesk' AND created_at >= NOW() - INTERVAL '24 hours';"

# 3. Is inventory stale? (threshold: >7 days = warning)
PGPORT=5432 psql -h /var/run/postgresql -U successbrian -d ecosystem_central -t -A -c \
  "SELECT MAX(updated_at) FROM public.dealsdesk_simple_inventory;"
```

## Fix Pattern

If inventory is stale but price sync works: the inventory write path needs investigation separately from price sync. Check `dealsdesk/scripts/` for the inventory update script, or check if DealsDesk writes inventory via the API (`deal_api.py`) rather than direct DB writes.
