# Cycle #599 — Physician/PA + PT Vein Draw-Down (10 deployed)

## 1. Deployment

10 leads (#5817-#5826), 4,242 total (was 4,232), 243 straight cycles.

| Vein | Count | Names |
|------|-------|-------|
| Physician (MD/DO) | 3 | Joshua Day, Nicole Foster, Samantha Gallo (all Fresno) |
| Physician Assistant (PA-C) | 3 | Garrett Austin, Benjamin Bradley, Miguel Castro (all Fresno) |
| Physical Therapist | 4 | Paul Beeghly (Tulare), Russell Biggers (Clovis), Angela Corchado (Fresno), Heather Johnson (Visalia) |

100% Grade A (first+last / first-initial+last / first-only local-parts). Fresno (6) + Tulare (1) + Clovis (1) + Visalia (1).

## 2. Method (reused #596/#597/#598)

- Source: `/tmp/gb_fresno_all.csv` (3,747-row full fresno_search email dump).
- Filter: `/tmp/gb_filter_596.py` (personal-domain whitelist + reduced-local-part EQUALITY gate +
  `^\|+\s*\d+\s*\|` dedup on BOTH email and name). Unchanged.
- Deploy via SAFE-APPEND: `cp leads-found.md leads-found.md.bak.cycle599` + patch header (2 lines) +
  `cat /tmp/gb_append_599.txt >> leads-found.md`.

## 3. Fresh reserve (ground-truth counts, post-#599)

| Sub-vertical | Fresh remain |
|--------------|--------------|
| physician/PA | ~24 (was 30, deployed 6) |
| physical therapist | ~22 (was 26, deployed 4) |
| dietitian | ~27 |
| optometrist | ~22 |
| counselor/social worker | ~20 |
| chiropractor/acupuncturist | ~18 |
| massage/OT | ~15 |
| **Total** | **~148 (~15 more cycles)** |

## 4. Next cycle (#600)

Continue physician/PA (~24) as primary + PT (~22) as filler (same as #599). Then rotate
to dietitian (~27) / optometrist (~22) / chiro (~18) as follow-on veins. No new source
scouting needed.
