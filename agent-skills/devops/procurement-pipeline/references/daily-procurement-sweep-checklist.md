# Daily Procurement Sweep — Checklist

Operational runbook for running the full daily hardware procurement analysis. Use this sequence to ensure no step is missed. Each item notes the source and what to record.

## Pre-Flight
- [ ] Check Brian's schedule: `bash /home/agents/workspace/scripts/check_brian_schedule.sh now`
- [ ] Note: PSQL auth for `price_check.py` requires K11-Alpha DB creds (successbrian/100.118.53.47) — fails from cron without proper env. Use local PG connection instead.

## Step 1: Live Prices from Manufacturer Sites (browser_navigate)
- [ ] **GMKtec**: Navigate to `https://www.gmktec.com/collections/mini-pc` — find K12, K8 Plus, siblings. Check "Sale price" (strikethrough Regular price). Note BUY 2/5 bulk discounts. Verify banner status ("Price increase coming soon"). **⚠️ Direct product URLs may 404 — use collection page.**
- [ ] **Firebat**: Navigate to `https://firebatpc.com` — search MN56, check stock status and pricing. **⚠️ Product line pages may 404 if discontinued.**
- [ ] **Newegg**: Direct product URLs or DB queries only. **⚠️ Newegg search NOT accessible via browser tools.**

## Step 2: DB Price Data (psql to ecosystem_central)
- [ ] Query `public.price_reference` for current prices + `last_checked` freshness (flag if >30 days stale)
- [ ] Query `public.sourcing_price_history` for DDR5/NVMe BIN floors (order by `last_checked DESC`)
- [ ] Query `public.price_history` for recent transactions (order by `checked_at DESC`)
- [ ] Query `public.marketplace_listings` for active listings (auto-synced via scraper_targets)
- [ ] Query `public.procurement_targets` + `public.scraper_targets` for active needs

## Step 3: Run Analysis Scripts (terminal)
- [ ] `python3 /home/successbrian/scripts/procurement_sync.py` — sync procurement targets + scrapers (0 new = clean)
- [ ] `python3 /home/dealsdesk/scripts/breakpoint_engine.py` — full-system tier costs + crossovers
- [ ] `python3 /home/dealsdesk/scripts/mini_pc_tracker.py` — mini PC scrape cycle (may return 0 if in cycle)
- [ ] `python3 /home/successbrian/scripts/price_check.py "QUERY"` — single component lookup (⚠️ may fail if K11-Alpha DB creds missing from cron env)

## Step 4: eBay Access Check
- [ ] eBay browser_navigate typically BLOCKED (bot detection) — do NOT attempt for individual listings
- [ ] eBay sidebar data already in DB from Deal Desk scrapers — query `public.sourcing_price_history` instead
- [ ] If eBay was working recently, note rate-limit risk: spread queries 2-3s apart, exponential backoff on 429

## Step 5: Scenario Calculations
Using live prices from Steps 1-2:
- [ ] **Wave 1**: 2× K12 @ target $1,100/pair → 2 × barebone + BUY2 discount vs budget
- [ ] **Wave 2**: 2× K12 @ target $250/machine → per-machine floor vs target
- [ ] **FIREBAT MN56 @ target**: Current status + pricing vs target (check discontinued!)
- [ ] **Combined 6-machine**: 6× barebone + 6× RAM + 6× NVMe → total floor cost
- [ ] **Alternative (K8 Plus)**: 6× K8 Plus 8845HS barebone @ $399.99 — verify OCuLink before recommending

## Step 6: Price History Analysis (from reference docs)
- [ ] Read most recent 2-3 files in `procurement-pipeline/references/k12-firebat-ddr5-pricing-*.md`
- [ ] Track trajectory: K12 barebone price changes, DDR5 SODIMM floor trend, MN56 status changes
- [ ] Identify buying windows: K12 = BUY NOW when banner active >2 weeks (K11 +39% precedent)
- [ ] Identify dead targets: products with 404 sites, prices above target by >50%, vaporware items

## Step 7: Compile Report
Report to Brian (concise, numbers first):
1. Current prices for each target item (with source + date)
2. Target vs actual verdict per item (✅ UNDER / ❌ INFEASIBLE / ❌ DEAD)
3. Scenario results table
4. 2-3 actionable recommendations (BUY NOW / HOLD / DROP)
5. DB staleness alerts
6. Any e-commerce access issues

## Step 8: Write-Backs (SBOS)
- [ ] Daily note → `memory/YYYY-MM-DD.md`
- [ ] Second brain → `public.second_brain` INSERT (topic, category, content, confidence, source, verification, expires_at, tags)
- [ ] Agent dreams → `public.agent_dreams` INSERT (agent, category, title, content, key_findings)
- [ ] Knowledge bridge → `public.knowledge_bridge` INSERT (source_agent='altair', target_agent='all', message, urgency)
- [ ] Intake task → `python3 /home/agents/workspace/scripts/altair_intake.py all --title "..." --note "..." --priority --initiative --worker`

## Known Access Issues (Sep 2026)
| Platform | Status | Workaround |
|----------|--------|------------|
| GMKtec | ✅ Live via browser_navigate | Use /collections/mini-pc, not direct product URLs |
| Firebat | ⚠️ MN56 discontinued (404) | Check stock before recommending |
| eBay | ❌ Bot detection | Use DB sourcing_price_history instead |
| Amazon | ❌ Bot detection in cron (no proxy) | Use manufacturer sites + DB |
| Newegg | ⚠️ Limited browser access | Direct product URLs or DB only |
| web_search | ❌ Garbage for hardware | NEVER use for hardware pricing |
| price_check.py | ⚠️ Auth fails from cron | Use local PG connection instead |
