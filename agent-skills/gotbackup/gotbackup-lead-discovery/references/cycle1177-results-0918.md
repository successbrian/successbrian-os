# Cycle #1177 (Sep 18 2026) — Results

**Date**: 2026-09-18
**Total candidates**: 750 (11 sources)
**Verified leads**: 1 (0.13% pass rate)
**New lead**: Shawn Morgan | cslb_contractors | Santee, CA | shawn@dunbarmorgan.com

## Source Pass Rates

| Source | Raw | Verified | Pass Rate | Failure Types |
|--------|-----|----------|-----------|---------------|
| cslb_contractors | 100 | 1 | 1.0% | Bad email (gov/bank/employer domains), placeholder names, name/email mismatch |
| lslbc_la_contractors | 100 | 0 | 0.0% | Placeholder names, bad email (@cox.net, @bellsouth.net, @att.net), name/email mismatch |
| npi_atlanta | 40 | 0 | 0.0% | Bad email (@att.net, @sbcglobal.net, @chase.com), placeholder names |
| six_state_scraper | 27 | 0 | 0.0% | ALL placeholder names or name/email mismatch (city/gov domains) |
| fastexpert_realtor | 29 | 0 | 0.0% | ALL duplicates or name/email mismatch |
| health-scout | 100 | 0 | 0.0% | GitHub noreply emails, placeholder names, name/email mismatch |
| atlanta_church_staff | - | 0 | N/A | No results returned |
| npi_clovis | 10 | 0 | 0.0% | Bad email (@sbcglobal.net, @earthlink.net), name/email mismatch |
| npi_visalia | 19 | 0 | 0.0% | Bad email, name/email mismatch, malformed addresses |
| npi_fresno_metro | 3 | 0 | 0.0% | Bad email, name/email mismatch |
| fresno_search | 94 | 0 | 0.0% | Bad email, name/email mismatch, placeholder names, duplicates |

## Verification
- IDs in file: 750, Unique IDs: 750
- Lead entry lines: 750
- Header/footer totals: 750/750
- PASSED: No duplicates, counts consistent

## SQL Filter Status
- Workspace script: filter present and correct
- Gotbackup script: filter present and IDENTICAL
- No three-version fragmentation this cycle; fix from Sep 16 holding

## Yield Decline Trend
| Cycle | Date | Verified | Raw | Pass Rate |
|-------|------|----------|-----|-----------|
| #1177 Run 1 | Sep 16 | 10 | 334 | 3.0% |
| #1177 Run 2 | Sep 16 | 10 | 404 | 2.5% |
| #1177 Run 3 | Sep 17 | 9 | 558 | 1.6% |
| #1177 Run 4 | Sep 18 | 1 | 750 | 0.13% |

Alert: Yield decline is accelerating (3.0% to 2.5% to 1.6% to 0.13%), not stabilizing. Email quality is structurally deteriorating across all sources.

## Dominant Failure Modes
1. Government/employer/bank email domains (e.g., @dfps.texas.gov, @chase.com, @theupsstore.com) — 60%+ of failures
2. Placeholder names (e.g., "Hugo Rosales", "Michael Camacho", "Coon Rapids Contact") — ~15% of failures
3. Name/email mismatches (e.g., store6552@theupsstore.com, penitas.1@thevalleyins.com) — ~20% of failures
4. Duplicate records (concentrated in fastexpert_realtor and health-scout) — ~5% of failures