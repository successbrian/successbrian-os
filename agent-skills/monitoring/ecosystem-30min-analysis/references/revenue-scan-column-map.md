# Revenue Scan Column Map

Verified column names across ecosystem_central tables for 4x revenue scans.
Run `\d tablename` BEFORE writing queries — names differ from assumptions.

## marketplace_listings
- Scoring: `flip_score` (numeric, default 0), NOT `buy_score`
- Deal classification: `deal_tier` (STEAL/GREAT_DEAL/EXCELLENT/GOOD/DROPPED), `deal_score` (text)
- Margin: `market_value`, `discount_pct`
- GPU filtering: search `category`/`subcategory`/`title` ILIKE '%GPU%' — no dedicated GPU column
- Timestamps: `created_at` (listing creation), `last_seen` (recency)

## deal_pipeline
- Grading: `dids_score` (numeric, 0=ungraded, 9999=max), NOT boolean
- Status enum: DISCOVERED, GRADED, RESERVED, ACQUIRED, IN_REPAIR, LISTED, SOLD, SETTLED, SCRAPPED
- Revenue: `acquisition_cost`, `estimated_resale`, `actual_resale`
- Timestamps: `created_at`, `updated_at`

## grading_queue
- Statuses: done, graded, skipped (NOT complete/processing/pending)
- Key: `listing_id` links to marketplace_listings, `status` shows completion

## crypto_intel_log
- Type: `intel_type` (NOT alert_type) — values: new_launch, exit_scam, collapse_warning, fraud_warning, regulatory_action, promoter_activity, social_signal, etc.
- Severity: `severity` (info, warning, critical)
- Timestamps: `discovered_at` (event time), `created_at` (insert time)

## content_ideas
- Volume: `seo_search_volume` (NOT search_volume)
- Timing: `suggested_at` (NOT created_at)
- Status: suggested, assigned, in_progress, published, rejected (NOT ready)

## knowledge_bridge
- Columns: source_agent, target_agent, message, urgency (NOT agent/target/priority)
