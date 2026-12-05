# Cycle #1177 Sep 19 — Zero-Prospect Deep Analysis

**Date:** 2026-09-19 | **Result:** 0/1231 verified prospects
**Written:** Sep 19 2026 deep-dive analysis

## Root Cause: Complete Source Freeze (CONFIRMED)

All 11 sources had **0 records created in the Sep 16-19 cycle window**:

| Source | Total Records | In Cycle Window | Most Recent |
|--------|--------------|-----------------|-------------|
| cslb_contractors | 21965 | 0 | 2026-08-19 |
| npi_atlanta | 45569 | 0 | 2026-08-19 |
| lslbc_la_contractors | 3786 | 0 | 2026-08-19 |
| fresno_search | 11859 | 0 | 2026-08-19 |
| npi_fresno_metro | 29632 | 0 | 2026-08-19 |
| health-scout | 3074 | 0 | 2026-08-28 |
| six_state_scraper | 805 | 0 | 2026-09-08 |
| npi_clovis | 1772 | 0 | 2026-08-13 |
| npi_visalia | 2303 | 0 | 2026-08-13 |
| fastexpert_realtor | 669 | 0 | 2026-07-11 |
| atlanta_church_staff | 43 | 0 | NULL |

**Conclusion:** The cycle had no new data to process. Sources were inactive for 25+ days before the cycle.

## SQL_FREE_EMAIL_FILTER: Confirmed Identical Across All 3 Copies

All 3 `cycle1177_find_apply.py` copies have character-identical regex:
```
'(gmail|yahoo|hotmail|aol|outlook|live|msn|icloud|me|mac|protonmail|inbox|gmx|comcast|verizon|earthlink|juno|bellsouth|sbcglobal|att)\.com$'
```

**No divergence.** (Unlike cycle1179 which adds `ymail|` and `charter\.net`.)

## .gov Name-Fragment Exception: Present in All Copies

- gotbackup-agent-output: line 216 (has_name_fragment defined BEFORE is_bad_email — correct order)
- workspace root: line 291 (has_name_fragment defined AFTER is_bad_email — works at runtime but unusual)
- workspace/scripts: line 252 (correct order)

**Divergence found:** workspace/scripts copy has extended `.us` sub-domain check with `county|parish` (line 304) while other copies don't (line 268).

## False Rejection Analysis (.us/.org/.mil Scope)

Using each source's own max ID - 1500 range:

**cslb_contractors** (IDs 240493512-240495012):
- Pass SQL filter: 647; Institutional domains: 210; Without name match: 41
- False rejections (.us/.org/.mil that fail name-fragment): **10** (.us: 4, .org: 6)

**npi_atlanta** (IDs 240467818-240469318):
- Pass SQL filter: 722; Institutional domains: 216; Without name match: 41
- False rejections (.us/.org/.mil that fail name-fragment): **8** (.us: 2, .org: 6)

## Diagnostic Method: Source Freeze Check

When a cycle returns 0/0 across all sources, query:
```sql
SELECT source, COUNT(*), COUNT(*) FILTER (WHERE created_date >= 'CYCLE_START' AND created_date < 'CYCLE_END'), MIN(created_date), MAX(created_date)
FROM people.people
WHERE source IN ('source1', 'source2', ...)
GROUP BY source ORDER BY source;
```
If `in_cycle_window` = 0 for ALL sources → SOURCE FREEZE (not a filter/code issue).

## See Also
- Full write-up: `/tmp/cycle1177-deep-analysis.txt`
- Cycle #1177 Sep 16 results: `references/cycle1177-results.md`
- Cycle #1177 failure analysis (empty filter): `references/cycle1177-failure-analysis.md`
- Cycle #1177 source quality audit: `references/cycle1177-source-quality-analysis.md`
