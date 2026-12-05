# Pricing Hygiene & Schema Migration — Aug 1, 2026

## Test Data Purge

ALL pricing tables were contaminated with un-dated, un-sourced test data. Purged Aug 1:

| Table | Rows Deleted | Problem |
|-------|:-----------:|---------|
| price_reference | 186 | No source dates |
| sourcing_price_history | 91 | Stale since Jul 31 |
| price_tracking | 88 | Stale since Jul 21 |
| price_alerts | 42 | No source column |
| price_snapshot_log | 37 | No source column |
| price_history | 36 | Stale since Jul 26 |
| alibaba_price_history | 20 | No source, no dates |
| procurement_price_alerts | 16 | No source column |
| platform_price_history | 7 | No source column |
| component_market_pricing | 5 | No source column |
| pricing_intelligence | 3 | No source URL |
| storage_sourcing_tiers | 4 | No timestamps |
| **Total** | **345** | |

## Rule Going Forward

**Every price requires `source` + `fetched_at`.** Anything without both is test data. Delete it.

Verified sources: "Gemini Pro" (market reference, track accuracy over time), "eBay sold" (actual comps), "PicClick" (BIN only — often inflated).

## Schema Migration

Build tracking tables moved from `public` to `dealsdesk` schema in `ecosystem_central`:

```
dealsdesk.builds              — one row per build (name, priority, status, cost, mobo, cpu, ram_goal)
dealsdesk.build_items         — components per build (status: needed/priced/ordered/in_hand/installed)
dealsdesk.build_decisions     — audit trail of decisions
dealsdesk.build_workloads     — what each build runs (planned/deployed/migrated/retired)
dealsdesk.ecosystem_budget    — monthly budget pool ($1,600/mo Aug 2026)
dealsdesk.price_reference     — verified pricing with source + date
```

Query as `altair` user. Original DealsDesk tables (build_instances, inv_inventory) remain in `public` — eventual migration target.

## Key Pricing Corrections (Aug 1)

| Component | Old (PicClick BIN) | Gemini Sold Avg | Real Estimate |
|-----------|:---:|:---:|:---:|
| 32GB DDR4 UDIMM | $149 | $45-55 | ~$75-100 |
| Z390 ATX board | $60 | $85-100 | ~$90 |
| 512GB NVMe Gen3 | $45 (stale Gemini) | $20-25 | ~$23 |
| Dell R730xd complete | ~$844 | $700-850 | ~$775 |

Lesson: PicClick BIN prices are inflated. Gemini sold comps are closer to market. Cross-reference both.

## Gemini Pro Pricing Pipeline

1. Prompt Gemini Pro with specific component list
2. Store results in `dealsdesk.price_reference` with `source='Gemini Pro'`, `fetched_at=today`
3. Tag as market reference (not verified)
4. Over time, compare Gemini prices against actual purchases to build trust score
