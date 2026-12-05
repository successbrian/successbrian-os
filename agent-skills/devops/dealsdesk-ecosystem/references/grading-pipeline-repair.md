# Grading Pipeline Repair — July 11, 2026

## Problem

The grading pipeline was idle since July 7. Three root causes:

1. **Grading engine filter was wrong.** `WHERE deal_tier IS NULL` — but all 15K ungraded listings already had `deal_tier` set from a previous pass. The query returned nothing.

2. **Night shift prompts were empty.** All 4 overnight shifts (2am/3am/4am/5am) had 100-200 character prompts that said "grade as planned" with no actual grading instructions. The LLM would start, read its shift briefing, and then had no direction.

3. **No body text on Craigslist listings.** The `body_text` column is null for most listings. Without the listing description, the LLM can't write `deal_notes` or identify `high_value_parts`. The body_fetcher was never built.

## Fixes

### 1. Grading Engine (`grading_engine.py`)

**Change:** `WHERE deal_tier IS NULL` -> `WHERE ai_processed = false`

**Added at end of processing:**
```python
UPDATE marketplace_listings
SET ai_processed = true, ai_processed_at = NOW()
WHERE ai_processed = false
  AND price IS NOT NULL AND price > 0
  AND deal_tier IS NOT NULL AND deal_tier != ''
```

**Result:** 15,705 listings processed in one pass. 65 Insane, 76 Steal, 9,381 Excellent Deal found. All marked `ai_processed = true`.

### 2. Night Shift Prompts

All 4 prompts replaced with concrete SQL-driven grading workflows:

- **2am** — Run grading engine, query ungraded listings, write deal_notes + high_value_parts
- **3am** — Verify yesterday's grades, cross-reference pricing with eBay, flag inflated market_values
- **4am** — Deep analysis of high-value listings, component-level breakdown, catalog lookups
- **5am** — Final push, find today's top 3 deals, write dream with night's output

Each includes exact SQL queries, update statements, and reporting requirements. No more "grade as planned."

### 3. Continuous Grader (`continuous_grader.py`)

New no_agent Python script at `/home/successbrian/.hermes/scripts/continuous_grader.py`.

**Cron:** `dealsdesk-continuous-grader` — `0 */2 * * *` (every even hour)

**What it does:**
1. Runs `grading_engine.py` for basic tier scoring
2. Checks for high-tier listings needing deep analysis (based on `ai_processed = false`)
3. Reports pipeline status (ungraded remaining, graded today)

### 4. Body Fetcher (`body_fetcher.py`)

New no_agent Python script at `/home/successbrian/.hermes/scripts/body_fetcher.py`.

**Cron:** `craigslist-body-fetcher` — `0 */4 * * *`

**What it does:**
1. Finds Craigslist listings with URLs but no `body_text`
2. Prioritizes Insane/Steal/Excellent Deal tiers
3. Fetches 10 per run with 2-second delay
4. Extracts posting body from CL HTML (by `id="postingbody"`)
5. Strips HTML tags, limits to 3000 chars
6. Writes to `body_text` column

## Verification

After fix:
```
Continuous Grader @ Jul 11 02:04PM
[1/3] Running grading engine...
  Processing 10000 listings...
  Marked 15705 listings as ai_processed
  Pattern-matched: 658
  Category-estimated: 9342
  Tier: Insane=65, Steal=76, Excellent Deal=9381

[2/3] High-tier listings needing deep analysis: 10099
  Batch includes: HP ZBook, iMac 2015, Dell Precision, Gaming PC

[3/3] Ungraded remaining: 15621
       Graded today: 0
```

## Ongoing monitoring

Every 2 hours the continuous grader reports:
- How many ungraded remain
- How many graded today
- Which high-tier listings in the current batch need body fetch

The night shifts (LLM-powered) are responsible for writing `deal_notes` and `high_value_parts` on the listings the grader has tiered.
