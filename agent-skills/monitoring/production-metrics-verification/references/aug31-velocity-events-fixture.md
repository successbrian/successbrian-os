# Aug 31 — velocity_events as Test Fixture (Pattern 9)

## Symptom
Cron run at 2026-08-31 18:00 reported:
- `revenue.revenue_hour = 0.0` (target $6.85)
- `revenue.revenue_day = 0.0` (target $164)
- `revenue.revenue_total = $14067`

But direct DB checks:
```sql
SELECT count(*), sum(sale_price) FROM public.flip_sales
WHERE sold_at > now() - interval '24 hour';
-- (0, None, None) — also empty

SELECT count(*), sum(total) FROM public.sales_orders
WHERE created_at > now() - interval '24 hour' AND payment_status ILIKE '%paid%';
-- (0, None) — also empty
```
…also returned 0. So revenue really is $0 today. But the script's `revenue_total = $14067` is suspicious — that's not zero, and not a "today" value either.

## Root cause
`production_tracker.py collect_revenue()` queries `public.velocity_events` first:
```python
ch.execute("SELECT sum(revenue_usd) FROM velocity_events WHERE timestamp > NOW() - INTERVAL '1 hour'")
ch.execute("SELECT sum(revenue_usd) FROM velocity_events WHERE timestamp > CURRENT_DATE")
ch.execute("SELECT sum(revenue_usd) FROM velocity_events WHERE revenue_usd > 0")
```

`velocity_events` is a **manually-populated test fixture from July 2026**:
```sql
SELECT max(timestamp), max(created_at), count(*) FROM velocity_events;
-- max(timestamp)    = 2026-07-11
-- max(created_at)   = 2026-07-19
-- count(*)          = 25

SELECT * FROM velocity_events ORDER BY id DESC LIMIT 3;
-- id=116, stream='affiliate', event_type='conversion', entity_id='CONV-003',
--   metadata={'product':'AI Mastery Course','order_id':'ord_003','commission':47.5,'campaign_id':'TEST-AFF-001'},
--   revenue_usd=47.50, agent_source='meghan-assist-1'
-- id=115: CONV-002 / Course Creator Pro / $120.00 / TEST-AFF-002
-- id=114: CONV-001 / AI Mastery Course / $47.50 / TEST-AFF-001
```

The entire $14,067 "revenue_total" comes from 25 meghan-test rows. Live revenue has *never* written to `velocity_events`.

The actual live revenue sinks are:
- `public.flip_sales.sale_price` — DealsDesk flips (sold via eBay/sourcing flows)
- `public.sales_orders.total` (with `payment_status ILIKE '%paid%'`) — ecom/order-fulfillment
- `public.content_revenue.amount` — affiliate / content monetization

The script sums zero of these.

## Detection recipe

```sql
-- 1. Is velocity_events live?
SELECT max(timestamp), max(created_at), now() - max(timestamp) AS ts_age, count(*)
FROM velocity_events;
-- max(timestamp) older than ~30 days = fixture

-- 2. Where is real money landing right now?
SELECT 'flip_sales' AS src, count(*), sum(sale_price)
FROM flip_sales WHERE sold_at > now() - interval '24 hour'
UNION ALL
SELECT 'sales_orders paid', count(*), sum(total)
FROM sales_orders
WHERE created_at > now() - interval '24 hour' AND payment_status ILIKE '%paid%'
UNION ALL
SELECT 'content_revenue', count(*), sum(amount)
FROM content_revenue WHERE received_at > now() - interval '24 hour';
```

## Fix (in `~/.hermes/profiles/altair/scripts/production_tracker.py`)

Replace `collect_revenue()` body with a UNION ALL across the real sources:

```python
def collect_revenue(conn_ecosystem):
    ch = conn_ecosystem.cursor()
    results = []

    # Combined revenue across live sinks (last hour)
    ch.execute("""
        SELECT
            COALESCE((SELECT sum(sale_price) FROM flip_sales
                       WHERE sold_at > NOW() - INTERVAL '1 hour'), 0)
          + COALESCE((SELECT sum(total) FROM sales_orders
                       WHERE created_at > NOW() - INTERVAL '1 hour'
                         AND payment_status ILIKE '%paid%'), 0)
          + COALESCE((SELECT sum(amount) FROM content_revenue
                       WHERE received_at > NOW() - INTERVAL '1 hour'), 0)
    """)
    rev_hour = float(ch.fetchone()[0] or 0)
    results.append(("revenue_hour", rev_hour, "revenue_usd", True))

    # Same UNION for daily
    ch.execute("""
        SELECT
            COALESCE((SELECT sum(sale_price) FROM flip_sales WHERE sold_at > CURRENT_DATE), 0)
          + COALESCE((SELECT sum(total) FROM sales_orders
                       WHERE created_at > CURRENT_DATE AND payment_status ILIKE '%paid%'), 0)
          + COALESCE((SELECT sum(amount) FROM content_revenue WHERE received_at > CURRENT_DATE), 0)
    """)
    rev_day = float(ch.fetchone()[0] or 0)
    results.append(("revenue_day", rev_day, "revenue_usd", False))

    # Sanity check: warn if velocity_events hasn't been written in 30 days
    ch.execute("""
        SELECT max(GREATEST(timestamp, created_at)) FROM velocity_events
    """)
    last_ve = ch.fetchone()[0]
    if last_ve and last_ve < now() - timedelta(days=30):
        log.warning(f"velocity_events stale since {last_ve} — not used as revenue source")

    # ... rest of function unchanged
```

## Lesson captured
When a metric is sourced from a table whose `max(timestamp)` is months ago, the metric is reading a fixture. Don't "patch" the fixture — go find the live source.

For revenue specifically, **always cross-check at least 2 of these 3 sinks** before declaring revenue down. A single $0 from any one of them doesn't mean the ecosystem isn't earning.

This pattern will recur: every legacy "X_events" or "X_log" table in this ecosystem should be assumed stale unless proven live. Add a one-line sanity check (`max(timestamp) > now() - interval '30 day'`) before trusting any such table.