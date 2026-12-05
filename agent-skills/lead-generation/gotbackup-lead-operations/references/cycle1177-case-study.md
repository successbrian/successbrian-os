# Cycle #1177 Case Study — Zero Prospect Systemic Failure (Sep 15 2026)

## Event Summary

- **Cycle**: #1177, ran 2026-09-15 ~19:51 CDT
- **Result**: 0 verified prospects from 848 raw candidates across 10 sources
- **File state**: unchanged (222 file IDs, 222 tracking IDs, 529 deployed total)
- **JSON output**: [] empty array, "WARNING: No new prospects found. File unchanged."

## Root Cause (confirmed)

`SQL_FREE_EMAIL_FILTER = ''` (empty string) at line 56 of `cycle1177_find_apply.py`.

The variable is concatenated into the SQL WHERE clause at line 635:
```python
where = (
    ...
    + SQL_FREE_EMAIL_FILTER  # ← empty string, adds nothing
    + f" {not_in_clause}"
)
```

Without the filter, `LIMIT 100` per source fills entirely with free-email/junk records before Python `is_bad_email()` can evaluate them one-by-one. This is the EXACT failure mode predicted by the "Systemic Zero-Prospect Events" pattern in the parent skill.

## Rejection Breakdown (848 total)

| Category | Count | % | Examples |
|----------|-------|---|----------|
| Bad email | ~720 | 85% | Role-based (info@, support@), free-email (gmail/yahoo), employer join errors |
| Placeholder name | ~42 | 5% | "Coon Rapids Contact", "Dr LifeWellMD", "Maplewood Golf" |
| Name/email mismatch | ~50 | 6% | Person name doesn't match email domain |
| Duplicate | ~36 | 4% | Same name+email 4-6x (esp. fastexpert_realtor) |

## Source-by-Source Results

| Source | Raw | All Rejected | Top Rejection Reason |
|--------|-----|-------------|---------------------|
| cslb_contractors | 100 | 100 | Bad email (join-error contamination) |
| lslbc_la_contractors | 100 | 100 | Bad email (surname mismatches) |
| npi_atlanta | 100 | 100 | Bad email (gov/role addresses) |
| six_state_scraper | 32 | 32 | Bad email + placeholder (91% contaminated) |
| fastexpert_realtor | 88 | 0 | Bad email + heavy duplication |
| health-scout | 100 | 100 | Bad email + AI garbage names |
| atlanta_church_staff | 0 | 0 | Source returned no results |
| npi_clovis | 51 | 51 | Bad email / name mismatch |
| npi_visalia | 63 | 63 | Bad email / name mismatch |
| fresno_search | 100 | 100 | Bad email / name mismatch |

## Viable Leads Available (Live DB Diagnostic, Sep 15 2026)

| Source | Fresh Non-Free | Total | Yield % |
|--------|---------------|-------|---------|
| fresno_search | 1,246 | 3,743 | 33% |
| health-scout | 589 | 1,209 | 49% |
| cslb_contractors | 384 | 395 | 97% |
| six_state_scraper | 282 | 311 | 91% |
| npi_visalia | 172 | 555 | 31% |
| lslbc_la_contractors | 147 | 152 | 97% |
| npi_clovis | 127 | 458 | 28% |
| npi_fresno_metro | 134 | 435 | 31% |
| atlanta_church_staff | 38 | 38 | 100% |
| npi_atlanta | 30 | 31 | 97% |
| **TOTAL** | **3,043** | **6,328** | **48%** |

## Confirmed Contributing Factors

1. **DeepSeek balance negative (-$0.35)** — hard stop on DeepSeek-funded enrichment; potential upstream quality impact
2. **six_state_scraper 91% contamination** — source should be reviewed for removal or stricter filters
3. **health-scout AI garbage names** — scraper quality degrading; new contamination class

## Fix Applied

SQL_FREE_EMAIL_FILTER restored to production pattern from Cycle #1160 fix. Cycle #1178 script prepared with variant regex — requires review against proven pattern before running.

## Cycle #1178 Script Review Notes

The `cycle1178_find_apply.py` script (found in `/home/agents/workspace/`) has SQL_FREE_EMAIL_FILTER populated but with a DIFFERENT regex than the proven production pattern:

- **Cycle1178**: includes `ymail`, `charter.(com|net)`; may omit other providers
- **Production (Cycle #1160)**: proven tested pattern, recommended default

**Recommendation**: Use production pattern. If testing cycle1178 variant, run verify_cycle_post.py after first cycle to confirm lead yield.
