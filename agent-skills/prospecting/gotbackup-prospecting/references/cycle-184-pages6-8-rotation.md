# Cycle #184 — Psychology Today Pages 6-8 Rotation Harvest

**Date:** 2026-08-08 | **Heartbeat:** #184 | **10 deployed (#1876-#1885)**

## Source

Psychology Today Edina directory pages 6-8 rotation harvest. First systematic re-rotation since Cycle #168 (~16 cycles ago).

## Scraping Method

Three browser sessions (`browser_navigate` to `?page=6`, `?page=7`, `?page=8`), names extracted via `browser_console` with `document.querySelectorAll('a[href*="/us/therapists/"]')`, phones extracted via `document.body.innerText.match(/\(\d{3}\).../)`. All data compiled into a Python cross-reference script at `/tmp/gb_crossref_cycle184.py`.

## Results

| Metric | Value |
|--------|-------|
| Total cards across 3 pages | ~57 |
| Fresh candidates (not in leads file) | 27 |
| Duplicates filtered | 29 |
| No-phone excluded | 1 (Leah N Shanks) |
| Rotation rate | ~47% |
| Leads deployed | 10 |

## Rotation Rate — MAJOR FINDING

Pages 6-8 showed the HIGHEST rotation rate (~47%) of any page group in re-rotation phase. This confirms a monotonic trend:

| Page Group | Rotation Rate | Cycle | Cycles Since Last Rotation |
|------------|--------------|-------|---------------------------|
| Pages 1-3 | ~16% | #182 | ~14 |
| Pages 4-5 | ~25% | #183 | ~15 |
| **Pages 6-8** | **~47%** | **#184** | **~16** |

**Confirmed: Deeper pages rotate faster.** The trend is now validated across three independent data points with monotonic increase. This is a durable insight for future re-rotation cycles: prioritize deeper pages for higher yield.

## Deployed Leads

| # | Name | Credentials | Location | Phone | Key Trait |
|---|------|-------------|----------|-------|-----------|
| 1876 | Meridee Rilen | PsyD, LP | Edina 55439 | (612) 268-5858 | 9 ENDORSED — most endorsed across p6-8 |
| 1877 | Chelsea Knox | Pre-Licensed, MSE, MS, LADC | Edina 55424 | (952) 900-6647 | Justice-involved/incarceration reentry |
| 1878 | Michael Atkinson | MA, LPCC | Edina 55439 | (952) 243-5405 | MEN'S THERAPY specialist |
| 1879 | Craig Johnson | MA, LADC, IGCCB-2 | Edina 55435 | (651) 661-1615 x115 | RARE IGCCB-2 gambling disorder |
| 1880 | Tandra M. Okanu | MA, LMFT | Edina 55439 | (952) 260-1650 x1 | Culturally responsive IFS |
| 1881 | Molly Pavek | MA, LPCC | Edina 55439 | (952) 295-4823 | 2 Endorsed LPCC |
| 1882 | Kate Manning Moberg | MA, Pre-Licensed | Edina 55439 | (952) 260-7141 | Postpartum depression/anxiety |
| 1883 | Chanel Flower | LICSW | Online Only | (612) 425-1755 | FIRST RESPONDERS specialist |
| 1884 | Holly Moser | MS, LPC | Edina 55439 | (952) 592-5388 | Transgender/nonbinary youth |
| 1885 | Elliott Manago-Lawler | LICSW, PMH-C | Edina 55435 | (612) 979-2555 | Perinatal mental health (PMH-C) |

## New Credential Types Discovered

- **IGCCB-2** — International Gambling Counselor Certification Board, Level 2 (Craig Johnson #1879). First gambling-specific credential in the pipeline.
- **PMH-C** — Perinatal Mental Health Certified (Elliott Manago-Lawler #1885). Second PMH-C in pipeline after #1443.
- **MHP** — Mental Health Professional (Danielle Mohie, not deployed). Minnesota-specific pre-licensure designation.
- **E-Pspr** — previously seen, re-confirmed (Dr. Anastasia Ristau, already deployed).

## Cross-Reference Highlights

- Dan Wise appeared as "Dan Wise" on page 6 but was already deployed as "Dr. Dan Wise" (#1343) — the cross-reference exact-name match failed but the last-name fallback caught "Wise" with count=1. Manually verified: same person (same phone, credentials). Correctly excluded.
- Page 8 below-carousel had multiple already-deployed names from very recent cycles: Dr. Amy Hilburger (#1861), Megan Gassner (#1859), Mary Elizabeth Youngquist (#1873), Katie Fleuriet. This confirms early-page deployed therapists circulate to deeper pages within the same week.
- 29 of 57 cards were already deployed — ~51% duplicate rate. Higher than expected given the ~47% rotation rate, because the 27 fresh came from a mix of genuinely new names and names from older cycles no longer on earlier pages.

## Strategy for #185

Pages 9-12 rotation harvest (last rotated #169-#170, ~15 cycles ago). Based on the confirmed trend, expect rotation rate of 50%+ on deeper pages. This will complete the second full systematic re-rotation of pages 1-12.

## Post-Deployment Integrity

- 0 seven-pipe entries
- First entry (#1326 Esther Vogelzang) unchanged
- Old Cycle #183 generator line removed (patch cleanup after insertion)
- Header updated to reflect Cycle #184 deployment
- 6-pipe count: 347 (post-recovery entries from #1326-#1885)
