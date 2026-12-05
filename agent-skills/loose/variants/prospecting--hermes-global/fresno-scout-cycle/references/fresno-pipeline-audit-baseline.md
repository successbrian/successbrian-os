# Fresno Pipeline Audit — Baseline (2026-07-14)

Captured during the Fresno scout cycle on July 14, 2026. Use this as a baseline to measure pipeline growth and enrichment progress in future cycles.

## Pipeline Snapshot

| Metric | Cy6 (Jul 13) | Cy7 (Jul 14 03:05 UTC) | Cy8-Cy9 (Jul 14-15) | Notes |
|--------|-------------|------------------------|---------------------|-------|
| **Total Pipeline Leads** | 7,938 | 11,906 | **39,160** | NPI Metro survey added ~27K |
| **Email-Verified** | 37 | 37 | 37 | Stagnant — no Holehe enrichment run |
| **Usable Emails** (primary_email) | — | — | **1,499** | 3.8% coverage |
| **Email Coverage Rate** | **0.47%** | **0.31%** | **0.10%** | Dropped as pipeline outgrew enrichment |
| **Wellness/Health/Fitness** | — | — | **546** | Combined occupation count |
| **MLM Consultants** | — | 8 | 8 | Stable - verified Arbonne/Norwex/Scentsy/Herbalife |

## Primary Lead Sources (Updated Jul 15)

| Source | Count | Type | Notes |
|--------|-------|------|-------|\n| npi_fresno | 11,165 | Healthcare providers | Chiropractors, pharmacists, physicians |\n| fresno_search | 6,441 | Healthcare providers | Nurse practitioners, dentists |\n| chicago_search | 5,089 | Healthcare providers | **MISLABELED - all CA Fresno metro, NOT IL** |\n| irs990 | 3,477 | IRS nonprofit filers | |\n| npi_visalia | 2,961 | Healthcare providers | |\n| npi_clovis | 2,238 | Healthcare providers | |\n| npi_madera | 1,583 | Healthcare providers | |\n| npi_hanford | 1,178 | Healthcare providers | |\n| thatsthem_relative | 994 | Relative links | |\n| npi_tulare | 824 | Healthcare providers | |\n| fec_donor_2010 | 626 | Political donors | |\n| thatsthem_split | 576 | Name-split records | |\n| fec_donor_2014 | 110 | Political donors | |\n| fresno_searxng | 8 | MLM contacts | Score 55, verified MLM consultants |

## Strategic Implications

### The Enrichment Gap — Widening
7,938 → 11,906 leads with only 37 emails (0.31%, down from 0.47%) means the gap is growing. Email enrichment (Holehe on the 66 pending emails) has not kept pace with pipeline growth.

### Pipeline Growth Rate Signal
**50% growth in ~24h is significant.** Likely a bulk data source was added between cycles. Investigate:
1. Which source contributed the ~3,968 new records?
2. Are these quality leads or volume padding?
3. Do any new records have emails?

### The Date Danger — More Urgent
Dream Big Fresno is **Aug 15, 2026** — 32 days from this baseline.
- Enrichment must accelerate NOW
- 66 pending emails (0 verified) is the critical bottleneck
- Even if enrichment starts today, ~3-4 weeks needed for 100-200 verified emails

## Recommended Next Cycle Checks
- [ ] Has email coverage increased from 37?
- [ ] What new source contributed the 3,968-record jump?
- [ ] Pipeline still growing or has bulk import stabilized?
- [ ] Chicago pipeline comparison: still 400K+?
- [ ] New SearXNG leads from this cycle (86) cross-referenced against scraper table?
