# SBOS Night Architecture — August 1, 2026

## New Subsystems Built

### Build Tracking (dealsdesk schema)
- `builds` — 12 builds with priority, status, motherboard, cpu, ram_goal, estimated_cost
- `build_items` — 68 components with item_status (needed/priced/ordered/in_hand/installed)
- `build_workloads` — 32 workloads mapped to builds with status (planned/deployed/migrated/retired)
- `build_templates` — 4 BOM templates for reusable build configs
- `build_decisions` — audit trail of build decisions
- `platform_comparison` — cost-per-core analysis (X79 $17/core vs EPYC $37/core)
- `score_all_builds()` — ranks builds by strategic value × readiness × budget fit

### Financial (dealsdesk schema)
- `accounts` — 17 accounts (checking, reserve, 10 revenue streams, 5 expense categories)
- `transaction_journals` — double-entry journal with type (income/expense/transfer)
- `transactions` — individual legs with sign convention (positive=debit, negative=credit)
- `stream_revenue` — per-month per-stream P&L with computed net_profit
- `budgets` — monthly budget tracking with period_start/end
- `ecosystem_budget` — global $1,600/month pool, spent tracking
- `cashflow` view — running balance

### Verification Pipeline (dealsdesk schema)
- `fraud_check` view — multi-layer outlier detection with ROI calculation
- `daily_verification_queue` — ranked by priority_score, with tier system
- Three tiers: FREE FIRST (Penny/SearXNG, $0) → GEMINI (limited credits) → PENNY MONITOR (daily, $0)
- `get_verification_batch(N)` — marks items as 'verifying', returns top N
- `record_verification()` — stores result, updates quota, logs to verification_chain
- `get_penny_preverify_batch(N)` — free tier pre-verification via SearXNG
- `record_penny_result()` — stores free tier findings or escalates to Gemini
- `penny_monitor_queue` — daily re-check of verified listings for live/die
- Verified items drop out of queue forever — no re-verification

### Price Intelligence
- `price_reference` — 27 Gemini-verified prices with min/max/avg, source, fetched_at
- Dual-track: `ebay_asking_*` (active listings) + `ebay_sold_*` (completed sales)
- `price_quality` badge: SOLD(14), ASK(23), est, NEEDS GEMINI
- Cross-reference conflict detection between different Gemini sessions
- Resolution workflow: detect conflict → Gemini re-price → update → log in verification_chain

### Content Engine
- `content_pipeline` — 8 ideas seeded, blog/video workflow tracking
- `seo_keywords` — 10 keywords tracked with search volume
- `competitor_tracker` — 6 YouTube channels
- `video_ideas` — 7 topics linked to flips and builds
- `seo_blogs` schema — 65 consolidated blogs on Hostinger Cloud Starter, 15K+ traffic target, December WordPress migration

### SEO Blog Database (New — Aug 2026)
- Schema: `seo_blogs` on `ecosystem_central`
- 65 active blogs (120 ideas → 55 consolidated into comprehensive guides)
- Traffic targets: 15K+ monthly visits per blog, 50K+ long-term goal
- Hostinger Cloud Starter → own WordPress server in December
- Publish queue: every 5 days starting Aug 1
- Top blog: Chip and Platform Selection for AI Inference 2026 (16K/mo)

## Key Pitfalls Discovered

1. **Test data contamination**: DealsDesk left test data in price_reference (186 rows) and storage_sourcing_tiers. $18 NVMe price was test data. Purge pattern: DELETE WHERE fetched_at < NOW() - INTERVAL 'X days' OR source IS NULL.

2. **Gemini self-conflict**: Same Gemini Pro model gave swapped prices for E5-2650 v2 ($10 vs $27.72) and E5-2680 v4 ($27.72 vs $10). Resolution: cross-reference all new Gemini prices against existing price_reference, flag discrepancies >25%.

3. **NULL in WHERE clauses**: `ebay_sold_count < 3` silently drops NULL rows. Always use COALESCE(col, 0) when comparing nullable columns.

4. **Scraper URL capture**: Craigslist scraper wasn't saving source_url — 19 of 57 flips had no URL. Fixed by DealsDesk. Without URLs, Gemini can't verify.

5. **Scraper title garbling**: City names prepended to component names ("Dallas Clean Pc Priced Cheap And Ready"). Prevents accurate Gemini pricing. DealsDesk working on title parsing.

6. **Outreach approval gate**: Brian Lathe personally approves ALL outreach sends. Never tell DealsDesk or any agent to send emails/contact suppliers. Build drafts only, flag for Brian review. This is a hard rule — Altair got corrected on it Aug 1.

7. **Supplier inventory must be automated**: Manual copy-paste of supplier listings doesn't scale. Core 4 Solutions has 18.7K items, wheelerdealerinc has 42K. Pattern: `dealsdesk.supplier_inventory` table with cron scraper, auto-populates price_reference on new lows. Track first_seen, last_seen, price changes, active status.

8. **n8n v2.x workflow import**: Direct DB insert requires 3 tables (workflow_entity, workflow_history, shared_workflow). Webhooks won't register without workflow_history and shared_workflow entries. Must restart n8n after DB insert for webhook registration.

## 10 Income Streams (Reorganized)
BUILD-TO-SELL: Gaming Builds, AI Appliances, Office/Home Systems
MOVE MERCHANDISE: Hardware Flipping, Pallet Flipping, Component Sales
CONTENT & SERVICES: Social Media, Affiliate Sales, Consulting, Courses

## Database Schema
All DealsDesk tables consolidated to `dealsdesk` schema in ecosystem_central.
Remaining tables in public schema with mixed ownership need migration.

## No-MD Rule
All knowledge goes to AnythingLLM workspaces or database tables. No markdown trackers.
Workspace 9 (Hardware Fleet) for build specs and pricing research.
Workspace 8 (Agent Ecosystem) for architecture decisions.