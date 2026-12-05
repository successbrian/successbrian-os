# NPI Chicago Pipeline Status — Post Cycle #86 (2026-08-09)

> Auto-generated snapshot. The skill's main body has deeper context; this file is the quick-lookup numbers.

## Active Pipelines

| Pipeline | Deployed | Remaining | Lead #s | Status |
|----------|----------|-----------|---------|--------|
| **SLPs** | **56** | ~25+ (pages 0-3) | #909–#913 (Cycle #86) | **PRIMARY pipeline. Page=0 A-name continuation delivering 5/cycle clean. Deepest runway at ~25 fresh.**
| **RNs** | **50** | ~9 (pages 1-2) | #914–#918 (Cycle #86) | **🌟 RN 50 MILESTONE. ~2 cycles runway. 4th NPI Chicago profession to 50.**
| **MFTs** | 66 | **~27 fresh (RECOVERED)** | — | **🌟 RECOVERED Cycle #86. NPI API `state=IL` without city filter returned 41 Chicago MFTs — 27 phone-grep clean. Restart Cycle #87.**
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

- **NPI Chicago total:** 361 (across 16 professions, +10 in Cycle #86)
- **Global Got Backup total:** 918 (+10 in Cycle #86)

## Cycle #86 Key Findings

- **SLP page=0 continues delivering clean:** 5 more A-name SLPs deployed with zero phone-grep matches. ~7 fresh A-names remain on page=0 alone.
- **RN 50 MILESTONE:** The RN vertical crosses 50 — 4th NPI Chicago profession to do so (after SWs 70, MFTs 66, SLPs 56). Consistent 5/cycle velocity since Cycle #55.
- **MFT pipeline RECOVERED:** The NPI API `state=IL` query WITHOUT `city=Chicago` returned 41 Chicago-area MFTs — 27/41 phone-grep clean. The city filter was too restrictive for narrow taxonomies. Top fresh candidates: Bithynia Abarca (847-680-2715 LMFT), Linda Abdelsayed (312-620-1453), Wendy Abraham (630-428-7890 LMFT), Ayda Ad Astra (847-859-9862 LMFT), Amanda Adams (312-554-5851 LMFT).
- **Pipeline-note pre-vetting is now two-step:** All Cycle #86 candidates were independently re-verified against scraper DB + phone-grep before deployment. The Cycle #85 phantom-candidate lesson is codified.

## Cycle #87 Recommended Strategy

1. **PRIMARY: MFT pipeline RESTART** — 5 fresh MFTs from NPI API: Bithynia Abarca (847), Linda Abdelsayed (312), Wendy Abraham (630), Ayda Ad Astra (847), Amanda Adams (312). ~22 more fresh from the 41-name batch.
2. **SECONDARY: SLP page=0 continuation** — 5 more A-name SLPs: Lauren Akinlawon (708), Maha Adnan (708), Elisabeth Abbatacola (815), Ellen Adler (847), Isabella Aguilar (312). ~20 fresh remaining on pages 0-1.
3. **TERTIARY: RN page=1-2 continuation** — 5 RNs: Seaquist (847), Shideler (708), Smith (312), Springer (312), Sygaco (708). ~2 cycles runway.
4. **QUATERNARY: Hawaii MLM** — 0-5 from `leads_db.people_pool`.
