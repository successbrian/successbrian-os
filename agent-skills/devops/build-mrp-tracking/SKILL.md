---
name: build-mrp-tracking
description: "Build MRP/ERP tracking — query, plan, and manage ecosystem hardware builds with Brian using database tables, Gemini pricing, and monthly budget allocation."
version: 1.0.0
tags: [build, mrp, budget, pricing, hardware, dealsdesk]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Build MRP Tracking

## Overview

Manages the ecosystem hardware build plan. Every build discussion starts with querying the database — never re-searching from scratch.

## Database

All tables in `ecosystem_central` on localhost, user `altair`.

### Core Tables

- **`public.builds`** — one row per build. Columns: id, name, description, priority, status, estimated_cost, motherboard, cpu, ram_goal
- **`public.build_items`** — components per build. Columns: build_id, component_name, quantity, item_status, item_priority, price_ea, ebay_item_number
- **`public.build_decisions`** — decision audit log. Columns: build_id, decision_text, decided_by
- **`public.ecosystem_budget`** — monthly budget tracking. $1,600/month for all builds.
- **`public.price_reference`** — verified pricing with source and date.

### Item Priorities
| Priority | Meaning |
|:--------:|---------|
| 1 | Required — build won't function without it |
| 2 | Desired — upgrade when budget allows |
| 3 | Wishlist — nice to have someday |

### Item Statuses
`in_hand`, `priced`, `needed`, `ordered`

## Platform Comparison & Scoring

### Build Scoring Engine
`dealsdesk.score_all_builds()` ranks every build by strategic_value × readiness × budget_fit. Run it before every build discussion to show what's actionable now.

### Platform Comparison View
`dealsdesk.platform_comparison` compares cost-per-core and cost-per-GB-RAM across X79/E5-2650v2, X79/E5-2680v2, EPYC 7002, and SBOS/Lyra (8350K). Used for upgrade-path decisions.

### Build Decision Matrix
`dealsdesk.build_decision_matrix` shows strategic_value, action (READY TO BUILD/NEEDS PRICING), cost, parts_in_hand, parts_needed.

### Inventory Gaps
`dealsdesk.inventory_gaps` shows all components needed across builds, quantities in_hand vs needed, surplus/shortage, and which builds need what.

```sql
-- All builds with status
SELECT priority, name, status, estimated_cost, motherboard, cpu, ram_goal 
FROM public.builds ORDER BY priority, id;

-- Unpriced gaps
SELECT b.name, bi.component_name, bi.item_status, bi.item_priority
FROM public.build_items bi
JOIN public.builds b ON b.id = bi.build_id
WHERE bi.item_status = 'needed'
ORDER BY b.priority, bi.item_priority, bi.id;

-- Current prices with source
SELECT category, component_name, avg_price, source, fetched_at 
FROM public.price_reference 
WHERE source IS NOT NULL 
ORDER BY fetched_at DESC, category;

-- Monthly budget status
SELECT monthly_limit, spent_this_month, month_start FROM public.ecosystem_budget 
ORDER BY id DESC LIMIT 1;
```

## Pricing Workflow

1. **Check price_reference first** — never re-search if we have recent data
2. **Gemini Pro** is the primary pricing source. Prompt format:
   ```
   I need current US eBay pricing for these components. August 2026. Used/working condition. 
   Buy It Now + sold comps. Price per unit, source type, confidence. Don't guess.
   ```
3. **Store all prices** with `source='Gemini Pro'` and `fetched_at='2026-08-01'`
4. **Tag everything** — untagged prices are test data. Delete them.
5. **Over time** the table reveals which sources are reliable

## Budget Allocation

- **$1,600/month total** ecosystem build budget
- Priority 1 builds get funded first
- Within a priority tier, lower estimated_cost builds get funded first
- Unspent budget rolls into next month (track in ecosystem_budget)

## Build Planning with Brian

1. Query current builds → show him the table
2. Identify gaps (needed + priced with NULL prices)
3. Get pricing from Gemini Pro for unpriced items
4. Present monthly plan: existing commitments + new items within $1,600
5. Update build_items statuses and build_decisions as decisions are made

## Build Cost Rule

**$900 ceiling.** No build may exceed $900 unless it uses EPYC (7002/7003) or DDR5 mini (EVO-X1 class). The scoring engine enforces this: `dealsdesk.score_all_builds()` applies a 0.1x penalty multiplier to any build over $900 that isn't EPYC or DDR5 mini. The recommendation text will show "VIOLATES $900 RULE."

**Exception builds:** DealsDesk R730 (Jan/Feb 2027) and ET900N G3 dream build (priority 5) are exempt — they're future/dream builds, not current procurement.

## Pitfalls

- **Test data is everywhere.** DealsDesk left stale pricing in multiple tables. Verify source and date before trusting any price. When in doubt, delete and re-price.
- **Never create .md tracker files.** The database IS the tracker. BUILD_TRACKER.md and similar are anti-patterns.
- **32GB DDR4 UDIMM pricing trap.** PicClick showed $149/stick. Gemini showed $50. Real market is ~$75-100. Single-source pricing is unreliable.
- **Old boards are the bottleneck, not CPUs.** Haswell boards are failing at high rates. Coffee Lake is still OK.
- **NVMe pricing tier trap.** 256GB is dying — plan 512GB minimum. Gen3 vs Gen4 matters for compatibility.
- **Three parallel inventory systems exist.** `builds` + `build_items` (legacy), `build_instances` + `inv_inventory` (DealsDesk original), and `build_component_tracking` + `inv_builds` (current — the ones the audit/planning work actually touches). Check `build_component_tracking` (`build_id`, `component_type`, `component_name`, `quantity_needed`, `quantity_owned`, `quantity_sourced`, `status`) and `inv_builds` (`spec_json`, `missing_components`, `component_status`) first — they carry the owned-vs-needed truth.
- **`quantity_owned` can be stale — verify before reporting buy-gaps.** `status='NEEDED'` with `quantity_owned=0` does NOT mean the part isn't on hand; it often means nobody entered it. Bug that bit us live: reported "you own 0 CPUs / 0 boards, buy everything" when Brian actually owned 16 E5-2650 v2 CPUs and 4 X79 boards. Always ask what's physically on the shelf, then fix the row.
- **Don't double-count a BOM.** A build spec like `total_cpus: 8, total_gpus: 8, motherboard: 4` may already be the COMBINED total across multiple nodes, not per-node. Doubling it (16 CPUs) produced a wrong buy-list. Confirm per-node vs combined before multiplying.
- **X79 = DDR3, not DDR4.** E5-2650 v2 is LGA2011 (Ivy Bridge-EP) = DDR3 ECC RDIMM. A `build_component_tracking` RAM row saying "DDR4 ECC RDIMM" is wrong and would cause a bad RAM purchase. X79/E5-2600 v2 → DDR3; X99/E5-2600 v3+ → DDR4.
