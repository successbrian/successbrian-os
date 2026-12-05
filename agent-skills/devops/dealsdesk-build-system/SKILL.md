---
name: dealsdesk-build-system
description: "DealsDesk build tracking — builds, items, workloads, budget, verification, financials, infra ranking"
version: 1.1
author: Altair / SuccessBrianOS
tags: [dealsdesk, builds, budgeting, procurement, infrastructure-ranking]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# DealsDesk Build System

## Database Location
- Database: `ecosystem_central` on localhost
- Schema: `dealsdesk`
- User: `altair`
- Access: `PGPASSWORD=*** psql -h localhost -U altair -d ecosystem_central`

## Key Tables

### builds
One row per planned/active build. Columns: id, name, description, priority (1=highest), status (planning/priced/ordered/building/running/complete), estimated_cost, motherboard, cpu, ram_goal.

### build_items
Components for each build with quantity, item_status (needed/priced/ordered/in_hand/installed), price_ea, ebay_item_number, item_priority (1=required/2=desired/3=wishlist).

### build_workloads
What each build runs. One row per workload per build. Columns: build_id, workload, status (planned/deployed/migrated/retired).

### build_decisions
Audit trail: id, build_id, decision_text, decided_by, created_at.

### price_reference
Verified pricing: category, component_name, avg_price, min_price, max_price, source (Gemini Pro), fetched_at. NEVER trust prices without a source and date.

### ecosystem_budget
Monthly budget tracking: monthly_limit ($1,600), month_start, spent_this_month.

## Critical Rules
1. **QUERY THE DATABASE FIRST.** Before proposing any price, spec, or answer — check price_reference, builds, or build_items. Never guess. Never re-search eBay from scratch when data exists.
2. NEVER create .md files for build tracking — use these tables
3. NEVER trust test data — price_reference must have source + fetched_at
4. All prices must be source-tagged (Gemini Pro, eBay sold, etc.)
5. **When Brian mentions a supplier or price, log it immediately.** His research goes into the database on the spot. Core 4 Solutions was missing until he pointed it out.
6. **Check existing build specs before contradicting Brian.** If he says "M40 24GB" and you think M40 is 12GB only — check dealsdesk references first. The x79-build-planning.md spec said 24GB. You were wrong.
7. **Log ALL data Brian shares, never cherry-pick.** When he pastes search results, store everything. He'll ask for the link or the best one later — you don't get to decide what matters.
8. **Cross-reference prices against actual build needs** — don't just list prices, map them to which build they serve.
9. **Rules go in the decision engine code, not in text notes.** If it's a business rule (budget cap, cost ceiling, scoring criteria), it belongs in `dealsdesk.score_all_builds()` or a constraint/check. Text notes get forgotten.
10. **$900 build ceiling** — no build over $900 unless it's EPYC (7002/7003) or DDR5 mini (EVO-X1 class). Exceptions must be explicitly documented in `build_decisions`.
11. Brian can query Gemini for fresh pricing anytime
12. Build priority drives budget allocation — priority 1 gets funded first
13. MRP triggers track component swaps (e.g., 14 NVMe temp drives rotating through builds)
14. **NEVER send outreach or emails without Brian's explicit approval.** Draft only. Flag for review. Brian Lathe makes that call.

## Infrastructure Ranking Subsystem

Ranks eBay hardware listings for ecosystem build suitability. Run via `rank_infra.py` at `/home/successbrian/.hermes/profiles/dealsdesk/scripts/rank_infra.py`.

### Script Usage
```bash
cd /home/successbrian/.hermes/profiles/dealsdesk/scripts
python3 rank_infra.py --all-pending --min-score 30   # rank all unscored infra_sourcing listings
python3 rank_infra.py --listing-id 780137             # rank a single listing
python3 rank_infra.py --all-pending --min-score 30 --explain   # full per-factor breakdown to stderr
```
Source table is `marketplace_listings WHERE scraped_via='infra_sourcing'` (not a table named
`infra_sourcing`). Gates live in `weights.yaml` at the scripts dir: `min_workload_fit: 10`,
`min_total_score: 50`. See `references/infra-ranking-dual-threshold.md` for verified run data
and the `--explain` recipe.

### infra_rankings Table (public schema, ecosystem_central)

| Column | Type | Notes |
|---|---|---|
| `listing_id` | integer PK | FK → marketplace_listings.id |
| `score` | numeric(6,2) | Composite 0–100 |
| `recommendation` | varchar(10) | BUY / HOLD / SKIP |
| `rationale` | text | Free-text scoring rationale |
| `workload_fit_score` | numeric(5,2) | Max 30 pts |
| `platform_continuity_score` | numeric(5,2) | Max 15 pts (weights.yaml; docs previously said 8 — corrected 2026-08-27) |
| `completeness_score` | numeric(5,2) | Max 8 pts |
| `power_efficiency_score` | numeric(5,2) | Max 15 pts |
| `strategic_unblock_score` | numeric(5,2) | Max 15 pts |
| `risk_adjustment_score` | numeric(5,2) | Max 10 pts |
| `resale_option_score` | numeric(5,2) | Max 5 pts |
| `missing_components` | text[] | Gaps preventing deployment |
| `est_total_cost` | numeric(10,2) | Total estimated cost (price + est. shipping + tax) |
| `primary_workload` | varchar(50) | e.g. "P0 GPU Inference (vLLM)" |
| `strategic_tags_matched` | text[] | Tags from weights.yaml that fired (bonus source) |
| `risk_flags` | text[] | Red flags (e.g. `mv_inflated`, `used_pull`) |
| `ranked_at` | timestamptz | When this row was scored — accumulates per ranking pass; re-ranking a listing overwrites by PK |

**⚠️ Key pitfall:** The PK is `listing_id`, not `id`. JOINs use `infra_rankings.listing_id = marketplace_listings.id`.

#### ⚠️ Dual-threshold distinction (verified empirically)

There are TWO independent score thresholds — confusing them causes wrong filtering:

1. **CLI `--min-score N`** (default 30) — *reporting* filter. Which rows print to stdout / are written to `infra_rankings`. Below this → invisible, not saved.
2. **`gates.min_total_score`** (in `weights.yaml`, currently 50) — *decision* gate. A listing that clears the CLI filter but scores below this is forced to recommendation `SKIP` regardless of component scores.

**Observed result:** a listing scoring 40 is *written and printed* (≥30 CLI) but gets `SKIP` (below the 50-point gate). A listing scoring 83+ with a clean gate passes to `BUY`. Always check `recommendation`, not raw `score`, when deciding action priority. See `references/infra-ranking-dual-threshold.md` for the full verified analysis.

### Common Queries
```sql
-- Top BUY recommendations with listing details
SELECT r.listing_id, r.score, r.est_total_cost, r.primary_workload,
       r.platform_continuity_score, r.completeness_score,
       substr(m.title, 1, 80) as title, m.url
FROM infra_rankings r
JOIN marketplace_listings m ON r.listing_id = m.id
WHERE r.recommendation = 'BUY'
ORDER BY r.score DESC, r.est_total_cost ASC;

-- Summary by recommendation tier
SELECT recommendation, COUNT(*) as cnt, ROUND(AVG(score),1) as avg_score,
       ROUND(MIN(est_total_cost),0) as min_cost, ROUND(MAX(est_total_cost),0) as max_cost
FROM infra_rankings WHERE score >= 30
GROUP BY recommendation ORDER BY cnt DESC;
```

### Cron Integration
The ranker operates as a silent system cron job — results go to the `infra_rankings` table and logs only. No Telegram delivery. Listing IDs with "TEST" in the title (common in eBay scrapes) need Oliabo verification before any purchase decision.

## Quick Queries
```sql
-- All builds with key specs
SELECT priority, name, status, estimated_cost, motherboard, cpu, ram_goal 
FROM dealsdesk.builds ORDER BY priority, id;

-- Unpriced gaps
SELECT b.name, bi.component_name, bi.quantity, bi.item_status
FROM dealsdesk.build_items bi
JOIN dealsdesk.builds b ON b.id = bi.build_id
WHERE bi.item_status IN ('needed','priced') AND bi.price_ea IS NULL
ORDER BY b.priority, bi.id;

-- Workload coverage (who runs what)
SELECT workload, string_agg(b.name, ', ') as handled_by
FROM dealsdesk.build_workloads bw
JOIN dealsdesk.builds b ON b.id = bw.build_id
GROUP BY workload ORDER BY workload;

-- Budget status
SELECT monthly_limit, month_start, spent_this_month FROM dealsdesk.ecosystem_budget 
ORDER BY id DESC LIMIT 1;
```

## Verification Pipeline

Three-tier system for verifying Craigslist flips before buying:

### fraud_check view
`dealsdesk.fraud_check` auto-classifies every flip: SCAM (placeholder price), TOO GOOD (4x+ return), SUSPICIOUS (verify listing), GOOD DEAL (secondary check), POTENTIAL (needs sold data), CLEAN. Uses COALESCE(ebay_sold_avg, market_value) preferring sold comps.

### verification_chain table
Tracks every verification step: scraper_sanity → gemini_pricing → price_reference_crosscheck → gemini_daily_4am. Audit trail of who verified what, when, and result.

### Daily Verification Queue
`dealsdesk.daily_verification_queue` ranks unverified flips by priority_score (ROI × suspiciousness × has_URL). TOP items get Gemini verify at 4am. Once verified (verification_count > 0), they never re-enter Gemini queue — Penny monitors them via penny_monitor_queue.

### Quota Tracking
`dealsdesk.daily_api_usage` tracks Gemini API calls per day (limit: 20). Functions: get_verification_batch(N), record_verification().

## Financial System

Double-entry accounting in dealsdesk schema:
- **accounts** — 17 accounts (checking, reserve, 10 revenue streams, 5 expense)
- **transaction_journals** — type (income/expense/transfer), date, description
- **transactions** — legs with amount (positive=debit, negative=credit), zero-sum enforced
- **budgets** — monthly budget periods with category
- **stream_revenue** — per-stream P&L with computed net_profit column
- **cashflow view** — running balance across all accounts

## Active Builds (Aug 2026)
21 builds — 20 real, 1 dream:
- SBOS/Lyra (P1, $461, components_priced) — Z390 + i3-8350K + 128GB
- PostgreSQL DB Server (P2, $900, planning) — Core 4 R730 + 128GB DDR4 + drives, Sept 2026
- DealsDesk Node R730 (P4, $900, planning) — Jan/Feb 2027, Core 4 R730 + 128GB DDR4 + drives
- DealsDesk Node 3620 (P3, $23, parts_ordered) — DealsDesk agent
- K11 Bravo (P1, planning) — 4TB NVMe upgrade
- X79 Board #1-4 (P2, $218/ea, components_priced) — 2x M40 24GB GPU nodes
- X79 Board #5-8 (P2, $330/ea, planning) — CPU-only inference nodes
- X9 GPU Node #1-8 (P2, planning) — single-socket E5-2650 v2, 4x Titan X Pascal, 2U, ~$1,090/ea (over $900 ceiling — needs Brian override or reduce to 3 GPUs at ~$810)
- ET900N G3 Dream (P5, $25K, dream) — Grace-Blackwell Superchip

## Build Cost Ceiling
**$900 hard cap** — no build over $900 unless it's EPYC (7002/7003) or DDR5 mini (EVO-X1 class). The DB Server R730 at $900 (Core 4, $599 + $125 drives) sits at the ceiling. X9 GPU Nodes at ~$910 need EPYC justification or a redesign. The scoring function `dealsdesk.score_all_builds()` enforces this with a 0.1x penalty multiplier for violations.

## X9 GPU Node Build Type
Single-socket LGA2011 (E5-2650 v2), Supermicro X9SRI board, 4x Titan X Pascal GPUs in 2U, 256GB DDR3 ECC RDIMM. Dense GPU inference fleet — 32 GPUs across 8 nodes. CPUs already owned (8x E5-2650 v2). GPUs need sourcing. See `references/x9-gpu-node.md` for full spec.

## Supplier Tracking

### supplier_inventory table
DealsDesk cron (207055346222) scrapes supplier eBay stores every 6hr. Auto-populates price_reference on new lows.

### Tracked suppliers
- Core 4 Solutions (Eden Prairie, MN) — 18.7K items, 99.9%, local pickup
- Wheeler Dealer Inc (Lawrenceville, GA) — 42K items, 99.9%

### supplier_crm table

## Gen 8 DL360p Memory Upgrade Strategy (Option A)

**Option A is the ONLY approved memory upgrade path for Gen 8 DL360p systems.**

| Parameter | Value |
|-----------|-------|
| **Target Capacity** | 384 GB total (192 GB per CPU) |
| **DIMM Type** | 16 GB DDR3-1600/1866 ECC RDIMM (2Rx4 or 2Rx8, 1.35V) |
| **Quantity** | 16 total (8 per CPU, 2 per channel) |
| **Rank/Channel** | 6 (2 headroom from 8 max) |
| **Cost** | $400–600 total ($25–38/stick) |
| **Slots Used** | All 24 slots (12 per CPU) |

### Hardware Constraints (Gen 8 DL360p)
| Parameter | Limit |
|-----------|-------|
| CPUs | 2 × Xeon E5-2650 v2 (Ivy Bridge-EP) |
| Channels/CPU | 4 |
| Slots/Channel | 3 |
| Max Ranks/Channel | 8 (hardware limit) |
| Safe Rank Target | 6 (Option A target) |
| DIMM Type | DDR3 RDIMM only |

### Rank Math (Why Option A Works)
- Current: 16 GB DDR3 = 2 ranks, 16 DIMMs/4 channels = 8 ranks/channel (at limit!)
- Option A: Add 8×16 GB per CPU = 2 per channel → +4 ranks/channel
- **Final: 6 ranks/channel** (2 headroom from 8 max) ✅
- 32 GB DIMMs (4R) would exceed 8 ranks/channel → BLOCKED ❌

### Validated Configurations
- ✅ APPROVED: Option A (8×16 GB per CPU) — 8 empty slots/CPU, 6 ranks/ch, 384 GB
- ❌ BLOCKED: Insufficient slots (< 8 empty/CPU)
- ❌ BLOCKED: Rank limit exceeded (32 GB DIMMs or >8 ranks/ch)

### Implementation
Enforced by `scripts/dealsdesk_gen8_memory_strategy.py` — validates current config, checks Option A feasibility, generates purchase order.

See `references/gen8-dl360p-memory-upgrade.md` for full spec.

## Enrichment Monolith
Unified 5-minute cycle orchestrator owned by Enrichment Specialist.
Runs as: systemd service (enrichment-monolith.service)
Interval: 300 seconds (5 minutes)

Modes (schedule-aligned):
- morning (6am weekdays): Light infra + pipeline health
- evening (4:30pm weekdays): Pipeline velocity + deal flow + overnight prep
- wednesday-am (6am Wed): Deep infra + model fleet + disk/memory
- wednesday-pm (4:30pm Wed): Mid-week pipeline deep-dive + scout audit
- saturday-deep (5am Sat): FULL DEEP DIVE + Saturday huddle prep
- sunday-late (12:30am Sun): Pre-Idemia overnight health + weekend summary

Runs as: systemd service (enrichment-monolith.service)
See `scripts/enrichment_monolith.py` for full implementation.

### Key Components
- **MSVPerformanceMonitor** — Measures MSV pipeline performance, detects stuck states
- **HoleheTaskGenerator** — Generates holehe_enrich tasks for all emails without results
- **EnrichmentPipelineHealth** — Overall pipeline health check
- **Autonomous huddle feeding** — Feeds MSV intelligence to autonomous huddle system
- **SBOS snapshot writing** — Pipeline snapshots to enrichment.pipeline_snapshots

See `scripts/enrichment_monolith.py` for full implementation.

## Autonomous Huddle System
Enrichment Specialist ↔ Domain VPs (Oliabo Lead, Got Backup, OneTrade, etc.)
Runs every 5 min via `autonomous_huddle_executor.py` (cron */15)
Creates SBOS goals/tasks from huddle agreements.

See `scripts/autonomous_huddle_executor.py` for implementation.

## DealsDesk Collaboration
When something needs DealsDesk to act, generate a prompt Brian can paste:
```
DealsDesk — [one-line objective]
[clear numbered requirements]
[what success looks like]
```

DealsDesk owns: dealsdesk schema, flip_calculator, marketplace_listings, content engine, scrapers, cron jobs, n8n workflows.
Altair owns: querying, presenting to Brian, managing build priority, budget allocation, SSH deployment to Node Zero.

### SSH Deployment Path
For n8n workflow deployment and remote node operations:
- Node Zero: `aiprofits@100.118.196.66` (key-based) or `root@100.118.196.66` (via 82.29.155.117)
- Deploy workflow JSONs via scp, import via `n8n import:workflow` CLI, activate in SQLite
- See `references/n8n-workflow-deployment.md` for full procedures

## References
- `references/gen8-dl360p-memory-upgrade.md` — Option A spec, rank math, installation
- `references/decision-engine-scoring.md` — Business rules in code, not notes
- `references/x9-gpu-node.md` — GPU node build specs (different platform)
- `references/pipeline-grading-connection.md` — Pipeline → deal_pipeline wiring
- `references/supplier-pricing-discipline.md` — When Brian shares supplier intel, log it immediately
- `references/n8n-workflow-deployment.md` — Deploy n8n workflows via direct SQLite insertion
- `references/infra-ranking-dual-threshold.md` — CLI --min-score (reporting) vs gates.min_total_score (decision) distinction, verified 2026-08-25
- `references/infra-ranker-session-sep4-2026.md` — Session Sep 4 2026: PG connection slot management, .env password parsing, --all-pending flag behavior, and ranker output pattern

## Scripts
- `scripts/dealsdesk_gen8_memory_strategy.py` — Option A validation & upgrade logic
- `scripts/enrichment_monolith.py` — Unified 5-minute cycle orchestrator
- `scripts/autonomous_huddle_executor.py` — Autonomous huddle executor
- `scripts/verify_option_a.py` — Ad-hoc verification for Gen 8 memory
- `scripts/verify_option_a.py` — Ad-hoc verification for Enrichment Monolith

## Changelog
| Date | Change | Author |
|------|--------|--------|
| 2026-08-09 | Added Gen 8 DL360p Option A strategy | Altair |
| 2026-08-09 | Added Enrichment Monolith unified 5-min cycle | Altair |
| 2026-08-09 | Added Autonomous Huddle Executor | Altair |
| 2026-08-09 | Added Gen 8 DL360p memory upgrade reference | Altair |
| 2026-08-25 | Expanded infra_rankings schema (rationale, strategic_tags_matched, ranked_at); added dual-threshold distinction | Altair |
| 2026-08-27 | Added T4 cluster de-duplication pitfall, VERITON_GPU_UPGRADE strategic-tag caveat, schema-verify-before-SELECT rule, cron-report template; expanded infra-ranking-dual-threshold reference with 2026-08-27 run data | Altair |
| 2026-08-28 | Added `--explain` flag, `weights.yaml` gate values (min_workload_fit=10, min_total_score=50), marketplace_listings source-table/column pitfalls, and verified Aug 28 run (153→41→45; 13 BUY all GPU cards) to infra-ranking reference | Altair |
