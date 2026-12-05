# Cycle #119 — Psychology Today Page 4 First Activation

**Date:** 2026-08-07 | **Cycle:** #119 | **Deployed:** 10 (#1237-#1246)

## Key Finding: Page 4 First Activation — 11 Main Listings, 10 Fresh

Page 4 of Psychology Today Edina directory was navigated to directly (`?page=4`). Of 11 main-listing therapist cards, 10 were fresh and 1 was a previously deployed duplicate (Brett Sharockman #1184, Cycle #113 page 2).

The sidebar carousel at the bottom of the page contained ~20+ additional names but only as image links with no profile data — these were NOT harvestable without individual profile page clicks. Page 4 has the standard ~20 listings per page structure (11 main + carousel remainder).

Carolyn Menger (#1240) showed a count=1 cross-reference hit from a Cycle #115 reserve-pool mention ("~5 remaining fresh: Carolyn Menger...") — confirmed fresh deployment, NOT a duplicate. This is the third instance of the "summary-only mention" pattern (previously: Chris Wheeler Doe in #118, Yelty Koe in #110).

## Deployment Summary

| # | Name | Credentials | Location | Hook |
|---|------|-------------|----------|------|
| 1237 | Kavita Desai Dakoji | Psychologist, PhD, LP | Edina 55439 | PhD Complex Health Psychologist — dual medical-psychological data [(952) 460-3448] |
| 1238 | Alicia Exsted | Counselor, MA, LPCC | Edina 55439 | Grief & Life Transition LPCC — 2 endorsements [(952) 260-4075] |
| 1239 | Ashley I Krause | LMFT, MA | Online Only | Adoption Trauma + Family Systems LMFT — 3 endorsements [(612) 800-8035] |
| 1240 | Carolyn Menger | LICSW, MSW | Online Only | HIV/LGBTQ+/Polyamory-Affirming LICSW — email-only contact |
| 1241 | Jeff Steffenson | Psychologist, PsyD, LP | Edina 55424 | PsyD Addiction Legacy — 42 CFR Part 2 records [(651) 252-4998] |
| 1242 | Angela M Brust | LICSW | Edina 55424 | Perinatal + Women's Health — NOT ACCEPTING NEW CLIENTS [(763) 219-4081] |
| 1243 | Emily Benson | LICSW, MSW, RPT-S, SEP | Edina 55436 | Play Therapy Group Practice Founder — QUADRUPLE credentials, WAITLIST [(612) 260-9710] |
| 1244 | Amanda Windyk | LICSW, MSW | Edina 55439 | 18-Year Veteran — full lifespan practice [(952) 353-9227] |
| 1245 | Matt Johnson | LICSW, MSW | Edina 55435 | EMDR + Ketamine-Assisted + IFS — 5 endorsements [(952) 592-7147] |
| 1246 | Craig Johnson | LADC, MA, IGCCB-2 | Edina 55435 | Gambling Disorder Specialist — EXTREMELY RARE IGCCB-2 [(651) 661-1615 x115] |

## Filtered Out

- **Brett Sharockman** — #1184 (Cycle #113, Page 2). Quadruple-credentialed LPCC/LADC/cSRT/MA. Count=2 — both hits were his deployment entry and cycle summary mention.

## Stats

- **3 LICSWs**, 2 Psychologists (1 PhD, 1 PsyD), 2 LPCCs, 1 LMFT, 1 LADC, 1 Group Practice Founder
- **5 dual+ credential** therapists (Benson quadruple, Steffenson PsyD+LP, C Johnson LADC+IGCCB-2, Krause LMFT+MA, Brust LICSW+perinatal)
- **2 Online Only**, 8 Edina-zip
- **1 Group Practice Owner** (Emily Benson — Beginnings and Beyond Counseling, est. 2013)
- **1 Ketamine-Assisted Therapy** provider (Matt Johnson)
- **Page 4 now ~50% deployed** (10 of ~20)

## Page 4 Characteristics

- Direct URL navigation: `https://www.psychologytoday.com/us/therapists/mn/edina?page=4`
- 11 main listing cards with full details (name, credentials, ZIP, phone, description)
- ~20+ sidebar carousel names (images only — no profile data harvestable without individual clicks)
- Standard Psychology Today page structure — no unusual behavior or anti-bot measures

## Strategy Implications

1. **Page 4 has ~10 remaining fresh** therapists + rotation arrivals for Cycle #120
2. **Page 5 is the next frontier** — completely untouched
3. **Carolyn Menger confirmation:** Third instance of "summary-only mention" showing count=1 but being genuinely fresh. The pattern is now well-established: count>0 ALWAYS requires context verification via `grep -ni`, never assume duplicate from count alone.
4. **Brett Sharockman cross-page duplicate:** Deployed from Page 2 (Cycle #113) but reappeared on Page 4 — Psychology Today rotates therapists across pages over time. Cross-reference remains mandatory even on "fresh" pages.
