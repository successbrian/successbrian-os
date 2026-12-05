# Health Scout — Residual #16 Run (Aug 14, 2026, 16:15 CDT)

**Summary:** 8 net-new people / 8 emails → 644 people / 580 emails cumulative (was 636 / 572).

## Method
Two passes in one cron session:
1. Date-qualified sweep `pushed:>2026-08-13` (18 terms, sort=updated) → 7 raw, **0 net-new** (all 7 dupes — window now fully swept by the earlier 4th-cycle run that used `pushed:>2026-08-12`).
2. Retinopathy page-depth scan (date-independent) → **8 net-new** across detection p9-11, classification p1, segmentation p1.

## Net-New Leads (8 people / 8 emails)

| First | Last | Email | Repo | Angle |
|-------|------|-------|------|-------|
| Aditya | Surana | to.adityasurana@gmail.com | adityasurana/APTOS-Blindness-Detection-Kaggle (5★) | retinopathy detection p9 |
| Mohammad | Masudur Rahman | masudurism@gmail.com | themasudur/Diabetic-Retinopathy-Detection (5★) | retinopathy detection p9 |
| Sumit | Saha | sumit.saha666@gmail.com | ss-is-master-chief/diabetic.retinopathy__deep.learning (5★) | retinopathy detection p9 |
| Sneha | Gathani | snehadms@gmail.com | sneha-gathani/Diabetic-Retinopathy-Detection (5★) | retinopathy detection p10 |
| Rasim | Akhunzyanov | brotherofken@gmail.com | dudevil/DRD (5★) | retinopathy detection p10 |
| Dong | Huk Park | dong.huk.park@berkeley.edu | Seth-Park/fundus-diabetes-detection (4★) | retinopathy detection p11 |
| Evan | Peterson | evan.peterson@lifeomic.com | nkicsl/DDR-dataset (130★) | retinopathy segmentation p1 |
| Song | Guo | guomugong@hotmail.com | nkicsl/DDR-dataset (130★) | retinopathy segmentation p1 |

DB IDs: 237121721–237121725, 237122372–237122374.

## Dupes caught (9)
Date-qualified `>2026-08-13` → Rushi Patel, Nilotpal Bose, Yannis Karagiannidis, Arpit Jha, Chhavi Inani, Jack Antico, Yoseph Franco (all prior-run leads).
Retinopathy → Rishi Swethan (×2 emails), Ramzi Charradi (residual #14).

## Saturation Updates

**CONFIRMED SATURATED:**
- Date-qualified `pushed:>2026-08-13` — 7/7 dupes. Window swept by the 4th-cycle (`>2026-08-12`) + this run. Next run must use `pushed:>2026-08-14` or later.
- `diabetic+retinopathy+classification` p1 — Rishi Swethan dupe.
- `retinopathy+diabetes+deep+learning` p1 — 0 net-new (non-health skip).

**Still yielding (push deeper):**
- `diabetic+retinopathy+detection` p9-11 → 6 net-new. Push p12+.
- `diabetic+retinopathy+segmentation` p1 → 2 net-new (DDR-dataset). Push p2+. NOTE: big dataset repos like `nkicsl/DDR-dataset` (130★) yield MULTIPLE contributors — harvest all commit authors, not just the first.

## Pitfalls / notes
- The DDR-dataset repo is an academic dataset repo with multiple individual contributors (Evan Peterson @lifeomic.com, Song Guo @hotmail.com). Don't treat "dataset" repos as org-only — they carry real academic contributor emails.
- Search rate limit (10/min) fires when running two harvest scripts back-to-back without a gap. Add `time.sleep(7)` between search calls (already in health_retinopathy2.py continuation).
