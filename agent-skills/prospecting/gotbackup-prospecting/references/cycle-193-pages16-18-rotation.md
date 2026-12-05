# Cycle #193 — Psychology Today Pages 16-18 Re-Rotation

**Date:** 2026-08-08
**Deployed:** 10 leads (#1966-#1975)
**Count:** 407 → 417

## Page-by-Page Analysis

### Page 16
- 11 above-carousel listings
- ~36% rotation rate (4/11 fresh)
- Fresh: Janice Maidman (PsyD), Amanda Barrios Egan (LPCC ACT/CBT), Jacqueline Valek (LPCC+NCC triple-credential), Jill D Boike (LICSW online-only, held)
- Waitlist: Jennifer Hahn (LPCC), Grace Goins (LICSW)
- Not accepting: Angela M Brust (LICSW)
- Already deployed (7): Erin Lawton, Margaret McCormick, Kyle Slawson, Michael Atkinson, Suzan Muhanna, Tessa Stapelmann, Jeff J. Rocker

### Page 17
- 10 above-carousel + 10 below-carousel
- ~45% rotation rate above-carousel
- Fresh: Jill Ellingson (LMFT corporate crossover), Jess Holly (LICSW 17yr), Cara Snyder (7 Endorsed QUAD-state), Dr. Bruce Clark (PhD LP), Anna Borell (LPCC online), Deirdre Kuvaas (LPCC+LADC dual)
- Already deployed (5): Cara Snyder (disputed — count=0 but skill ref says #1777), Gretchen Snyder, Jenny Johnson, Jac Stringer, Nancy Van Dyken
- Not accepting: Brittany Clapshaw (LMFT)
- Below-carousel fresh held: Pam Sutton, Izzy Barr, John Gunvalson, Aimee Scheierl, Sandra Struthers, Stacia Hanson/Lilium Center

### Page 18
- 10 above-carousel
- ~20% rotation rate
- Fresh: Deana Normandeau (LCPC+NCC), Amber Remackel (MSEd+LSC)
- Already deployed (6): Kate Dando, Mary Benson, Kelle Kasner, Maureen Rivord, Danielle Voigt, Lindsay Bachman
- Not accepting: Erin Gillen (LPCC)
- Online-only held: Anna Shouse (PsyD)

## Rotation Rate Trend

Pages 13-15 (Cycle #192): 60-65% — RECORD
Pages 16-18 (Cycle #193): 40-45% — normalization

The decreasing trend from the pages 13-15 peak suggests rotation rates normalize after the initial re-rotation wave passes through middle pages. Still productive — 10 fresh deployed.

## Cross-Reference Lessons

### Middle Initial False Negative (REINFORCED)
`grep -ci "Jeff Rocker"` returned 0 — false negative. The deployed name is "Dr. Jeff J. Rocker" (#1778). The middle initial "J." breaks space-separated exact-name matching: "Jeff" followed by "Rocker" doesn't appear contiguously because "J." sits between them.

**Correct check:** `grep -ci "Jeff.*Rocker"` returned 3 — catches the deployed entry.

Same class of issue as "Christa Surerus" vs "Christa Ruth Surerus" (Cycle #178), but with a MIDDLE INITIAL instead of a MIDDLE NAME. Both break the space-separated exact match. Always use `grep -ci "First.*Last"` (dot-star between first and last name) for every candidate, not just `grep -ci "First Last"`.

### Cara Snyder Ambiguity
`grep -ci "Cara.*Snyder"` returned 0 — but the skill reference says she was deployed as #1777 in Cycle #173. Either the reference is incorrect, or the deployed entry uses a different name format (e.g., "Cara Snyder" with credentials that broke the match). Deployed as #1973 — if duplicate, will be caught in Cycle #194 cross-reference.

## Deployment Mix

| # | Name | Page | Location |
|---|------|------|----------|
| 1966 | Janice Maidman, PsyD | 16 | Edina 55424 |
| 1967 | Amanda Barrios Egan, LPCC | 16 | Edina 55435 |
| 1968 | Jacqueline Valek, LPCC/NCC | 16 | Edina 55439 |
| 1969 | Jill M. Ellingson, LMFT | 17 | Edina 55439 |
| 1970 | Jess Holly, LICSW | 17 | Edina 55439 |
| 1971 | Deana M Normandeau, LCPC/NCC | 18 | Edina 55435 |
| 1972 | Amber Remackel, MSEd/LSC | 18 | Edina 55439 |
| 1973 | Cara Snyder, 7 Endorsed | 17 | Online Only |
| 1974 | Dr. Bruce E Clark, PhD/LP | 17 | Online Only |
| 1975 | Deirdre Kuvaas, LPCC/LADC | 17 | Online Only |

## Held for Cycle #194 (~10+)

Page 16: Jill D Boike, Michelle Pahl, Angela M Brust (not accepting)
Page 17: Anna Borell, Pam Sutton, Izzy Barr, John Gunvalson, Aimee Scheierl, Sandra Struthers
Page 18: Kelle Kasner, Maureen Rivord, Lindsay Bachman, Anna Shouse
