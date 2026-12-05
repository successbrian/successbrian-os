# Meghan CEO Dream Cycle

Rebuilt Jul 5, 2026. Runs during 2am-6am deepnight window Mon-Fri.

## Architecture (as of Jul 5, 2026)

**Split into mechanical + LLM layers:**

```
02:00  Mechanical dream (data gathering + recording)
03:00  Mechanical dream (data gathering + recording)
04:00  LLM-POWERED MONEY EVALUATION (deepseek-v4-pro)
05:00  Mechanical dream (report delivery)
```

**Scripts:**
- Mechanical: `/home/successbrian/.openclaw/workspace/housekeeper/meghan_ceo_dream.py`
- Wrapper: `/home/successbrian/.hermes/profiles/altair/scripts/run_meghan_ceo_dream.py`
- Money eval: `/home/successbrian/.hermes/profiles/altair/scripts/daily_flips.py`
- Agent status: `/home/successbrian/.hermes/profiles/altair/scripts/agent_status.py`

**Crons:**
- `cff048546af0` — `meghan-ceo-dream-mechanical` — runs at 2,3,5am Mon-Fri (no_agent)
- `7a2718f4df7b` — `meghan-money-evaluation` — runs at 4am Mon-Fri (LLM, deepseek-v4-pro)

## Mechanical Dream Phases (2am, 3am, 5am)

### Phase 1 — GATHER
Scan everything from the last 24 hours:
- `people_unified.people.tasks` — new leads by source_group, enrichment completions, errors by type
- `leads_db.goals_registry` — stuck goals, active goals by owner
- `leads_db.task_registry` — stale tasks (>24h in defined/in_progress)
- `ecosystem_central.marketplace_listings` — deal desk activity
- Memory files from yesterday

### Phase 2 — DIAGNOSE
- **Win/loss**: enrichment throughput vs failure rate
- **Efficiency**: stale tasks, stuck goals
- **Money velocity**: ungraded deals, enriched leads ready for outreach, high-volume lead sources
- **Intel gaps**: dead task types, missing data sources

### Phase 3 — DECIDE
Auto-resolve at 75%+ confidence. Archive dead goals. Close resolved tasks. Research projects for everything below threshold.

### Phase 4 — PLAN
Build today's priorities, research tasks to delegate to Altair via A2A.

### Phase 5 — RECORD
Write dream log to `dreams/YYYY-MM-DD_HHMM_dream.md`. Research tasks to `research_projects/`. Route to Altair via A2A at `http://100.118.196.66:18087`.

## LLM Money Evaluation (4am)

**This is the real thinking.** Runs with deepseek-v4-pro. Not arithmetic — actual reasoning.

### What it does:

1. **Reads agent statuses** from 00:30 check-in (`agent_status.py read`)
   - Who's healthy/degraded/down? What's the baseline?
   
2. **Runs daily flips** (`daily_flips.py`)
   - Queries 33K+ graded Craigslist listings for Insane/Steal hardware deals
   - Filters to Brian's wheelhouse: PCs, workstations, MacBooks, GPUs, servers
   - Sorted by profit potential (market_value - price)

3. **Checks money opportunities** from mechanical runs
   - Ungraded deals needing attention
   - Enriched leads ready for outreach (Brian authorizes)
   - High-volume lead sources worth scaling

4. **Checks revenue stream rankings**
   - 8 streams scored and ranked: Deal flipping, MLM outreach, Paid ads, Vibe coding, Affiliate, Content, Crypto, Stocks

5. **Produces unified report:**
   - 🤖 Agent status summary
   - 💰 Top 5-10 flips with prices, profit, location
   - 📊 Revenue stream health
   - 🎯 Today's money move (concrete action, not "consider")
   - ⚠️ What needs Brian's attention

### Report location:
`/home/successbrian/.hermes/profiles/altair/reports/meghan_money_YYYY-MM-DD.md`

### Consumption:
- Altair's 6:30am bus report reads this and includes it in Brian's morning brief
- Brian reads it on the bus to Crew 2

## Grading Engine Integration

The money evaluation depends on `deal_tier` data from the grading engine:

**Grading engine:** `/home/dealsdesk/grading_engine.py`
- Pattern-matches listings against real market values (eBay sold comps)
- Categories: Dell Optiplex, HP EliteDesk/ProDesk/Z-series, Lenovo ThinkCentre/ThinkStation, Apple MacBooks/iMacs/Mac Mini/Mac Pro, GPUs, servers, monitors
- Category-fallback items NEVER get Insane/Steal — capped at Good Deal
- Pattern-matched deals get `deal_flags = {"graded_by": "pattern_match"}`
- Tiers: Insane (≥40% discount), Steal (≥25%), Excellent Deal (≥20%), Good Deal (≥10%), Marginal (<10%), Non-Tech

**Key fix (Jul 5, 2026):** Old Mac Minis (2011-2015) and Mac Pros (pre-2013) were overvalued at $900. Now:
- Mac Mini with M1-M4 or 2018+ → $350-900
- Mac Mini older → $50-150
- Mac Pro 2013+ (trashcan/cylinder) → $400-2000
- Mac Pro older → $100-300

**`daily_flips.py`** queries only pattern-matched Insane/Steal, filters out boxes, domains, vehicles, jewelry. Price range $30-$2000.

## Confidence Thresholds

- **75%**: Meghan's auto-resolve threshold
- Below 75%: creates research project → delegates to Altair

## A2A Integration

Meghan sends research tasks to Altair via JSON-RPC 2.0:
```json
{
  "method": "message/send",
  "params": {
    "sender": "meghan-alpha",
    "recipient": "altair",
    "message_type": "research_task",
    "content": {
      "topic": "...", "question": "...", "priority": "high/medium/low"
    }
  }
}
```

## Money Opportunities Table

`altair.meghan_money_opportunities` — records every money-relevant finding:
- `deal_grading` — ungraded deals = untapped revenue
- `enriched_leads_ready` — leads with verified emails, awaiting Brian's outreach authorization
- `high_volume_source` — lead sources producing 50+ leads/day worth scaling
