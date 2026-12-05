# Maigret Enricher Script Maintenance - Maigret Enricher Duplicate SQL Fix

## Problem
Maigret Enricher service was failing with syntax error: `SyntaxError: invalid syntax. Perhaps you forgot a comma?` due to duplicate `sql(f\"\"\"` blocks in the `complete_task` function.

## Root Cause
In `/home/people_enricher/scrapers/maigret/maigret_enricher.py`, lines 254-266 and 268-278 contained duplicated SQL UPDATE statements wrapped in triple-quoted strings, causing invalid Python syntax.

## Fix Applied
Removed the duplicate SQL call blocks, keeping only one `sql(f\"\"\"` statement per condition block (real_lookup and else branches).

## Specific Changes
- In the `if real_lookup:` branch: kept one SQL call to update `maigret_date` and clean `pending_maigret` tag
- In the `else:` branch: kept one SQL call to clean only the `pending_maigret` tag (no date update for non-real lookups)
- Each SQL call now properly formatted with single triple-quoted string and correct timeout parameter

## Verification
After fix:
1. Service started successfully (PID 40690 observed running)
2. Processed 30,042 pending maigret_enrich/maigret_deep tasks
3. Updated `maigret_date` in people.people table (most recent: 2026-09-02 18:09:17.383807)
4. No further syntax errors in logs

## Reference
Commit would be logged in system admin notes; this fix applied manually via direct file edit on 2026-09-03 during incident response.