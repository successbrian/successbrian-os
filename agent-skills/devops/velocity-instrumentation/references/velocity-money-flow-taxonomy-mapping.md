# Velocity Streams vs Money Flow Taxonomy Mapping (Aug 23, 2026)

## Current Velocity Streams (from velocity-instrumentation skill)

| Velocity Stream | Agent Owner | Metrics |
|-----------------|-------------|---------|
| `marketplace` | DealsDesk | deals/week, buy_score_pass_rate, avg_days_to_flip, avg_profit_per_deal |
| `real_estate` | Oliabo-lead / Real-estate-lead | leads/week, qualified_buyers, acquired, closed, commission_revenue |
| `affiliate` | Meghan-assist-1 | campaigns, clicks, conversions, revenue_per_post |
| `content` | Blog Specialist / Meghan-assist-2 | posts/week, traffic_per_post, affiliate_revenue_per_post |
| `training` | Lyra | inference_requests/week, tokens_per_inference, revenue_per_inference |

## New Money Flow Taxonomy (5-Stream, from Aug 23 audit)

| Money Flow Stream | Revenue | Profit | Velocity Mapping |
|-------------------|---------|--------|------------------|
| `hardware_sourcing_flipping` | $1,215 | $525 | **→ marketplace** (same) |
| `ai_appliance_value_stream` | $1,992 | $620 | **NEW** — hybrid: hardware (marketplace) + coaching (training?) + courses (content?) |
| `content_audience_monetization` | $234.56 | $0 | **→ content** (rename from social_media_monetization) |
| `affiliate_partnership_revenue` | $147 | $0 | **→ affiliate** (cleaned, same) |
| `product_incubation` | $0 | $0 | **NEW** — pre-revenue, track milestones not velocity |

## Mapping Issues

### 1. `ai_appliance_value_stream` doesn't map cleanly
It's a **hybrid product**: hardware appliance + 90-day coaching + courses
- Hardware sourcing → `marketplace` velocity (buy/flip cycle)
- Coaching delivery → `training` velocity? (but it's service revenue, not inference)
- Course content → `content` velocity? (but it's paid product, not blog posts)

**Recommendation**: Either split ai_appliance into 3 velocity sub-streams, or add a 6th velocity stream `ai_appliance` with its own metrics:
- units_sold/week
- coaching_clients_active
- course_revenue/week
- avg_revenue_per_appliance

### 2. `product_incubation` is pre-revenue
Velocity instrumentation tracks **deal flow velocity** — requires transactions.
Product incubation should track **milestone velocity**:
- spec_complete/week
- prototype_ready/week
- beta_launched/week
- first_dollar/week (graduation trigger)

### 3. Stream renames needed in velocity_schema.sql
| Old Velocity Stream | New Money Flow Stream | Action |
|---------------------|----------------------|--------|
| `marketplace` | `hardware_sourcing_flipping` | Rename or alias |
| `content` | `content_audience_monetization` | Rename or alias |
| `affiliate` | `affiliate_partnership_revenue` | Rename or alias |
| `real_estate` | (moved to product_incubation) | Deprecate or move to incubation |
| `training` | (split: ai_appliance coaching) | Re-evaluate |

## Recommended Velocity Schema Updates

### Option A: Minimal — Alias Map Only
Keep velocity schema as-is, add mapping layer in emitter:
```python
VELOCITY_TO_MONEY_FLOW = {
    'marketplace': 'hardware_sourcing_flipping',
    'content': 'content_audience_monetization', 
    'affiliate': 'affiliate_partnership_revenue',
    'real_estate': 'product_incubation',  # deprecated for revenue
    'training': 'training',  # keep for Lyra inference
    'ai_appliance': 'ai_appliance_value_stream',  # NEW
}
```

### Option B: Full Migration — Update velocity_schema.sql
```sql
-- Add ai_appliance stream
INSERT INTO velocity_streams (stream_key, display_name) VALUES 
('ai_appliance', 'AI Appliance Value Stream'),
('product_incubation', 'Product Incubation');

-- Deprecate real_estate (moved to incubation)
UPDATE velocity_streams SET active=false WHERE stream_key='real_estate';

-- Rename others
UPDATE velocity_streams SET stream_key='hardware_sourcing_flipping' WHERE stream_key='marketplace';
UPDATE velocity_streams SET stream_key='content_audience_monetization' WHERE stream_key='content';
UPDATE velocity_streams SET stream_key='affiliate_partnership_revenue' WHERE stream_key='affiliate';

-- Update velocity_events stream CHECK constraint
-- Update velocity_weekly_aggregates stream CHECK constraint
-- Update velocity_alerts stream CHECK constraint
```

### Option C: Dual-Track — Keep Velocity + Add Money Flow Attribution
Keep velocity streams as operational metrics, add `money_flow_stream` column to `velocity_events`:
```sql
ALTER TABLE velocity_events ADD COLUMN money_flow_stream text;
-- Populate via trigger or emitter
-- Enables JOIN velocity_events ↔ money_flow for unified reporting
```

## Emitter Updates Needed

### New Emitters for ai_appliance
```python
# In velocity_emitter.py
def emit_ai_appliance_unit_sold(unit_id, sale_price, days_in_inventory, metadata, timestamp=None):
    ...

def emit_ai_appliance_coaching_start(client_id, monthly_rate, duration_months, metadata, timestamp=None):
    ...

def emit_ai_appliance_course_sale(course_id, revenue, metadata, timestamp=None):
    ...
```

### Incubation Emitters
```python
def emit_incubation_milestone(product_id, milestone, metadata, timestamp=None):
    # milestone: 'spec_complete', 'prototype', 'beta_launch', 'first_revenue'
    ...
```

## Alert Threshold Updates

| New Stream | Key Metric | Warning | Critical |
|------------|------------|---------|----------|
| `hardware_sourcing_flipping` | deals_entered_week | < 5 | < 2 |
| `ai_appliance_value_stream` | units_sold_week | < 2 | < 1 |
| `ai_appliance_value_stream` | coaching_clients_active | < 5 | < 3 |
| `content_audience_monetization` | posts_per_week | < 3 | < 1 |
| `affiliate_partnership_revenue` | campaigns_per_week | < 2 | < 1 |
| `product_incubation` | milestones_per_week | < 1 | 0 |

## Android Dashboard Integration

The Android dashboard revenue tab currently reads from `vw_stream_performance` (money_flow).
Velocity dashboard reads from `velocity_weekly_aggregates`.

**Unified view needs**: Join money_flow stream + velocity metrics per stream.
With Option C (dual-track), this is a single JOIN on `money_flow_stream`.

## Decision Required

Brian to choose:
1. **Option A** (alias map) — fastest, velocity stays operational, mapping in app layer
2. **Option B** (full migration) — clean, but breaks existing velocity emitters/queries until updated
3. **Option C** (dual-track) — most flexible, enables unified reporting, slight schema complexity

**Recommendation**: Option C — add `money_flow_stream` column, populate via emitter, keep velocity streams for operational metrics, join for dashboard. This preserves the working velocity system while aligning with the new taxonomy.

## Files to Update
- `/home/successbrian/velocity_schema.sql` — add column, update constraints
- `/home/successbrian/velocity_emitter.py` — add new emitters, populate money_flow_stream
- `/home/successbrian/velocity_aggregator.py` — handle new streams
- `/home/successbrian/velocity_dashboard.py` — add money_flow_stream filter
- `references/emitter-signatures.md` — document new signatures
- `references/alert-thresholds.md` — add new stream thresholds