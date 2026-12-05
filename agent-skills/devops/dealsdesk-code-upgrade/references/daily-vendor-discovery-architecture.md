# Daily Vendor Discovery Architecture

The `daily_vendor_discovery.py` script runs every 6 hours (00:00, 06:00, 12:00, 18:00 UTC) and executes a 7-step discovery pipeline.

## Pipeline Steps

1. **Universal Endpoint Resolver** — Auto-negotiates format with each source (jawa.gg, Craigslist, B-Stock, Liquidation.com, DirectLiquidation)
2. **CRM Binding** — Zero-latency PostgreSQL trigger binding for discovered vendors
3. **DIDS Scoring** — STEAL-tier finds get immediate capital reservation
4. **Deep-Tier Asset Mining** — PDF/XLSX/CSV + K11-Alpha LLM semantic parsing for unstructured data
5. **Autonomous Query Evolution** — Prevents search decay over iterations
6. **Vendor Enrichment** — Builds vendor profiles, reliability scores, trust tiers
   - ⚠️ **Table name fix:** The enrichment script queries `vendor_profiles` but the actual table is `vendor_reputation_score`. The `vendor_scorecard` table uses `overall_score` not `reliability_score`.
7. **Cross-Channel Comparison** — Finds arbitrage opportunities across channels

## Key Functions

| Function | Line | Purpose |
|----------|------|---------|
| `run_full_daily_cycle()` | 1731 | Orchestrates all 7 steps |
| `run_search_cycle()` | 1480 | Standard 28-slot rotation with deep scraping |
| `run_gap_analysis_before_rotation()` | 1445 | Autonomous gap analysis before each rotation |

## DIDS Scoring

DIDS = Deals Intelligence Scoring. STEAL-tier items get immediate capital reservation and Telegram alerts.

## CRM Binding

Zero-latency PostgreSQL trigger binding means discovered vendors are immediately written to the `vendor_discovery` table with no intermediate storage.

## Data Flow

```
Cron (every 6h) → daily_vendor_discovery.py
  → Universal Endpoint Resolver
  → CRM Binding (PostgreSQL)
  → DIDS Scoring
  → Deep-Tier Asset Mining
  → Autonomous Query Evolution
  → vendor_discovery table
  → vendor_scorecard table (enrichment)
  → arbitrage_opportunities table (comparison)
```

## Integration with DealsDesk Agent

The `daily_vendor_discovery.py` is a separate script from `dealsdesk_agent.py`. The agent's `scan_cycle()` handles the 4-hour eBay + vendor discovery loop, while `daily_vendor_discovery.py` handles the deeper 6-hour pipeline. Both write to the same PostgreSQL tables.

## File Location

`/home/dealsdesk/scripts/daily_vendor_discovery.py` (67KB, 1731+ lines)