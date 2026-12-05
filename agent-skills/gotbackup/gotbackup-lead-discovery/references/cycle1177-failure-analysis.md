# Cycle #1177 Failure Analysis — 2026-09-15

## Result
0 verified prospects out of ~878 raw candidates across 10 sources.

## Root Cause
The cron job executes `/home/agents/workspace/cycle1177_find_apply.py`.
That file had `SQL_FREE_EMAIL_FILTER = ''` (empty string) at line 56,
causing the SQL query to pull ALL records including free-email junk.
With `LIMIT 100` per source, windows filled entirely with junk before
Python-level `is_bad_email()` could filter.

The fixed version exists at `/home/successbrian/gotbackup-agent-output/cycle1177_find_apply.py`
with `SQL_FREE_EMAIL_FILTER` populated (production regex from Cycle #1160 fix).

## Timeline
- Sep 6: Fixed version created in gotbackup-agent-output
- Sep 7: cycle1178 created in workspace with SQL filter (different regex)
- Sep 10: workspace cycle1177 modified — SQL filter reverted to empty (REGRESSION)
- Sep 11: Successful run — 2 new leads from health-scout
- Sep 15 18:40: First zero-result cycle detected
- Sep 15 19:56: cycle1177_analysis.md written
- Sep 15 19:58: Second brain entries written
- Sep 15 20:00: Second zero-result cycle (same root cause)

## Rejection Breakdown (from 20:00 run)
- Bad email: ~85% (role-based, free-email, join errors)
- Placeholder names: ~5%
- Name/email mismatch: ~5-8%
- Duplicate names: ~3-5% (esp. fastexpert_realtor)

## Contributing Factors
1. DeepSeek balance NEGATIVE (-$0.35) — enrichment pipeline hard stop
2. six_state_scraper 91% contaminated (282/311 free-email)
3. health-scout AI-generated garbage names (Most Oplesam, Gly Coresetdrops, Alignlab AI)
4. atlanta_church_staff returned 0 results

## DB State
- 5,188 fresh non-free records available across all sources
- Lead file: 222 total, 2 new leads (last updated Sep 11)
- NOT IN clause: 529 IDs already known and excluded

## Lessons for Future Cycles
1. ALWAYS check SQL_FREE_EMAIL_FILTER in BOTH workspace and gotbackup-agent-output script locations
2. Cron executes workspace version, NOT gotbackup-agent-output version
3. Cycle1178 workspace script has the SQL filter — verify before running
4. Zero-result cycles with 5,000+ viable records almost always mean a script regression, not data exhaustion

## Brian Decisions (unresolved)
1. Run cycle1178 vs fix cycle1177 workspace script
2. Update cron target if switching to cycle1178
3. Remove six_state_scraper from active sources?
4. Add health-scout garbled-name blocklist entries
5. DeepSeek balance top-up