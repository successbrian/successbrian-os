# Pricing Discipline & Schema Rules (Aug 1, 2026)

## Pricing Hygiene — Brian Enforcement

**Every price requires source + date. Untagged prices are TEST DATA. Delete them.**

### Rules
1. Query `dealsdesk.price_reference` before proposing any price — check `source` and `fetched_at`
2. If no verified price exists, tag it clearly: "(unverified, {source})"
3. Store new prices with source tag and today's date
4. Gemini Pro prices are market references, not verified — treat accordingly; over time the table builds trust per source
5. Cross-reference BIN prices against sold comps — BINs are often inflated

### Known-bad example
PicClick BIN search returned 32GB DDR4 UDIMM at $149/stick. Gemini Pro sold avg was $50. Real market is between. Without cross-referencing, SBOS/Lyra build would have been mispriced by $400.

### Test data purge (Aug 1)
345 rows across 12 tables deleted — all un-dated, un-sourced. Tables: `price_reference`, `storage_sourcing_tiers`, `sourcing_price_history`, `price_tracking`, `price_alerts`, `price_snapshot_log`, `price_history`, `alibaba_price_history`, `procurement_price_alerts`, `platform_price_history`, `component_market_pricing`, `pricing_intelligence`.

### Verified price table
`dealsdesk.price_reference` — category, component_name, specification, condition, avg_price, min_price, max_price, source, fetched_at. 28 prices seeded Aug 1 all tagged "Gemini Pro".

## Schema Organization

**All DealsDesk tables live in `dealsdesk` schema** in `ecosystem_central`. Not `public`. Query as `altair` user.

16 tables in `dealsdesk` as of Aug 1:
- **Build/MRP**: builds, build_items, build_decisions, build_workloads, price_reference, ecosystem_budget
- **Content**: content_pipeline, seo_keywords, competitor_tracker, video_ideas, content_calendar  
- **Infrastructure**: daily_deal_metrics, knowledge_entries, ram_price_trends, seller_listing_history, seller_metrics

## Build Tracking Rules

### Individual builds, not groups
X79 Boards were originally tracked as "X79 Boards (4x)" — one build with 4x quantities. Brian corrected: each board is its own build (X79 Board #1-4). Same BOM, individual tracking.

### Column naming
- `estimated_cost` NOT `total_budget` — it's what the build costs, not a budget allocation
- Budget is one pool in `ecosystem_budget` — $1,600/month across ALL builds
- Priority 1 builds get funded first from the shared pool

### Workloads = separate table
`build_workloads` — one row per workload per build. Not a CSV column on builds. Enables queries like "which builds run Penny?" or "who handles AnythingLLM?"

## 10 Income Streams (Reorganized Aug 2026)

Grouped for clarity:

**BUILD-TO-SELL:** 1. Gaming Builds, 2. AI Appliances, 3. Office/Home Systems
**MOVE MERCHANDISE:** 4. Hardware Flipping, 5. Pallet Flipping, 6. Component Sales
**CONTENT & SERVICES:** 7. Social Media Monetization, 8. Affiliate Sales, 9. Consulting, 10. Courses

## Double-Entry Financial System

Built Aug 1 based on Firefly III patterns:
- `dealsdesk.accounts` — 17 accounts (checking, reserve, 10 revenue, 5 expense)
- `dealsdesk.transaction_journals` — type (income/expense/transfer), date, description
- `dealsdesk.transactions` — account_id, amount (positive=debit, negative=credit), sum per journal must be 0
- `dealsdesk.stream_revenue` — per-stream monthly P&L with computed net_profit
- `dealsdesk.cashflow` — view joining journals + transactions + accounts

## Markdown File Ban

Brian directive: "stop using md files. build your knowledge into anythingllm and databases." All research, specs, tracking goes into databases or AnythingLLM workspaces. If you create a .md file, delete it immediately.
