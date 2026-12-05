# Scan Errors and Lessons - Altair Revenue Opportunity Scan (Aug 28 2026)

## Errors Encountered

1. **marketplace_listings: column "buy_score" does not exist**
   - Attempted to select `buy_score` directly.
   - Lesson: Buy Score must be computed as `(market_value / price) * 100`. No stored column exists.
   - See skill pitfall #2: "`flip_score` / `deal_score` ≠ Buy Score."

2. **deal_pipeline: column "id" does not exist**
   - Attempted to select `id`.
   - Lesson: Primary key is `deal_id`. See skill pitfall #14.

3. **crypto_intel_log: column "alert_type" does not exist**
   - Attempted to select `alert_type`.
   - Lesson: Column is `intel_type`. See skill pitfall #14.

4. **mlm_companies: column "company_name" does not exist**
   - Attempted to select `company_name`.
   - Lesson: Column is `name`. See skill pitfall #13.

5. **content_ideas: column "keyword" does not exist**
   - Attempted to select `keyword` from `altair.altair.content_ideas`.
   - Lesson: This is a decoy table; the canonical content_ideas for revenue scan is in `llm_trainer.altair.content_ideas`. See skill decoy warning and pitfall #14.

## Root Cause
The scan assumed column names based on task prompt without verifying schema via `\d` first, violating pitfall #14.

## Prevention
- For each target table, run `\d <table>` before writing SELECT.
- Use the canonical table map from the skill.
- When in doubt, select a few rows to see column names.

## Working Queries (post-fix)
See `references/working-queries-2026-08-26.md` and `references/midnight-scan-2026-08-28.md` for verified SQL.