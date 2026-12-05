---
name: dealsdesk-velocity-metrics
description: Deal flow velocity instrumentation for DealsDesk - measure deals/week, Buy Score pass rate, days-to-flip, profit/deal, buyer absorption capacity
category: devops
tags: [dealsdesk, velocity, metrics, arbitrage, grading, monetization]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Deal Flow Velocity Instrumentation for DealsDesk

## Current State (July 2026) — UPDATED from Task 8 Deliberation
- **90+ cron jobs** running in dealsdesk profile (K11-Alpha)
- **Buy Score formula LOCKED in production**: `eBay Median Sold / Asking Price × Condition × Liquidity` (deal_calculator.py)
- **Budget modifier (Jul 25):** Buy Score is adjusted by working capital utilization — 0.85x when price > 50% WC, 0.70x when > 80%. High-cost deals score lower, affecting pass rate and velocity metrics. See `references/ecosystem-integration-points.md` in the dealsdesk-ecosystem skill for full integration details.
- **deal_pipeline wired (Jul 25):** `push_graded_deal_to_pipeline()` in `dealsdesk_agent.py` now inserts qualified deals into `deal_pipeline` after `save_deal()`. Velocity metrics should track pipeline flow (deals entering pipeline vs. deals acquired). See `references/dealsdesk-pipeline-wiring.md` in the dealsdesk-ecosystem skill for the wiring pattern.
- **eBay Browse API production key ACTIVE** — DealsDesk is price authority
- **11 cash buyers found** (Phase 2, 10hrs/8 blocks) — **ALL UNGRADED**, absorption capacity COMPLETELY UNKNOWN
- **25/25 NULL prices resolved**, legal foundation in place
- **Infrastructure**: K11-Alpha (4x RTX 3060 12GB, 92GB RAM, 40GB free, 16 threads) — sufficient for Playwright fleet + grading
- **DealsDesk Live State** (Jul 13): 34,259 total listings, 33,324 evaluated (96.7%), 935 pending (2.7%)
- **⚠️ GRADING BACKLOG GROWING**: Grading worker at 3 concurrent, backlog INCREASING +26/cycle — grading NOT keeping pace with intake
- **Source Mix Risk**: 99.9% Craigslist (34,226), eBay feed erroring (5xx) as of Jul 6, only 26 eBay listings

## Critical Gap: ZERO Velocity Metrics — CONFIRMED BY ALL 6 AGENTS
All of these are currently UNKNOWN (Task 8 consensus — Altair, DealsDesk, Meghan-Gamma, Meghan-Assist-1, Meghan-Assist-2, Oliabo-Lead):
- Deals/week entering pipeline
- Buy Score pass rate (% graded deals passing threshold)
- Days-to-flip (acquisition → sale)
- Profit/deal (net after fees, shipping, fees)
- Cash buyer absorption capacity (11 buyers ungraded)
- Buy Score distribution across graded inventory

## Task 8 Consensus & Resolution Path
**CONSENSUS**: All 6 agents agree **deal flow velocity measurement is the #1 gap**. Infrastructure (Altair), grading (DealsDesk), revenue targets (Gamma), attribution (Assist-1), tracking (Assist-2), and lead strategy (Oliabo) all require **instrumented pipeline metrics** before scaling decisions.

**DISAGREEMENT**: Altair pushes infra-first (scraper fleet); DealsDesk demands grade-first (no ungraded inventory); Gamma kills non-revenue infra.

**RESOLUTION PATH (AGREED)**: Instrument existing pipeline for 2 weeks → measure velocity → then scale infra to match grade throughput.

**VERIFICATION CHECKLIST (from deliberation — ALL UNCHECKED)**:
- [ ] DealsDesk: Export Buy Score distribution for last 30 days of graded inventory
- [ ] DealsDesk: Report current deals/week entering pipeline, % passing grade threshold
- [ ] Real Estate Lead: Report cash buyer capacity (max deals/month per buyer, preferred markets)
- [ ] Altair: Provision Playwright scraper fleet on K11-Alpha (test 5 parallel city agents)
- [ ] Oliabo-Lead: Implement source tagging on all city agent outputs → DealsDesk ingestion
- [ ] Meghan-Assist-2: Build deal velocity dashboard (deals/week, grade pass rate, days-to-flip, profit/deal)
- [ ] Meghan-Gamma: Set 30-day velocity target for Dream Cycle based on baseline
- [ ] All: Tag verification needs in tasks.json for next Saturday deliberation

## Budget-Aware Velocity Tracking (Jul 25, 2026)

DealsDesk now factors budget constraints into deal grading. Velocity metrics must account for budget-aware tier adjustments and the financial feedback loop:

- **Budget modifier affects Buy Score** — 0.85x when price > 50% WC, 0.70x when > 80% WC. This means Buy Score pass rate and velocity metrics will shift as budget utilization changes. Track both raw and budget-adjusted scores.
- **Tier downgrade affects pipeline** — Deals that exceed working capital get downgraded (Insane→Steal, Steal→Good). This means the "pass rate" metric depends on which tier threshold you're measuring against.
- **Budget utilization should be a velocity dimension** — Track `budget_utilization_pct` alongside existing metrics. When WC exceeds 80%, expect pass rates to drop as the budget modifier kicks in.
- **Financial feedback loop active** — `settle_deal_sale()` records flip revenue, `reinvest_profit()` routes 40% to growth_upgrades, `can_fund_upgrade()` gates upgrade funding. See `dealsdesk-ecosystem` skill for the full financial feedback loop pattern.

### Updated Velocity Schema — Budget Fields

Add these columns to `dealsdesk_velocity_metrics`:
```sql
ALTER TABLE dealsdesk_velocity_metrics ADD COLUMN IF NOT EXISTS budget_utilization_pct DECIMAL(5,2);
ALTER TABLE dealsdesk_velocity_metrics ADD COLUMN IF NOT EXISTS wc_effective BOOLEAN DEFAULT false;
ALTER TABLE dealsdesk_velocity_metrics ADD COLUMN IF NOT EXISTS tier_downgrades INTEGER DEFAULT 0;
```

See `references/ecosystem-integration-points.md` in the dealsdesk-ecosystem skill for full integration details.

### 1. Database Schema Additions
```sql
-- Velocity metrics table
CREATE TABLE IF NOT EXISTS dealsdesk_velocity_metrics (
    id SERIAL PRIMARY KEY,
    week_start DATE NOT NULL,
    deals_entered INTEGER DEFAULT 0,
    deals_graded INTEGER DEFAULT 0,
    buy_score_pass_count INTEGER DEFAULT 0,
    buy_score_pass_rate DECIMAL(5,2),
    avg_days_to_flip DECIMAL(5,1),
    avg_profit_per_deal DECIMAL(10,2),
    total_profit DECIMAL(12,2),
    cash_buyers_active INTEGER DEFAULT 0,
    cash_buyer_absorption_rate DECIMAL(5,2),
    created_at TIMESTAMP DEFAULT NOW()
);

-- Deal lifecycle tracking
ALTER TABLE marketplace_listings ADD COLUMN IF NOT EXISTS graded_at TIMESTAMP;
ALTER TABLE marketplace_listings ADD COLUMN IF NOT EXISTS buy_score DECIMAL(5,2);
ALTER TABLE marketplace_listings ADD COLUMN IF NOT EXISTS buy_score_tier VARCHAR(20);
ALTER TABLE marketplace_listings ADD COLUMN IF NOT EXISTS acquired_at TIMESTAMP;
ALTER TABLE marketplace_listings ADD COLUMN IF NOT EXISTS sold_at TIMESTAMP;
ALTER TABLE marketplace_listings ADD COLUMN IF NOT EXISTS sale_price DECIMAL(10,2);
ALTER TABLE marketplace_listings ADD COLUMN IF NOT EXISTS net_profit DECIMAL(10,2);
ALTER TABLE marketplace_listings ADD COLUMN IF NOT EXISTS days_to_flip INTEGER;

-- Buyer absorption tracking
CREATE TABLE IF NOT EXISTS dealsdesk_buyer_absorption (
    id SERIAL PRIMARY KEY,
    buyer_id INTEGER REFERENCES cash_buyers(id),
    week_start DATE NOT NULL,
    deals_offered INTEGER DEFAULT 0,
    deals_accepted INTEGER DEFAULT 0,
    deals_closed INTEGER DEFAULT 0,
    total_volume DECIMAL(12,2) DEFAULT 0,
    avg_days_to_close DECIMAL(5,1),
    created_at TIMESTAMP DEFAULT NOW()
);
```

### 2. Velocity Tracker Script (`velocity_tracker.py`)
```python
#!/usr/bin/env python3
"""Deal flow velocity metrics collector - runs weekly"""
import psycopg2
from datetime import datetime, timedelta
import json

DB_CONFIG = {
    'host': '100.118.53.47',
    'dbname': 'ecosystem_central',
    'user': 'memory_writer',
    'password': 'Mem0ry_Wr1t3!2026'
}

def get_week_start(date=None):
    d = date or datetime.now().date()
    return d - timedelta(days=d.weekday())

def collect_velocity_metrics():
    week_start = get_week_start()
    conn = psycopg2.connect(**DB_CONFIG)
    cur = conn.cursor()
    
    # Deals entered this week
    cur.execute("""
        SELECT COUNT(*) FROM marketplace_listings 
        WHERE created_at >= %s AND created_at < %s
    """, (week_start, week_start + timedelta(days=7)))
    deals_entered = cur.fetchone()[0]
    
    # Deals graded this week
    cur.execute("""
        SELECT COUNT(*) FROM marketplace_listings 
        WHERE graded_at >= %s AND graded_at < %s
    """, (week_start, week_start + timedelta(days=7)))
    deals_graded = cur.fetchone()[0]
    
    # Buy Score pass rate (score > 1.0 = pass)
    cur.execute("""
        SELECT COUNT(*) FILTER (WHERE buy_score > 1.0) as pass_count,
               COUNT(*) as total_graded
        FROM marketplace_listings 
        WHERE graded_at >= %s AND graded_at < %s
    """, (week_start, week_start + timedelta(days=7)))
    pass_count, total_graded = cur.fetchone()
    pass_rate = (pass_count / total_graded * 100) if total_graded > 0 else 0
    
    # Days-to-flip for closed deals this week
    cur.execute("""
        SELECT AVG(days_to_flip) FROM marketplace_listings 
        WHERE sold_at >= %s AND sold_at < %s AND days_to_flip IS NOT NULL
    """, (week_start, week_start + timedelta(days=7)))
    avg_days_to_flip = cur.fetchone()[0] or 0
    
    # Profit per deal
    cur.execute("""
        SELECT AVG(net_profit), SUM(net_profit) FROM marketplace_listings 
        WHERE sold_at >= %s AND sold_at < %s AND net_profit IS NOT NULL
    """, (week_start, week_start + timedelta(days=7)))
    avg_profit, total_profit = cur.fetchone()
    avg_profit = avg_profit or 0
    total_profit = total_profit or 0
    
    # Cash buyer absorption
    cur.execute("""
        SELECT COUNT(DISTINCT buyer_id) FROM flip_sales 
        WHERE sale_date >= %s AND sale_date < %s
    """, (week_start, week_start + timedelta(days=7)))
    active_buyers = cur.fetchone()[0]
    
    cur.execute("""
        SELECT COUNT(*) FROM flip_sales 
        WHERE sale_date >= %s AND sale_date < %s
    """, (week_start, week_start + timedelta(days=7)))
    deals_closed = cur.fetchone()[0]
    
    absorption_rate = (deals_closed / active_buyers * 100) if active_buyers > 0 else 0
    
    # Insert metrics
    cur.execute("""
        INSERT INTO dealsdesk_velocity_metrics 
        (week_start, deals_entered, deals_graded, buy_score_pass_count, 
         buy_score_pass_rate, avg_days_to_flip, avg_profit_per_deal, 
         total_profit, cash_buyers_active, cash_buyer_absorption_rate)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT (week_start) DO UPDATE SET
            deals_entered = EXCLUDED.deals_entered,
            deals_graded = EXCLUDED.deals_graded,
            buy_score_pass_count = EXCLUDED.buy_score_pass_count,
            buy_score_pass_rate = EXCLUDED.buy_score_pass_rate,
            avg_days_to_flip = EXCLUDED.avg_days_to_flip,
            avg_profit_per_deal = EXCLUDED.avg_profit_per_deal,
            total_profit = EXCLUDED.total_profit,
            cash_buyers_active = EXCLUDED.cash_buyers_active,
            cash_buyer_absorption_rate = EXCLUDED.cash_buyer_absorption_rate
    """, (week_start, deals_entered, deals_graded, pass_count, pass_rate,
          avg_days_to_flip, avg_profit, total_profit, active_buyers, absorption_rate))
    
    conn.commit()
    cur.close()
    conn.close()
    
    return {
        'week_start': str(week_start),
        'deals_entered': deals_entered,
        'deals_graded': deals_graded,
        'buy_score_pass_rate': round(pass_rate, 2),
        'avg_days_to_flip': round(avg_days_to_flip, 1),
        'avg_profit_per_deal': round(avg_profit, 2),
        'total_profit': round(total_profit, 2),
        'active_buyers': active_buyers,
        'absorption_rate': round(absorption_rate, 2)
    }

if __name__ == '__main__':
    metrics = collect_velocity_metrics()
    print(json.dumps(metrics, indent=2))
```

### 3. Cron Integration
Add to dealsdesk cron jobs:
```json
{
  "name": "dealsdesk-velocity-weekly",
  "prompt": "Run velocity metrics collection: python3 /home/successbrian/.hermes/profiles/dealsdesk/scripts/velocity_tracker.py",
  "schedule": {"kind": "cron", "expr": "0 14 * * 1"},  // Monday 2PM
  "script": "velocity_tracker.py",
  "no_agent": true
}
```

### 4. Integration Points
- **Grading worker**: Update `graded_at`, `buy_score`, `buy_score_tier` on grade completion
- **Acquisition**: Set `acquired_at` when deal moves to purchased
- **Flip completion**: Set `sold_at`, `sale_price`, `net_profit`, `days_to_flip` on sale
- **Buyer tracking**: Link `flip_sales` to `cash_buyers` table for absorption metrics

## Verification Commands
```bash
# Test velocity tracker
python3 /home/successbrian/.hermes/profiles/dealsdesk/scripts/velocity_tracker.py

# Check metrics table
psql -h 100.118.53.47 -U memory_writer -d ecosystem_central -c "SELECT * FROM dealsdesk_velocity_metrics ORDER BY week_start DESC LIMIT 5;"
```

## Success Criteria (Week 1 Target)
- [ ] `deals_entered` > 0 (pipeline flowing)
- [ ] `buy_score_pass_rate` > 20% (grading selectivity)
- [ ] `avg_days_to_flip` < 14 (velocity target)
- [ ] `avg_profit_per_deal` > $50 (profitability floor)
- [ ] `absorption_rate` > 50% (buyer capacity validation)
- [ ] 11 cash buyers graded and ranked by capacity

---

## Task 9: Revenue Ops Architecture Consolidation (Jul 18, 2026)

### Consolidated 4-Role Architecture (Gamma-Decreed)

| Role | Owner | Lane | Handoff |
|------|-------|------|---------|
| **Gamma (Strategy/Portfolio)** | Meghan-Gamma | Owns 5 revenue stream priorities, quarterly targets, procurement approval | Sets stream priority; approves outreach templates; provisions Twilio/himalaya creds |
| **Assist-1 (Vertical Revenue Execution)** | Meghan-Assist-1 | Cash buyer matching engine, multi-channel outreach (SMS→email→call→voicemail), deal attribution tagging | Consumes `dealsdesk:graded` Redis events (Buy Score≥1.3 + liquidity≥0.7) → matches buyers → executes outreach |
| **Assist-2 (Velocity Instrumentation + Did-It-Work)** | Meghan-Assist-2 | Owns velocity schema (`deals_entered`, `buy_score_pass_rate`, `days_to_flip`, `profit/deal`, `absorption_rate`), dashboard, weekly attribution report to Gamma | Consumes `dealsdesk:graded` events for counters; owns attribution tags on EVERY deal: `source_channel`, `acquisition_agent`, `buyer_match_agent`, `revenue_stream(1-5)`, `profit` |
| **DealsDesk (Price Authority ONLY)** | DealsDesk | Grading engine, Buy Score formula, marketplace ingestion, snipe alerts, Redis graded events | Emits `{listing_id, buy_score, tier, graded_at, source}` to `dealsdesk:graded` channel; owns canonical price verification |

### Role Drift Frozen
- **Assist-1**: Was defined as content/funnel ops in `agent_personas.py` — **NOW vertical revenue execution** (buyer matching/outreach/attribution)
- **Assist-2**: Was analytics/verification — **NOW velocity instrumentation owner** (schema/dashboard/Did-It-Work)
- **DealsDesk**: Was marketplace/grading/arbitrage/cash-buyers — **NOW price authority ONLY** (grading/Buy Score/ingestion/snipe)

### Critical Dependency Chain
```
DealsDesk instrumentation (Task 8) → Redis graded events → Assist-2 velocity dashboard → Assist-1 attribution pipeline → Gamma weekly report
```
**Current block**: Task 8 unimplemented → Assist-2 has ZERO data → Assist-1 attribution blocked → Gamma gets no velocity baseline for Dream Cycle.

### 5 Revenue Streams Requiring Attribution Tags
1. `real-estate-lead` (tax liens, mobile homes, cash buyers)
2. `dealsdesk-arbitrage` (hardware flips, $995 AI node supply chain)
3. `content/blog` (Medium→Substack→WordPress funnel)
4. `affiliate` (MunchEye/WarriorPlus/JVZoo launches)
5. `agent-services` (group coaching, Systeme.io funnels)

### Integration Requirements (This Week)
1. **Deploy Task 8 velocity schema + `velocity_tracker.py` cron (Mon 2PM)** — unblocks Assist-2
2. **DealsDesk emits graded events to Redis `dealsdesk:graded`** with `{listing_id, buy_score, tier, graded_at, source}`
3. **Assist-1 builds deal-matching engine + outreach sequence** in `dealsdeskcrm` using himalaya+Twilio; target 50 qualified buyers Day 30
4. **Assist-2 owns attribution tags on EVERY deal** — weekly dashboard to Gamma
5. **Gamma approves outreach templates, provisions Twilio/himalaya creds in `.dealsdesk.env`, sets stream priority quarterly**

### Related Task 9 Deliberation Files
- `saturday-deliberation/references/task-009-revenue-ops-architecture-deliberation-jul18.md` (Gamma position)
- `saturday-deliberation/references/task-009-meghan-assist1-vertical-revenue-deliberation-jul18.md` (Assist-1 position)
- `dealsdesk-ecosystem/references/cash-buyer-scaling-deliberation-2026-07-18.md` (DealsDesk position)