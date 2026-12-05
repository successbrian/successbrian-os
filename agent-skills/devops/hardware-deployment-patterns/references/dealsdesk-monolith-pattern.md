# DealsDesk Monolith Pattern

**When:** Consolidating ALL DealsDesk assets onto a single dedicated machine.

## Reference Build: Dell Precision 3620 (Aug 10, 2026)

| Component | Spec |
|-----------|------|
| CPU | Xeon E3-1220 V5 (4C/4T, 3.0GHz) |
| RAM | 16GB DDR4 2133MHz |
| Disk | 256GB Patriot SSD |
| GPU | Quadro K420 or K620 (doorstop — not needed) |
| OS | TBD (Ubuntu 26.04 recommended) |

## What Moves

**From K11-Alpha:**
- `/home/dealsdesk/` — 50+ commerce scripts (eBay typo sniper, surplus sweeper, pallet scraper, grading engine, price checkers, flip engine, GPU hunters, govdeals watcher)
- `deal_api.py` — connects to Postgres, currently at `ecosystem_central` on localhost
- `dealsdesk-agent.service` — Hermes gateway for deal hunting
- `redis-bridge.service` — Altair↔DealsDesk messaging
- `dealsdesk_inventory.db`, `ebay_cache.db`, `verification_evidence.db` — SQLite DBs
- AnythingLLM workspace #7 — 106 docs (daily logs, strategies, eBay patterns)
- Tables from `ecosystem_central`: `dealsdesk` schema (6 tables) + ~81 public deal/flip/pricing tables

**From Node-Zero:**
- Commerce scrapers (eBay, typo sniper, Amazon, Walmart, Wix, wholesale sites)

## Database Layout Discovery (Aug 10, 2026)

`deal_api.py` connects to `ecosystem_central` (NOT `leads_db`). DealsDesk data spans:
- **`dealsdesk` schema** — 6 tables: daily_deal_metrics, deal_pipeline, flip_archive, price_reference, ram_price_trends, supplier_inventory
- **public schema** — ~81 tables: deal_alerts, flip_pipeline, component_pricing, grading_queue, ebay_sellers, gpu_pricing, market_pricing, price_history, deal_evaluations, etc.
- `ecosystem_central` has 325+ tables total — extract only DealsDesk-specific ones for migration

## Migration Checklist

1. Dump DealsDesk tables from `ecosystem_central` on K11 → restore to new `dealsdesk` DB on Precision 3620
2. Copy AnythingLLM workspace #7 SQLite data → new AnythingLLM instance on 3620
3. Rsync `/home/dealsdesk/` → 3620
4. Install systemd units: deals-api, dealsdesk-agent, redis-bridge
5. Repoint all connection strings from K11 localhost to 3620's Tailscale IP
6. Repoint A2A bridge to register dealsdesk agent at new host
7. Verify eBay API credentials and .env file transferred
8. Kill old services on K11 after verification

## Pitfalls

- **`deal_api.py` uses `ecosystem_central`, not `leads_db`** — don't assume the wrong database
- **AnythingLLM on 3620 needs its own instance** — workspace #7 data, not the full K11 AnythingLLM
- **Redis bridge stays on whichever machine hosts the A2A hub** — or moves with DealsDesk if A2A hub moves
- **Test scrapes before killing originals** — verify eBay auth, API keys, and DB writes land on 3620
