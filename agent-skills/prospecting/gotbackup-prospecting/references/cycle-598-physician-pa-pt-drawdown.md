# Cycle #598 — Physician/PA + PT Vein Draw-Down (10 deployed)

## 1. Deployment

10 leads (#5807-#5816), 4,232 total (was 4,222), 242 straight cycles.

| Vein | Count | Names |
|------|-------|-------|
| Physician (MD/DO) | 3 | Christopher Cortez (Fresno), Victor Gunn (Clovis), Robert Sirrine (Madera) |
| Physician Assistant (PA-C) | 3 | Jacqueline Gomez, Christopher Kampfe, Sarah Mastronardi (all Fresno) |
| Physical Therapist | 4 | Ceferino Aquino (Fresno), Derek Hansen (Tulare), Larry Nava (Visalia), Ryan Gil (Fresno) |

100% Grade A (first+last / first-initial+last local-parts). Tulare newly opened.

## 2. Method (reused #596/#597)

- Source: `/tmp/gb_fresno_all.csv` (3,747-row full fresno_search email dump).
- Filter: `/tmp/gb_filter_596.py` (personal-domain whitelist + reduced-local-part EQUALITY gate +
  `^\|+\s*\d+\s*\|` dedup on BOTH email and name). Unchanged from #596.
- Deploy via SAFE-APPEND: `cp leads-found.md leads-found.md.bak.cycle598` + patch header +
  `cat /tmp/gb_append_598.txt >> leads-found.md`.

## 3. Fresh reserve (ground-truth counts, post-#598)

| Sub-vertical | Fresh remain |
|--------------|--------------|
| physician/PA | ~30 (was 36, deployed 6) |
| physical therapist | ~26 (was 30, deployed 4) |
| dietitian | ~27 |
| optometrist | ~22 |
| counselor/social worker | ~20 |
| chiropractor/acupuncturist | ~18 |
| massage/OT | ~15 |
| **Total** | **~158 (~16 more cycles)** |

## 4. Next cycle (#599)

Continue physician/PA (~30) as primary + PT (~26) as filler (same as #598). Then rotate
to dietitian (~27) / optometrist (~22) / chiro (~18) as follow-on veins. No new source
scouting needed.
