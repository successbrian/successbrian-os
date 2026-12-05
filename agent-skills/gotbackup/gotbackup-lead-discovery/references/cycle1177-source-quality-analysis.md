# Cycle #1177 Source Quality Analysis — 2026-09-16

## Verified Results (10/648 = 1.5% pass rate)

| Source | Raw | Verified | Pass Rate | Outcome |
|--------|-----|----------|-----------|---------|
| cslb_contractors | 100 | 3 | 3% | CA contractors — viable |
| npi_atlanta | 63 | 3 | 4.8% | GA nurses — viable |
| health-scout | 100 | 3 | 3% | Healthcare pros — marginal |
| fresno_search | 100 | 1 | 1% | 1 Fresno NP |
| lslbc_la_contractors | 100 | 0 | 0% | DEAD |
| six_state_scraper | 27 | 0 | 0% | DEAD (Assurant spam) |
| fastexpert_realtor | 29 | 0 | 0% | DEAD (100% duplicates) |
| npi_clovis | 10 | 0 | 0% | DEAD (subsource) |
| npi_visalia | 19 | 0 | 0% | DEAD (subsource) |
| npi_fresno_metro | 3 | 0 | 0% | DEAD (subsource) |
| atlanta_church_staff | 0 | 0 | — | EMPTY |

## Rejection Type Breakdown (all sources combined)
- Bad email: ~70% (gov, bank, employer domains not matching individual names)
- Placeholder name: ~15% (e.g. "Steve Von", "William L.", "Dr LifeWellMD")
- Name/email mismatch: ~12% (e.g. store4758@theupsstore.com, licensing@lightedison.com)
- Duplicate name: ~3% (concentrated in fastexpert_realtor — 100% of that source)

## Source Quality Tiers

### TIER 1 — Keep and Invest (6/10 verified leads)
- **CSLB (CA contractors)**: Real licenses, professional emails (prim.com, fsbodem.com, mitchhallhaskell.com), verifiable locations. Only source with contractor profession.
- **NPI Atlanta (GA nurses)**: Real NPI providers, institutional emails (mckinneyisd.net, houstonfirst.com, childressca.com). Best pass rate at 4.8%.

### TIER 2 — Keep with Reduced Budget (3/10 verified leads)
- **Health-scout**: 3 legitimate healthcare professionals found (drivetrainagency.com, knutson.io, GitHub noreply). High noise but produces some real contacts.
- **Fresno Search**: 1 NP found (wongman@cyberdude.com). Marginal but functional.

### TIER 3 — DEAD — Deprioritize or Remove
- **fastexpert_realtor**: 100% duplicate name failures. Upstream dedup is broken. Every record matched a prior record in the same source. Cannot extract unique leads.
- **six_state_scraper (pastor)**: ALL 27 records were garbage — Assurant flood policy emails, Renton WA government contacts, placeholder names. Not pastoral outreach leads.
- **lslbc_la_contractors**: ALL 100 records failed (bad email, placeholder, mismatch). Louisiana contractor data appears to be systematically poor quality.
- **npi_clovis / npi_visalia / npi_fresno_metro**: Combined 32 records, 0 passes. Small geographic NPI subsources produce near-zero yield.

## Recommendations
1. **Redirect budget**: From dead sources (7 total) to CSLB and NPI Atlanta
2. **Expand CA/GA sources**: Both regions consistently produce verified leads
3. **Remove fastexpert_realtor**: Upstream dedup bug unfixable from our side
4. **Investigate CSLB data quality**: 27/100 bad emails but still 3/100 verified — filter improvement could boost yield significantly
5. **NPI Atlanta optimization**: 60/63 rejected mostly .gov/.k12 — pre-filter at SQL level to save query budget
