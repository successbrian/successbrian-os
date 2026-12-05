# Cycle #596 — Physician/PA + PT Vein Draw-Down (10 deployed)

## 1. Deployment

10 leads (#5787-#5796), 4,212 total (was 4,202), 240 straight cycles.

| Vein | Count | Names |
|------|-------|-------|
| Physician (MD/DO) | 3 | Ana Ali (Fresno), Stephanie Conte (Visalia), Curtis Tanner (Madera) |
| Physician Assistant (PA-C) | 3 | Joseph Bender, Vanessa Dowd, Jenna Reading (all Fresno) |
| Physical Therapist | 4 | Andrew Alvarez, Joshua Friesen (Fresno), Myraelen Aguilar (Madera), Kevin Rodriguez (Visalia) |

100% Grade A (first+last / last+first local-parts). Visalia + Madera geographic expansion.

## 2. Classification refinement (key technique)

The #595 `classify()` treated every `'physician' in occupation` as PHYS, which would
silently fold in two contaminants. Corrected classifier:

- **PT:** `'physical therap' in o`
- **PA (physician assistant):** `' - physician' in o` (dash form: "PA-C - Physician",
  "p.a. - physician") OR `o.startswith('physician assistan')`
- **PHYS (MD/DO):** `o == 'physician'` OR o in {family medicine, internal medicine *,
  psychiatry & neurology, neurology}
- **EXCLUDE from physician vein:** `chiropractor, sports physician` (a DC, belongs in
  chiro vein) and `pa-c - pharmacist` (a pharmacist, not a PA).

Discover script reused `/tmp/gb_fresno_all.csv` (3,747-row full fresno_search email dump)
+ `/tmp/gb_filter_596.py` (whitelist + reduced-local-part EQUALITY gate + corrected
`^\|+\s*\d+\s*\|` dedup on both email AND name).

## 3. Fresh reserve (ground-truth counts, post-#596)

| Sub-vertical | Fresh remain |
|--------------|--------------|
| physician/PA | ~42 (was 48, deployed 6) |
| physical therapist | ~34 (was 38, deployed 4) |
| dietitian | ~27 |
| optometrist | ~22 |
| counselor/social worker | ~20 |
| chiropractor/acupuncturist | ~18 |
| massage/OT | ~15 |
| **Total** | **~178 (~18 more cycles)** |

## 4. Next cycle (#597)

Continue physician/PA (~42) as primary + PT (~34) as filler (same as #596). Then rotate
to dietitian (~27) / optometrist (~22) / chiro (~18) as follow-on veins. No new source
scouting needed.
