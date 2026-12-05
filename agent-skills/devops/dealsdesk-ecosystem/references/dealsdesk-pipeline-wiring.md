# DealsDesk → deal_pipeline Wiring Pattern (Jul 25, 2026)

## Problem
DealsDesk grades deals and inserts them into `marketplace_listings` but did NOT insert them into `deal_pipeline`. Revenue tracking was disconnected — DealsDesk knew about deals but the pipeline couldn't track them for acquisition.

## Solution
Added `push_graded_deal_to_pipeline()` to `dealsdesk_agent.py` and wired it into `save_deal()`.

### Function: `push_graded_deal_to_pipeline()`
- **Location:** `/home/dealsdesk/dealsdesk_agent.py`
- **Trigger:** Called at the end of `save_deal()` after the `marketplace_listings` insert
- **Qualifying tiers:** Insane, Steal, Excellent Deal, Great, GOOD Deal, Good
- **Schema mapping:**
  - `marketplace_listings.title` → `deal_pipeline.title`
  - `marketplace_listings.source` → `deal_pipeline.source_platform`
  - `marketplace_listings.external_id` → `deal_pipeline.external_listing_id`
  - `marketplace_listings.deal_score` (text) → `deal_pipeline.dids_score` (numeric, cast via `float()`)
  - `marketplace_listings.price` → `deal_pipeline.acquisition_cost`
  - `marketplace_listings.estimated_resale` → `deal_pipeline.estimated_resale`
  - `marketplace_listings.deal_tier` → `deal_pipeline.tier`
  - `budget_aware_tier()` result → `deal_pipeline.status` (PENDING_ACQUISITION)
- **Conflict handling:** `ON CONFLICT (external_listing_id) DO NOTHING` prevents duplicates
- **DB connection:** Uses lazy `psycopg2` import inside function body to avoid module-level import issues

### Verification
Tested end-to-end with a Steal-tier deal ($450/$900): inserted correctly into `deal_pipeline` with all fields populated, then cleaned up the test record.

## Key Patterns
1. **Lazy DB imports** — import `psycopg2` inside the function body, not at module level
2. **Type coercion** — `deal_score` is text in listings but numeric in pipeline; cast explicitly
3. **Tier qualification** — use a tuple of tier strings for matching, not a single string
4. **Conflict safety** — always use `ON CONFLICT DO NOTHING` for idempotent inserts
5. **Post-insert verification** — query the pipeline table after insert to confirm the row exists with correct values

## Crontab Harmonization (Related)
The dynamic crontab generator (`cron_scheduler_optimizer.py` → `generate_crontab()`) overwrites the VPS crontab on each cycle. Legacy pipeline jobs were being removed. Fix: modified `generate_crontab()` to APPEND legacy jobs after DealsDesk dynamic jobs.

**Legacy jobs now included:**
- `pipeline_improver` — q12h
- `people_discovery_swarm` — q6h
- `pipeline_watchdog` — hourly
- `fresno_fast_track_corrected` — daily 3am

**Integration rule:** When a crontab is regenerated dynamically, modify the GENERATOR, not the crontab itself.