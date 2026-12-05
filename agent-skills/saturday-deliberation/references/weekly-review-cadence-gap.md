# Weekly Review Cadence Gap — Task 24 Analysis

**Date**: 2026-07-18  
**Role**: Meghan Gamma (CEO / Revenue Operations)  
**Context**: Saturday deliberation runs 8am-12pm CT; Task 24 requested structured weekly review feeding 3 execution queues.

## Current State (What Exists)

### PostgreSQL Tables (deliberation_store.py)
- `deliberation_weekly_reviews` — rollup table with fields for all metrics (tasks, consensus, disagreements, gold discoveries, procurement, tokens, cost, effectiveness composite)
- `deliberation_sessions` — per-Saturday session data
- `deliberation_tasks` — per-task deliberation results with consensus flag
- `deliberation_disagreements` — agent disagreements with severity
- `deliberation_deep_research` — research topics with gold_discoveries, usefulness_score
- `deliberation_procurement` — device/model/training proposals with status
- `deliberation_token_accounting` — per-agent token/cost tracking
- `deliberation_effectiveness` — per-session metrics

### Deep Research Cycle (deep_research_cycle.py)
- `review_previous_week(week_id)` — reviews prior week's completed research topics
- Extracts gold discoveries, usefulness scores, new questions
- Proposes next week's topics from top 5 new questions
- `generate_weekly_review_report(week_id)` — markdown report

### Verification Loop (verification_loop.py)
- Tracks task resolution_status: pending/resolved/stagnant/superseded/deferred
- `get_stagnant_tasks(days=14)` — flags tasks >2 weeks unresolved
- `build_disagreements_report()` — includes resolution tracking section
- `build_gamma_bridge()` — syncs high-priority pending tasks to Gamma (for_gamma.json)

### Output Delivery (output_delivery.py)
- `deliver_effectiveness_report(week_id)` — sends metrics to PostgreSQL + Telegram + AnythingLLM
- Real-time delivery for disagreements, procurement approvals, gold discoveries

## What's Missing (The Gap)

### No Structured Weekly Review Artifact
- `deliberation_weekly_reviews` table exists but **no process populates it with execution queue outputs**
- `review_previous_week()` only reviews deep research, not full deliberation
- `deliver_effectiveness_report()` sends metrics but **not actionable review decisions**
- `build_gamma_bridge()` only syncs pending tasks, **not review outcomes**

### No Three Execution Queue Outputs
The weekly review should produce three distinct execution queues:
1. **GammaRevenueQueue** — revenue tasks, monetization experiments, deal flow, affiliate launches, content funnel actions
2. **LyraInfraQueue** — hardware procurement approvals, training job scheduling, infra fixes, watchdog configs
3. **AltairOpportunityQueue** — arbitrage leads, hardware deals, prospecting targets, scraper fleet assignments

### No Review of Disagreements Week-Over-Week
- Disagreements table accumulates but no process reviews `resolution_status` week-over-week
- Stagnant disagreements (>2 weeks) not escalated in review
- No "did the resolution hold?" verification loop for resolved disagreements

### No Gold Discovery Assessment Process
- Deep research finds gold discoveries with usefulness scores (1-10)
- No process evaluates: "Did this gold discovery lead to revenue/action?"
- No feedback loop to improve topic selection

### No Procurement Decision Routing
- Procurement items get approved/rejected in deliberation
- No automatic routing of approved items to execution queues (Lyra for infra, Altair for hardware deals)

## Recommended Implementation

### New Module: `weekly_review_cadence.py`
```python
def generate_weekly_review(week_id: str, session_id: int) -> WeeklyReviewArtifact:
    """
    Runs at end of Saturday deliberation (11:30-12:00 CT).
    Produces:
    1. WeeklyReviewArtifact with sections:
       - Disagreements Review (resolved/stagnant/escalated)
       - Gold Discoveries Assessment (usefulness → action)
       - Procurement Decisions (approved → execution queue)
       - Effectiveness Metrics (trend + course correction)
       - Action Items (owner, due, queue)
    2. Three execution queue JSON outputs:
       - GammaRevenueQueue
       - LyraInfraQueue
       - AltairOpportunityQueue
    3. Persists to deliberation_weekly_reviews with queue_json fields
    4. Delivers via output_delivery.py to PostgreSQL + Telegram + AnythingLLM
    """
```

### Add to `saturday_deliberation.py` main()
After `deliver_effectiveness_report(week_id)` (line ~648):
```python
# Weekly Review Cadence (Task 24)
from weekly_review_cadence import generate_weekly_review, deliver_weekly_review

weekly_review = generate_weekly_review(week_id, session_id)
if not DRY_RUN and session_id:
    deliver_weekly_review(session_id, weekly_review, week_id)
    print("Weekly review with execution queues delivered.")
```

### PostgreSQL Schema Addition
Add to `deliberation_weekly_reviews` table:
```sql
ALTER TABLE deliberation_weekly_reviews ADD COLUMN IF NOT EXISTS gamma_revenue_queue JSONB;
ALTER TABLE deliberation_weekly_reviews ADD COLUMN IF NOT EXISTS lyra_infra_queue JSONB;
ALTER TABLE deliberation_weekly_reviews ADD COLUMN IF NOT EXISTS altair_opportunity_queue JSONB;
ALTER TABLE deliberation_weekly_reviews ADD COLUMN IF NOT EXISTS review_notes TEXT;
```

## Evidence from Code Exploration

- `deliberation_store.py` lines 782-826: `compute_and_store_effectiveness()` populates `deliberation_weekly_reviews` but only with metrics, not queues
- `saturday_deliberation.py` lines 488-530: Deep research cycle runs but no full deliberation review
- `verification_loop.py` lines 258-286: `build_gamma_bridge()` only sends pending tasks, not review outcomes
- `output_delivery.py`: No `deliver_weekly_review()` function exists
- `deep_research_cycle.py`: `review_previous_week()` only covers research, not all deliberation outputs

## Priority
**HIGH** — This is the missing link between deliberation (analysis) and execution (action). Without it, the Saturday deliberation produces insight but no systematic actionable data that doesn't route to the three execution nodes.