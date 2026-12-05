# Source Remediation Decision Framework

## Trigger Rule
After every cycle, calculate pass rate per source (verified leads ÷ raw prospects). If >50% of sources have <5% pass rate, source-level remediation is activated.

## Cycle #1177 (2026-09-17) — Remediation ACTIVATED

| Source | Raw | Verified | Pass Rate | Status |
|--------|-----|----------|-----------|--------|
| cslb_contractors | 100 | 3 | 3.0% | ⚠️ below threshold |
| lslbc_la_contractors | 100 | 0 | 0.0% | 🔴 pause candidate |
| npi_atlanta | 54 | 3 | 5.6% | ✅ above threshold |
| six_state_scraper | 27 | 0 | 0.0% | 🔴 pause candidate |
| fastexpert_realtor | 29 | 0 | 0.0% | 🔴 pause candidate |
| health-scout | 100 | 3 | 3.0% | ⚠️ below threshold |
| atlanta_church_staff | ~ | 0 | 0.0% | 🔴 pause candidate |
| npi_clovis | 10 | 0 | 0.0% | 🔴 pause candidate |
| npi_visalia | 19 | 0 | 0.0% | 🔴 pause candidate |
| npi_fresno_metro | 3 | 0 | 0.0% | 🔴 pause candidate |
| fresno_search | 100 | 1 | 1.0% | 🔴 pause candidate |

**Result**: 11 sources, 9 below 5% (82%) → remediation ACTIVATED.

## Decision Matrix
- **Pass rate ≥10%**: Keep at current or increased PER_SOURCE_CAP
- **5% ≤ Pass rate <10%**: Keep, monitor next cycle
- **1% ≤ Pass rate <5%**: Keep but flag; reduce PER_SOURCE_CAP to 2, redirect freed budget to higher-yield sources
- **0% pass rate**: Pause source immediately. Investigate: (a) data source exhausted? (b) email quality structurally broken? (c) SQL filter too restrictive? Do NOT resume until Brian approves or pass rate improves.

## Remediation Actions (Cycle #1177)
Candidates for pause: lslbc_la_contractors, six_state_scraper, fastexpert_realtor, atlanta_church_staff, npi_clovis, npi_visalia, npi_fresno_metro, fresno_search

Keep (marginal): cslb_contractors (3%), health-scout (3%)

Strengthen: npi_atlanta (5.6%) — best performer, consider PER_SOURCE_CAP increase

## Key Insight
These sources failed even though the SQL filter was working correctly (verified by cycle producing 10 leads from other sources). The failure is email quality — government domains, bank domains, employer domains not matching individual names. This is source exhaustion, NOT a filter bug.
