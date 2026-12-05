# Grading Pattern Reference

## Local Infra Grader (grade_infra_local.py)

**Purpose:** Grades infra_sourcing items from the grading_queue against local market prices, populating marketplace_listings with market_value, discount_pct, and deal_tier.

**Expected Output when System is Caught Up:**
```
Graded 0 items
```
This is the **correct, expected state** — not an error. All infra_sourcing listings have already been processed.

**When Grader Reports 0 Items:**
- All 553 infra_sourcing listings in marketplace_listings have deal_tier populated
- Deal tier distribution: STEAL: 377, EXCELLENT_DEAL: 92, GOOD_DEAL: 46, GREAT_DEAL: 12, REJECTED: 10, SNATCH: 9, DROPPED: 7
- Grading queue: 0 pending, 538 graded, 5591 skipped
- System is current — no new processing needed

**When Grader Reports Items Graded:**
- New infra_sourcing items have been added to the queue
- The grader processes them and updates marketplace_listings
- Typical output: "Graded N items" where N is the number of pending items processed

**Usage:**
```bash
python3 /home/successbrian/.hermes/profiles/dealsdesk/scripts/grade_infra_local.py
```

**Integration:**
- Items are sourced via `infra_sourcing_engine.py`
- Grading happens via this local grader
- Results flow into the 24/7 dealsdesk-agent pipeline
- Tier assignments guide procurement decisions

**Tier Thresholds:**
- discount >= 40% → Insane
- discount >= 25% → Steal
- discount >= 20% → Excellent Deal
- discount >= 10% → Deal
- discount < 10% → Skipped/Rejected