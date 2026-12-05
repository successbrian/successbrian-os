---
name: build-planner
description: "Track all ecosystem builds — what's needed, what's procured, priority order, procurement queue"
version: 2.0.0
tags: [procurement, infrastructure, builds, planning, dealsdesk]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Ecosystem Build Planner

## Source of Truth

Builds are tracked in **`ecosystem_central.public.builds`** (PostgreSQL, managed by DealsDesk). This is the authoritative record. Do NOT maintain parallel markdown files.

**Key tables (all in `ecosystem_central`, user `altair`):**
- `public.builds` — id, name, description, priority, status, estimated_cost, motherboard, cpu, ram_goal
- `public.build_items` — component-level tracking with item_status (needed/priced/ordered/in_hand/installed), price_ea, ebay_item_number
- `public.build_decisions` — decision log with decided_by and timestamps
- `public.ecosystem_budget` — monthly budget pool ($1,600 as of Aug 2026), spent_this_month

## Quick Queries

```sql
-- All builds with status
SELECT id, name, priority, status, motherboard, cpu, ram_goal, estimated_cost
FROM public.builds ORDER BY priority, id;

-- Unpriced gaps
SELECT bi.build_id, bi.component_name, bi.item_status
FROM public.build_items bi
JOIN public.builds b ON b.id = bi.build_id
WHERE bi.item_status IN ('needed','priced') AND bi.price_ea IS NULL
ORDER BY b.priority, bi.id;

-- Monthly budget status
SELECT monthly_limit, spent_this_month, monthly_limit - spent_this_month AS remaining
FROM public.ecosystem_budget ORDER BY id DESC LIMIT 1;
```

## Current Active Builds

DealsDesk maintains this in `public.builds`. Query the database — do not hardcode here.
Priority order: 1 = fund first, 3 = fund last. Monthly budget $1,600 covers priority 1 first.

## Workflow

1. **Session start:** Query `public.builds` to know what's active
2. **New build discussion:** DealsDesk adds it to `public.builds` + `build_items`
3. **Pricing research:** Any new prices → `build_items` (price_ea, ebay_item_number, item_status → 'priced')
4. **Purchase decision:** Update `item_status` → 'ordered', log to `build_decisions`
5. **Component arrival:** `item_status` → 'in_hand'
6. **Assembly:** `item_status` → 'installed', build `status` → 'building' then 'running'

## Budget Rule

All builds draw from ONE monthly pool (`ecosystem_budget`). Priority 1 gets funded first. When `spent_this_month >= monthly_limit`, defer remaining items to next month. Never exceed the cap without Brian's explicit approval.

## Pricing Discipline (CRITICAL)

**Never guess a price. Never present unverified pricing as fact.** Every price must have:

1. **Source** — where it came from (Gemini Pro, eBay sold, PicClick, DealsDesk scraper)
2. **Date** — when it was captured (prices older than 30 days are stale)
3. **Confidence** — is this verified (eBay sold comp) or estimated (LLM, aggregator)?

Price storage: `public.price_reference` (category, component_name, avg_price, min_price, max_price, source, fetched_at).

### Pricing Pipeline

1. Query `price_reference` FIRST — check if we already have this component priced
2. If not found or stale (>30 days) → ask Brian for Gemini Pro prompt
3. Brian pastes Gemini response → store in `price_reference` with `source='Gemini Pro'` and today's date
4. Over time, track which sources are accurate vs which drift

### Gemini Pro as a Source

Gemini Pro is an LLM — not a live pricing engine. Treat it as a market estimate. Tag it as `Gemini Pro` in the source column. Track accuracy over multiple sessions. If a Gemini price contradicts a prior Gemini price, use the more recent one with higher specificity.

### Test Data Trap

DealsDesk has test/stale data in multiple pricing tables (`storage_sourcing_tiers`, `price_reference`, `price_history`, `sourcing_price_history`, etc.). Before trusting any price:
- Check `fetched_at` or `checked_at` — if older than August 2026, suspect test data
- Verify the source column is populated — no source = no trust
- If in doubt, DELETE stale rows and repopulate from Gemini Pro or live eBay search

## Inventory Flow System

DealsDesk maintains parallel inventory tracking in `build_instances` + `inv_inventory` + `inventory_movements` + `build_inventory_link`. This tracks component lifecycle:
- 14 x 128GB NVMe temp drives (`NVMe-128GB-TEMP-01` through `-14`) — TEMPORARY FIX for node builds
- When a node gets a proper NVMe, the 128GB returns to the warehouse pool
- Flow: 4TB NVMe purchased → installed in K11 Bravo → 128GB NVMe removed → returned to pool → allocated to next build

## Knowledge Persistence

- **Structured data** (builds, components, pricing) → `ecosystem_central` PostgreSQL tables
- **Unstructured knowledge** (research, specs, strategies) → AnythingLLM Workspace 9 (Hardware Fleet)
- **NO markdown files** scattered around the filesystem for build tracking

## Pitfalls

- **Do NOT create ad-hoc .md build trackers.** The database is the source of truth.
- **Never guess prices.** Always tag source + date. Unverified = say so.
- **estimated_cost is COST, not budget.** Budget is in `ecosystem_budget.monthly_limit`.
- **X79 boards are tracked individually** (4 separate builds), not as a group.
- **DealsDesk owns the data.** If tables need schema changes, route through DealsDesk.
- **DealsDesk pricing tables contain test data.** Verify freshness before trusting. Delete stale rows.
- **32GB DDR4 UDIMM is ~$50 not ~$150.** PicClick/eBay aggregators can misclassify kits vs single sticks.
