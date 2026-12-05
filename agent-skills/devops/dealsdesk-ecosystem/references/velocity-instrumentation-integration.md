# Velocity Instrumentation Integration — DealsDesk Marketplace Stream

## Overview

The **Velocity Instrumentation System** (built as Saturday Deliberation Tasks 8/9 output) provides a unified event stream for all 5 revenue streams. DealsDesk owns the **marketplace** stream and must integrate the marketplace emitters into its grading engine and flip pipeline.

## Integration Points

### 1. Grading Engine → `emit_marketplace_qualified`

**Location:** `/home/dealsdesk/dealsdesk_agent.py` (grading loop)

```python
from velocity_emitter import emit_marketplace_qualified

# After Buy Score computed in grading engine:
if buy_score >= 1.2:  # Qualified threshold
    emit_marketplace_qualified(
        listing_id=listing.id,
        buy_score=buy_score,
        metadata={
            "liquidity": liquidity_score,
            "ebay_median": ebay_median_price,
            "condition": condition,
            "category": category
        }
    )
```

**Timing:** Every grading cycle (hourly). Batch via `VelocityEmitter` context manager for efficiency.

### 2. Acquisition → `emit_marketplace_acquired`

**Location:** Purchase confirmation logic (when deal moves to 'acquired' status)

```python
from velocity_emitter import emit_marketplace_acquired

emit_marketplace_acquired(
    listing_id=listing.id,
    purchase_price=actual_purchase_price,
    metadata={
        "purchase_source": source,  # 'Craigslist', 'eBay', 'GovDeals'
        "shipping_cost": shipping,
        "fees": transaction_fees
    }
)
```

### 3. Flip/Sale → `emit_marketplace_flipped`

**Location:** Sale confirmation (when status = 'flipped' or 'sold')

```python
from velocity_emitter import emit_marketplace_flipped

emit_marketplace_flipped(
    listing_id=listing.id,
    sale_price=final_sale_price,
    days_held=(sale_date - purchase_date).days,
    metadata={
        "buyer_id": buyer_id,
        "platform": "eBay",  # or 'direct', 'wholesale'
        "fees": platform_fees,
        "shipping": outbound_shipping
    }
)
```

### 4. Initial Listing → `emit_marketplace_listing`

**Location:** When new listing enters pipeline (scraped or submitted)

```python
from velocity_emitter import emit_marketplace_listing

emit_marketplace_listing(
    listing_id=listing.id,
    title=listing.title,
    source=listing.source,  # 'eBay', 'Craigslist', 'FB Marketplace', 'GovDeals'
    asking_price=listing.asking_price,
    metadata={
        "condition": listing.condition,
        "category": listing.category,
        "seller_rating": listing.seller_rating,
        "url": listing.url
    }
)
```

## Batch Emission Pattern (Recommended)

```python
from velocity_emitter import VelocityEmitter

with VelocityEmitter() as emitter:
    for listing in newly_graded_listings:
        emitter.emit_marketplace_listing(
            listing.id, listing.title, listing.source, listing.asking_price,
            {"condition": listing.condition, "category": listing.category}
        )
        if listing.buy_score >= 1.2:
            emitter.emit_marketplace_qualified(
                listing.id, listing.buy_score,
                {"liquidity": listing.liquidity, "ebay_median": listing.ebay_median}
            )
    # Single commit on exit
```

## Database Connection

- Uses **TCP** to `127.0.0.1:5432` (not Unix socket)
- Database: `ecosystem_central`
- Connection pool managed by `velocity_emitter.py:_get_pool()`
- No additional credentials needed — runs as `postgres` user via `trust` auth on TCP

## Environment

- Requires `velocity_emitter.py` on `PYTHONPATH` or in same directory
- DealsDesk runs from `/home/dealsdesk/` — symlink or copy `velocity_emitter.py` there
- Or add `/home/successbrian` to `PYTHONPATH` in systemd service

## Verification

After integration, verify events appear:

```sql
SELECT stream, event_type, COUNT(*)
FROM velocity_events
WHERE stream = 'marketplace'
  AND timestamp >= NOW() - INTERVAL '1 hour'
GROUP BY stream, event_type;
```

Expected: `listing`, `qualified`, `acquired`, `flipped` events flowing hourly.

## Related

- **Skill:** `velocity-instrumentation` (devops) — full system docs
- **Reference:** `velocity-instrumentation/references/emitter-signatures.md` — quick signature reference
- **Deliberation Output:** `saturday-deliberation/references/velocity-instrumentation-deliberation-output.md` — Tasks 8/9 context