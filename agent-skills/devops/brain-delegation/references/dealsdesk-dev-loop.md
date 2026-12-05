# DealsDesk Continuous Improvement Loop

## Architecture

Three agents work together continuously to improve the DealsDesk grading and deal-finding system:

```
EVERY 4 HOURS — DealsDesk finds problems
  → cycle_improve.py analyzes grading gaps, false positives, missing sources
  → Creates dev tasks in altair.dev_tasks table
  → Categories: grading_engine, data_quality, scraper, ui

5x/DAY (8am-4pm Mon-Fri) — Altair writes code
  → altair-dev-cycle cron (LLM-powered, deepseek-v4-pro)
  → Picks highest priority task from altair.dev_tasks
  → Reads relevant file, writes fix, tests it
  → git commit with clear message
  → Marks task complete

4am — Meghan evaluates money
  → Reads daily flips (budget + big sections)
  → Revenue streams, money move
  → Reports to Brian via Telegram
```

## Dev Task Schema

Table: `altair.dev_tasks` in `llm_trainer`

| Column | Purpose |
|--------|---------|
| created_by | Which agent created the task (dealsdesk, meghan, altair) |
| assigned_to | Which agent should work it (usually altair) |
| priority | low/medium/high/critical |
| category | grading_engine, data_quality, scraper, ui |
| title | One-line description |
| description | What's wrong, why it matters |
| suggested_fix | What to do about it |
| evidence | Data showing why this matters (query results) |
| impact_estimate | "Would grade 500 more listings/day" |
| code_changed | What file was modified (filled on completion) |

## Task Lifecycle

```
pending → in_progress → completed
                ↓
            (can't fix) → pending (with notes on what was tried)
```

Duplicate detection: tasks with same title that are pending/in_progress are NOT recreated.

## Git Version Control

All DealsDesk code lives in `/home/dealsdesk/.git`. Every Altair dev cycle commits after successful changes:

```bash
cd /home/dealsdesk && git add -A && git commit -m "fix: <description>"
git tag v1.1  # for known-good states
```

Revert safety:
```bash
git checkout grading_engine.py     # revert one file
git revert <commit>                # undo specific change
git checkout v1.0                  # back to known-good
```

## Key Files

- `/home/dealsdesk/grading_engine.py` — MARKET_VALUES patterns, tier computation, exclusions
- `/home/dealsdesk/cycle_improve.py` — task-creating cycle (runs every 4 hours)
- `/home/dealsdesk/searxng_scraper.py` — Craigslist scraper
- `/home/agents/workspace/daily_flips.py` — flip reporting (budget + big sections)

## Grading Engine Architecture

### Pattern Matching (5.8% rate, target 20%+)
- `MARKET_VALUES` list: regex patterns → real market values from eBay sold comps
- Exclusion patterns at TOP of list: adapter, charger, box only, empty box, looking to buy → mv=0 (non-tech)
- Category fallback: items that don't match any pattern get `price * 1.2-1.4` as market value
- **Category fallback items NEVER get Insane/Steal tier** — capped at Good Deal max

### Tier Thresholds
- Insane: discount ≥ 40%
- Steal: discount ≥ 25%
- Excellent Deal: discount ≥ 20%
- Good Deal: discount ≥ 10%
- Marginal: discount < 10%
- Non-Tech: excluded items, price=0, or mv=0

### Known Issues
- Old Mac Minis (pre-2018) and Mac Pros (pre-2013) get separate patterns with lower values
- Pattern `mac\s+mini.*(?:m[1-4]|201[89]|202[0-9])` catches post-2018 → $350-900
- Pattern `mac\s+mini` (catch-all for older) → $50-150
- Empty boxes and adapters now excluded at the top of MARKET_VALUES

## Daily Flips Report

Two sections:
1. **💰 BUDGET FLIPS ($10-100):** What Brian can actually afford. Sorted by ROI%. Servers, workstations, multi-core CPUs.
2. **🏦 BIG FLIPS ($100-2000):** Capital-heavy. Pattern-matched Insane/Steal. For reference.

Budget query filters: servers, Xeons, workstations, multi-core. Excludes: rails, coolers, brackets, cables, empty boxes.
Big query filters: pattern-matched only, real hardware, no vehicles/domains/jewelry.

## Deal Alerter

Runs every 2 hours. Finds NEW deals (since last run) in budget range. Sends to Brian's Telegram via OpenClaw bridge.

```
Hermes cron (every 2h at :00) → deal_alerter.py → writes deal_alert.md
OpenClaw cron (every 2h at :02) → reads deal_alert.md → sends to Telegram
```

Deal format:
```
$20 → 900% ROI | BOSTON
Mac Pro Dual Xeon
https://www.craigslist.org/view/d/...
```

Every alerted deal is recorded to `altair.deal_alerts` (listing_id, price, market_value, roi_pct, location, url, timestamp).
