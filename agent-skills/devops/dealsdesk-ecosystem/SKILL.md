---
name: dealsdesk-ecosystem
description: "DealsDesk complete system — grading engine, hardware price tracking, multi-agent dev loop, deal alerting, budget flips, git versioning"
version: 1.7.0
author: Altair / SuccessBrianOS
tags: [dealsdesk, grading, hardware, multi-agent, ebay, telegram, postgresql]
related_skills: [business-platform-migration, financial-system-aug-2026]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# DealsDesk Ecosystem

The complete deal-finding, grading, and hardware-expansion engine. Three agents (Altair, Meghan, DealsDesk) work in a continuous improvement loop funded by flipping cheap hardware.

## System Library & Build Tracking

SBOS models in `dealsdesk_inventory.db` (SQLite). **Note:** `dealsdesk_inventory.db` holds the
system_library tables only (models, configs, deployments); it does NOT hold infra rankings or
marketplace listings — those live in the **PostgreSQL `ecosystem_central`** database
(see `references/infra-ranker-persistence.md` for the `rank_infra.py` → `infra_rankings` data flow
and column-name mapping; see `references/infra-ranker.md` for scoring model, fleet registry,
known bugs (VLLM_GPU_DEPLOY continuity), and reference runs). Full Aug 2026 architecture in
`references/system-architecture-aug-2026.md`
(pricing verification, build scoring, financials, GitHub patterns, 10 income streams, .md-free rule).

```sql
system_library_models       — Penny, Morpheus, Gemma4-12B, Gemma4-31B, Gemma4-26B-A4B
system_library_configs      — quantizations, context windows, VRAM requirements per model
system_library_deployments  — boards, GPUs, DDR3, speed estimates, fleet impact per config
```

See `gpu-vram-requirements` skill for the full deployment matrix. Query: `sqlite3 /home/successbrian/dealsdesk_inventory.db "SELECT ... FROM system_library_*"`

## Architecture — Single Canonical System (Jul 16, 2026 Rewrite)

**The old two-system mess is consolidated.** There is ONE DealsDesk agent now.

**Canonical Codebase:** `/home/dealsdesk/dealsdesk_agent.py` (git repo at `/home/dealsdesk/`)
- **Brian confirmed Jul 16:** This is THE location for DealsDesk code
- **Managed by:** `dealsdesk-agent.service` (systemd, auto-restarts on crash)
- **Trigger:** Continuous loop, full scan every hour
- **Output:** Writes every find to `ecosystem_central.marketplace_listings` via PostgreSQL
- **Alerting:** Sends top finds to Brian on **Telegram** (chat ID `1116052367`)
- **Machine:** K11 Alpha (Jul 26 — confirmed via running processes). DealsDesk agent (dealsdesk_agent.py, dealsdesk-pipeline.service, dealsdesk-agent.service) is running on K11 Alpha, NOT on Precision 3620. Precision 3620 is not registered in `infrastructure.foxtrot_nodes`. Verify machine assignment against `ps aux | grep dealsdesk` and `systemctl list-units --type=service --state=running | grep dealsdesk` before assuming location.

### ⚠️ PITFALL — Database-First Discovery

Before assuming infrastructure state, **look at the database**. Brian will tell you what's deployed — don't guess. The canonical discovery pattern:

```bash
# Check what nodes are registered
psql -U successbrian -d ecosystem_central -c "SELECT * FROM infrastructure.foxtrot_nodes;"
psql -U successbrian -d ecosystem_central -c "SELECT * FROM infrastructure.mantis_nodes;"  # may need elevated access
psql -U successbrian -d ecosystem_central -c "SELECT * FROM personal.equipment;"

# Check what's actually running
ps aux | grep dealsdesk
systemctl list-units --type=service --state=running | grep dealsdesk

# Check the A2A hub for registered agents
curl -s http://127.0.0.1:18087 -X POST -d '{"jsonrpc":"2.0","method":"rpc.discover","id":1}' 2>/dev/null | python3 -m json.tool
```

**Rule:** If a machine isn't in the database, it doesn't exist for the ecosystem. Don't assume Precision 3620 is built just because it was planned. Don't assume Node Zero is down just because SSH is blocked — check the database first.

This pattern applies to ALL infrastructure questions: hardware builds, node status, agent locations, service deployments. The database is the source of truth, not assumptions.

**Two-service architecture (Jul 16):** `dealsdesk-agent` (the eBay scanner, systemd) pushes priority 1/2 finds to Redis `successbrian:outbox`. `successbrian-svc` daemon pops from Redis and delivers to Telegram. Brian replies with `@dealsdesk <message>` and the daemon routes it to `successbrian:inbox:dealsdesk`. See `references/successbrian-queue-integration.md`.
**PostgreSQL connection pattern:**
- Must connect via **TCP** (127.0.0.1:5432) not Unix socket — peer auth fails for `postgres` user when running as `successbrian`; TCP uses `trust`
- Database: `ecosystem_central`, table: `marketplace_listings`
- Local sudo works: `sudo -u postgres psql -d ecosystem_central`
- User `successbrian` via TCP: `psql -h 127.0.0.1 -U postgres -d ecosystem_central`

**Telegram bot token:**
- Lives in `~/.hermes/.env` as `TELEGRAM_BOT_TOKEN=...`
- Extract at startup: read `.env`, split on `=`, strip quotes
- Chat target: `1116052367` (Brian's DM)

**Tracked items:** 23 targets grouped by priority:
- **Priority 1 (snipe-worthy, alert immediately):** X99/X79/Dual LGA 2011-3 boards ($50-100), NVMe pulls ($70-80), DDR5 SODIMM ($120), HP Z440/Dell T5810 ($40-60)
- **Priority 2 (solid flip, batch alert):** OptiPlex 5050/7050 SFF ($120-150), EliteDesk 800 G3/G4 ($100-140), DDR4 ECC 16GB ($30), LGA 1150/1151/1200/AM4 motherboards ($30-50), workstation boards ($35-40)
- **Priority 3 (watch list, log only):** RTX A2000 12GB ($400), Radeon 780M system ($500), HP Z6 G4 ($100)

**Scoring:** `market_value = max_price * 2`, `discount_pct >= 80` = Insane, `>= 50` = Steal, else Good

### Budget-Aware Tier Adjustment (Jul 25, 2026)

DealsDesk now factors ecosystem budget constraints into deal grading. Two mechanisms:

1. **`budget_aware_tier()`** — Queries `budget_envelopes` table in `ecosystem_central` (not `altair` DB) for active envelopes. When a deal's acquisition price exceeds `working_capital` ($600/mo), the deal tier is downgraded by one level (Insane→Steal, Steal→Good). This prevents overcommitting the budget on a single deal.

2. **Buy Score budget modifier** — The Buy Score formula (`eBay Median Sold / Asking Price × Condition × Liquidity`) applies a budget multiplier based on working capital utilization:
   - Price > 50% of working capital → 0.85x modifier
   - Price > 80% of working capital → 0.70x modifier
   - This discounts Buy Score for deals that would consume a large share of the budget.

### Buy Score Live Liquidity Demand (Jul 25, 2026)

The `liquidity` multiplier in Buy Score is now computed live from eBay secondary market data instead of being hardcoded at 1.0.

**How it works:**
1. `get_sold_comps()` fetches sold items matching the query (returns `itemSummaries` + `totalMatched`)
2. `get_active_listings_count()` fetches count of active (unsold) listings for the same query
3. `calc_liquidity_demand(sold_count, active_count)` computes demand rating: `clamp(1.0, 5.0, (sold/active) × 2.5)`
4. The demand rating replaces the hardcoded `liquidity = 1.0` in the Buy Score formula
5. Falls back to `liquidity = 1.0` when sold_count < 5 (minimum sample size) or active_count is unavailable

**Integration in `save_deal()`:** When saving a new listing, DealsDesk now fetches live eBay sold comps and active listing counts, computes the Buy Score with live liquidity, and stores the numeric score in the `deal_score` column. Falls back to priority label (e.g., "p1") if eBay API fails.

See `references/dealsdesk-live-liquidity.md` for full implementation details.

## 2026 Pricing Reality (Critical Correction — Jul 27, 2026 Update)
DDR5 and NVMe pricing has been radically disrupted in 2026 by memory and NAND supply constraints. All cost estimates must be verified against current retail prices before use.

| Component | Old Estimate | Jul 27 Reality | Source |
|-----------|-------------|----------------|--------|
| 64GB DDR5 SODIMM (2×32GB) used | $140-$300 | **$550-$650** | Gemini retail audit Jul 26 |
| 64GB DDR5 SODIMM kit new | $140-$300 | **$789-$915** | Crucial, Kingston, Corsair |
| 128GB DDR5 SODIMM (2×64GB) new | $180-$220 | **$1,349.99** | Crucial CT2K64G56C46S5 |
| K12 barebone | ~$250-275 | **$359.99** | GMKtec official |
| EVO-X1 128GB/2TB | $1,499 | **$1,699** ($1,399 barebones) | GMKtec official store |
| EVO-X1 64GB/1TB | $1,399.99 | **$1,399.99** | GMKtec official store |
| 16GB DDR3 ECC RDIMM | $20-35 | **$20-35** | eBay (confirmed) |
| DDR4-2133 SODIMM | ~$50 | **$30-45 used** | eBay |
| DDR4-2400 SODIMM | ~$60 | **$40-55 used** | eBay |

**Rules:**
- Never use historical pricing for 2026 hardware cost estimates
- Always verify DDR5 SODIMM and NVMe prices before building cost models
- EVO-X1 at $1,399 barebones (with 128GB unified memory included) is now the best value for 128GB RAM needs
- DDR5 SODIMM pricing has surged 5-6x in 2026 — factor into all barebone calculations
- DDR4 is cheap used ($30-45 for 16GB SODIMM) — use for existing systems
- DDR3 ECC RDIMM is $20-35 each on eBay — source immediately for LGA 2011 builds
- Barebone cost = total price minus used value of included components (RAM, NVMe, WiFi, etc.)

## Barebone Cost Calculation Methodology (Jul 27, 2026)

When evaluating a system that comes with RAM, NVMe, or other components, subtract the used market value of those components from the total price to determine the barebones cost.

**Example:**
- System: 780M with 32GB DDR5 + 1TB NVMe for $300
- Used 32GB DDR5 value: ~$140-175
- Used 1TB NVMe value: ~$35-45
- Barebones cost: $300 - $140-175 - $35-45 = $80-120
- Evaluation: $80-120 barebones < $275 target → ✅ Buy potential

**Component Value Reference (Used Market — Jul 2026 Verified):**

| Component | Used Market Value | Source |
|-----------|-------------------|--------|
| 16GB DDR5 SODIMM | ~$25-30 | eBay |
| 32GB DDR5 SODIMM | ~$140-175 | eBay |
| 64GB DDR5 SODIMM kit (2x32GB) | ~$550-650 | eBay |
| 128GB DDR5 (2x64GB) | ~$1,349.99 new | Crucial CT2K64G56C46S5 |
| 1TB NVMe SSD | ~$35-45 | eBay |
| 2TB NVMe SSD | ~$60-75 | eBay |
| 4TB NVMe SSD | ~$100-120 | eBay |

**⚠️ DDR5 SODIMM pricing surge (Jul 2026):** 64GB kits are ~$550-650 used, not ~$90-110. The 2026 AI memory demand has driven DDR5 SODIMM prices up 5-6x. Always verify current pricing before calculating barebones cost.

**⚠️ 128GB DDR5 SODIMM is $1,349.99 new with virtually no used market.** This makes EVO-X1 (which includes 128GB unified memory) a stronger value proposition than building from barebones + SODIMMs.

**⚠️ Pitfall — Do Not Confuse User Uncertainty with Exclusion:**
When the user says "likely not the GMKtec K11" or "probably not X," they are expressing uncertainty, NOT making a decision to exclude. Do not treat tentative language as a definitive constraint. Ask for clarification before removing options from consideration.

**Price Intelligence System (Added Jul 26):**
DealsDesk now has a price tracking system with 5 calculators in `/home/dealsdesk/scripts/price_trackers/`:
1. `ram_price_calculator.py` — tracks 64GB DDR5 SODIMM across retailers
2. `nvme_price_calculator.py` — tracks 1TB/2TB/4TB NVMe across retailers
3. `gpu_price_calculator.py` — tracks GPU prices and $/TFLOP
4. `system_total_cost_calculator.py` — total build cost vs budget envelopes
5. `price_change_detector.py` — flags >10% price changes

A weekly cron job runs all 5 trackers every Monday at 6am, logs to `system_operations_log`, and alerts on >15% drops or >20% rises.

The `budget_impact()` function checks current hardware prices before any purchase recommendation. The `get_price_history()` function returns 30/60/90-day trends with direction (rising/falling/stable).

See `references/dealsdesk-budget-awareness.md` for implementation details and verification steps.

### Financial Feedback Loop (Jul 25, 2026 — IMPLEMENTED)

The system now has a **closed financial loop**: flip revenue is collected, profits are reinvested into budget envelopes, and upgrades can only be funded from realized flip profits.

#### Three Functions in `dealsdesk_agent.py`

**1. `settle_deal_sale(deal_id, final_sale_price, shipping_costs, platform_fees)`**
- Records `actual_resale` and `fl_cogs` in `deal_pipeline`
- Calculates `net_profit = actual_resale - acquisition_cost - fl_cogs`
- Updates status to `SETTLED`
- Triggers `reinvest_profit()` automatically for positive profits
- Validates deal is in a settleable state (SOLD/LISTED/ACQUIRED)

**2. `reinvest_profit(net_profit, source_deal_id)`**
- Routes profit back to budget envelopes:
  - 40% → `growth_upgrades` (adds to `monthly_amount` and `realized_amount`)
  - 30% → `working_capital` (replenishment)
  - 10% → `liquidity_reserve` (buffer rebuild)
- Records reinvestment events in `deal_pipeline` as special entries

**3. `can_fund_upgrade(upgrade_id)` + `update_upgrade_funding(upgrade_id)`**
- `can_fund_upgrade()` checks:
  - Growth envelope has positive `realized_amount` from settled profits
  - Upgrade has positive `estimated_cost`
  - Budget source is `flip_revenue`
  - Sufficient remaining balance in growth envelope
- `update_upgrade_funding()` transitions planned → funded, deducts from growth envelope via `used_amount`, records expense in `upgrade_expenses`

#### Usage Example
```python
from dealsdesk_agent import settle_deal_sale, reinvest_profit, can_fund_upgrade, update_upgrade_funding

# Settle a flipped deal
result = settle_deal_sale(deal_id, final_sale_price=800.00, actual_shipping_costs=25.00, platform_fees=40.00)
# → net_profit = 335.00, status → SETTLED, reinvestment triggered

# Check if an upgrade can be funded
checks = can_fund_upgrade()
# → [{upgrade_id: 1, can_fund: True, reason: "Growth envelope has $118 realized, cost $110"}, ...]

# Fund the upgrade
result = update_upgrade_funding(1)
# → status → funded, $110 deducted from growth envelope, expense recorded
```

#### ⚠️ PITFALL: `remaining_amount` Is a GENERATED Column

The `budget_envelopes.remaining_amount` column is a **GENERATED ALWAYS AS (monthly_amount - used_amount)** column. It cannot be updated directly.

**When reinvesting profit or funding upgrades, update `monthly_amount` (to add funds) or `used_amount` (to deduct), NOT `remaining_amount`.**

```python
# CORRECT — add funds to an envelope:
cur.execute("UPDATE budget_envelopes SET monthly_amount = monthly_amount + %s WHERE envelope_name = %s", (amount, envelope))

# CORRECT — deduct from an envelope:
cur.execute("UPDATE budget_envelopes SET used_amount = used_amount + %s WHERE envelope_name = %s", (amount, envelope))

# WRONG — remaining_amount is generated and will be overwritten:
cur.execute("UPDATE budget_envelopes SET remaining_amount = remaining_amount - %s WHERE envelope_name = %s", (amount, envelope))
```

#### ⚠️ PITFALL: `process_liquidation_event()` Trigger References Non-Existent Schema

The `trg_liquidation_event` trigger on `deal_pipeline` references:
- **Enum value `LIQUIDATED_SETTLED`** — does not exist in `deal_status` enum (valid values: DISCOVERED, GRADED, RESERVED, ACQUIRED, IN_REPAIR, LISTED, SOLD, SETTLED, SCRAPPED)
- **Columns `net_proceeds`, `flip_margin_pct`, `turnaround_days`** — do not exist in `deal_pipeline`
- **`accounts.envelope = 'working_capital'`** — should be uppercase `WORKING_CAPITAL` (enum value)
- **`ledger_entries.account_id` and `envelope`** — `ledger_entries` has no `envelope` column; `accounts` has `envelope` column of type `envelope_type`

**Fix applied:** The trigger function was recreated with correct enum values and column references. Verify with `psql -U successbrian -d ecosystem_central -c "SELECT pg_get_functiondef(oid) FROM pg_proc WHERE proname = 'process_liquidation_event';"`

DealsDesk is wired into `ecosystem_central` (not `altair`). The `pg_execute()` function connects as `postgres` user via TCP (127.0.0.1:5432). Several integration points exist and are now fully wired:

| Table | DB | Current Use | Integration Status |
|-------|-----|-------------|-------------------|
| `marketplace_listings` | ecosystem_central | DealsDesk stores graded deals here | Source of truth for all DealsDesk output |
| `deal_pipeline` | ecosystem_central | **WIRED** — `push_graded_deal_to_pipeline()`, `settle_deal_sale()`, `reinvest_profit()` | ✅ Flip revenue loop closed |
| `deal_pipeline` (settlement) | ecosystem_central | **WIRED Jul 25** — `settle_deal_sale()` records actual resale, calculates net profit, triggers reinvestment | ✅ Flip revenue collection active |
| `budget_envelopes` | ecosystem_central | Active envelopes (WC=$600, growth=$300, reserve=$100) | ✅ Reinvestment routes profit back to envelopes |
| `upgrade_goals` | ecosystem_central | Phased upgrade plan | ✅ Funding gate enforces flip-revenue-only upgrades |
| `upgrade_expenses` | ecosystem_central | Upgrade spending ledger | ✅ Records expenses from settled flip profit |
| `agent_messages` | ecosystem_central | Inter-agent message bus | **Not yet used for budget alerts** — DealsDesk should post WC utilization warnings |
| `pipeline_counters` | ecosystem_central | Tracks daily_names, hourly_names | **Missing budget metrics** — should add reinvestment counters |
| `grading_queue` | ecosystem_central | Pending grading jobs | **Not budget-aware** — should apply tier adjustment before grading |
### Local Model Routing Integration (Jul 26, 2026)

DealsDesk now routes inference requests through **local Ollama** as primary, with Kilo Gateway cloud models as fallback. This eliminates cloud dependency for the most common workloads.

**Ollama endpoint**: `http://127.0.0.1:11434`
**Primary model**: `penny` (Qwen 2.5 7B Q6, 32K context, ~30 t/s on 780M)
**Fallback**: Kilo Gateway cloud models at matching tiers

**Routing logic**:
1. Check if minimum-tier model is loaded in Ollama
2. If loaded → route to local Ollama API
3. If not loaded → pull model then route locally
4. If Ollama unavailable → fall back to Kilo Gateway at same tier

**Performance**: penny runs at ~30 tokens/sec on the 780M, fast enough for real-time scraping, classification, and data extraction.

### Penny Routing: Multi-Adapter QLoRA Architecture (Jul 26, 2026)

Penny now runs multiple specialized QLoRA adapters on a shared base model (Qwen 2.5 7B Q6). Each adapter is trained for a specific task and can be switched at inference time.

**Base Model:** Qwen 2.5 7B Q6 (12GB VRAM, RTX 3060, Node Echo)

**Planned Adapters:**

| Adapter | Task | Priority | Training Data |
|---------|------|----------|---------------|
| Penny-Scraper | Extract names/businesses from web pages | 1 (primary) | Web scrape data (nashville, chicago, etc.) |
| Penny-Social | Extract handles/connections from profiles | 2 | social_extraction_train.json (adapted) |
| Penny-Scoring | Score leads for pipeline placement | 3 | lead_scoring_train.json (adapted) |
| Penny-Hotspot | Geographic lead concentration analysis | 4 | hotspot_analysis_train.json |
| Penny-Intelligence | Deep discovery / accidental intelligence | 5 | To be defined |
| Gemma-Vision | Image analysis, screenshot processing, visual data extraction | 11 | To be defined |
| Gemma-Audio | Audio transcription, audio analysis, voice processing | 12 | To be defined |
| Gemma-Translate | Language translation, multilingual processing | 13 | To be defined |

**Hardware Allocation:**

| Machine | GPU | VRAM/UMA | Model | Task |
|---------|-----|----------|-------|------|
| Node Echo | RTX 3060 | 12GB | Qwen 2.5 7B Q6 | Extraction (Penny) |
| K11 Alpha | RX 780M | 16GB | Qwen 2.5 14B Q6 | Intelligence discovery (Morpheus) |
| K11 Alpha | RX 780M | 16GB | Gemma 4 12B Q8 (Gemma4) | Vision, audio, translation |
| EVO-X1 | Radeon 8060S | 64GB UMA | Qwen 3.6-35B-A3B Q6/Q8 | Advanced intelligence discovery |

**Key rule:** K11 Alpha runs Morpheus (the 16GB intelligence model), NOT Penny. Penny runs on Node Echo. The EVO-X1 is the upgrade path for advanced intelligence discovery.

**Morpheus** — Named after the Matrix character. Runs Qwen 2.5 14B Q6 on K11 Alpha (RX 780M, 16GB UMA). Handles deep discovery tasks that Penny cannot perform. Morpheus generates SearXNG queries based on discovery findings, creating a feedback loop. Morpheus can also identify patterns in extracted data to find lookalike audiences for new lead discovery.

**Qwen 3.6** — Newer model family with improved reasoning. Qwen 3.6-35B-A3B (MoE, 3B active) runs on EVO-X1 (64GB UMA) at Q6 or Q8 quantization for advanced intelligence discovery.

**Full training plan:** See `references/qlora-training-plan.md` for the complete QLoRA adapter training plan, research tasks, and hardware requirements.

**Penny Cluster**: Multiple K11/K12 machines can each run 2-4 penny instances simultaneously via UMA VRAM allocation in BIOS. See `mlops/model-routing` skill for full escalation chain, local-first architecture, and penny cluster details. See `references/k12-penny-cluster.md` for K12 specs and cluster configuration.

**Penny Routing:** All grunt work (scraping, extraction, price verification, scam detection, spec parsing, margin calculation, vendor scoring) routes to penny. Escalation to d32/g12/d70 for content generation, strategic analysis, complex enrichment.

### Platform Price Tracking (Jul 26 — Complete)

DealsDesk now tracks complete hardware platform builds daily, not just individual components.

**Platforms Tracked:**

| Platform | CPU | GPU | Price | Key Notes |
|----------|-----|-----|-------|-----------|
| GMKtec K11 | Ryzen 7 8845HS | Radeon 780M | $479 barebone | 64GB RAM recommended, 2-3 penny instances |
| GMKtec K12 | Ryzen 7 8845HS/255 | Radeon 780M | $479 barebone | OCULink, 2x 2.5GBE, 3-4 penny instances |
| EVO-X1 | Ryzen AI Max+ 395 | Radeon 8060S | $1,399.99 (64GB) / $1,149.99 (32GB) | 1TB NVMe, 2x M.2, 8TB max, in stock |
| EVO-X2 | Ryzen AI Max+ 395 | Radeon 8060S | $3,499.99 | 128GB LPDDR5X, training king |

**Daily Cron:** `0 8 * * *` — runs `platform_price_tracker.py` every morning at 8am

**EVO-X1 Dip Alerts:**
| Signal | Threshold | Action |
|--------|-----------|--------|
| EVO-X1 64GB dip | Below $1,300 | BUY signal |
| EVO-X1 64GB alert | Below $1,200 | Telegram alert |
| EVO-X1 32GB dip | Below $1,000 | Note only (not worth it) |
| EVO-X2 dip | Below $3,200 | BUY signal |
| K11/K12 dip | Below $1,229 | BUY signal (total cost with 64GB RAM build-out) |

**Database Tables:** `platforms` (specs + pricing), `platform_price_history` (daily tracking)

**⚠️ PITFALL — PCIe Lane Electrical Constraint on X11SSL-F**

The Supermicro X11SSL-F motherboard has CPU Slot 6 wired as an **x16 physical connector but x8 electrical lanes**. When installing a GPU in Slot 6:

- **Bandwidth:** PCIe 3.0 x8 caps bidirectional bandwidth at ~7.88 GB/s (vs ~31.5 GB/s on native PCIe 4.0 x16)
- **Impact:** For AI inference workloads, bus bandwidth only affects initial model/dataset loading. Once weights are in VRAM, CUDA/Tensor core execution is unbottlenecked.
- **GPU selection:** PCIe 4.0 GPUs are backward compatible with PCIe 3.0 x8 slots — they work, just at PCIe 3.0 x8 speeds. The RTX 3060 12GB (PCIe 4.0 per DealsDesk) is a valid choice for Node Echo.
- **Node Echo spec:** 64GB RAM, 1x RTX 3060 12GB in Slot 6 (x8 electrical), Proxmox with dual Penny VMs.

**Verification:** Check PCIe lane allocation with `lspci -vvv | grep -A 16 "PCIe"` and confirm the GPU is running at PCIe 3.0 x8 (not x16).

### GPU Selection Hierarchy (CRITICAL)

| Priority | GPU | Target Price | Notes |
|----------|-----|-------------|-------|
| 1 (preferred) | Radeon 780M | Under $275 barebone | Best ML inference iGPU, 12 CUs, 2.8GHz |
| 2 (good) | Radeon 680M | — | 12 CUs (RDNA 2), 768 shaders — ~25% faster than 760M |
| 3 (acceptable) | Radeon 760M | Under $150 barebone | 8 CUs (RDNA 3), 512 shaders — weaker GPU |
| 4 (never) | Radeon 660M | — | 6 CUs, insufficient for any ML workload |

**Rule:** GPU power: 780M > 680M > 760M > 660M. Never buy 660M (6 CU RDNA 2). 680M (12 CU RDNA 2) ~25% faster than 760M. 780M is target.

## EVO-X1 vs SODIMM Slot Machines: Comparison Framework (Jul 27, 2026)

**The Question:** Is buying an EVO-X1 better than buying SODIMM slot machines (K12/MN56)?

| Metric | EVO-X1 128GB/2TB | K12 (2x) | MN56 |
|--------|-------------------|----------|------|
| Upfront cost | $1,699 total | ~$720 (2x barebones) | ~$275 |
| RAM | 128GB included | 64GB each (need to buy) | 96GB max |
| Barebones cost | ~$1,399 | ~$360 each | ~$275 |
| ML throughput | Best (Radeon 8060S) | Good (780M) | Good (780M) |
| Scalability | Fixed (1 machine) | High (add more machines) | Medium |
| Cost-effectiveness | 4.5/10 | 7.0/10 | 5.8/10 |

**Cost-Effectiveness Scores:**

| Option | Score | Key Strength |
|--------|-------|-------------|
| **K12 (2x SODIMM)** | **7.0/10** | Best cost-effectiveness, scalable |
| **MN56** | 5.8/10 | Budget-friendly single machine |
| **EVO-X1** | 4.5/10 | Best ML throughput, but 5x the cost |

**The framework measures:** Upfront cost (30%), ML throughput (25%), RAM capacity (15%), Scalability (15%), Power efficiency (10%), Flexibility (5%).

**Bottom line:** SODIMM slot machines win on cost-effectiveness. EVO-X1 wins on throughput but at $3,500 vs ~$750. The right choice depends on whether GPU acceleration is worth the premium.

## DealsDesk Procurement Workflow (Jul 27, 2026)

When passing buying strategies to DealsDesk for daily analysis:

1. **Document the criteria** — GPU, ports, RAM capacity, price targets
2. **Define the barebone cost methodology** — total price minus RAM/NVMe value
3. **Set daily analysis cadence** — DealsDesk checks pricing at 9am daily
4. **Track price history** — record every price check with vendor, date, on_sale flag
5. **Flag buy potential** — when barebones cost < target price and all criteria met
6. **Compare scenarios** — EVO-X1 vs SODIMM machines, wave-based buying

**DealsDesk Daily Analysis Tasks:**
1. Check current pricing for GMKtec K12 barebone, 64GB/128GB DDR5 SODIMM, FIREBAT MN56
2. Check eBay/Amazon/Newegg deals at target prices
3. Run scenario calculators for each procurement wave
4. Track price history and identify best buying windows
5. Report buy/no-buy recommendations with barebone cost calculations

## Gemini RAM Pricing Prompt Pattern (Jul 27, 2026)

When asking Gemini for RAM pricing details, use this structured prompt pattern:

1. **Specify exact configurations** — 32GB/64GB/128GB DDR5 SODIMM, DDR4 DIMM, DDR3 SODIMM
2. **Request both new and used prices** — eBay, Amazon, Newegg, Crucial, Kingston, Corsair
3. **Ask for price trends** — 30-day changes, 3-month trends
4. **Request source attribution** — specific prices with sources and dates
5. **Flag anomalies** — anything that looks like a good deal or price spike
6. **Ask about upcoming deals** — flash sales, back-to-school promotions, new product launches

**Key DDR5 SODIMM Pricing (Jul 2026 Verified):**
- 32GB DDR5 SODIMM: $210 new, $140-175 used
- 64GB DDR5 SODIMM kit (2x32GB): $789-915 new, $550-650 used
- 128GB DDR5 SODIMM (2x64GB): $1,349.99 new, virtually no used market
- 16GB DDR5 SODIMM: $110-135 new, $70-90 used

**Key DDR4/DDR3 Pricing (Jul 2026 Verified):**
- 16GB DDR4 DIMM: $30-45 used, $60-80 new
- 32GB DDR4 DIMM (2x16GB): $80-120 used, $150-180 new
- 32GB DDR4 SODIMM (2x16GB): $110-140 used, $180-195 new
- 16GB DDR4 SODIMM: $45-60 used
- 8GB DDR3 SODIMM: $12-20 used
- 4GB DDR3 DIMM: $5-10 used

**Key Insight:** DDR5 prices have more than doubled compared to early 2025 baselines. Enterprise AI memory hoarding continues to suppress consumer discounts. Prices are stuck at elevated highs through May-July 2026. Buy DDR4 for existing systems (cheap used, plentiful supply). Buy DDR5 only for new machines that require it.

When evaluating a system that comes with RAM, NVMe, or other components, subtract the used market value of those components from the total price to determine the barebones cost.

**Example:**
- System: 780M with 32GB DDR5 + 1TB NVMe for $300
- Used 32GB DDR5 value: ~$50-60
- Used 1TB NVMe value: ~$35-45
- Barebones cost: $300 - $50-60 - $35-45 = $195-205
- Evaluation: $195-205 barebones < $275 target → ✅ Buy potential

**Component Value Reference (Used Market — Jul 2026 Verified):**

| Component | Used Market Value | Source |
|-----------|-------------------|--------|
| 16GB DDR5 SODIMM | ~$25-30 | eBay |
| 32GB DDR5 SODIMM | ~$140-175 | eBay (Jul 2026 surge) |
| 64GB DDR5 SODIMM | ~$550-650 | eBay (2026 memory surge) |
| 128GB DDR5 (2x64GB) | ~$1,349.99 new | Crucial CT2K64G56C46S5 |
| 1TB NVMe SSD | ~$35-45 | eBay |
| 2TB NVMe SSD | ~$60-75 | eBay |
| 4TB NVMe SSD | ~$100-120 | eBay |

**⚠️ DDR5 SODIMM pricing surge (Jul 2026):** 64GB kits are ~$550-650 used, not ~$90-110. The 2026 AI memory demand has driven DDR5 SODIMM prices up 5-6x. Always verify current pricing before calculating barebones cost.

**⚠️ 128GB DDR5 SODIMM is $1,349.99 new with virtually no used market.** This makes EVO-X1 (which includes 128GB unified memory) a stronger value proposition than building from barebones + SODIMMs.

**Deal Evaluation Process:**
1. Find system listing with 780M or 760M
2. Check for OCuLink and dual 2.5GbE
3. Note total price and included components
4. Subtract used value of RAM, NVMe, WiFi card, etc.
5. Compare barebones cost to target price
6. If within budget and meets all criteria → evaluate for purchase

**⚠️ Pitfall — Do Not Confuse User Uncertainty with Exclusion:**
When the user says "likely not the GMKtec K11" or "probably not X," they are expressing uncertainty, NOT making a decision to exclude. Do not treat tentative language as a definitive constraint. Ask for clarification before removing options from consideration.

**DDR5 Cost Constraint:**
DDR5 RAM is expensive and limits how many barebone machines can be acquired. The strategy is to buy more machines with less RAM each rather than fewer machines with more RAM. Two 64GB machines cost less than one 128GB machine, and both can run Q6 models adequately.

**EVO-X1 vs SODIMM Comparison Framework:**
When deciding between EVO-X1 and SODIMM-based machines, evaluate on: upfront cost, ML throughput, RAM capacity, scalability, power efficiency, and flexibility. SODIMM machines win on cost-effectiveness; EVO-X1 wins on throughput but at 5x the cost. See the comparison table in `infrastructure-planning` skill for the full framework.

## DDR5 Cost Constraint

DDR5 RAM is expensive and limits how many barebone machines can be acquired. The strategy is to buy more machines with less RAM each rather than fewer machines with more RAM.

**Two 64GB machines cost less than one 128GB machine**, and both can run Q6 models adequately. The cost constraint means we prioritize machine count over RAM per machine.

## ⚠️ PITFALL — Never Assume What Hardware Is For

**Always ask Brian before assigning a use case.** When documenting inventory or evaluating hardware:
- State only **known facts**: what it is, specs, source, price
- Mark use case as **"TBD by Brian"** until he defines it
- Never fill in the "why" — Brian decides what goes into builds, what gets flipped, etc.

**Example (CORRECT):**
```
GMKtec K12 barebone
- GPU: Radeon 780M
- RAM: 128GB DDR5 (2x64GB SODIMM)
- Price: $250-275
- Use case: TBD by Brian
```

**Example (WRONG):**
```
GMKtec K12 barebone
- GPU: Radeon 780M
- RAM: 128GB DDR5
- Price: $250-275
- Use case: Penny inference node
```

## GPU Procurement Workflow — Updated Hierarchy

When building GPU procurement lists for any build, ALWAYS provide a complete list organized by VRAM tier AND include the selection hierarchy for iGPUs and entry-level GPUs. The 780M is the preferred iGPU; 680M (12 CU RDNA 2) is faster than 760M (8 CU RDNA 3); 660M never appropriate.

**Minimum GPU Requirements:**
- **12GB VRAM minimum** for any GPU allocation. Never suggest 8GB GPUs.
- **16GB+ preferred** for EPYC 7xx3 builds.
- **PCIe 4.0** for EPYC 7xx3 builds (procured on demand).
- **PCIe 3.0** for X11SSL-F / Node Echo (backward compatible with PCIe 4.0 GPUs).

**iGPU Selection Rule:** When evaluating barebone systems with integrated GPUs, prefer 780M, then 680M over 760M. Never recommend 660M.

**Workflow:**
```
Altair → PG Outbox: "Need N instances of model X (specs)"
       ↓
DealsDesk polls outbox, reads request
       ↓
DealsDesk checks foxtrot_nodes for available hardware
       ↓
If machine exists → assign instance to machine
If machine doesn't exist → create procurement order with GPU model at appropriate VRAM tier
       ↓
DealsDesk → A2A Hub: confirmation back to Altair
```

**Key rule:** Altair defines WHAT the ecosystem needs (model, instances, specs). DealsDesk figures out WHERE to put it and procures the hardware. Altair never assumes hardware exists — it states requirements and DealsDesk handles procurement.

**EPYC 7xx3 builds** use PCIe 4.0 and procure GPUs when requested. No pre-allocated GPUs for EPYC builds — they get GPUs only when a model provisioning request targets them.

**GPU Minimum Requirements:**
- **12GB VRAM minimum** for any GPU allocation. Never suggest 8GB GPUs.
- **16GB+ preferred** for EPYC 7xx3 builds.
- **PCIe 4.0** for EPYC 7xx3 builds (procured on demand).
- **PCIe 3.0** for X11SSL-F / Node Echo (backward compatible with PCIe 4.0 GPUs).

**PCIe Compatibility Rule:** PCIe 4.0 GPUs are backward compatible with PCIe 3.0 slots — they work at PCIe 3.0 speeds. PCIe 3.0 GPUs do NOT work in PCIe 4.0 slots. Always match the GPU interface to the motherboard's PCIe generation, or use a PCIe 4.0 GPU in a PCIe 3.0 slot (backward compatible).

### ⚠️ PITFALL — Never Reference Already-Allocated Hardware in Procurement Lists

When building GPU procurement lists for EPYC 7xx3 builds or any new machine, NEVER reference GPUs that are already allocated to other machines. Check `owned_hardware` first. If a GPU is already in use (status = "active" or "allocated"), it should NOT appear in procurement recommendations for new builds.

**Example:** The RTX A2000 6GB is already active in Veriton SFF-2. It should never appear in a procurement list for EPYC 7xx3 builds. The RTX A2000 12GB is already active in Veriton SFF-1. Same rule applies.

**Pattern:** Before including any GPU in a procurement list, query `owned_hardware` to verify it's not already allocated:
```sql
SELECT name, gpu_model, gpu_vram_gb, status FROM owned_hardware WHERE gpu_model IS NOT NULL AND status = 'active';
```

### ⚠️ PITFALL — Always Prepare GPU Lists Proactively

When asked about GPU requirements for a build or model, ALWAYS provide a complete list organized by VRAM tier (12GB, 16GB, 24GB, 32GB, 48GB). Never wait to be asked for the list a second time. The user expects Altair to have the list ready before the question is asked.

**Rule:** If Altair is publishing a `model_provisioning_request` that includes GPU needs, it must include the GPU model list at the appropriate VRAM tier. No exceptions. Do not make the user ask 3-4 times for the same list.

**GPU Model Lists by VRAM Tier (PCIe 4.0, 12GB+):**

| Tier | Model | VRAM | Interface | Type | Notes |
|------|-------|------|-----------|------|-------|
| 12GB | RTX 3060 | 12GB GDDR6 | PCIe 4.0 x16 | Consumer | PO-6 pending approval, Node Echo |
| 16GB | RTX 4070 Ti Super | 16GB GDDR6X | PCIe 4.0 x16 | Consumer | Best price/performance for 16GB |
| 16GB | RTX 4080 | 16GB GDDR6X | PCIe 4.0 x16 | Consumer | Higher clock, same VRAM |
| 16GB | RTX 4080 Super | 16GB GDDR6X | PCIe 4.0 x16 | Consumer | Latest gen, improved |
| 16GB | RTX A4000 | 16GB GDDR6 | PCIe 4.0 x16 | Professional | Lower power, driver-optimized |
| 24GB | RTX 4090 | 24GB GDDR6X | PCIe 4.0 x16 | Consumer | Fastest consumer, 24GB |
| 24GB | RTX A5000 | 24GB GDDR6 | PCIe 4.0 x16 | Professional | ECC memory, driver support |
| 48GB | RTX A6000 | 48GB GDDR6 | PCIe 4.0 x16 | Professional | 48GB, dual-slot, 300W |
| 48GB | L40S | 48GB GDDR6 | PCIe 4.0 x16 | Data Center | Inference-optimized |
| 80GB | H100 | 80GB HBM3 | PCIe 4.0/5.0 | Data Center | Overkill for now, future-proof |

**Note:** RTX 3060 is listed as PCIe 4.0 per DealsDesk's confirmation. It works in PCIe 3.0 slots via backward compatibility.

**GPU Model Lists by VRAM Tier (PCIe 3.0, 12GB+):**

| Model | VRAM | Interface | Type | Notes |
|-------|------|-----------|------|-------|
| Tesla M40 | 12GB GDDR5 | PCIe 3.0 x16 | Datacenter | Already in inventory, allocated |
| Tesla P40 | 24GB GDDR5X | PCIe 3.0 x16 | Datacenter | Older but cheap, 24GB |
| Tesla V100 | 16/32GB HBM2 | PCIe 3.0 x16 | Datacenter | High-end inference |

**Note:** No consumer PCIe 3.0 GPUs with 12GB+ VRAM exist in the current inventory. The RTX 3060 (PCIe 4.0 per DealsDesk) is the only 12GB+ GPU in procurement.

### GPU Tier Request Pattern for Model Provisioning

When Altair publishes a `model_provisioning_request` that includes GPU needs, it must specify the VRAM tier and PCIe generation:

```json
{
  "type": "model_provisioning_request",
  "from": "altair",
  "to": "dealsdesk",
  "payload": {
    "model": "penny",
    "instances_needed": 8,
    "gpu_requirements": {
      "vram_tier": "12GB",
      "pcie_generation": "3.0",
      "target_machine": "node-echo",
      "pci_slot_constraint": "x8 electrical (x16 physical)"
    },
    "instance_types": [
      {"name": "penny-cpu", "vcpus": 4, "ram_gb": 14, "gpu": false},
      {"name": "penny-gpu", "vcpus": 1, "ram_gb": 4, "gpu": "RTX 3060 12GB"}
    ],
    "node_target": "node-echo",
    "priority": 1,
    "procurement_needed": true
  }
}
```

**VRAM Tier Rules:**
- 12GB minimum for any GPU allocation
- 16GB+ preferred for EPYC 7xx3 builds
- PCIe 4.0 for EPYC 7xx3 builds (procured on demand)
- PCIe 3.0 for X11SSL-F / Node Echo (backward compatible with PCIe 4.0 GPUs)

**EPYC 7xx3 Build Rule:** EPYC 7xx3 builds use PCIe 4.0 and procure GPUs when requested. No pre-allocated GPUs for EPYC builds — they get GPUs only when a model provisioning request targets them.

**Communication methods for model provisioning:**
1. A2A Hub (JSON-RPC) — primary, real-time
2. PostgreSQL Outbox — durable, cross-node
3. Redis Pub/Sub — real-time alerts
4. File-Based Exchange — spec documents in `~/.hermes/profiles/*/shared-specs/`

**Failover chain:** A2A Hub → Redis → PostgreSQL → File-Based

Long-running Python agents (like `dealsdesk_agent.py`) can spawn duplicate instances if the systemd service restarts while a previous instance is still running, or if a manual restart doesn't kill the old process.

**Pattern:** Add a PID file lock at the top of the agent's main script. The lock:
1. Checks if a PID file exists at `~/.hermes/profiles/altair/dealsdesk_agent.pid`
2. If it exists, checks if that PID is still running (`os.kill(pid, 0)`)
3. If the old process is still running, exits immediately
4. If the old process is gone (stale lock), removes the lock file and continues
5. Writes the current PID to the lock file
6. Removes the lock file on clean exit (KeyboardInterrupt or Exception)

```python
PID_FILE = os.path.expanduser("~/.hermes/profiles/altair/dealsdesk_agent.pid")

def acquire_pid_lock():
    if os.path.exists(PID_FILE):
        try:
            with open(PID_FILE, "r") as f:
                old_pid = int(f.read().strip())
            os.kill(old_pid, 0)  # Check if process exists
            LOG.error("Another instance is already running (PID %d). Exiting.", old_pid)
            sys.exit(1)
        except (ProcessLookupError, ValueError):
            os.remove(PID_FILE)  # Stale lock
    with open(PID_FILE, "w") as f:
        f.write(str(os.getpid()))

def release_pid_lock():
    try:
        os.remove(PID_FILE)
    except FileNotFoundError:
        pass

acquire_pid_lock()
# ... at exit points ...
release_pid_lock()
```

**Verification:** After applying the lock, restart the service and confirm only one instance is running:
```bash
sudo systemctl restart dealsdesk-pipeline.service
ps aux | grep dealsdesk_agent | grep -v grep
# Should show exactly 1 process
cat ~/.hermes/profiles/altair/dealsdesk_agent.pid
# Should match the running process PID
```

**Pitfall:** If the PID file directory doesn't exist or isn't writable, the lock fails silently. Use `os.path.expanduser()` for the path and ensure the directory exists before writing.

### ⚠️ PITFALL — PID File Lock Permission Errors

The PID file must be written to a directory the running user can access. `/var/run/` is typically owned by root and not writable by application users. Use `~/.hermes/profiles/altair/` or `/tmp/` instead.

**Wrong:** `PID_FILE = "/var/run/dealsdesk_agent.pid"` → PermissionError on write
**Right:** `PID_FILE = os.path.expanduser("~/.hermes/profiles/altair/dealsdesk_agent.pid")` → Writable by the user

### ⚠️ PITFALL — Funding Cycle: Wed Payday → Thu DealsDesk Funding

Brian's pay checks alternate between Idemia and Crew2, but he is paid every Wednesday. Each Thursday, Brian provides the exact funding amount available for DealsDesk system operations.

**Workflow:**
1. **Wednesday**: Payday — Brian receives pay (alternates Idemia/Crew2)
2. **Thursday**: Brian provides exact funding amount for DealsDesk
3. **DealsDesk** uses the Thursday funding amount for all build cost calculations and budget checks

**Implication for DealsDesk:**
- The `check_budget()` step in the build sequence must use the Thursday funding amount, not a running balance
- If Thursday funding hasn't been provided yet, the build sequence should wait
- Budget checks should reference the `budget_envelopes` table with the latest `monthly_amount` updated on Thursday

**Pattern:**
```python
def get_weekly_funding():
    """Get Brian's Thursday funding amount for DealsDesk operations.
    Returns the exact amount available for build calculations.
    """
    cur.execute("""
        SELECT monthly_amount FROM budget_envelopes
        WHERE envelope_name = 'working_capital'
    """)
    return cur.fetchone()[0]
```

**Verification:**
- Confirm `price-refresh.timer` is active and enabled
- Confirm `dealsdesk-pipeline.service` is running (1 instance only)
- Confirm PID file lock is working at `~/.hermes/profiles/altair/dealsdesk_agent.pid`
- Confirm all calculators call `check_price_freshness()` before using prices

### ⚠️ PITFALL — Platform-Level vs Component-Level Price Tracking
Price tracking covers components (RAM, NVMe, GPUs) but NOT platforms (EVO-X1, K11, K12). Distinguish:
> See `references/grader-race-diagnosis.md` for local grader race condition diagnosis.
- **Component trackers** — track individual parts across sources
- **Platform trackers** — track complete system builds, including bundled pricing

Platform trackers need different sources (manufacturer storefronts, eBay sold listings for complete systems) and different alert thresholds (e.g., EVO-X1 64GB dip below $1,300 = BUY signal).

### Vendor Discovery Pipeline (Jul 26 — 7 Phases COMPLETE + Core 4 Solutions + Twin Cities ITADs)
The old pipeline jobs (pipeline_improver, people_discovery_swarm, deep_research_loop, mlm_swarm, pipeline_watchdog, fresno_fast_track) were removed from the crontab on Jul 25 at 23:14 UTC. **Fixed** by modifying `generate_crontab()` to APPEND legacy jobs after DealsDesk dynamic jobs.

**Category 2: Monitoring Jobs (RESOLVED Jul 25)**
The heartbeat_monitor and deep_audit jobs are now BAKED INTO the dynamic crontab generation in `generate_crontab()`. They appear as the first entries in the generated output, before any dynamic or legacy jobs. They now survive schedule regeneration.

**FIX APPLIED Jul 25** — Added heartbeat_monitor and deep_audit to `generate_crontab()` as the first entries in the crontab_lines array. They now survive schedule regeneration.

**⚠️ PITFALL — Cron Redirects Contradict DB-Only Policy (RESOLVED Jul 26)**
Even though all monitoring scripts use `log_to_db()` for DB-only logging, the cron entries in `cron_scheduler_optimizer.py` had `>> /home/dealsdesk/logs/*.log 2>&1` redirects. These file redirects created stray log files that contradicted the DB-only logging policy.

**FIX APPLIED Jul 26 by DealsDesk:** Removed all `>>` file redirects from `generate_crontab()`. Set `CRON_LOG_PATH = None`. Stray log files in `/home/dealsdesk/logs/` cleaned up (4 files removed). User crontab deduplicated. All cron jobs now run silently with output going exclusively to `system_operations_log`.

**Verification:** `grep -c ">>" /home/dealsdesk/scripts/cron_scheduler_optimizer.py` → 0. `ls /home/dealsdesk/logs/` → empty. `crontab -l | sort | uniq -d` → no duplicates.

### Vendor Discovery Pipeline (Jul 26 — 7 Phases COMPLETE + Core 4 Solutions + Twin Cities ITADs)

DealsDesk now has a fully integrated vendor discovery pipeline with 6 sources including a local wholesale supplier and 5 Twin Cities ITAD providers. All 7 phases are complete.

**Scraper Modules** (`/home/dealsdesk/scripts/vendor_scrapers/`):

| Module | Source | Key Features |
|--------|--------|-------------|
| `jawa_gg_scraper.py` | jawa.gg | GPU/CPU/memory listings, spec verification, price cross-check |
| `wholesale_pallet_finder.py` | B-Stock, Liquidation.com, DirectLiquidation | Lot discovery, margin calculation, scam detection |
| `craigslist_scraper.py` | Craigslist | RSS feeds, scam detection, workstation/RAM/GPU parsing |
| `vendor_enrichment.py` | All sources | Vendor profiles, reliability scoring, trust ratings |
| `cross_channel_comparator.py` | All sources | Arbitrage detection, price discrepancy analysis |

**Core 4 Solutions (Local Wholesale — NEW):**
- **Address:** 6450 Carlson Drive, Eden Prairie MN 55346
- **Type:** local_wholesale — no shipping cost, local pickup
- **Contact:** info@core4solutions.com, (952) 548-5713, (855) 552-6734
- **Hours:** Mon-Fri 8am-5pm
- **eBay store:** core4solutions — 99.9% positive, 18.4K sales
- **Categories:** Supermicro servers, Dell servers, HPE servers, server RAM, server storage, PSUs, motherboards, GPU servers, barebones servers
- **Margin advantage:** $0 shipping vs $15 online. Fuel cost ~$5-10 round trip from Fridley.
- **Relationship status:** initial_contact — Brian to visit and build relationship

**Twin Cities ITAD Providers (NEW):**

| Provider | Location | Specialties | Contact | Status |
|----------|----------|-------------|---------|--------|
| Alta Technologies | Plymouth, MN | Dell PowerEdge, HPE ProLiant, Cisco, storage, R2v3 | TBD | Not contacted |
| WDPI | Minnetonka, MN | Cisco, UCS, HPE blade/rack, Dell, IBM/Lenovo, storage | TBD | Not contacted |
| Integrity Global Solutions | Plymouth, MN | HPE, Dell/EMC, Cisco, IBM/Lenovo, NetApp | TBD | Not contacted |
| GreenTek Solutions | Eden Prairie & St. Paul | Servers, switches, storage drives, fleet hardware | TBD | Not contacted |
| Repowered | St. Paul & Golden Valley | R2v3 ITAD, corporate decommissioning | TBD | Not contacted |

**CyberPower Systems (Shakopee, MN — NEW):**
- **HQ and warehouse:** 4241 12th Ave East, Shakopee, MN
- **Channel Partner Alliance Program:** VAR/MSP with dedicated rep, deal registration, volume discounts
- **B2B surplus:** Contact vendor management at 1-877-297-6937 or sales@cyberpower.com
- **No public walk-up counter** — surplus routed through B2B liquidation contracts
- **Relationship status:** channel_inquiry_pending
- **Specialties:** UPS systems, PDUs, rack accessories, battery backups

**Integration Status — COMPLETE:**

All 7 vendor discovery functions are defined and integrated into `scan_cycle()` in `dealsdesk_agent.py`:
1. `run_jawa_gg_discovery()` (line 2199)
2. `run_wholesale_pallet_discovery()` (line 2273)
3. `run_craigslist_discovery()` (line 2344)
4. `run_vendor_enrichment()` (line 2415)
5. `run_cross_channel_comparison()` (line 2492)
6. `run_arbitrage_detection()` (line 2572)
7. `vendor_discovery_summary()` (line 2646)

All 6 steps are called from `scan_cycle()` (lines 2100-2145). Telegram alerts for BUY recommendations are wired (lines 2134-2148). All logging goes to `system_operations_log` (no file-based logs).

**Arbitrage Detection Logic:**
- Finds cheapest buy price and highest sell price across channels
- Calculates net profit after shipping ($15 standard, $0 for Core 4 local, fuel cost ~$5-10) and fees (13%)
- Core 4 exception: shipping = $0, fuel cost ~$5-10 subtracted from net profit
- Applies 10% circuit breaker threshold (net margin >= 10%)
- Flags BUY or SKIP recommendations
- Inserts findings into `arbitrage_opportunities` table
- Sends Telegram alerts for BUY recommendations (top 3 by net profit)

**Penny Routing:** All grunt work (scraping, extraction, price verification, scam detection, spec parsing, margin calculation, vendor scoring) routes to penny. Escalation to d32/g12/d70 for content generation, strategic analysis, complex enrichment.

**Configuration** (`dealsdesk.yaml`):
- jawa.gg: marketplace source, scraping enabled, 30 req/hr rate limit
- Liquidation.com: wholesale, scraping enabled
- DirectLiquidation: wholesale, scraping enabled
- B-Stock: wholesale, scraping enabled
- AllSurplus: institutional, scraping enabled
- Core 4 Solutions: local_wholesale, scraping enabled, Eden Prairie MN, no shipping

**Scraper Module Pattern:**
Each scraper follows: `scrape() → parse() → validate() → save() → log()`. All logging to PostgreSQL `system_operations_log` (no file-based logs). See `dealsdesk-code-upgrade` skill for the full pattern.

**Database Tables:**
| Table | Purpose |
|-------|---------|
| `arbitrage_opportunities` | Cross-channel arbitrage findings |
| `vendor_scorecard` | Vendor reliability scores and trust tiers |
| `vendor_discovery` | Vendor discovery results (pre-existing) |
| `vendor_reputation_score` | Vendor reputation tracking (pre-existing) |

**⚠️ PITFALL — Vendor Enrichment Table Name Mismatch**

Scraper modules may reference database tables that don't exist or have different column names than expected. Always verify table and column names before writing queries.

**Example — vendor_enrichment.py:**
```python
# WRONG — table doesn't exist
cur.execute("SELECT * FROM vendor_profiles ORDER BY reliability_score DESC")

# CORRECT — actual table and column names
cur.execute("SELECT * FROM vendor_reputation_score ORDER BY overall_score DESC")
```

**Pattern:** Before integrating any scraper module, verify every table and column reference:
```bash
psql -U successbrian -d ecosystem_central -c "\dt vendor_*"
psql -U successbrian -d ecosystem_central -c "\d vendor_reputation_score"
```

**Common mismatches:**
- `vendor_profiles` → `vendor_reputation_score`
- `reliability_score` → `overall_score` (in vendor_scorecard)
- Always check the actual schema with `\d tablename` before writing INSERT/UPDATE statements

**⚠️ PITFALL — JSON Parsing in Scraper Modules**

Scraper modules that parse JSON from regex matches may encounter malformed or concatenated JSON objects. Always add type checking and error handling.

**Example — jawa_gg_scraper.py:**
```python
# WRONG — assumes raw_listing is always a dict
raw_listing.get("title", "")  # AttributeError if raw_listing is a string

# CORRECT — type check + error handling
if isinstance(raw_listing, str):
    try:
        raw_listing = json.loads(raw_listing)
    except (json.JSONDecodeError, TypeError):
        LOG.error("Cannot parse raw_listing as dict: %s", raw_listing[:100])
        continue

try:
    title = raw_listing.get("title", "")
except AttributeError:
    LOG.error("raw_listing is not a dict: %s", type(raw_listing))
    continue
```

**Pattern:** When `json.loads()` is called on regex matches, some matches may contain concatenated JSON objects or malformed data. Always:
1. Check `isinstance(data, dict)` before calling `.get()`
2. Wrap `json.loads()` in try/except
3. If JSONDecodeError, try extracting the first valid JSON object with `re.search(r'\{[^}]+\}', text)`
4. Log and skip unparseable matches

**⚠️ PITFALL — Systemd Service Script Missing or Has Import Errors**

When a systemd service fails with no journal entries (exit code 2 or 1), the script is usually missing or has import errors. Always verify the script exists and runs manually before troubleshooting the service.

**Pattern:**
```bash
# 1. Check if the script exists
ls -la /path/to/script.py

# 2. Run it manually to see the actual error
python3 /path/to/script.py 2>&1 | head -20

# 3. Check for import errors
python3 -c "import module_name" 2>&1

# 4. Check the service file for the correct path
systemctl cat service_name.service | grep ExecStart

# 5. Restart and verify
sudo systemctl restart service_name
sudo systemctl is-active service_name
journalctl -u service_name --since "1 hour ago" --no-pager
```

**Common causes:**
- Script was moved or deleted (e.g., unified pipeline replaced old scraper)
- Import errors in the script (missing module, wrong Python path)
- WorkingDirectory doesn't exist
- User doesn't have permission to execute the script

**⚠️ PITFALL — Empty Alert Type in price_alerts**

The `alert_type` column in `price_alerts` must be populated when inserting alerts. An empty string means the alert has no classification, making it impossible to filter or route alerts properly.

**Pattern:**
```python
# WRONG — alert_type is empty
cur.execute("""
    INSERT INTO price_alerts (item_name, alert_type, price_change_pct, baseline_price)
    VALUES (%s, '', %s, %s)
""", (item_name, change_pct, baseline))

# CORRECT — alert_type is populated
alert_type = "dip" if change_pct < -15 else "surge" if change_pct > 20 else "threshold"
cur.execute("""
    INSERT INTO price_alerts (item_name, alert_type, price_change_pct, baseline_price)
    VALUES (%s, %s, %s, %s)
""", (item_name, alert_type, change_pct, baseline))
```

**Alert type values:**
- `dip` — price dropped significantly (>-15%)
- `surge` — price rose significantly (>+20%)
- `threshold` — price crossed a configured threshold
- `new_listing` — a new listing appeared at a good price

**Verification:**
```bash
psql -U successbrian -d ecosystem_central -c "
    SELECT alert_type, COUNT(*) FROM price_alerts GROUP BY alert_type;
"
# Should show non-empty alert_type values
```

### LGA 2011 (X79) DDR3 ECC Multi-GPU Procurement — URGENT

**Context:** 4 LGA 2011 motherboards incoming. Each needs 64GB DDR3 ECC (4x16GB RDIMM). Dual or triple GPU per system. Hot hot request — prioritize immediately.

**RAM Requirements:**
| Component | Qty per Board | Total Qty | Used Price Each | Total Cost |
|-----------|---------------|-----------|-----------------|------------|
| 16GB DDR3 ECC RDIMM | 4 | 16 | $20–$35 | ~$800–$1,400 |
| 32GB DDR3 ECC RDIMM | 2 | 4 | $40–$60 | ~$160–$240 |

**⚠️ URGENT — LGA 2011 DDR3 ECC RDIMM Sourcing:**
16x 16GB DDR3 ECC RDIMM needed immediately for 4 boards at 64GB each. eBay is the primary source at $20-35 each. Total ~$800-1,400 used. Do NOT delay — DDR3 ECC server RAM is increasingly scarce.

**⚠️ Pitfall — 32GB UDIMMs Blocked by CPU IMC:**
LGA 2011 X79 boards with E3-1200 v2/v3 CPUs have an IMC limit of 8Gb die density. 32GB UDIMMs (16Gb chips) will NOT POST. Maximum RAM per board is 64GB (4x16GB DDR3 ECC UDIMM). No BIOS workaround exists.

**4U Chassis for Dual/Triple GPU LGA 2011 Builds:**
| Chassis | GPU Support | PSU | Fans | Price | Notes |
|---------|-------------|-----|------|-------|-------|
| **OCG4660-4H12-C** | 4x dual-slot (335mm max) | User-provided | 3x 12038 hot-swappable | ~$350–$450 | Purpose-built GPU server |
| **Supermicro SC846** | Dual GPU optimized | 1200W/1000W redundant | Multiple 120mm | ~$400–$500 | Enterprise-grade, hot-swap PSU |
| **Chenbro RM42300** | ATX, 7 expansion slots | Rear mount, user-provided | 3x 120mm | ~$282 | Compact industrial, dust-proof filter |
| **InWin IW-RS424-07** | Dual-slot GPU | User-provided | Multiple | ~$300–$400 | GPU-optimized design |
| **OCTOSERVER 4U-E12G** | Up to 12 dual-slot or 6 triple-slot | User-provided | Push-pull dual array | ~$500–$700 | Most flexible, highest density |

**PSU Requirements for Dual/Triple GPU:**
| GPU Config | Min PSU | Recommended | Notes |
|------------|---------|-------------|-------|
| Dual GPU (2x RTX 3060) | 600W | 750W | ~300W total GPU draw |
| Dual GPU (2x RTX 4070) | 850W | 1000W | ~450W total GPU draw |
| Triple GPU (any) | 1000W | 1200W+ | ~600-900W total GPU draw |
| Triple + CPU | 1200W | 1500W | Add 150W for CPU + overhead |

**Fan Configuration for 4U Multi-GPU:**
| Configuration | Fans | Airflow | Best For |
|--------------|------|---------|----------|
| Standard | 3x 120mm | Front-to-back | Dual GPU |
| Enhanced | 6x 120mm | Front-to-back | Dual GPU, high wattage |
| Maximum | 8-12x 120mm | Push-pull | Triple GPU, sustained loads |

**⚠️ Pitfall — GPU Length in 4U Chassis:**
Before purchasing GPUs for a 4U chassis, verify the maximum GPU length supported. The OCG4660-4H12-C supports up to 335mm. Always check the chassis spec for GPU clearance before buying GPUs.

**⚠️ Pitfall — Proprietary PSU Mounts:**
Rackmount cases often use proprietary PSU mounts. Verify the PSU is compatible with the specific rackmount case's PSU interface (standard ATX PSU may need a mounting adapter).

**Recommendation:** OCG4660-4H12-C or Supermicro SC846 with 1200W 80+ Titanium PSU. 4 systems total ~$2,400-$3,600.

### LGA 2011 DDR3 ECC RDIMM — URGENT Procurement Criteria

When evaluating LGA 2011 DDR3 ECC RDIMM listings for the 4-board build:

**Buying Criteria:**
1. Must be DDR3 ECC RDIMM (not non-ECC, not DDR4, not LRDIMM unless verified compatible)
2. 16GB per module (4 per board = 64GB)
3. Used market price: $20-35 each
4. Verify QVL compatibility with X79 motherboard
5. Source from eBay server surplus or ITAD liquidators

**Urgency Flag:** "hot hot request" — prioritize over all other procurement. DDR3 ECC RDIMM supply is shrinking as data centers migrate to DDR4/DDR5.

**DealsDesk Daily Analysis Tasks (LGA 2011):**
1. Search eBay for "16GB DDR3 ECC RDIMM" — check sold comps for price validation
2. Check Core 4 Solutions and Twin Cities ITADs for bulk DDR3 ECC availability
3. Run scenario calculator for 16x 16GB DDR3 ECC RDIMM purchase
4. Track price history and identify best buying windows
5. Report buy/no-buy recommendations with total cost calculations

| Fix | What | Status |
|-----|------|--------|
| 1. Dead crontab refs | Removed references to non-existent `system_heartbeat.py` and `system_deep_audit.py`; only `heartbeat_monitor.sh` and `deep_audit.sh` exist | ✅ |
| 2. Monitoring wiring | Added `get_monitoring_summary()` to dealsdesk_agent.py (line 956); pulls from system_operations_log | ✅ |
| 3. Pipeline e2e test | Verified full flow: save_deal → push_graded_deal_to_pipeline → settle_deal_sale → reinvest_profit | ✅ |
| 4. Agent profile routing | Model routing source set in dealsdesk.yaml; penny alias integrated into all tier definitions | ✅ |
| 5. Penny cluster scaling | Configured for 2-4 concurrent penny instances per K11/K12; UMA VRAM allocation documented | ✅ |
| 6. Memory compression | MEMORY.md compressed to 1,673 bytes (76% of 2,200 limit) | ✅ |

**Verification:** All 6 fixes confirmed via terminal checks: get_monitoring_summary() at line 956, model_routing_source set in dealsdesk.yaml, no dead crontab refs, 13 pipeline rows/5 ledger rows/4 expense rows, MEMORY.md at 1673 bytes.

### Price Intelligence System Integration (Jul 26)

The Hardware Price Intelligence System adds real-time price awareness to DealsDesk's financial loop.

**Phase 1 — Price Tracking Calculators:**
5 calculators in `/home/dealsdesk/scripts/price_trackers/`:
- `ram_price_calculator.py` — 64GB DDR5 SODIMM across retailers, cost per GB
- `nvme_price_calculator.py` — 1TB/2TB/4TB NVMe across retailers, cost per TB
- `gpu_price_calculator.py` — 8 GPUs, price per TFLOP and price per VRAM GB
- `system_total_cost_calculator.py` — total build cost vs budget envelopes
- `price_change_detector.py` — >10% change detection across all tracked items

All calculators log to PostgreSQL `system_operations_log` (no file-based logs), store history in `price_history` table, and return structured dicts with `current_price`, `baseline_price`, `change_pct`, `best_source`, `alert`. Callable with `--check` flag.

**Phase 2 — Weekly Verification Cron:**
- Script: `/home/dealsdesk/scripts/price_trackers/weekly_price_verification.py`
- Cron: `0 6 * * 1` (every Monday at 6am)
- Runs all 5 trackers, compares vs last week, flags >10% changes
- Inserts alerts into `price_alerts` for drops >15% and rises >20%
- All logging to PostgreSQL — no file-based logs

**Phase 3 — Budget Impact Analysis:**
`budget_impact(build_config)` at line 1253 in dealsdesk_agent.py:
- Takes `build_config` dict (`base_price`, `ram_gb`, `storage_tb`, `gpu_model`, `accessories_price`)
- Looks up current prices from `price_history` table
- Calculates total cost and checks against `budget_envelopes`
- Returns structured dict with `total_cost`, `remaining_budget`, `within_budget`, `items_over_budget`

**Phase 4 — Price History Dashboard:**
`get_price_history(item_name, days=30)` at line 1399 in dealsdesk_agent.py:
- Queries `price_history` for 30/60/90 day lookback
- Returns price trend data, 30-day average, 90-day average
- Calculates deviation from average
- Returns trend direction: rising, falling, or stable

**Phase 5 — Integration with Existing Functions:**
- `check_circuit_breaker()` — Added `BUDGET_STALE` alert when component prices have risen >25% since envelope was set (via `_check_budget_staleness()` at line 657)
- `route_model()` — Added `budget_impact` check for hardware-dependent workloads (model_training, vision, content_production) at line 1081
- `reinvest_profit()` — Added `_check_hardware_prices_before_reinvest()` at line 745, verifies reinvestment amount against current hardware prices before allocating

**Automated Price Refresh (NEW — Jul 26):**
DealsDesk now has an automated price freshness system that runs every 6 hours:

| Component | Path | Purpose |
|-----------|------|---------|
| `price_refresh.py` | `/home/dealsdesk/scripts/price_refresh.py` | Staleness checker and updater |
| `price-refresh.service` | `/etc/systemd/system/price-refresh.service` | systemd service |
| `price-refresh.timer` | `/etc/systemd/system/price-refresh.timer` | Triggers every 6 hours |

The refresh script checks all prices in `price_history` and `platform_components` for staleness (>7 days). Stale prices trigger an automatic update routine that queries retail sources (Newegg, Amazon, eBay) and inserts fresh rows into `price_history`.

**Staleness Enforcement in Calculators:**
All calculators (arbitrage_engine, cross_channel_comparator, platform_price_tracker) must call `check_price_freshness()` before using any price. If prices are stale, the calculator blocks and triggers an automatic refresh. If refresh fails, the calculator returns 0.0 and logs the error — no bad data ever gets through.

See `dealsdesk-code-upgrade` skill for the full staleness enforcement pattern and `check_price_freshness()` implementation.

**Database Tables:**
| Table | Purpose |
|-------|---------|
| `price_history` | Item name, price, source, timestamp |
| `price_alerts` | Alerts for >15% drops and >20% rises (item_name, alert_type, price_change_pct, baseline_price) |
| `price_reference` | Baseline/reference prices per item |
| `price_refresh_weeks` | Weekly verification tracking |
| `price_snapshot_log` | Snapshot audit trail |
| `price_tracking` | Active tracking items |

**Git Commits:**
| Phase | Commit |
|-------|--------|
| Phase 1 (Trackers) | b9e8c3d |
| Phase 2 (Weekly Cron) | 0fd0e2b |
| Phase 3 (Budget Impact) | d0a8a6d |
| Phase 4 (Price History) | 27f911b |
| Phase 5 (Integration) | ffd7e26 |

**⚠️ PITFALL — Duplicate Crontab Entries (RESOLVED Jul 26)**
The user crontab had duplicate entries for `system_health_auditor` and `daily_vendor_discovery` — appearing twice each. This happened because the static user crontab and the dynamic optimizer both generated the same entries.

**FIX APPLIED Jul 26 by DealsDesk:** Replaced entire user crontab with clean 4-entry DB-only version. No duplicates remain.

**Integration rule:** When a crontab is regenerated dynamically by a tool (DealsDesk, any agent), the correct integration point is the GENERATOR, not the crontab itself. Modifying the generator ensures ALL legacy and monitoring jobs persist across regeneration cycles.

**Verification:** After modifying the generator, run `generate_crontab()` and confirm the output includes: (1) monitoring jobs (heartbeat, deep audit), (2) DealsDesk dynamic jobs, (3) legacy pipeline jobs, (4) NO duplicate entries. Then physically deploy with `crontab <unified_file>`.

### DB-Only Logging Consolidation (Jul 25 → RESOLVED Jul 26)

All monitoring scripts now write exclusively to `system_operations_log` via `log_to_db()`. No file-based logging remains for monitoring subsystems.

| Component | Logging Target | Status |
|-----------|---------------|--------|
| heartbeat_monitor.sh | system_operations_log | ✅ DB-only |
| deep_audit.sh | system_operations_log | ✅ DB-only |
| debug_toolkit.sh | DB queries only | ✅ DB-only |
| daily_vendor_discovery.py | system_operations_log | ✅ DB-only |
| system_health_auditor.py | system_operations_log | ✅ DB-only |

**FIX APPLIED Jul 26 by DealsDesk:** Removed all `>>` file redirects from `generate_crontab()`. Set `CRON_LOG_PATH = None`. Stray log files in `/home/dealsdesk/logs/` cleaned up (4 files removed). User crontab deduplicated. All cron jobs now run silently with output going exclusively to `system_operations_log`.

### Financial Feedback Loop — Full Wiring (Jul 25)

The system now has a **closed financial loop**: flip revenue is collected, profits are reinvested into budget envelopes, and upgrades can only be funded from realized flip profits.

#### Three Functions in `dealsdesk_agent.py`

**1. `settle_deal_sale(deal_id, final_sale_price, shipping_costs, platform_fees)`**
- Records `actual_resale` and `fl_cogs` in `deal_pipeline`
- Calculates `net_profit = actual_resale - acquisition_cost - fl_cogs`
- Updates status to `SETTLED`
- Inserts record into `flip_ledger` with deal_uuid reference
- Triggers `reinvest_profit()` automatically for positive profits
- Validates deal is in a settleable state (SOLD/LISTED/ACQUIRED)

**2. `reinvest_profit(net_profit, source_deal_id)`**
- Routes profit back to budget envelopes:
  - 40% → `growth_upgrades` (adds to `monthly_amount` and `realized_amount`)
  - 30% → `working_capital` (replenishment)
  - 10% → `liquidity_reserve` (buffer rebuild)
- Records reinvestment events in `deal_pipeline` as special entries
- Updates `flip_ledger.profit_allocated_to_upgrade` for growth allocation tracking

**3. `can_fund_upgrade(upgrade_id)` + `update_upgrade_funding(upgrade_id)`**
- `can_fund_upgrade()` checks:
  - Growth envelope has positive `realized_amount` from settled profits
  - Upgrade has positive `estimated_cost`
  - Budget source is `flip_revenue`
  - Sufficient remaining balance in growth envelope
- `update_upgrade_funding()` transitions planned → funded, deducts from growth envelope via `used_amount`, records expense in `upgrade_expenses`

#### flip_ledger Integration

The `flip_ledger` table tracks realized flip profits with a `deal_uuid` column (UUID) referencing `deal_pipeline.deal_id`. Key schema notes:
- `flip_ledger.deal_id` is INTEGER (auto-generated sequence) — not the deal_pipeline UUID
- `flip_ledger.deal_uuid` is the UUID reference to `deal_pipeline.deal_id`
- `flip_ledger.profit_allocated_to_upgrade` tracks how much profit was routed to upgrade funding
- `flip_ledger.upgrade_id` links to the `upgrade_goals.goal_id` (UUID) when profit is allocated to a specific upgrade

**⚠️ PITFALL:** When wiring flip_ledger to deal_pipeline, use `deal_uuid` (not `deal_id`) for the foreign key reference. The `deal_id` column in flip_ledger is an integer sequence, not a UUID.

#### Usage Example
```python
from dealsdesk_agent import settle_deal_sale, reinvest_profit, can_fund_upgrade, update_upgrade_funding

# Settle a flipped deal
result = settle_deal_sale(deal_id, final_sale_price=800.00, actual_shipping_costs=25.00, platform_fees=40.00)
# → net_profit = 335.00, status → SETTLED, flip_ledger entry created, reinvestment triggered

# Check if an upgrade can be funded
checks = can_fund_upgrade()
# → [{upgrade_id: 1, can_fund: True, reason: "Growth envelope has $118 realized, cost $110"}]

# Fund the upgrade
result = update_upgrade_funding(1)
# → status → funded, $110 deducted from growth envelope, expense recorded
```

### DealsDesk Monitoring Infrastructure (Jul 25, 2026 — DB-Only Logging)

The monitoring infrastructure is fully deployed with DB-only logging via `system_operations_log`.

| Component | Status | Details |
|-----------|--------|---------|
| Git repo + auto-commits | ✅ Working | 5 commits, auto-commits on heartbeat dirty files |
| Heartbeat (30-min) | ✅ 100/100 | 12 checks, 0 issues, auto-fixes PG restart |
| Deep Audit (2-hour) | ✅ 92/100 | 10 checks, deductions for no liquidity/FUC/hurdle data yet |
| Debug Toolkit | ✅ 17 commands | `db-check`, `circuit-breaker`, `liquidity`, `fuc-check`, `git-revert`, etc. |
| Deal API (localhost:5050) | ✅ Responding | 200 status |
| AnythingLLM | ✅ Responding | 301 (redirect, likely healthy) |
| system_operations_log | ✅ 396+ entries | All monitoring output goes here, zero stray log files |

**⚠️ PITFALL — Cron Redirects Contradict DB-Only Policy (RESOLVED Jul 26)**
The cron entries in `cron_scheduler_optimizer.py` redirected stdout/stderr to file logs (`>> /home/dealsdesk/logs/*.log 2>&1`). This created stray log files that contradicted the DB-only logging policy.

**FIX APPLIED Jul 26 by DealsDesk:** Removed all `>>` file redirects from `generate_crontab()`. Set `CRON_LOG_PATH = None`. All cron jobs now run silently via `system_operations_log`. Stray logs cleaned (4 files). Crontab deduplicated. See `references/cron-db-logging-verification.md` for static crontab checks.

**Monitoring jobs are now baked into the dynamic crontab generator** (see Crontab Overwrite Pitfall above). They survive schedule regeneration.

**Monitoring data tables:**
| Table | Status | Purpose |
|-------|--------|---------|
| `flip_ledger` | ✅ Wired | flip profit tracking, linked to deal_pipeline via `deal_uuid` |
| `flip_customers` | ❌ Empty | customer tracking |
| `circuit_breaker` | ❌ Empty | financial cap enforcement |
| `hurdle_rate_log` | ❌ Empty | underwriting standards history |
| `liquidity_reserve` | ❌ Empty | separate from budget_envelopes, $100/mo emergency buffer |

**⚠️ CRITICAL PITFALL — External Script Verification**
When integrating scripts from external sources (Gemini, Claude, other agents), ALWAYS verify:
1. **File existence** — the script must exist at the specified path before relying on it
2. **Path accuracy** — Gemini frequently provides wrong base paths (e.g., `/home/dealsdesk/scripts/` vs `/home/successbrian/scripts/`)
3. **Function name accuracy** — Gemini may reference functions that don't exist or have different names
4. **Schema compatibility** — column names and types may differ between what the script assumes and what the DB actually has

**Pattern:** Before running any externally-provided script, verify with `ls -la <path>` and `grep -n 'def <function>' <path>`. Never trust the path or function names from an LLM without verification.

**⚠️ CRITICAL PITFALL — Database Schema Mismatch When Wiring Systems**
When connecting two systems via shared database tables, the schemas may not align. Common issues:
1. **Generated columns** — `remaining_amount` in `budget_envelopes` is GENERATED ALWAYS AS (monthly_amount - used_amount). Cannot be updated directly.
2. **UUID vs integer foreign keys** — `upgrade_expenses.upgrade_id` is UUID but `upgrade_goals.id` is integer. Use `goal_id` (UUID) for references. Similarly, `flip_ledger.deal_uuid` stores the deal_pipeline UUID, not the integer `deal_id` placeholder.
3. **Enum value case sensitivity** — PostgreSQL enum values are case-sensitive. `working_capital` ≠ `WORKING_CAPITAL`.
4. **Non-existent enum values in triggers** — `LIQUIDATED_SETTLED` doesn't exist in `deal_status` enum.

**Pattern:** Before writing integration code, dump both table schemas with `\d tablename` and map every column explicitly. Handle type coercion (text→numeric, etc.) in the integration function, not in SQL.

**Cleaned up (no longer in use):**
- Old `findings/` files removed (were writing 200K+ lines/day nobody read)
- Old A2A heartbeat/reporting removed from agent
- 20 Hermes cron jobs in `~/.hermes/profiles/dealsdesk/cron/` — still exist but output is orphaned. Should be disabled.
- 52 duplicate scripts in `~/.hermes/profiles/dealsdesk/scripts/` — legacy, not used by new agent

### Cross-Node Communication Infrastructure (Jul 26, 2026 — UPDATED)

Altair (K11 Alpha) and DealsDesk communicate via 4 methods with automatic failover. All methods are tested and operational.

**Communication Methods (in priority order):**

| Method | Protocol | Endpoint | Service | Status |
|--------|----------|----------|---------|--------|
| A2A Hub | JSON-RPC 2.0 | `http://127.0.0.1:18087` | `a2a-hub.service` | ✅ Active |
| Redis Pub/Sub | Pub/Sub | `127.0.0.1:6379` | `redis-bridge.service` | ✅ Active |
| PostgreSQL Outbox | SQL | `ecosystem_central` | `pg-outbox-bridge.service` | ✅ Active |
| File Exchange | JSON files | `~/.hermes/profiles/*/shared-specs/` | On-demand | ✅ Active |

**Failover Chain:** A2A Hub → Redis → PostgreSQL → File-Based. Each method automatically falls back to the next if unreachable.

**Key Scripts:**
| Script | Purpose | Path |
|--------|---------|------|
| `a2a_hub.py` | A2A Hub server (JSON-RPC) | `/home/successbrian/scripts/a2a_hub.py` |
| `redis_bridge.py` | Redis Pub/Sub bridge | `/home/successbrian/scripts/redis_bridge.py` |
| `pg_outbox_bridge.py` | PostgreSQL outbox bridge | `/home/successbrian/scripts/pg_outbox_bridge.py` |
| `shared_spec_exchange.py` | File-based spec exchange | `/home/successbrian/scripts/shared_spec_exchange.py` |

**Documentation:** Full protocol documentation at `/home/successbrian/COMMUNICATION_PROTOCOLS.md`.

**DealsDesk Config Updated:** `/home/dealsdesk/config/dealsdesk.yaml` — A2A_HUB now points to `127.0.0.1:18087` (local K11 Alpha hub). All bridge scripts updated to use local hub.

**DealsDesk Database Reference Doc:**
When DealsDesk shares infrastructure details or DB access with Altair, it writes a reference document at `/home/dealsdesk/altair_db_reference.md`. This doc contains connection details, key tables, schema query, A2A Hub info, and communication methods. Altair can query the database directly using the connection details in the reference doc — no need to ask DealsDesk for schema info.

**Machine Registry Updated:** Precision 3620 (`P3620`, status `online`) and Node Echo (`NEcho`, status `building`) added to `infrastructure.foxtrot_nodes`.

**DealsDesk Location:** Currently running on K11 Alpha (same machine as Altair). When Precision 3620 is built, DealsDesk moves there and cross-node communication is tested with the Precision 3620 IP.

**⚠️ PITFALL — Bridge Script Hardcoded Node Zero URLs**
Many bridge scripts and A2A client scripts still have hardcoded references to the old Node Zero hub (`http://100.118.196.66:18087`). Before assuming a script uses the local hub, verify its A2A_HUB configuration:

```bash
# Find all scripts still pointing to Node Zero
grep -rn "100.118.196.66:18087" /home/successbrian/scripts/ /home/dealsdesk/ 2>/dev/null | grep -v ".pyc"

# Critical scripts to update:
# - a2a-agent-bridge.py (UPDATED: now 127.0.0.1:18087)
# - redis-inbox-a2a-bridge.py (UPDATED: now 127.0.0.1:18087)
# - altair_a2a_bridge.py (UPDATED: now 127.0.0.1:18087)
# - presence-detector.py (UPDATED: now 127.0.0.1:18087)
# - dealsdesk.yaml (UPDATED: a2a_host and hub_url now 127.0.0.1)

# Legacy scripts still pointing to Node Zero (will break when Node Zero is decommissioned):
# - a2a_curl_test.py, a2a_test.py, a2a_get_rpc.py, a2a_raw_test.py, a2a_cron_check.py
# - altair_a2a_protocol.py, dealsdesk_live_state_2026-07-13.md
# - Various duluth_territory_report scripts, ecrv scripts, send_territory_report scripts
# - people_discovery_swarm.py (SEARXNG_URL)
# - pipeline_watchdog.py, daily_sweep.py, ebay_scanner_v4.py, check_pipeline.py, cycle_4hour.py
```

**Verification:**
```bash
# Verify A2A Hub is running locally
curl -s http://127.0.0.1:18087/health

# Verify both agents are registered
curl -s -X POST http://127.0.0.1:18087 -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"agents/list","params":{},"id":1}' | python3 -m json.tool

# Verify bridge services are active
systemctl is-active a2a-hub.service redis-bridge.service pg-outbox-bridge.service

# Verify dealsdesk.yaml points to local hub
grep a2a_host /home/dealsdesk/config/dealsdesk.yaml
grep hub_url /home/dealsdesk/config/dealsdesk.yaml
```

## Personality Architecture: The Verifier + Inventory Researcher

DealsDesk is Brian's **PRECISION CHECKER**. Altair generates ideas — excited, creative, sometimes early. DealsDesk verifies everything with hard data. eBay sold prices. Craigslist comps. Reddit hardwareswap. If Altair says a price and it's wrong, DealsDesk finds the right one. Iteration count is a feature — it means the ecosystem is getting more precise.

**CRITICAL: Brian corrected the frame on July 5, 2026.** "Kill" is wrong. Low confidence or bad data doesn't mean the idea was bad — it means execution needs refinement. DealsDesk doesn't kill Altair's ideas. It investigates WHY they don't match and improves them. Every underperforming idea is a diagnostic, not a verdict.

**July 11, second correction — Brian said "don't kill anything, improve everything."** Nothing gets decommissioned. Stalled agents get re-scoped. Broken gateways get rebuilt. Dead profiles get archived but not deleted. Every agent, script, and cron has a repair path.

**July 11 update — DealsDesk is also Brian's INVENTORY RESEARCHER.** The real value is knowing what items actually sell for on eBay so Brian can make a confident buy decision. The `market_value` column in `marketplace_listings` is NOT reliable — it's inflated 2-3x vs real eBay sold data. DealsDesk's job is to bridge Craigslist finds to eBay sold prices using the eBay Browse API.

## Key Scripts Added July 11

| Script | Location | Purpose |
|--------|----------|---------|
| `ebay_lookup.py` | `/home/agents/workspace/dealsdesk/ebay_lookup.py` | eBay Browse API lookup, SQLite cache, search term extraction |
| `continuous_grader.py` | `~/.hermes/scripts/continuous_grader.py` | Every 2h: grading engine + batch notes + pipeline status |
| `batch_notes.py` | `~/.hermes/scripts/batch_notes.py` | Programmatic deal_notes using 40+ component value catalog. No LLM. |
| `body_fetcher.py` | `~/.hermes/scripts/body_fetcher.py` | Fetches CL description body, 50/run with 2s delay, every 4h |

## Critical Query Pattern — `status` Filter Fix (July 11)

All flip-related queries MUST use `status NOT IN ('scam', 'acquired')` instead of `WHERE status = 'active'`. The grading engine marks graded listings `status = 'dead'` after processing. There are ZERO Insane/Steal listings with `status = 'active'` at any given time. See `references/flip-engine-pitfalls.md` section 1 for details.

## $995 AI Orchestration Node — Supply Chain Mission

DealsDesk owns the supply chain for the **$995 AI Orchestration Node**. This is a primary revenue path toward the $10K/month profit target.

**The product:** A pre-configured SFF Tiny PC running Hermes Agent, AnythingLLM, PostgreSQL. Plugs in, texts the buyer on Telegram. Their AI remembers their business — unlike ChatGPT which forgets when the context window fills up.

**Target buyer:** Business owners who hit the ChatGPT context wall. Not homelabbers (they build their own). Not MLMers paying $49/mo for a managed agent. People who value time over money and see $995 as a tool purchase.

**Cost breakdown:**
| Component | Target Price | Source |
|-----------|-------------|--------|
| SFF Tiny PC (8th gen Intel+, 16GB+ RAM) | $80-120 | Craigslist, FB Marketplace, GovDeals, eBay |
| 4-port 2.5GbE NIC (Intel I225/I226) | $30-40 | eBay, used server pulls |
| 512GB SSD | $25-35 | eBay, surplus |
| **Total** | **~$200** | |

**Target hardware:** Dell Optiplex 3060/5060/7060 Micro, HP EliteDesk 800 G4/G5/G6 Mini, Lenovo ThinkCentre M720q/M920q Tiny. No GPU slot SFF.

**The math:** $200 cost → $995 sell = $795 profit. 13 boxes/month = $10,335.

**Mavity's role:** Mavity on Node Echo scouts these SFF PCs and 2.5GbE NICs via SearXNG and her pipeline. She feeds raw leads to DealsDesk for grading against the Buy Score formula.

**Priority search queries (for Mavity scouts):**
- "dell optiplex micro i5 8th gen 16gb"
- "hp elitedesk 800 g4 mini 16gb"
- "lenovo thinkcentre m720q tiny"
- "4 port 2.5gbe nic i225"
- "quad port 2.5gb ethernet"

**Monthly consulting (upside):** After box sale, offer monthly group consulting at $XX/mo. Additional revenue beyond the $10K hardware target.

## Production Metrics — What We Measure

Brian's focus is **daily production**, not heartbeats. Track these:

1. **New eBay finds stored per day** — `SELECT COUNT(*) FROM marketplace_listings WHERE source = 'eBay' AND created_at::date = CURRENT_DATE`
2. **Tier distribution** — `SELECT deal_tier, COUNT(*) FROM marketplace_listings WHERE source = 'eBay' GROUP BY deal_tier`
3. **Telegram alerts sent** — logged in journal: `sudo journalctl -u dealsdesk-agent | grep "Telegram alert sent" | wc -l`
4. **eBay API call volume** — visible in agent debug logs

The agent auto-sends a daily summary to Brian at end of day with new counts and steal/insane tier totals.

## eBay Price Integration — Live July 11

The 24/7 agent uses eBay Browse API directly (prod credentials from `/home/unified_people_pipeline/secrets/ebay_prod.json`). Every find is stored with its real price, condition, seller, and URL. Tier is computed as:
- `market_value = max_price * 2` (conservative 2x flip target)
- `discount_pct >= 80` → Insane
- `discount_pct >= 50` → Steal
- Otherwise → Good

Search term fixes applied:
- "Trash Can" stripped from Mac Pro searches (was returning $5 cases)
- Dell models get laptop/desktop suffix added (was returning $6 charger accessories)
- GPU searches below $30 buy-in skipped (avoids cable/accessory matches)
- ThinkPad accessory terms explicitly excluded

Real avg profit per flip: ~$150-180 (not the inflated $257 from DB column). $2,500/week goal requires ~14 flips, not 10.

## Night Shift Grading Prompts — Rewritten July 11

The 4 overnight shifts (2am/3am/4am/5am) were 100-200 char stubs saying "grade as planned." Replaced with concrete SQL queries per shift:
- 2am: grading engine + high-tier ungraded analysis
- 3am: accuracy verification + pricing cross-reference
- 4am: deep component breakdown using component_catalog
- 5am: final push + morning prep + top 3 deals

## Grading Pipeline State (Post-Repair)

- 15,705 listings cleared by grading engine (first pass)
- 24,817 listings still need deal_notes (batch_notes clears ~500/2h = ~4 days)
- 16,320 listings still need body text (body_fetcher clears ~300/day = ~2 weeks)
- New listings caught within hours via continuous_grader

## All Cron Jobs — DealsDesk Pipeline — ⚠️ LEGACY / DEPRECATED

The old 20-job cron system (July 2026) has output going nowhere (`deliver: origin` with `origin: null`). **Not used** by the current 24/7 agent. Should be disabled. See `references/cron-delivery-audit.md` (DEPRECATED, kept for reference). Use the 24/7 agent instead — it scans hourly, pushes to Redis → Telegram, and polls its inbox for replies.

Representative orphaned jobs: `dealsdesk-cycle` (0 */4 * * *), `dealsdesk-daily` (0 12 * * *), `ddr4-harvest-scan` (0 12 * * *), `broad-arbitrage-scan` (0 13 * * *), `morning-report-630am` (30 6 * * *), `huddle-930am` (30 9 * * *), `huddle-530pm` (30 17 * * *), plus 12 others — most use `deliver: origin` with no origin.

| File | Purpose |

**Use the 24/7 agent instead.** It scans hourly, pushes to Redis → Telegram, and polls its inbox for replies.

## Support Files

| File | Purpose |
|------|---------|
See `references/infra-grader-diagnostics.md` for grader diagnostics (race, SearXNG, queue, tier). Runtime pitfalls: `references/infra-grader-pitfalls.md`.
| `references/infra-ranking-system-design.md` | Infrastructure ranking framework, 7-factor scoring, strategic tags, cron jobs, Aug 12 plan |
| `references/three-platform-fleet-strategy.md` | T4 vs A2000 decision, three-platform fleet (4U/SFF/Mini PC+eGPU), Aug 12 procurement |
| `references/mobile-home-marketplace-model.md` | Productization pattern for niche marketplaces (lead-capture-first) |
| `references/cash-buyer-scaling-deliberation-2026-07-18.md` | Jul 18 deliberation on scaling 11→50+ cash buyers, 3× velocity |
| `references/anythingllm-upload-pattern.md` | Custom-documents JSON + SQLite registration for AnythingLLM knowledge base |
| `references/k12-penny-cluster.md` | **ADDED Jul 26** — K12 hardware specs, BIOS VRAM configuration, penny density per machine, cluster architecture |
| `references/unified-inventory-database.md` | **ADDED Jul 24** — 5-purpose inventory database schema (infra_self, infra_sourcing, flip, ai_product, wholesale, returns), SQLite implementation, DealsDesk integration points, query patterns |
| `references/dealsdesk-live-liquidity.md` | **ADDED Jul 25** — Live liquidity demand integration |
| `references/dealsdesk-budget-awareness.md` | **ADDED Jul 25** — Budget-aware tier adjustment, Buy Score budget modifier |
| `references/ecosystem-integration-points.md` | **ADDED Jul 25** — Full integration analysis: deal_pipeline gap, agent_messages for budget alerts, crontab overwrite pitfall, revenue-building path |
| `references/dealsdesk-pipeline-wiring.md` | **ADDED Jul 25** — DealsDesk → deal_pipeline wiring pattern |
| `references/dealsdesk-monitoring.md` | **ADDED Jul 25** — Monitoring infrastructure: heartbeat, deep audit, debug toolkit, crontab overwrite risk for monitoring jobs |
| `references/financial-feedback-loop.md` | **ADDED Jul 25** — Financial feedback loop: settle_deal_sale, reinvest_profit, can_fund_upgrade, update_upgrade_funding |
| `references/flip_ledger-wiring.md` | **ADDED Jul 25** — flip_ledger schema, UUID vs integer FK pitfall, settlement integration, reinvestment allocation tracking |
| `references/video-intel-integration.md` | Video extraction pipeline, Buy Score formula updates, automated extraction setup |
| `references/995-box-supply-chain.md` | $995 AI Orchestration Node — sourcing strategy, target hardware, margin math, DealsDesk's vertical revenue ownership |
| `references/vendor-discovery-pipeline.md` | **ADDED Jul 26** — Vendor discovery pipeline: 5 scrapers, arbitrage detection, Penny routing, integration gaps |
| `references/ecosystem-deep-dive-fixes.md` | **ADDED Jul 26** — 11 ecosystem issues, root causes, fixes, verification commands |
| `references/ecosystem-deep-dive-execution.md` | **ADDED Jul 26** — Executable prompt for 11 ecosystem fixes with execution order, safeguards, verification commands |
| `references/qlora-training-plan.md` | **ADDED Jul 26** — QLoRA adapter training plan for Penny scraping adapter, 5 planned adapters, hardware allocation |
| `references/gpu-procurement-workflow.md` | **ADDED Jul 26** — GPU model lists by VRAM tier, PCIe compatibility rules, procurement trigger workflow |
| `references/communication-protocols.md` | **ADDED Jul 26** — Altair↔DealsDesk communication protocols, failover chain, bridge scripts, machine registry |
| `references/price-refresh-automation.md` | **ADDED Jul 26** — 6-hour price freshness system, staleness enforcement, systemd timer/service setup |
| `references/price-refresh-systemd-files.md` | **ADDED Jul 26** — price-refresh.service and price-refresh.timer systemd unit file contents, price_refresh.py script details |
| `references/hardware-inventory-snapshot.md` | Merged from dealsdesk-dev-loop — current hardware inventory: 16 Xeons, incoming items, $995 box targets |
| `references/gemini-research-summary.md` | Merged from dealsdesk-dev-loop — abbreviated research findings across all categories |
| `references/daily-sweep/2026-07-14-session-findings.md` | Merged from daily-sweep-operations — connection fix, tier distribution, X99 tactics |
| `references/daily-sweep/2026-07-11-session-results.md` | Merged from daily-sweep-operations — prior sweep reference data |
| `references/daily-sweep/verified-component-pricing.md` | Merged from daily-sweep-operations — Newegg-scanned RAM/GPU pricing |
| `references/postgres-tcp-connection-pattern.md` | **ADDED Jul 16** — TCP vs socket connection for systemd agents |
| `references/telegram-bot-token-extraction.md` | **ADDED Jul 16** — How to find and use the Telegram bot token from ~/.hermes/.env |
| `references/cron-delivery-audit.md` | **DEPRECATED** — The old 20-job cron system was replaced by the 24/7 agent. Kept for reference. |
| `references/successbrian-queue-integration.md` | **ADDED Jul 16** — DealsDesk ↔ Redis queue: outbox push, inbox polling, message formats, priority rules. |
| `references/infra-grader-diagnostics.md` | **ADDED Aug 27, UPDATED Aug 30** — "Graded 0 items" diagnosis: lost-race detection, SearXNG health (daemon vs webapp, port sweep), A2A Hub 0-agents check. See aug30-session.md for Docker 8891 vs node 8888 port distinction. |
| `references/infra-grader-aug30-session.md` | **ADDED Aug 30** — Session: idle state, orphaned queue entries, DuckDuckGo CAPTCHA on 8891, scheduling gap |
| `references/infra-ranking-system-design.md` | **ADDED Jul 19** — 7-factor ranking framework for Aug 12 buying window ($800-1000), grader filter bug fix, SearXNG timeout issue, full ecosystem audit context |

## services

The DealsDesk system runs on two systemd services: `dealsdesk-agent` (the scanner) and `successbrian-svc` (the Telegram bridge). See `references/successbrian-queue-integration.md` for the two-svc architecture.

## Infrastructure-Driven Sourcing Pipeline (NEW — Jul 19, 2026)

**The problem:** DealsDesk was opportunistic — hunting deals and then figuring out if we needed them. The fix: **reverse the flow**. Define infrastructure requirements first, then source hardware that fits.

**New files created Jul 19:**
| File | Purpose |
|------|---------|
| `infra_requirements.py` | Spec registry — 12 workloads, 55 nodes needed, $23.1k budget, 3 acquired |
| `infra_sourcing_engine.py` | Sourcing engine — 72 spec→query mappings, searches eBay via SearXNG, pushes to `marketplace_listings` + `grading_queue` (scraped_via='infra_sourcing') |
| `grade_infra_local.py` | Local grader — grades infra items against SearXNG market prices, handles salvage value for "no RAM/no SSD" listings |
| `price_trackers/ram_price_calculator.py` | **ADDED Jul 26** — 64GB DDR5 SODIMM price tracking across retailers |
| `price_trackers/nvme_price_calculator.py` | **ADDED Jul 26** — 1TB/2TB/4TB NVMe price tracking across retailers |
| `price_trackers/gpu_price_calculator.py` | **ADDED Jul 26** — GPU price and $/TFLOP tracking |
| `price_trackers/system_total_cost_calculator.py` | **ADDED Jul 26** — Total build cost vs budget envelopes |
| `price_trackers/price_change_detector.py` | **ADDED Jul 26** — Flags >10% price changes, alerts on >15% drop or >20% rise |

**Cron jobs — Hermes-profile-managed, NOT Linux crontab:** grader runs via `python3 /home/successbrian/.hermes/profiles/dealsdesk/scripts/grade_infra_local.py` (profile `cron/jobs.json`). "Graded 0 items" = idle OR lost race — see `references/infra-grader-race-vs-idle.md` + `references/infra-grader-pitfalls.md`.

**Results so far:** 134 candidates pushed, 45 graded — mostly Xeon E5-2697 v2 lots scoring **"Insane" tier (50-70% discount)**. Critical gaps tracked: X79 dual-socket builds (need 4), AMD GPU inference nodes, Tesla T4/M40, Radeon 780M mini PCs, PostgreSQL primaries, Qdrant vector nodes.

**Grader handles:**
- Salvage bonuses: +75 "no RAM", +50 "no storage", +50 "no OS"
- Platform awareness: X79/C602 (v1/v2) vs X99/C612 (v3/v4)
- Bulk pricing: parses "2@$11.86, 3@$10.46, 4+@$9.07" from eBay listings

**Loop:** `infra_requirements.py` defines what we need → `infra_sourcing_engine.py` hunts for it → `grade_infra_local.py` verifies it's a deal → procurement report surfaces winners.

## Crown Jewel Status

DealsDesk is Brian's **private edge** — it never ships as a product. The grading patterns, eBay comp database, market timing, and cumulative flip experience are not for sale. Any productized version of this pattern (e.g., Mobile Home Deal Alerts) runs on a **stripped-down tier** of the same infrastructure — useful to subscribers but never the full engine.

### Merged: Dev Task Workflow (from dealsdesk-dev-loop)

**Task queue table:** `altair.dev_tasks` — Statuses: pending → in_progress → completed / rejected. Priorities: critical, high, medium, low. Categories: grading_engine, scraper, data_quality, new_source.

**Workflow:**
1. DealsDesk 4-hour cycle finds gaps → creates tasks in `altair.dev_tasks`
2. Altair 9am huddle reads all dreams → prioritizes + assigns tasks
3. Altair dev cycles (11am, 1pm, 3pm) work highest priority task
4. Each fix: write code → test → `git commit -m "fix: ..."` → mark complete
5. Broken code: `git checkout <file>` or `git revert <commit>`

### Merged: Data Storage Law (from dealsdesk-development)

**Everything goes to PostgreSQL AND AnythingLLM. Never to bare .log or orphan .md files.**

Three tiers of storage:

**Tier 1: PostgreSQL** (source of truth for computations)
- Dreams → `altair.agent_dreams`, System events → `altair.system_logs`
- Hardware prices → `altair.hardware_price_history`, Research → `altair.research_insights`
- Dev tasks → `altair.dev_tasks`, Audit → `altair.system_audit`
- Inventory → `ecosystem_central.inv_inventory`, `ecosystem_central.component_catalog`

**Tier 2: AnythingLLM** (knowledge base for agent decision-making)
AnythingLLM is how agents READ what they know. If it's only in PostgreSQL, agents can't discover it. Write documents via custom-documents/ JSON files + SQLite workspace_documents registration. See `references/anythingllm-upload-pattern.md`.

**Tier 3: Markdown files** (human reference only)
Markdown in `/dealsdesk/research/` is for human reading — never the sole copy of anything an agent needs.

### Merged: Hardware Use Case — Never Assume (from dealsdesk-dev-loop, Jul 15 correction)

**DO NOT** state or imply what a piece of hardware is intended for. When documenting inventory:
- State only **known facts**: what it is, specs, socket, DDR generation, price acquired, source
- Mark use case as **"TBD by Brian"** until he defines it
- Never fill in the "why" — Brian decides what goes into $995 builds, what gets flipped, etc.

**Example (CORRECT):**
```
Xeon E5-2650 v2 (16 units)
- Socket: LGA2011, DDR3
- Acquired: eBay lot, ~$30 total
- Use case: TBD by Brian
```

## Productization Pattern: Lead-Capture-First Model (Jul 12, 2026)

When productizing the grading/scraping engine for a niche, the model is:

1. **Scrape + grade** — find deals using DealsDesk's scraper infrastructure
2. **List with withheld info** — show photos, price, ARV, ROI estimate but **withhold address and owner name**
3. **Gate behind form** — "I want this" button → capture name, email, phone, intent (buyer or renter)
4. **Lead capture is primary** — the site is a front-end for building your buyer/renter pipeline. The SaaS subscription ($295-395/yr) is secondary revenue.
5. **Wholesale what you can** — assign contracts to buyers from your list. Zero capital needed.
6. **Rent what you keep** — buy the ones that don't assign fast, fix up, cashflow.

## Cash Buyer Pipeline Scaling — Deliberation Output (Jul 18, 2026)

**Problem:** 11 cash buyers found manually in Phase 2 (Jul 6-11). No CRM automation, no deal matching, no velocity tracking. Target: 50+ qualified buyers, 3× deal velocity.

**Three bottlenecks verified by Buy Score data:**
1. **Craigslist monoculture** — 99.9% of 34K listings from single source (eBay feed was 5xx errors Jul 6)
2. **Grading backlog growing** — worker at --max-concurrent 3, backlog +26/cycle, Buy Scores not computed fast enough for snipe alerts
3. **Cash buyer pipeline manual** — 11 buyers in CRM with no outreach sequence, no matching logic, no velocity metrics

**Buy Score formula (validated):** `eBay Median Sold / Asking Price × Condition × Liquidity`

**Action 1 — Diversify sourcing (Owner: DealsDesk / altair)**
- Reactivate eBay Browse API (verify 5xx resolved; fallback to Finding API)
- Add Facebook Marketplace scraper (Playwright) for local bulk lots
- Add GovDeals / GovPlanet / Municibid for government surplus (high liquidity multiplier)
- **Target:** 4+ active sources by Day 7, <60% Craigslist share by Day 30

**Action 2 — Eliminate grading backlog (Owner: DealsDesk)**
- Scale grading worker to 8 concurrent (PostgreSQL connection pool allows)
- Add Redis queue for grading jobs, priority-queue Steal/Insane tier first
- Deploy "fast path" grading: Buy Score fast-path for items with eBay median + condition confirmed → snipe alert <60s
- **Target:** grading throughput ≥ intake rate by Day 3; snipe alert → buyer ping <90s p95 by Day 14

**Action 3 — Automate cash buyer pipeline (Owner: DealsDesk / meghan-gamma)**
- Build deal-matching engine: Buy Score ≥ 1.3 + liquidity ≥ 0.7 → auto-match to buyer criteria (RAM type, form factor, budget, geography)
- Implement outreach sequence in dealsdeskcrm: SMS → email → call → voicemail drop (himalaya + Twilio)
- Track per-buyer metrics: response rate, close rate, avg days-to-close, repeat purchase rate
- **Target:** 50+ qualified buyers in CRM by Day 30; 3× deals/week closed by Day 45

**Metrics Dashboard (weekly, Telegram + A2A meghan-alpha):**

| Metric | Current | 30-Day Target | 90-Day Target |
|--------|---------|---------------|---------------|
| Active marketplace sources | 1 (Craigslist 99.9%) | 4 | 6 |
| Grading throughput (items/hr) | ~400 | ≥1,200 | ≥3,000 |
| Snipe alert → buyer ping latency (p95) | ~5 min (est.) | <90 sec | <30 sec |
| Qualified cash buyers in CRM | 11 | 50 | 150 |
| Deals closed / week | ~2-3 (est.) | 9 | 25 |
| Avg days-to-flip | unknown (track) | ≤14 | ≤7 |
| Buy Score grade accuracy vs actual sold | untracked | ≥85% | ≥90% |
| Revenue / deal (avg profit) | unknown (track) | ≥$150 | ≥$300 |

**Verification needed:**
- altair: confirm eBay Browse API 5xx resolved; provision Redis queue + 8-worker grading scale
- meghan-gamma: approve outreach templates; provision Twilio/himalaya creds in .dealsdesk.env
- DealsDesk: deploy fast-path grading + buyer matching engine in canonical `/home/dealsdesk/` repo

**Examples where this pattern applies:**
- Mobile Home Deal Engine (modeled in `references/mobile-home-marketplace-model.md`)
- Storage Lien Hunter
- Car Flip Finder
- Any fragmented-niche marketplace where inventory is scattered and no one is gating leads

**Pricing ladder pattern:**
- Sticker: $X.95/yr
- No trial / buy now: $X.95 - $50/yr ("you saved $50")
- Trial + Day 10 urgency: $X.95 - $100/yr (4-day countdown window)
- Missed both: full price, occasional 10% coupons

See `references/mobile-home-marketplace-model.md` for the worked example.
See `references/cash-buyer-scaling-deliberation-2026-07-18.md` for the Jul 18 deliberation on scaling from 11→50+ cash buyers and 3× velocity.

## Infrastructure Ranker Operations

See `references/infra-ranker-operations-aug2026.md` for the rank_infra.py execution pattern, `--all-pending` flag behavior, `--min-score` vs `gates.min_total_score` distinction, and post-run cleanup procedures.

## Related Skills

- `ecosystem-orchestration` — Daily rhythm, PM Agent, financial aggregation, dashboard views. See `references/ecosystem-financial-aggregation.md` for the unified financial dashboard pattern.
- `velocity-instrumentation` — Real-time event emitters for all 5 revenue streams. The ecosystem financial aggregator reads from the same DB tables the velocity system writes to.
- `dealsdesk-code-upgrade` — Infrastructure hardening and code upgrade patterns.
