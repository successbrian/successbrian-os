# Health Scout — Residual #14 Run (Aug 14, 2026)

**Summary:** 8 net-new people, 10 emails inserted → 608 people / 544 emails cumulative (was 600 / 534).

## Method
Two passes in one cron session:
1. `health_github_harvest.py` (retinopathy p4–5 + gestational p5 page depths) → 6 raw, **5 net-new people**.
2. `health_supplemental.py` (date-qualified `pushed:>2026-08-01` searches across 8 health terms) → 11 raw, **3 net-new people** (7 dupes + 1 placeholder-name skip).

## Net-New Leads (8 people / 10 emails)

| Name | Email(s) | Angle | Tags |
|------|----------|-------|------|
| Ramzi Charradi | ramzi.charradi2@gmail.com | retinopathy p4 | health, diabetes, diabetic-retinopathy |
| Danial Maleki | d.maleki@ut.ac.ir + maleki.danial@yahoo.com | retinopathy p4 | health, diabetes, diabetic-retinopathy |
| Max Kapsecker | max.kapsecker@tum.de | retinopathy p5 | health, diabetes, diabetic-retinopathy |
| Swanand Mhalagi | swan1991m@gmail.com | retinopathy p5 | health, diabetes, diabetic-retinopathy |
| Ben Gerber | bgerber@uic.edu | gestational diabetes p5 (DPP) | health, diabetes, gestational-diabetes |
| Layla Oh | crispylemon7120@gmail.com | retinopathy (date-qualified) | health, diabetes, diabetic-retinopathy |
| Nilotpal Bose | nilotpal17@gmail.com | retinopathy (date-qualified) | health, diabetes, diabetic-retinopathy |
| Kristian Rauhe Harreby | kristianrauhe@gmail.com + kristian@rauhe.dk | t1d-simulator (date-qualified) | health, diabetes, type1-diabetes |

DB IDs: 236989304–236989323.

## Saturation Updates

**Still yielding (push deeper next run):**
- `diabetic+retinopathy+detection` — **3188 repos, p4–5 yielded 4 new.** Push p6–7.

**Thinning/depleted:**
- `gestational+diabetes+prediction` — p5 yielded 1 (Ben Gerber). Thinning; p6 likely empty.

**Date-qualified search (`pushed:>DATE`) still produces net-new at ~99.8% saturation:**
- 8 terms × `pushed:>2026-08-01` → 11 raw, 3 net-new (Layla Oh, Nilotpal Bose, Kristian Rauhe Harreby). 7 dupes (Parinita Malisetty, doris guerra, Jack Antico, ADNAN QURESHI, Kasi Vegisetti, Marienne Dosso all prior-run leads).

## Pitfalls observed
- `"Your Name"` placeholder git author (madhusivabudiredla/DiabetesTracker) passed the 2-word name filter — must skip template-default author names. Consider adding `"your name"` to BAD_NAMES.
- `psql -c "INSERT ... RETURNING id"` returns the command tag `INSERT 0 1` mixed into stdout alongside the id — parse only the digit line before reusing as a FK. (Already noted in db-schema-notes; re-confirmed.)

## Next Run (residual #15)
- `diabetic+retinopathy+detection` p6–7 (3188 repos, last rich vein).
- Re-run date-qualified `pushed:>2026-08-14` on fresh terms — the freshest-repo technique is the reliable path at saturation.
- Add `"your name"` (case-insensitive) to BAD_NAMES filter.
