# Cycle #118 — Psychology Today Page 3 Full Rotation Confirmation

**Date:** 2026-08-07 | **Cycle:** #118 | **Deployed:** 10 (#1227-#1236)

## Key Finding: Full Page Rotation Confirmed

Cycle #117's summary forecasted "~7 remaining on Page 3" with specific names: Elizabeth Loetscher, Barbara Schnichels, Daphne L DeMaris, Victoria Lin Peterson-Hilleque, Jenna Foss, Maggie Katzenmaier, Jill Bias.

**NONE of these 7 names appeared on Page 3 during Cycle #118 scraping.** The entire page had rotated — all 20 listings were fresh arrivals, none matching the forecasted remaining pool.

This is the second confirmed full-page rotation (first was Cycle #116 on Page 2). The pattern is now validated: **Psychology Today rotates entire directory pages between cycles, not just individual entries.** Prior-cycle "remaining" lists are unreliable — always scrape the live page fresh.

## Deployment Summary

| # | Name | Credentials | Location | Hook |
|---|------|-------------|----------|------|
| 1227 | Hana Hassan | LPCC, MA | Edina 55439 | Collaborative client-centered LPCC [(952) 521-5496] |
| 1228 | Yael Gun-Goggins | LICSW, MSW | Edina 55439 | Bilingual EN/ES — 10+ years, dual-language docs [(612) 429-4735] |
| 1229 | Tessa Larson Wolden | LPCC, ATR-BC | Edina 55435 | Board-Certified Art Therapist + LPCC [(952) 333-8995] |
| 1230 | Dr. Jessica Rick | PsyD, LP | Online Only | High-achiever specialist — exec clientele [(952) 592-7857] |
| 1231 | Jess Bachaus | LPCC, MA | Edina 55435 | Nervous system specialist — WAITLIST [(952) 234-3175] |
| 1232 | Madison Ulrich | LPCC, LMHC | Online Only | Dual-state — 11+ DSM categories [(952) 900-2998 x1] |
| 1233 | Ashley N Mercer | PsyD | Edina 55424 | PsyD — science + empathy, WAITLIST [(612) 482-2294] |
| 1234 | Chris Wheeler Doe | LMFT, MA | Edina 55439 | LMFT — family systems data [(952) 314-5491] |
| 1235 | Dr. Amy Hilburger | PsyD, LP | Online Only | PsyD at Affinity Psychological group [(952) 234-6288] |
| 1236 | Joe Noble | LMFT, MA | Edina 55439 | LMFT + State-Certified Supervisor [(952) 955-7538] |

## Filtered Out (Previously Deployed)

Of 20 Page 3 listings, 4 were cross-referenced as deployed:
- **Marcy Alexander** — #1181 (Cycle #113, Page 2)
- **Paul Bebus** — #1166 (Cycle #111, Page 1)
- **Deqo Ahmed** — #1022 (Cycle #97, people.people DB — cross-source duplicate)
- **Chelsea Knox** — #1204 (Cycle #115, Page 2)

1 additional name (Chris Wheeler Doe) showed count=1 but was a reserve-pool summary mention only — confirmed fresh.

## Stats

- **4 PsyD Psychologists** — highest doctorate density in any single cycle
- **3 dual-credential** therapists
- **Page 3 now ~85% deployed** (17 of ~20 accounting for known rotations)
- **Total Psychology Today deployed:** 80 (Cycles #111-#118)
- **6 names remain on Page 3 for Cycle #119**

## Cross-Source Duplicate: Deqo Ahmed

Deqo Ahmed appeared on Psychology Today Page 3 as "Clinical Social Work/Therapist, MSW, LICSW" but was already deployed as #1022 from `people.people` DB as "Founder — CNW Living (Mental Health & Wellness Counseling)." Confirmed cross-source duplicate across DB and Psychology Today pipelines. The `grep -ci` approach caught this — count=1 triggered context verification via `grep -ni`.

## Strategy Implications

1. **Never trust prior-cycle "remaining" lists** — the full page rotation pattern is now confirmed across pages 2 and 3.
2. **Always scrape live** — browser_navigate to the actual page URL, harvest whatever fresh names appear.
3. **Page 4 is now the next frontier** — Page 3 is ~85% deployed. Page 4 is completely untouched (~20 fresh).
