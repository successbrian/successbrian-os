# Ecosystem Integration Points — DealsDesk

## Database Architecture

DealsDesk connects to `ecosystem_central` (not `altair`) via TCP as `postgres` user:
```
host=127.0.0.1 port=5432 dbname=ecosystem_central user=postgres
```

The `pg_execute()` function in `dealsdesk_agent.py` uses this connection for all DB operations.

## Key Tables in ecosystem_central

| Table | Owner | Purpose | DealsDesk Integration |
|-------|-------|---------|----------------------|
| `marketplace_listings` | successbrian | Graded deals from eBay/CL | DealsDesk writes here (primary output) |
| `deal_pipeline` | successbrian | Deal lifecycle tracking | **GAP** — DealsDesk does not insert here |
| `budget_envelopes` | successbrian | Budget envelope tracking (WC=$600, growth=$300, reserve=$100) | DealsDesk reads for tier adjustment |
| `budget_config` | successbrian | Monthly budget config ($1,000/mo) | Not yet read by DealsDesk |
| `agent_messages` | successbrian | Inter-agent message bus | **GAP** — DealsDesk should post budget alerts |
| `agent_learnings` | postgres | Agent experience storage | Not yet used by DealsDesk |
| `opportunity_mine` | successbrian | Opportunity tracking | Not yet used by DealsDesk |
| `pipeline_counters` | memory_writer | Pipeline metrics counters | **GAP** — Missing budget utilization counters |
| `grading_queue` | postgres | Pending grading jobs | **GAP** — Not budget-aware |
| `approval_queue` | successbrian | Deal approval queue | Not yet budget-aware |

## Integration Gaps to Close

### 1. DealsDesk → deal_pipeline
DealsDesk grades deals and stores them in `marketplace_listings` but does NOT insert into `deal_pipeline`. The pipeline table exists with proper schema (deal_id, source_platform, status, tier, acquisition_cost, estimated_resale, actual_resale, metadata) but is empty of DealsDesk data.

**Action:** After `save_deal()` inserts into `marketplace_listings`, also insert into `deal_pipeline` with status='GRADED', tier from budget_aware_tier(), acquisition_cost=price, estimated_resale=market_value.

### 2. DealsDesk → agent_messages (Budget Alerts)
The `agent_messages` table supports inter-agent communication (from_agent, to_agent, message_type, priority, subject, body). DealsDesk should post budget alerts when:
- Working capital utilization exceeds 50% or 80%
- A deal is downgraded due to budget constraints
- Budget envelope is nearly exhausted

**Action:** Add `post_budget_alert()` function to `dealsdesk_agent.py` that inserts into `agent_messages` with `message_type='budget_alert'`.

### 3. Pipeline Counters → Budget Metrics
`pipeline_counters` tracks `daily_names`, `hourly_names`, etc. but has no budget utilization metrics.

**Action:** Add counters for `budget_utilization_pct`, `wc_remaining`, `tier_downgrades_count`.

### 4. Grading Queue → Budget-Aware Tier
The `grading_queue` table should apply `budget_aware_tier()` before finalizing grades.

**Action:** Modify grading queue processing to call `budget_aware_tier()` and store the adjusted tier.

## Crontab Overwrite Pitfall

The DealsDesk dynamic crontab generator rewrites the crontab on each run. On Jul 25 at 23:14 UTC, it replaced the previous crontab with a "DealsDesk Dynamic Crontab" containing only DealsDesk jobs. The old pipeline jobs (pipeline_improver, people_discovery_swarm, deep_research_loop, mlm_swarm, pipeline_watchdog, fresno_fast_track) were **removed from the crontab**.

**Fix:** Either patch the dynamic crontab generator to MERGE with existing entries, or move legacy pipeline jobs to the system crontab outside DealsDesk's control (Brian's rule: all cron → system crontab, decoupled from agent profiles).

## Revenue-Building Path

The current state is defensive (prevents bad deals) but not offensive (doesn't actively pursue revenue). The revenue path requires closing this loop:

1. DealsDesk grades deals → inserts into `marketplace_listings`
2. Graded deals also insert into `deal_pipeline` with status='GRADED'
3. pipeline_counters track velocity (deals/week, tier distribution, budget utilization)
4. agent_messages broadcast budget alerts and high-value deal notifications
5. Other agents (Meghan, Oliabo, etc.) consume `deal_pipeline` data for outreach and matching
6. Revenue tracking: actual_resale and net_profit flow back into `deal_pipeline`

This turns DealsDesk from a grading engine into a revenue pipeline with full visibility.