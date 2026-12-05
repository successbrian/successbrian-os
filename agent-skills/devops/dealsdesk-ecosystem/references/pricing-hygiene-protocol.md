# Pricing Hygiene Protocol — Aug 2026

## The Problem

DealsDesk's pricing tables accumulated 345+ rows of test/seed data with no source tags, no dates, and no verification. When queried, this garbage data presented as real pricing — leading to wildly wrong build estimates (e.g., $18 NVMe in 2026, $149 32GB DDR4 UDIMM when market is $50).

## Cleanup Executed (Aug 1, 2026)

All 345 test rows purged across 11 tables:
- `price_reference` — 186 rows (no source/date)
- `sourcing_price_history` — 91 rows (pre-Aug-2026)
- `price_tracking` — 88 rows (pre-Aug-2026)
- `price_alerts` — 42 rows (no source column)
- `price_snapshot_log` — 37 rows (no source column)
- `price_history` — 36 rows (pre-Aug-2026)
- `alibaba_price_history` — 20 rows (no source column)
- `procurement_price_alerts` — 16 rows (no source column)
- `platform_price_history` — 7 rows (pre-Aug-2026)
- `component_market_pricing` — 5 rows (no source column)
- `pricing_intelligence` — 3 rows (no source_url)
- `storage_sourcing_tiers` — 4 rows (no timestamps)

## The Rule Going Forward

**Every price needs source + date. No exceptions.**

Insert into `price_reference`:
```sql
INSERT INTO public.price_reference (category, component_name, specification, condition, avg_price, min_price, max_price, source, fetched_at)
VALUES ('STORAGE', '512GB NVMe M.2 Gen3', '90%+ health, Used', 'used', 22.50, 20.00, 25.00, 'Gemini Pro', '2026-08-01');
```

## Source Trust Hierarchy

| Source | Trust Level | Notes |
|--------|:-----------:|-------|
| Actual eBay purchase | Verified | Real money spent |
| eBay sold comps (manual) | High | Verifiable listings |
| Gemini Pro | Reference | LLM, not live — treat as market estimate |
| PicClick BIN | Low | Active listings only, often inflated vs sold |

## Gemini Pro Pricing Pipeline

When pricing is needed and no verified data exists:

1. Build prompt covering all unpriced components grouped by category
2. Brian pastes to Gemini Pro
3. Store results in `price_reference` with source="Gemini Pro" and today's date
4. Over time, compare against actual purchases to build trust score

## Tables With Source/Date Columns (Safe to Use)

- `price_reference` — source, fetched_at
- `price_history` — source, checked_at
- `price_tracking` — source, checked_at, last_updated
- `sourcing_price_history` — source_url, last_checked
- `market_pricing` — last_updated
- `platform_price_history` — source, checked_at

## Tables WITHOUT Source/Date (Test Data Only — Do Not Trust)

- `alibaba_price_history` — no source, no dates
- `component_market_pricing` — no source, no dates
- `price_alerts` — no source, no dates
- `procurement_price_alerts` — no source, no dates
- `storage_sourcing_tiers` — no timestamps
