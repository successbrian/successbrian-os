# Emitter Signatures — Quick Reference for Agent Integration

## Marketplace (DealsDesk)

```python
emit_marketplace_listing(listing_id: str, title: str, source: str, asking_price: float, metadata: dict, timestamp: datetime = None)
emit_marketplace_qualified(listing_id: str, buy_score: float, metadata: dict, timestamp: datetime = None)
emit_marketplace_acquired(listing_id: str, purchase_price: float, metadata: dict, timestamp: datetime = None)
emit_marketplace_flipped(listing_id: str, sale_price: float, days_held: int, metadata: dict, timestamp: datetime = None)
```

**Metadata examples:**
```python
# listing
{"condition": "Used - Good", "category": "RAM", "seller_rating": 98.5, "url": "..."}
# qualified
{"buy_score": 1.35, "liquidity": 0.72, "ebay_median": 145.00}
# acquired
{"purchase_source": "Craigslist", "shipping": 12.50}
# flipped
{"buyer_id": "buyer_123", "platform": "eBay", "fees": 18.50}
```

---

## Real Estate (Oliabo-lead / Real-estate-lead)

```python
emit_real_estate_lead(lead_id: str, source: str, asking_price: float, metadata: dict, timestamp: datetime = None)
emit_real_estate_buyer(lead_id: str, buyer_id: str, budget: float, criteria: dict, metadata: dict, timestamp: datetime = None)
emit_real_estate_closing(lead_id: str, buyer_id: str, sale_price: float, commission: float, metadata: dict, timestamp: datetime = None)
```

**Note:** No `acquired` or `qualified` events. Use `metadata` for acquisition flag:
```python
emit_real_estate_lead(lead_id, 'tax_lien', 15000, {"acquired": True, "county": "Fresno"})
```

---

## Affiliate (Meghan-assist-1)

```python
emit_affiliate_campaign(campaign_id: str, platform: str, offer_name: str, metadata: dict, timestamp: datetime = None)
emit_affiliate_click(campaign_id: str, click_id: str, metadata: dict, timestamp: datetime = None)
emit_affiliate_conversion(campaign_id: str, conversion_id: str, revenue_usd: float, metadata: dict, timestamp: datetime = None)
```

---

## Content (Blog Specialist / Meghan-assist-2)

```python
emit_content_post(post_id: str, platform: str, title: str, metadata: dict, timestamp: datetime = None)
emit_content_traffic(post_id: str, views: int, clicks: int, metadata: dict, timestamp: datetime = None)
emit_content_affiliate_revenue(post_id: str, revenue_usd: float, metadata: dict, timestamp: datetime = None)
```

---

## Training (Lyra)

```python
emit_training_inference_request(job_id: str, model: str, tokens_in: int, tokens_out: int, metadata: dict, timestamp: datetime = None)

# POSITIONAL revenue/cost - NOT keyword arguments!
emit_training_revenue(job_id: str, revenue: float, cost: float, metadata: dict, timestamp: datetime = None)
```

**Correct:**
```python
emit_training_revenue(job_id, 0.000019, 0.000008, {"model": "gemma-4-12b-altair"})
```

**Wrong (will raise TypeError):**
```python
emit_training_revenue(job_id, revenue_usd=0.000019, cost_usd=0.000008, metadata={...})
```

---

## Batch Emission (High Throughput)

```python
from velocity_emitter import batch_emit

events = [
    {"stream": "marketplace", "event_type": "listing", "entity_id": "lst_001", "entity_type": "listing", "metadata": {...}},
    {"stream": "marketplace", "event_type": "qualified", "entity_id": "lst_001", "entity_type": "listing", "metadata": {...}},
]
batch_emit(events)
```

---

## Context Manager (Recommended for Multi-Event Transactions)

```python
from velocity_emitter import VelocityEmitter

with VelocityEmitter() as emitter:
    emitter.emit_marketplace_listing(listing_id, title, source, price, metadata)
    emitter.emit_marketplace_qualified(listing_id, buy_score, metadata)
    # Single commit on exit
```

---

## Query Helpers

```python
from velocity_emitter import get_weekly_metrics, get_unacknowledged_alerts

# Weekly metrics for a stream
metrics = get_weekly_metrics("marketplace")  # Returns list of dicts

# Active alerts
alerts = get_unacknowledged_alerts()  # Returns list of (id, stream, metric, severity, message, created_at)
```