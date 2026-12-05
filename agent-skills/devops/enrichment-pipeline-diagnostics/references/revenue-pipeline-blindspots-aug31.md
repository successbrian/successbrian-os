# Revenue Pipeline Diagnostic Blind Spots — Aug 31 2026

## Root Cause Found

`check_revenue_pipeline()` in `~/.hermes/scripts/production_reactions.py` has three blind spots that let a zero-revenue stall persist undetected for 42+ days.

## The Three Blind Spots

### Blind spot 1: Never checks LISTED state

The function queries GRADED, SCRAPPED, and sold (`actual_resale > 0`) but **never checks if any deals are LISTED**.

```sql
-- Add this:
SELECT count(*) FROM deal_pipeline WHERE status = 'LISTED';
```

If LISTED = 0 but GRADED > 0, the lister/flipper process is dead. Deals sit graded forever without ever reaching buyers.

**Live finding (Aug 31 2026):** 2,502 graded, 5,042 scrapped, 0 listed, 0 sold.

---

### Blind spot 2: flip_items and flip_ledger never queried

The DealsDesk flip pipeline (`flip_items`, `flip_ledger`) tracks actual hardware sales. If these are empty, no amount of grading deals produces revenue.

```sql
SELECT count(*) FROM flip_items;   -- available to sell
SELECT count(*) FROM flip_ledger;  -- completed sales
```

**Live finding (Aug 31 2026):** Both tables are empty (0 rows each).

---

### Blind spot 3: velocity_events can be 42+ days stale silently

The function checks `WHERE timestamp > NOW() - INTERVAL '7 days'` but does NOT log the actual last event timestamp. A 42-day gap passes as "0 events in 7 days" without flagging staleness.

```sql
-- Always check freshness:
SELECT max(created_at) FROM velocity_events;

-- Then check recent:
SELECT count(*) FROM velocity_events WHERE created_at > NOW() - INTERVAL '7 days';
```

**Live finding (Aug 31 2026):** Last velocity_event = Jul 19, 2026 (42 days ago).

---

## Full Revenue Diagnostic Query Set

Run all of these when diagnosing revenue stalls:

```sql
-- Pipeline states (deal_pipeline.status, not 'stage')
SELECT status, count(*) FROM deal_pipeline GROUP BY status ORDER BY count(*) DESC;

-- LISTED is the critical missing check
SELECT count(*) FROM deal_pipeline WHERE status = 'LISTED';

-- Actual sales
SELECT count(*) FROM deal_pipeline WHERE actual_resale > 0;

-- Flip inventory
SELECT count(*) FROM flip_items;
SELECT count(*) FROM flip_ledger;

-- Velocity event freshness
SELECT max(created_at) FROM velocity_events;
SELECT count(*) FROM velocity_events WHERE created_at > NOW() - INTERVAL '7 days';
```

## DealsDesk Node Check

If LISTED = 0 and GRADED > 0, the lister/flipper process is dead. The DealsDesk node is the **Precision 3620 tower** (not K11 Alpha). Check if it's online:

```bash
ping -c 1 100.118.x.x  # Precision 3620 IP
ssh successbrian@<precision_ip> "ps aux | grep -E 'flip|list|sell'"
```

If the Precision 3620 is offline or the flipper process isn't running there, that's why 2,502 graded deals are sitting idle.

## Schema Confirmation (Aug 31 2026)

- `deal_pipeline.status` column exists (NOT `stage`) — script already uses `status`
- `deal_pipeline` lives in `ecosystem_central.public`
- `flip_items` lives in `ecosystem_central.public`
- `flip_ledger` lives in `ecosystem_central.public`
- `velocity_events` lives in `ecosystem_central.public`
