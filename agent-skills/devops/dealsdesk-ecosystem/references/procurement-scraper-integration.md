# DealsDesk Procurement Integration — Aug 2026

How DealsDesk scrapers connect to the procurement pipeline.

## Your Tables (ecosystem_central)

```
scraper_targets    — Your daily hunt list. Query WHERE active=true.
pricing_history    — Log every scraped price here.
procurement_targets — Update current_market when you find deals.
```

## Daily Workflow

```python
# 1. Pull active targets
targets = db_execute("""
    SELECT st.id, st.search_query, st.filters, pt.component_name, pt.target_price
    FROM scraper_targets st
    JOIN procurement_targets pt ON st.procurement_id = pt.id
    WHERE st.active = true AND pt.status = 'searching'
""")

# 2. Scrape eBay for each
for t in targets:
    results = ebay_search(t.search_query, t.filters)
    for r in results[:5]:
        db_execute("""
            INSERT INTO pricing_history (procurement_id, price_usd, source, url)
            VALUES (%s, %s, 'ebay_bin', %s)
        """, (t.procurement_id, r.price, r.url))
    
    avg = average([r.price for r in results])
    db_execute("""
        UPDATE procurement_targets 
        SET current_market = %s, last_price_check = now()
        WHERE id = %s
    """, (avg, t.procurement_id))

# 3. Flag deals below target
db_execute("""
    UPDATE procurement_targets 
    SET status = 'found'
    WHERE current_market <= target_price AND status = 'searching'
""")
```

## Files to Upgrade

| File | Change |
|------|--------|
| `ebay_typo_sniper_api_final.py` | Pull from scraper_targets instead of hardcoded list |
| `ebay_price_check.py` | Write to pricing_history |
| `daily_price_refresh.py` | Query procurement_targets, update current_market |
| `grading_engine.py` | Add deal_tier based on price vs target |

## Deal Grading Tiers

```
current_market < 70% of target  →  BUY_NOW
current_market < 90% of target  →  WATCH
current_market within 10%       →  HOLD
current_market > target         →  WAIT
```

## A2A Reporting

Send daily summary to Altair at 7am:
```
PROCUREMENT STATUS — {date}
FOUND:   {count} items below target
WATCH:   {count} items near target
STALE:   {count} items no listings in 72h
TOP DROP: {component} down {percent} since yesterday
```
