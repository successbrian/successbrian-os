# QLoRA Training Plan Audit — Sep 7, 2026

Cron-driven ecosystem scan that appended 9 new adapter ideas to `/home/successbrian/QLORA_TRAINING_PLAN.md`.

## Data Sources Queried

| Schema | Table | Size | Approx Rows | Key Columns |
|--------|-------|------|-------------|-------------|
| public | extracted_items | 35 MB | 21,566 | ai_summary JSONB, deal_score NULL, market_value, confidence, specs JSONB |
| public | discovered_domains | 6.6 MB | 2,600 | dids_score, crawl_depth, entity_intel JSONB, price_fresh |
| pipeline | query_effectiveness | 4.2 MB | 9,027 | query_text, quality_score, extra_data JSONB (pass1/pass2/pass3) |
| public | lead_claims | 10 MB | 36,175 | claim_type, claim_reason array, claim_score, status |
| public | free_model_offers | 4 MB | 6,905 | provider, offer_type, still_active, metadata JSONB |
| public | keyword_inventory | 11 MB | 15,145 | phrase, intent_category, opportunity_score, competition_numeric |
| public | intel_inbox | 49 MB | 113,404 | intel_type, confidence, pattern_group, metro_tier |
| public | seller_inventory | 20 MB | 47,429 | cpu_model, cores, socket_type, category |
| pipeline | searxng_query_queue | 18 MB | 70,118 | query, agent_id, campaign_id, priority, status |
| pipeline | searxng_results | 764 MB | 325,496 | snippet, raw_content, query_id |

## Key Finding: The deal_score Gap

`extracted_items` has 21,566 items where AI predicts:
- category (25 types)
- subcategory (1,958 types)
- condition
- is_builder / is_mechanic / is_repair_shop
- confidence

But **0 items have deal_score**. This is the highest-value training signal because:
1. The AI already understands the item semantics
2. deal_score is the missing link to DealsDesk grading
3. Directly unblocks the 31K grading queue

## New Adapter Ideas Proposed

1. **Penny-DealScorer** — predict deal_score from category/condition/specs/confidence
2. **Penny-HardwareSpecExtractor** — extract CPU/RAM/socket/PSU from specs JSONB
3. **Penny-DomainValuator** — predict dids_score before crawl
4. **Penny-QueryOptimizer** — predict quality_score 1-10 before SearXNG execution
5. **Morpheus-ModelScout** — classify/rank free LLM models by quality + safety
6. **Penny-KeywordIntentClassifier** — commercial/informational/junk classification
7. **Penny-ClaimRouter** — route leads by claim_type + reason arrays
8. **Penny-IntelLeadClassifier** — filter intel→lead vs noise
9. **Penny-SellerClassifier** — classify eBay sellers by hardware specialization

## Patterns Observed

- Search pipeline fully instrumented: 9K query_effectiveness + 71K query_queue + 325K results + 15K keywords
- Lead ownership tracked: 29K active claims with claim_type/reason arrays
- MLM keywords crystallizing: MoreMito has 50 keywords with avg opportunity 6.55
- Free model intel live: free_model_offers actively updated (Sep 7 09:30)
- Entity harvest consistent: local 324,543 matches K11 Alpha 323,916

## Hardware Assignment

| Node | GPU | VRAM | Adapters Assigned |
|------|-----|------|-------------------|
| K11 Alpha | RX 780M | 16GB | DealScorer, HardwareSpecExtractor, ModelScout, IntelLeadClassifier |
| Node Echo | RTX 3060 | 12GB | DomainValuator, QueryOptimizer, KeywordIntent, ClaimRouter, SellerClassifier |

## Commands Used

```bash
# Table inventory with sizes
psql -U successbrian -d ecosystem_central -c "
SELECT table_schema, table_name, pg_size_pretty(pg_total_relation_size(table_schema||'.'||table_name)) as size,
       (SELECT reltuples::bigint FROM pg_class WHERE oid = (table_schema||'.'||quote_ident(table_name))::regclass::oid) as approx_rows
FROM information_schema.tables
WHERE table_schema NOT IN ('pg_catalog', 'information_schema') AND table_type = 'BASE TABLE'
  AND pg_total_relation_size(table_schema||'.'||table_name) > 10240
ORDER BY pg_total_relation_size(table_schema||'.'||table_name) DESC
LIMIT 40;"

# Schema discovery
psql -U successbrian -d ecosystem_central -c "
SELECT column_name, data_type FROM information_schema.columns
WHERE table_schema = 'schema_name' AND table_name = 'table_name'
ORDER BY ordinal_position;"

# Pattern analysis
psql -U successbrian -d ecosystem_central -c "
SELECT deal_score, COUNT(*) as cnt FROM extracted_items GROUP BY deal_score;"
```
