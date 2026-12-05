# Atlanta Scout — Cycle 119 Report (Jul 13, 2026)

## Pipeline Snapshot
| Metric | Value |
|--------|-------|
| Total pipeline | 420,038 |
| Unique people | 383,600 |
| Elite (90-99) | 37,355 |
| Strong (70-89) | 2,121 |
| Good (50-69) | 66,684 |
| Baseline (40-49) | 144,376 |
| Weak (<40) | 169,502 |
| With email | 41,266 (10.8%) |
| Sent to | 6,494 unique |
| Opens | **0** |
| Ready to send (≥40, never sent) | 243,807 |

## Gaps Discovered

### 1. MLM Data: EMPTY
Despite 420K leads in the Atlanta pipeline, **zero MLM affiliations exist**. The `people.mlm_affiliations` table has no entries for `oliabo_atlanta` pipeline. The `people.mlm_companies` array only has `oliabo` entries (114). No Arbonne, Beachbody, Herbalife, Monat, Norwex, or any other MLM company data.

**Impact:** The send engine has no way to personalize emails with MLM background context. Every email sent to the pipeline lacks the MLM-curious/experienced angle.

**Root cause:** NPI providers and FEC donors don't include MLM affiliation. The church staff, legacy obituaries, and property records don't either. No dedicated MLM consultant discovery cycle has been run for Atlanta.

**Recommendation:** Run a targeted MLM consultant discovery cycle for Atlanta, similar to the Edina cycle that found Kris Holbrook (Norwex #1 US) and Suzanne Holt (Norwex 15yr). Search for "Atlanta {company} independent consultant" sites.

### 2. Zero Email Opens — Deliverability Red Flag
6,494 unique people sent emails, **0 opens**. This is worse than a "sub-1% open rate" — it's zero. Possible causes:
- All emails going to spam (sending domain reputation)
- Tracking pixel broken (host on successbrianvps.com:7777 may be down)
- Emails hitting non-existent mailboxes (holehe validation may be insufficient for deliverability)
- Content triggers causing Gmail/Outlook bulk filtering

**Recommendation:** Send a test email to a known-working personal inbox and verify the tracking pixel fires. Check MXToolbox for sending domain reputation.

### 3. Stale Discovery
Zero new leads added in the last 24 hours. The most recent additions were `gsccca_lien` (property records) — low-quality. The pipeline has been static for several days.

### 4. NPI Coverage Is Exhausted
Every Atlanta metro suburb with population > 5K has 600-3,700 NPI providers already in the pipeline. New NPI discoveries are limited to tiny towns (brooks, woolsey — single-digit provider counts). NPI as a lead source for Atlanta is functionally tapped out.

## New Leads This Cycle
- **33** NPI providers from small GA suburbs (brooks, woolsey, grantville, greenville, hogansville, moreland, palmetto, warm springs)
- **17** pipeline-linked
- Also checked Peachtree Christian Church: 14 staff already in DB

## Top Sources in Pipeline
1. npi_drjerryzoom: 144,198
2. oliabo: 38,606
3. frazer_cms_funeral_atlanta: 33,208
4. fec_donor_2010: 27,316
5. npi_atlanta: 20,542
6. irs990: 19,596
7. legacy_atlanta_ajc: 11,419
8. npi_atlanta_suburb: 10,456
9. thatsthem_relative: 6,934
10. msv_verified: 5,037

## Raw Leads in ecosystem_central.oliabo_leads
2,383 raw Atlanta leads exist, mostly from:
- people_unified:GA_atlanta (1,056, all with email)
- tracey_biller:nutrition_networkers (432, all with email)
- linkedin.com (295, 165 with email)
- Various small sources (wellness push, earthley, msv-relatives, massagebook)

## Next Cycle Priority
1. **MLM consultant discovery** — direct web searches for Atlanta-area MLM reps
2. **Test email deliverability** — confirm tracking pixel works
3. **Church staff expansion** — Atlanta has 100+ large churches; only 3 church sources in pipeline
4. **Wellness event prospecting** — Jul 31 SCW Atlanta MANIA is the next big event
