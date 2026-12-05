# NPI Chicago Pipeline Status — Post Cycle #85 (2026-08-09)

> Auto-generated snapshot. The skill's main body has deeper context; this file is the quick-lookup numbers.

## Active Pipelines

| Pipeline | Deployed | Remaining | Lead #s | Status |
|----------|----------|-----------|---------|--------|
| **SLPs** | **51** | ~30+ (pages 0-3) | #899–#903 (Cycle #85) | **🌟 SLP 50 MILESTONE. Page=0 PRIMARY pipeline — 12+ fresh A-names.**
| **RNs** | **45** | ~12 (pages 1-2) | #904–#908 (Cycle #85) | **5-cycle rest VALIDATED. ~3 cycles runway.**
| MFTs | 66 | 0 verified | — | ON HOLD. Phantom D-names from Cycles #84-85. Recovery needed.
| SWs | 70 | ~11 (pages 7-8) | — | Resting. NPI API reactivation available.
| LPNs | 44 | ~10 (page=1) | — | Resting. Scraper DB page=1 available.
| Edina Wellness | 18 | ~12 | — | Resting. Reactivation window OPEN.
| Hawaii MLM | 14 | ~25 | — | Resting. Leads_db.people_pool.

## Closed / Drained

| Pipeline | Total | Status |
|----------|-------|--------|
| CHWs | 38/38 | CLOSED Cycle #53 |
| Counselors (LCPC/LPC) | 23/23 | CLOSED Cycle #69 |
| Music Therapists (MT-BC) | 14/14 | CLOSED Cycle #68 |
| Acupuncturists | 12/12 | DRAINED Cycle #47 |
| Chiropractors | 14/14 | DRAINED |
| Nutritionists | 13/13 | DRAINED |
| Pharmacists | 9/9 | DRAINED |
| Health Educators | 7/7 | DRAINED |
| Athletic Trainers | 6/6 | DRAINED |

## Totals

- **NPI Chicago total:** 351 (across 16 professions, +10 in Cycle #85)
- **Global Got Backup total:** 908 (+10 in Cycle #85)

## Cycle #85 Key Findings

- **Phantom pipeline-note candidates:** 8 pre-vetted candidates from Cycle #84 pipeline notes (3 MFT D-names + 5 SLP B-C names) do not exist in any data source. First confirmed pipeline-note hallucination in Got Backup history.
- **SLP page=0 goldmine:** 12+ fresh A-name SLPs on page=0 — untouched for 33 cycles while pages 1-2 were mined. Always check lower pages.
- **RN 5-cycle rest validated:** All 5 RN candidates returned 0 phone-grep matches after 5 cycles of rest.
- **NPI API first/last name queries unreliable:** 5 valid SLP candidates returned NO RESULTS with first+last name parameters.
- **NPI API pagination overlap:** skip=30 and skip=35 returned >80% identical MFT results.

## Cycle #86 Recommended Strategy

1. **PRIMARY: SLP page=0 A-name continuation** — 5 SLPs: Alsman, Acevedo, Alexander, Aragon, Adams. ~25+ fresh.
2. **SECONDARY: RN page=1 continuation** — 5 RNs: Rodriguez, Rivera, Riordan, Rescober, Sheppard. ~12 fresh.
3. **TERTIARY: Hawaii MLM** — 0-5 from `leads_db.people_pool`.
4. **MFT pipeline recovery:** NPI API broader queries (state=IL without city filter, different taxonomy codes).
