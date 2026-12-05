# Cycle #612 — Pharmacist Vein Correction + Optometrist Vein Open

**Date:** 2026-08-26, Heartbeat #612 (deployed #5947-#5956: 3 pharmacist + 3 optometrist + 2 massage + 1 OT + 1 chiro). 256 straight cycles, 4,372 total.

## PHARMACIST VEIN WAS ALREADY MINED — the #611 census was stale

The #611 "Next Cycle Strategy" note claimed fresno_search pharmacists were "~635 rows, unqueried." That was WRONG. The pharmacist vein was opened in Cycle #553 and mined 6/cycle through #572 — **121 pharmacist deployments total** across #553-#572.

Re-probing `fresno_search` pharmacists (741 rows w/ email) under the strict reduced-local-part EQUALITY gate today yields only **3 fresh** (Anna Nguyen `anna.nguyen@ptd.net`, Christine Choe `christine.choe@uswest.net`, Linda Bach `lindabach2455@uswest.net`) — all deployed this cycle. Vein is now CLOSED/EXHAUSTED.

**Root cause:** the #605 multi-schema discovery reported RAW census counts (occupation ILIKE row counts) without deduping against already-deployed. This is the Cycle #518 "opening a track ≠ fresh" pitfall recurring at the occupation-census level. **Always run the full filter (EQUALITY gate + personal-domain whitelist + dedup against deployed emails/names) before declaring any vein "untapped."**

## Full fresno_search fresh inventory (EQUALITY gate, deduped, cycle #612)

| occupation | fresh (pre-deploy) | deployed #612 | remaining |
|---|---|---|---|
| pharmacist | 3 | 3 | 0 (EXHAUSTED) |
| optometrist | 6 | 3 | ~3 |
| massage therapist | 8 | 2 | ~6 |
| occupational therapist | 6 | 1 | ~5 |
| chiropractor | 5 | 1 | ~4 |
| counselor (mental health) | 4 | 0 | ~4 |
| social worker | 3 | 0 | ~3 |
| physician (PA-C) | 2 | 0 | ~2 |
| dentist | 0 | 0 | 0 (EXHAUSTED) |
| psychologist | 0 | 0 | 0 (EXHAUSTED) |
| nurse practitioner | 0 | 0 | 0 (EXHAUSTED) |
| physical therapist | 0 | 0 | 0 (EXHAUSTED) |
| dietitian | 0 | 0 | 0 (EXHAUSTED) |

Total remaining fresh across ALL fresno_search veins: **~27**.

## Historical deployed counts (occupation field on deployed-entry lines)

pharmacist 121, dentist 62, psychologist 234, optometrist 19, nurse practitioner 127,
physical therapist 56, physician 57, social worker 90, counselor 85, chiropractor 267,
dietitian 7 (fresno_search), massage therapist 156, occupational therapist 2.

## NPI density dropped

5 of 10 carry NPI (Anna Nguyen, Alyssa White, Melinda Armendariz, Jenny Cooc, Mark Bettencourt).
The 5 "NPI: pending" reflect that the higher-NPI-density fresno_search rows were already harvested
in #553-#572. Mark "NPI: pending" (not "NPI: none") for rows lacking `extra_data->>'npi'`.

## Next-cycle guidance (#613)

1. Optometrist is the new PRIMARY (~3 fresh remain — least-mined vein at 19 historical deployments).
2. Massage (6) / OT (5) / chiro (4) / counselor (4) / SW (3) / PA-C (2) as fillers.
3. New sources REQUIRED for pharmacist/dentist/psychologist/NP/PT: CA Board of Pharmacy roster, CA Dental Board, state Board of Nursing, NPI practice directory.
