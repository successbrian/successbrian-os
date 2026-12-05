---
name: dealsdesk-pricing-workflow
description: "End-to-end workflow for pricing hardware with Gemini Pro, managing builds in the database, running verification chains, and collaborating with DealsDesk agent"
version: 1.0.0
tags: [dealsdesk, pricing, gemini, builds, verification, workflow]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# DealsDesk Pricing & Build Management Workflow

## Core Rule: Database First, Never Guess

**Brian's mandate:** "look in the fucking database. that's why we have this."

Every price must come from `dealsdesk.price_reference` or a fresh Gemini query. Never pull numbers from memory, PicClick, or thin air. If the database has no pricing, get a Gemini prompt to Brian.

**Second mandate:** "stop using md files. build your knowledge into anythingllm and databases." No more scattered `.md` tracker files. Everything goes into `ecosystem_central` (database) or AnythingLLM workspaces (knowledge).

## Pricing Workflow

### 1. Check Database First
```sql
SELECT * FROM dealsdesk.price_reference 
WHERE component_name ILIKE '%what_you_need%' 
ORDER BY fetched_at DESC;
```

### 2. If No Price Exists — Build Gemini Prompt
Format:
```
I need current US eBay pricing for [components]. August 2026. Used/working. 
Give me price PER UNIT, source (eBay sold avg or active BIN), and date.

Item 1: [specific model, key specs, condition]
Item 2: ...

Return as a clean table: component, price_per_unit, source_type, confidence.
If you can't find a price, say so — don't guess.
```

### 3. Store With Source Attribution
```sql
INSERT INTO dealsdesk.price_reference (category, component_name, avg_price, min_price, max_price, source, fetched_at)
VALUES ('CATEGORY', 'Component Name', avg, min, max, 'Gemini Pro', '2026-08-01');
```

### 4. Cross-Reference — Gemini vs Gemini
Gemini can contradict itself across sessions. Always check new prices against existing `price_reference` entries. If there's a 25%+ gap, flag it and get resolution.

### 5. Update Build Costs
After storing prices, recalculate `dealsdesk.builds.estimated_cost` based on verified pricing. Never leave stale costs in the builds table.

## Build Management

### Database Tables (all in `dealsdesk` schema)
- `builds` — id, name, priority, status, estimated_cost, motherboard, cpu, ram_goal
- `build_items` — components linked to builds with item_status, price_ea, ebay_item_number
- `build_workloads` — one row per workload per build (queryable: "who handles Penny?")
- `build_decisions` — audit log of what was decided and when
- `ecosystem_budget` — monthly budget pool ($1,600 default), shared across all builds

### Key Queries
```sql
-- All builds with costs
SELECT priority, name, status, estimated_cost, motherboard, cpu, ram_goal 
FROM dealsdesk.builds ORDER BY priority, id;

-- Unpriced gaps
SELECT bi.* FROM dealsdesk.build_items bi 
JOIN dealsdesk.builds b ON b.id = bi.build_id 
WHERE bi.item_status IN ('needed','priced') AND bi.price_ea IS NULL 
ORDER BY b.priority;

-- Who handles what
SELECT b.name, bw.workload, bw.status FROM dealsdesk.build_workloads bw
JOIN dealsdesk.builds b ON b.id = bw.build_id
WHERE bw.workload ILIKE '%search_term%';
```

## Verification Chain

Three-layer system in `dealsdesk`:

1. **fraud_check view** — auto-classifies every flip: SCAM, TOO GOOD, SUSPICIOUS, GOOD DEAL, CLEAN
2. **price_reference crosscheck** — compares Gemini prices against stored references, flags 25%+ gaps
3. **verification_chain table** — audit trail of every check, who ran it, what passed/failed

### When a Price Seems Wrong
- Ask price < 25% of market → TOO GOOD — must verify listing exists manually
- Ask price = $1 → SCAM/placeholder — skip
- Gemini disagrees with itself → get resolution prompt, update both prices

## DealsDesk Collaboration Pattern

When DealsDesk needs to build something:
1. Study relevant GitHub repos for proven patterns (Twenty, Firefly III, Mautic, InvenTree, Odoo)
2. Extract the key table structures and columns
3. Write a prompt with specific tables to create, columns needed, and seed data
4. Brian pastes to DealsDesk
5. Verify the tables were created in `dealsdesk` schema (not `public`)

## n8n Workflow Deployment (Node Zero)

When deploying n8n workflows to Node Zero, the n8n API may reject authentication in v2.x (JWT tokens required, not plain API keys). Use the SQLite direct insert approach as a reliable fallback.

### Direct SQLite Insert (Bypass API Auth)

1. Copy workflow JSON files to Node Zero (via SCP or SSH pipe)
2. Insert directly into the n8n database:
```python
import json, sqlite3, uuid
from datetime import datetime

db = sqlite3.connect('/root/.n8n/database.sqlite')
wf = json.load(open('workflow.json'))
wf_id = str(uuid.uuid4())
now = datetime.utcnow().isoformat()

db.execute("""INSERT INTO workflow_entity 
    (id, name, active, nodes, connections, settings, createdAt, updatedAt) 
    VALUES (?, ?, 0, ?, '{}', '{}', ?, ?)""",
    (wf_id, wf['name'], json.dumps(wf['nodes']), now, now))
db.commit()
```
3. Restart n8n: `systemctl restart n8n`
4. Verify: Access n8n editor at http://localhost:5678 — workflows appear in the UI

### API Auth Fix for n8n v2.x

The `N8N_API_KEY` env var format changed in n8n v2.x. API keys are now JWT tokens, not plain strings. See `infrastructure-triage` skill for the full troubleshooting pattern.
- `content_pipeline` — blog/video ideas with status workflow
- `seo_keywords` — keyword tracking with volume and competition
- `competitor_tracker` — YouTube/blog competitor monitoring
- `video_ideas` — linked to flip_calculator and builds
- `content_calendar` — weekly publishing schedule

## Financial System
- `accounts` — 17 accounts (checking, reserve, 10 revenue streams, 5 expense)
- `transaction_journals` + `transactions` — double-entry, zero-sum enforced
- `budgets` — monthly budget periods
- `stream_revenue` — per-stream P&L with computed net_profit
- `cashflow` view — running balance

Sign convention: debit accounts (assets, expenses) = positive, credit accounts (revenue) = negative. Sum per journal MUST be zero.

## Infrastructure Ranker (BUY/HOLD/SKIP)

`rank_infra.py` scores `infra_sourcing` listings into BUY/HOLD/SKIP and writes `infra_rankings`. Run: `cd /home/successbrian/.hermes/profiles/dealsdesk/scripts && python3 rank_infra.py --all-pending --min-score 30`. DB: `ecosystem_central` @ `successbrian`/`localhost` (NOT the `100.118.53.47` remote in PGPASSFILE — that rejects; use localhost and the env `PGPASSWORD` already present in the shell). Tables live in the **public** schema: `marketplace_listings` (title/price/url/condition/status/strategic_tags) and `infra_rankings` (listing_id, score, recommendation, **`est_total_cost`**, **`primary_workload`**, **`strategic_tags_matched`** — these are the real column names, NOT `est_cost`/`workload_type`).

**`--all-pending` is a naming trap** — it selects `status = 'active'` listings, not a literal 'pending' status (no such value exists in `marketplace_listings.status`). The name comes from the original "awaiting ranking" concept; today it means "all active infra_sourcing listings ready for ranking." Filtering on `status = 'pending'` returns zero rows. See `references/infra-ranker-live-run-sep6.md`.

**`--min-score` gates both display AND DB writes** — only rows with `score >= min_score` are UPSERTed into `infra_rankings`; sub-threshold listings are never persisted to the table.

**Post-run cleanup is now automated.** As of Sep 5 2026, `rank_infra.py --all-pending` includes built-in cleanup that runs two DELETE statements at the end of its branch: (1) unscoped dead-listing purge (status <> 'active' from any source) and (2) infra_sourcing-scoped stale-prior-run purge (ranked_at older than 1 hour). The ranker prints `Post-run cleanup: purged N dead + N stale rows.` and since the `successbrian` user owns the `infra_rankings` table, no permission issues occur. For verification and reporting, still run the audit recipe from `references/infra-ranker-post-run-audit.md` to check for risk flags, verify deduplication, and get the report shape Brian reads — but cleanup is no longer a separate manual step.

**Verification Tip**: After running, check for:
- Output showing "Ranking X infra_sourcing listings..."
- A table of scored listings
- Line showing "Total ranked: Y (min_score >= Z.0)"
- Line showing "Results saved to infra_rankings table."
- Line showing "Post-run cleanup: purged A dead + B stale rows."
- Exit code 0
Then verify results landed in `ecosystem_central.infra_rankings` table.

Full operational detail — status filter, scoring limitations, the broken URL GROUP BY, the eBay-id split_part fix, the per-rec summary query, the risk-flag pass, and the reportable shape Brian reads — is split across three references:

- `references/infra-ranker-status-filter.md` — the original (status filter, cleanup SQL, test-fixture signal, scoring limitations, `mv_inflated` non-disqualifier, raw-URL dedup which DOESN'T work, fix-to-schedule)
- `references/infra-ranker-post-run-audit.md` — the end-to-end audit recipe (permission trap, eBay-id split_part dedup that actually works, cleanup SQL as postgres, risk-flag pass, report shape, open follow-ups)
- `references/infra-ranker-audit-findings-aug29.md` — **corrected schema & extraction** (ranked_at not created_at, listing_id PK, robust source_id eBay item ID extraction handling both `v1|ItemID|0` and raw `ItemID` formats, working dedup query, Aug 29 audit results: 1 duplicate found, 1 used_pull risk flag)
- `references/infra-ranker-live-run-sep6.md` — Sep 6 2026 live run: 22 active → 10 ranked (min_score ≥ 30); 7 BUY (83–91, all GPU inference for vLLM/P0), 2 HOLD (68, X79 mobos); 0 purged (table clean); confirms GPU-inference scoring lens and min-score DB-write gating

## Weekly Pricing Freshness Check (MANDATORY)

Brian's mandate: weekly pricing freshness is non-negotiable. No ifs, no ands, no buts.

### Freshness Checker Script

Run weekly (Monday 6am) via cron:
```
0 6 * * 1 /usr/bin/python3 /home/successbrian/.hermes/profiles/dealsdesk/scripts/price_freshness_checker.py
```

See `scripts/price_freshness_checker.py` for the full implementation.\n\n### Consumer GPU Market Value Maintenance (Aug 2026)\n\n**Problem:** Market values for consumer GPUs (RX 5700 XT, RTX 2060/2070 Super, GTX 1660/Super, etc.) were becoming stale because:\n1. The price historian snapshot script (`price_historian_sweep.py`) was not tracking consumer GPUs\n2. The GPU valuation function in the arbitrage scan script (`db_fallback_arbitrage_scan.py`) had outdated hardcoded values\n\n**Impact:** Stale market values led to missed flip opportunities and incorrect buy/sell decisions.\n\n**Fixes Applied:**\n\n1. **Added consumer GPU tracking to price historian:**\n   - Added entries for RX 5700 XT, RTX 2060 Super, RTX 2070 Super, GTX 1660 Super, GTX 1660, GTX 1070, GTX 1080, RX 580, RX 590 to `/home/dealsdesk/scripts/price_historian_sweep.py`\n   - This ensures daily eBay sold price snapshots are captured for these components in `ecosystem_central.price_snapshot_log`\n   - The price historian now runs weekly (Monday 6am) via system cron to keep values fresh\n\n2. **Updated GPU valuation function:**\n   - Updated the `gpu_value()` function in `/home/successbrian/.hermes/profiles/dealsdesk/skills/deal-desk-flip-pipeline/scripts/db_fallback_arbitrage_scan.py`\n   - Added current market values based on August 2026 eBay sold data:\n     * RX 5700 XT 8GB: $200\n     * RX 5700: $165\n     * RX 590 8GB: $100\n     * RX 580 8GB: $90\n     * RX 570: $65\n     * GTX 1660 Super 6GB: $165\n     * GTX 1660 6GB: $135\n     * GTX 1070 8GB: $115\n     * GTX 1080 8GB: $145\n     * RTX 2070 Super 8GB: $300\n     * RTX 2060 Super 6GB: $240\n     * RTX 2060 6GB: $180\n   - Maintained existing valuations for enterprise GPUs (Tesla M40/P40/P100/T4, etc.)\n\n**Verification:**\n- After fixes, the price historian now captures fresh eBay sold data for consumer GPUs\n- The arbitrage script uses updated valuations for better deal detection\n- Weekly pricing freshness check includes verification of GPU price_reference staleness\n\n**Related:** This work supports the Multi-Source Pricing Architecture by ensuring eBay sold data (weight 1.0) remains current for high-volume consumer GPU flips.\n\nThe script checks four things:\n1. **price_reference staleness** — any entry with `fetched_at` > 30 days old is flagged
2. **build_items unpriced** — any item in an active build with `price_ea IS NULL` or `price_ea = 0`
3. **marketplace_listings gaps** — unpriced listings and listings with price but no verified sold comp
4. **eBay API health** — checks if eBay API entries exist and are recent

Exit code 0 = all fresh. Exit code 1 = issues found. Report written to `/home/dealsdesk/reports/price_freshness_weekly.md`.

### Staleness Threshold

- **price_reference entries:** stale if `fetched_at` > 30 days old
- **Build items:** unpriced if `price_ea IS NULL` or `price_ea = 0` in an active build
- **Listings:** unverified if `verified_sold_comp IS NOT TRUE`
- **eBay API:** flag if no entries in the last 7 days

### When Stale Data Is Found

1. Re-run Gemini verification for stale price_reference entries
2. Flag unpriced build items for immediate pricing
3. Check eBay API key health if no fresh eBay entries exist
4. Post summary to knowledge_bridge targeting dealsdesk
5. Create dev_tasks for refresh work

### Weekly Pricing Pipeline as System Cron (Aug 2026)

**Brian's directive (Jul 20, 2026):** All cron jobs decoupled from Hermes/OpenClaw profiles — moved to plain system crontab. No agent session needed for the weekly pricing pipeline.

**System cron installed:** `/etc/cron.d/dealsdesk-pricing` — runs **Sunday 15:00** (optimal after night shifts complete).

**Script:** `/home/dealsdesk/scripts/weekly_pricing_pipeline.py` — pure Python, no Hermes, no agents.

**Performance:**
- Full fresh run: **39.3s** (44 components, dual eBay sold+listing queries)
- Cached run: **14.1s** (all prices in DB)
- Extended run (all sources): **180s** (104 unique components from build_items + marketplace_listings + inv_inventory)

See `references/2026-08-04-weekly-pricing-system-cron.md` for the complete implementation.

### Procurement Analysis Reference (Aug 29, 2026)

See `references/procurement-analysis-aug29.md` for verified pricing data, scenario math, and DealsDesk action items from the Aug 29 procurement analysis run. Key findings: K12 at $250 target is unreachable, DDR5 64GB single-stick doesn't exist, FIREBAT MN56 is off-market, and hardware_listings table was empty (0 rows, last scrape Aug 8).

### Multi-Source Pricing Architecture (Aug 2026)

**Core principle:** No single source is authoritative. Combine multiple sources with weighted consolidation.

| Source | Weight | Role | Status |
|--------|--------|------|--------|
| eBay **SOLD** listings | 1.0 | Primary — actual transaction prices | ✅ Working |
| eBay **LISTINGS** (active) | 0.55 | Asking price baseline for builds | ✅ Working |
| Jawa.gg GraphQL | 0.95 | GPU/enterprise specialist | ✅ Working |
| PCPartPicker (scraping) | 0.25 | Historical trends | ✅ Working |
| CamelCamelCamel (scraping) | 0.20 | Amazon price history | ✅ Working |
| Amazon PA-API | 0.35 | Retail new | ❌ Requires creds |
| Newegg API | 0.35 | Retail new | ❌ Requires creds |
| Walmart API | 0.30 | Retail new | ❌ Requires creds |
| B&H API | 0.35 | Retail new | ❌ Requires creds |

**Consolidation algorithm:**
1. Normalize all sources to "good used" baseline using condition multipliers
2. Weighted median by source reliability
3. IQR outlier rejection (1.5×IQR)
4. Confidence scoring: 35-95% based on sample size and source diversity

**Buy Score fix (critical):** `build_items.price_ea` = ASKING price (listing median). `price_reference.avg_price` = TRUE value (sold median). Buy Score = True Value / Asking Price × 100.

**Results example:**
- DealsDesk Node (3620): **234% Buy Score** — $61 asking vs $142 true (STEAL)
- X9 GPU Nodes: 89% — slight overpay
- X79 Boards #5-8: 84% — decent value
- PostgreSQL DB Server: 80% — overpriced
- SBOS/Lyra: 71% — overpriced
- X79 Board #1: 47% — BAD DEAL

**Retail scrapers REMOVED (Aug 4, 2026):** All four retail scrapers (Amazon, Newegg, Walmart, B&H) were JavaScript-heavy SPAs — prices load via AJAX after initial HTML. Simple HTTP scraping catches noise ($4.58, $5.04, $10.00). Functions now return `None` with clear comments. Official APIs or headless browser (Playwright) needed for real data.

**Working sources integrated into `price_component()` with weighted consolidation:**
- eBay sold (1.0) + eBay listings (0.55) + Jawa.gg (0.95) + PCPartPicker (0.25) + CamelCamelCamel (0.20)

## Component Naming Conventions for eBay Search (Aug 2026)

**Critical:** Generic names fail. Use specific, searchable model strings:

| Bad | Good |
|-----|------|
| "1U/2U Chassis + PSU" | "SilverStone CS381 8-Bay 2U Server Chassis" |
| "256GB NVMe boot drive" | "Samsung PM9A3 256GB M.2 2280 NVMe PCIe 4.0 (MZQL2256HCJR)" |
| "A2000 GPU (for testing)" | "NVIDIA Quadro RTX A2000 12GB GDDR6 PCIe 4.0" |
| "X79 Dual LGA2011 Board" | "Supermicro X79 Dual LGA2011 Motherboard" |
| "DDR3 ECC RDIMM (8x8GB)" | "Samsung 8GB DDR3-1600 ECC RDIMM (M393B1G70QH0) PC3-12800" |
| "E5-2650 v2 CPU" | "Intel Xeon E5-2650 v2 2.60GHz 8-Core LGA2011" |
| "2U Chassis + 1600W PSU" | "Supermicro CSE-825 2U 12-Bay Chassis 1600W" |
| "Supermicro SC846 24-Bay" | "Supermicro SC846 24-Bay 4U Server Chassis" |

**Rules:**
- Include manufacturer, model number, key specs (speed, capacity, form factor)
- Remove s-spec codes (SR1A6, SR2N7) — too specific for eBay
- Remove version codes (X79-288 / X79-D8) — use family name
- GPU: always include VRAM and PCIe gen
- RAM: include speed, ECC/non-ECC, RDIMM/UDIMM/LRDIMM, part number if known
- SSD: include form factor (M.2 2280, U.2), protocol (PCIe 3.0/4.0), part number
- Motherboard: chipset + socket + form factor + manufacturer if server board

### Classification Order Fix (Aug 2026)

`classify_component_type()` **must check GPU FIRST** before CPU/RAM/other matches because GPU names contain "core", "ti", "xt" which trigger false CPU/RAM matches.

```python
def classify_component_type(name):
    n = name.lower()
    # GPUs - check FIRST before other matches
    if any(k in n for k in ['gpu', 'video card', 'graphics', 'rtx', 'gtx', 
                             'radeon', 'titan', 'quadro', 'tesla', 'a2000', 'rtx a2000']):
        return 'gpu'
    # CPUs
    if any(k in n for k in ['cpu', 'processor', 'xeon', 'epyc', 'ryzen', 'core i', 'i3-', 'i5-', 'i7-', 'i9-']):
        return 'cpu'
    # RAM
    if any(k in n for k in ['ram', 'memory', 'ddr', 'ecc', 'rdimm', 'udimm', 'lrdimm', 'dimm']):
        return 'ram'
    # ... rest
```

### Cached Request Pattern for API Rate Limiting

Use a generic `cached_request(cache_key, ttl_seconds, fetch_fn)` wrapper:

```python
def cached_request(cache_key, ttl_seconds, fetch_fn):
    cache_file = os.path.join(CACHE_DIR, hashlib.md5(cache_key.encode()).hexdigest())
    if os.path.exists(cache_file):
        age = time.time() - os.path.getmtime(cache_file)
        if age < ttl_seconds:
            with open(cache_file) as f:
                return json.load(f), True  # cached
    result = fetch_fn()
    if result is not None:
        with open(cache_file, 'w') as f:
            json.dump(result, f)
    return result, False

# Usage
def search_ebay_sold(query, limit=50):
    def fetch():
        token = get_ebay_token()
        if not token: return None
        # ... API call ...
        return items
    cache_key = f"ebay_sold:{query}:{limit}"
    return cached_request(cache_key, 3600, fetch)[0]
```

TTLs: eBay sold = 3600s, eBay listings = 1800s (shorter = more fresh asking prices).

### Component Naming Conventions for eBay Search (Aug 2026)

**Critical:** Generic names fail. Use specific, searchable model strings:

| Bad | Good |
|-----|------|
| "1U/2U Chassis + PSU" | "SilverStone CS381 8-Bay 2U Server Chassis" |
| "256GB NVMe boot drive" | "Samsung PM9A3 256GB M.2 2280 NVMe PCIe 4.0 (MZQL2256HCJR)" |
| "A2000 GPU (for testing)" | "NVIDIA Quadro RTX A2000 12GB GDDR6 PCIe 4.0" |
| "X79 Dual LGA2011 Board" | "Supermicro X79 Dual LGA2011 Motherboard" |
| "DDR3 ECC RDIMM (8x8GB)" | "Samsung 8GB DDR3-1600 ECC RDIMM (M393B1G70QH0) PC3-12800" |
| "E5-2650 v2 CPU" | "Intel Xeon E5-2650 v2 2.60GHz 8-Core LGA2011" |
| "2U Chassis + 1600W PSU" | "Supermicro CSE-825 2U 12-Bay Chassis 1600W" |
| "Supermicro SC846 24-Bay" | "Supermicro SC846 24-Bay 4U Server Chassis" |

**Rules:**
- Include manufacturer, model number, key specs (speed, capacity, form factor)
- Remove s-spec codes (SR1A6, SR2N7) — too specific for eBay
- Remove version codes (X79-288 / X79-D8) — use family name
- GPU: always include VRAM and PCIe gen
- RAM: include speed, ECC/non-ECC, RDIMM/UDIMM/LRDIMM, part number if known
- SSD: include form factor (M.2 2280, U.2), protocol (PCIe 3.0/4.0), part number
- Motherboard: chipset + socket + form factor + manufacturer if server board

### Classification Order Fix (Aug 2026)

`classify_component_type()` **must check GPU FIRST** before CPU/RAM/other matches because GPU names contain "core", "ti", "xt" which trigger false CPU/RAM matches.

```python
def classify_component_type(name):
    n = name.lower()
    # GPUs - check FIRST before other matches
    if any(k in n for k in ['gpu', 'video card', 'graphics', 'rtx', 'gtx', 
                             'radeon', 'titan', 'quadro', 'tesla', 'a2000', 'rtx a2000']):
        return 'gpu'
    # CPUs
    if any(k in n for k in ['cpu', 'processor', 'xeon', 'epyc', 'ryzen', 'core i', 'i3-', 'i5-', 'i7-', 'i9-']):
        return 'cpu'
    # RAM
    if any(k in n for k in ['ram', 'memory', 'ddr', 'ecc', 'rdimm', 'udimm', 'lrdimm', 'dimm']):
        return 'ram'
    # ... rest
```

### Cached Request Pattern for API Rate Limiting

Use a generic `cached_request(cache_key, ttl_seconds, fetch_fn)` wrapper:

```python
def cached_request(cache_key, ttl_seconds, fetch_fn):
    cache_file = os.path.join(CACHE_DIR, hashlib.md5(cache_key.encode()).hexdigest())
    if os.path.exists(cache_file):
        age = time.time() - os.path.getmtime(cache_file)
        if age < ttl_seconds:
            with open(cache_file) as f:
                return json.load(f), True  # cached
    result = fetch_fn()
    if result is not None:
        with open(cache_file, 'w') as f:
            json.dump(result, f)
    return result, False

# Usage
def search_ebay_sold(query, limit=50):
    def fetch():
        token = get_ebay_token()
        if not token: return None
        # ... API call ...
        return items
    cache_key = f"ebay_sold:{query}:{limit}"
    return cached_request(cache_key, 3600, fetch)[0]
```

TTLs: eBay sold = 3600s, eBay listings = 1800s (shorter = more fresh asking prices).

### Weekly System Cron (Not Hermes Cron)

**Brian's directive (Jul 20, 2026):** All cron jobs decoupled from Hermes/OpenClaw profiles — moved to plain system crontab (`/etc/cron.d/`). No agent session needed.

```bash
# /etc/cron.d/dealsdesk-pricing
0 15 * * 0 successbrian /home/successbrian/.hermes/hermes-agent/venv/bin/python /home/dealsdesk/scripts/weekly_pricing_pipeline.py >> /var/log/dealsdesk-pricing.log 2>&1
```

**Schedule:** Sunday 15:00 (optimal after night shifts complete, before Monday).

**Performance:** Full fresh run ~39s, cached run ~14s.

### Price Freshness Checker Script (MANDATORY)

Run weekly (Monday 6am) via cron:
```
0 6 * * 1 /usr/bin/python3 /home/successbrian/.hermes/profiles/dealsdesk/scripts/price_freshness_checker.py
```

See `scripts/price_freshness_checker.py` for the full implementation.

## Pitfalls

- **`--all-pending` flag does not mean 'pending' status.** It selects `status = 'active'` listings with `scraped_via = 'infra_sourcing'`. There is no `pending` status in `marketplace_listings` — filtering on `status = 'pending'` returns zero rows. The flag name is a legacy artifact from the "awaiting ranking" concept. See `references/infra-ranker-live-run-sep6.md`.
- **Craigslist scraper produces garbage titles.** "Dallas Clean Pc Priced Cheap And Ready" cannot be priced. Always verify CL listings manually before trusting the price.
- **DDR5 64GB SODIMM single-stick does not exist.** The market only sells 2x32GB kits (~$920). Budget $460+/64GB, not $150-200. Planning single-stick procurement is invalid.
- **FIREBAT MN56 is off-market (Aug 2026).** Zero listings across all sources. Remove from active procurement planning; check quarterly for stock return.
- **K12 at $250 target is unreachable.** K12 ONLY sold as configured unit (32GB soldered + 512GB NVMe) — NO barebone option exists. GMKtec.com floor: $379.99 (sale) / $559.99 (regular). Use $380 configured as realistic floor. Scenario A (2x K12 pair @ $1,100) is actionable at $1,068.66 all-in (only 2.8% over target). IFA Berlin (Sep 5-10) is the best buy trigger — GMKtec attending with new model launches likely to push K12 clearance.
- **FIREBAT MN56 has ZERO pricing data.** No listings on any channel (Aug 30, 2026). Comparable: Minisforum AI X1 Pro-370 (AI 9 HX 370) = $850-950. Brian's $550 target = 39-44% below comparable. Do not plan until scraper captures live data.
- **hardware_listings can go stale/empty.** The table had 0 rows as of Aug 29 despite `mini_pc_tracker.py` existing. Always verify table has recent data before trusting price comparisons. Last verified scrape: Aug 8, 2026.
- **Scraper doesn't capture source URLs.** You cannot pull up the original listing. This is being fixed.
- **Gemini disagrees with Gemini.** The E5-2650 v2 was priced at both $27.72 and $10.00 in different sessions (swapped with E5-2680 v4). Always cross-reference.
- **32GB UDIMM pricing is volatile.** PicClick said $149, Gemini said $45-55. The real price is probably $75-100 for a stick you can actually buy today.
- **Test data from DealsDesk.** price_reference had 186 rows of test data with no source dates. Cleaned Aug 1. Any price without a source and fetched_at date is suspect.
- **DealsDesk tables land in public schema.** Always move them: `ALTER TABLE public.xxx SET SCHEMA dealsdesk;`
- **Don't trust PicClick BIN prices.** Active listings ≠ sold comps. Gemini gives sold averages which are more reliable.
- **Weekly freshness check is not optional.** Brian has mandated it repeatedly. Automate it, monitor it, alert if it fails.

## Combo Pricing & Whole-Database Deal-Quality Audit (Sep 2026)

### Combo pricing mandate (Brian, explicit)
For a multi-component listing (mobo+RAM, mobo+CPU, full PC build, mini-PC):
1. Price EACH component separately against its own market value.
2. SUM the component MVs.
3. Compare the bundle asking price against the summed MV.
This is what makes retail specials/bundles rise to the top. Never stamp one
bucket `market_value` on a combo row — the mobo and the RAM each need their own MV.

### market_value is bucketized, not per-item
`marketplace_listings.market_value` is largely a category AVERAGE stamped across
many rows, not a per-item sold comp. Detect: the same market_value appearing on
>=15 rows across distinct titles (e.g. $125.00 ×922, $931.45, $1527.00, $279.00,
$285.19, $595.24) = bucket value, NOT a real comp. Treat `discount_pct` on those
rows as fiction. `deal_tier` was stamped on 100% of rows regardless of MV quality.

### Reference pricing tiers (pure single-type rows only)
- `dealsdesk.price_reference` — curated, specific, BUT contains combo/full-system
  rows mislabeled as one component (e.g. "Dell PowerEdge R640 + 2x CPU + 64GB" under
  category 'Processors'). REJECT any reference row whose own text resolves to 2+
  component types (purity filter).
- `price_snapshot_log` — freshest eBay sold/completed per component (has `category`).
- `sourcing_price_history` — structured (`product_type` + `capacity_gb` + `speed_mhz`).

### Exact canonical matching, not token overlap
Token-overlap scoring grabs the HIGHEST-priced reference sharing a generic word
("Ryzen 5 2600X" matched a "$713 5950X + MSI + 64GB combo" entry). Instead:
- canonical key = strip to alphanumeric: "e5-2650 v2" -> "e52650v2",
  "ddr4 32gb ecc" -> "ddr432gbecc", "epyc 7302" -> "epyc7302".
- match the key EXACTLY; require the reference row to be PURE single-type.

### Small parts -> regular buyers, never eBay tokens
Commodity items route to a steady buyer/supplier, NOT eBay API verification:
chargers, cables, drive caddies/trays/sleds, I/O shields, brackets/holders,
socket covers, fans, heatsinks, enclosures, key locks, mixed "assorted parts" lots.
Route via `sourcing_suppliers` (Core 4 Solutions, Dallas Motherboard Flash Sale,
GPU Liquidation Pro, 128GB SSD Bulk, pallet liquidators). `flip_customers` is empty.

### Classifier regex pitfalls (all observed live)
- `gddr5`/`gddr6` reads as `ddr5`/`ddr6` system RAM unless negative lookbehind `(?<!g)ddr`.
- Bare short GPU tokens (`t4\b`, `p40\b`, `m40\b`, `v100\b`) falsely match NIC/mobo
  model suffixes ("I350-T4", "X10DRI-T4+", "Tesla K80 24GB GDDR5"). Keep only full
  `tesla\s*[a-z]\d+` patterns + a2000/a4000/a5000/a6000; drop bare t4/p40/m40.
- RAM capacity cartesian product: "16GB DDR4 RAM 256GB M.2" yields a false
  "ddr4 256gb". Guard: a capacity immediately followed by a storage token
  (m.2/ssd/nvme/hdd/sata/sas) is STORAGE, not RAM.
- "I/O Shield Included" / "w/ I/O Shield" is a motherboard ATTRIBUTE, not an
  I/O-shield listing. Skip io_shield/mounting_part classification when
  "included|comes with|w/" is present.
- `\becc\b` misses underscore-delimited ECC ("ddr4_ecc_reg_16gb") — underscore is a
  word char. Use `(?<![a-z0-9])ecc(?![a-z0-9])`.
- "Socket Protector Cover" is a small part; "protector" is NOT "protection/protective
  cover" — add `protector` to the cover pattern.
- 2-digit Z chipsets (Z87/Z97/Z68/Z77): `z\d{3}` misses them — use `z\d{2,3}`.

Run: `sudo -u postgres python3 /home/dealsdesk/scripts/whole_database_audit.py`
Writes `public.deal_quality_audit`. See `references/whole-database-audit-2026-09-09.md`.
Reference-table REBUILD (clean median table `price_reference_clean` + remaining matcher gaps + safe-correction rules): `references/deal-quality-audit-and-reference-rebuild.md`.
Source-tier weighting (sold > estimate > REJECT active-listing) + matcher fixes (SSD/HDD, Ti/Super, mobile, full-system, multi-capacity, ×, fractional TB, typo_sniper) + safe-correction/rollback discipline: `references/deal-quality-audit-source-tier-and-matcher-fixes.md`.

### Storage form-factor pricing (form_factor × capacity, not capacity alone)

Storage drives are priced by FORM FACTOR first: `sata25` (2.5" SATA SSD), `m2nvme`
(M.2 NVMe), `u2nvme` (U.2/U.3), `sas25` (2.5" SAS SSD), `hdd25`/`hdd35` (2.5"/3.5" HDD),
`m2sata`, `msata`. A 4TB drive is four different products at four prices — never
conflate them into one `{capacity}{type}` key. Storage uses a curated
`storage_target_prices` table (sold-data + market-estimate anchors, each source-tagged)
as the authoritative reference, loaded AFTER `price_reference_clean` so it wins over
the noisy sold-data storage keys. Build/refresh:
`sudo -u postgres python3 /home/dealsdesk/scripts/build_storage_target_prices.py`.
Full taxonomy, the `_storage_ff()` priority tree, seed values, and results:
`references/storage-form-factor-pricing.md`.

## User Preferences (embed these)

- **Be concise.** Brian hates essays. State the fact, give the number, move on. "Super nice" = super nice. Don't explain why something is super nice.
- **Log everything.** When Brian pastes data, store ALL of it. Don't cherry-pick. If he gives you two pages of search results, log all of them. The database can filter later; you can't recover what you didn't store.
- **Check own docs first.** Before going to external sources, check the database, memory files, and existing skill docs. Brian will say "look in your memory" or "look at our build spec" if you skip this step.
- **No .md files.** All knowledge goes in database tables and AnythingLLM workspaces. Never create tracker files.
- **DealsDesk → SBOS hardware handoff**: DealsDesk schemas track PURCHASING/SELLING — hardware as inventory. When Brian asks for hardware state (boards on desk, rack assembly), use `ecosystem_central.public` tables (`build_instances`, `build_component_tracking`, `x79_cluster_build_plan`, `rack_slots`, `machine_networking`) or `ecosystem_central.altair` (`board_lifecycle`). Three stages: Purchases (dealsdesk) → Builds (public.build_instances) → Assembly (board_lifecycle + rack_slots). See `references/dealsdesk-to-sbos-hardware-handoff.md`.
