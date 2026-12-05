# Cycle #1177 (Sep 18 2026, 19:45) — Zero Result Analysis

**Date**: 2026-09-18 ~19:45 CDT
**Total candidates**: 422 (8 sources; 1059 already-deployed IDs excluded via NOT IN)
**Verified leads**: 0 (0.0% pass rate)
**Result**: `[]` — WARNING: No new prospects found. File unchanged.

## Source Pass Rates

| Source | Raw | Verified | Pass Rate | Failure Types |
|--------|-----|----------|-----------|---------------|
| cslb_contractors | 100 | 0 | 0.0% | Bad email (gov/bank/employer domains), placeholder names, name/email mismatch |
| lslbc_la_contractors | 100 | 0 | 0.0% | Placeholder names, bad email (@cox.net, @bellsouth.net, @att.net), name/email mismatch |
| npi_atlanta | 40 | 0 | 0.0% | Bad email (@att.net, @sbcglobal.net, @chase.com), placeholder names |
| six_state_scraper | 27 | 0 | 0.0% | ALL placeholder names or name/email mismatch (city/gov domains) |
| fastexpert_realtor | 29 | 0 | 0.0% | ALL duplicates or name/email mismatch |
| health-scout | 100 | 0 | 0.0% | GitHub noreply emails, placeholder names, name/email mismatch |
| atlanta_church_staff | 0 | 0 | N/A | No results returned |
| npi_clovis+npi_visalia+npi_fresno+fresno_search | 126 | 0 | 0.0% | Bad email, name/email mismatch, placeholder names, duplicates |

## Rejection Breakdown (422 leads)
- Bad email: ~65% (gov domains, bank domains, employer domains, malformed)
- Placeholder name: ~15% (Hugo Rosales, Steve Von, Michael Camacho, Coon Rapids Contact)
- Name/email mismatch: ~18% (store6552@theupsstore.com, penitas.1@thevalleyins.com)
- Duplicate name: ~2% (concentrated in fastexpert_realtor)

## Key Difference from Run 4 (1/750 verified)
This run produced 0 results even from cslb_contractors and health-scout, which earlier in the day produced the only verified leads (6/673 across both). ALL remaining non-deployed data across ALL sources was garbage — not just a rolling-window variance.

## Critical Finding: Filter Present ≠ Filter Correct
The SQL_FREE_EMAIL_FILTER was PRESENT and NON-EMPTY in all script copies (verified by cycle script output). It correctly excluded free-email .com domains at SQL level. Yet ALL 422 candidates still failed Python verification because:
1. SQL filter only blocks .com free email — .net/.org/.edu free/employer domains pass SQL but fail Python FREE_EMAIL_RE and JUNK_DOMAINS checks
2. Data in people.people is structurally contaminated with employer join errors (e.g., @dfps.texas.gov, @chase.com, @sbcglobal.net on individual records), government occupational emails, and role accounts
3. The verification filters work correctly — they accurately identify garbage data; the problem is upstream data quality

## Source Permanent Death (REPLACE, do not pause)
- **six_state_scraper**: ALL 27 records are municipal/government contact pages (Shakopee Contact, Maplewood Golf, Council Member) — scrapes roles, not individuals. Source is fundamentally broken.
- **fastexpert_realtor**: ALL 29 records are duplicates of ~15 unique people — upstream dedup bug unfixable from our side.

## Multi-Run Quality Collapse (Same Day)
| Run | Time | Verified | Raw | Pass Rate |
|-----|------|----------|-----|-----------|
| Run 1 | Sep 18 ~00:40 | 6 | 673 | 0.9% |
| Run 2 | Sep 18 ~19:45 | 0 | 422 | 0.0% |

Even cslb_contractors (3 verified in Run 1) produced 0 in Run 2. Health-scout (3 verified in Run 1) also 0. Data quality is deteriorating, not stabilizing.

## Recommendations
1. REPLACE six_state_scraper — fundamentally broken
2. REPLACE fastexpert_realtor — 100% duplicates, zero unique leads
3. SUSPEND health-scout, lslbc_la_contractors, NPI subsources — 0% pass rate, investigate before resuming
4. EXPAND SQL_FREE_EMAIL_FILTER to block .net/.org free email for contractor/nurse sources
5. EXPLORE new source categories for contractor and wellness verticals