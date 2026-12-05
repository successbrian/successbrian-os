# Cycle #159 — Page 29 First Activation

**Date:** 2026-08-07
**Deployed:** 10 (#1636-#1645)
**Total leads:** 329 → 339

## Source

Psychology Today Edina page 29 — FIRST ACTIVATION. Completely untapped page. 20 above-carousel full listings + 9 below-carousel full listings + ~51 name-card carousel images.

## Scrape Data

- 20 above-carousel full listing cards (with credentials, descriptions, phones)
- 9 below-carousel full listings
- ~51 name-card carousel images (no text details extractable)
- 3 already deployed from prior pages (Tamar M. Marmor #1633, Morgan Grahovec #1514, Dr. Stacey Solakian #1613)
- 2 cross-page from earlier cycles (Jessica Schiller #1569, Jamie Larson Jones #1491)
- 17 fresh candidates total
- 8 fresh deployed + 2 held-reserve graduates + 3 held for future

## Deployed

| # | Name | Credentials | Key Differentiator |
|---|------|-------------|-------------------|
| 1636 | Renee Segal | MA, LMFT, 9E | 9 ENDORSED (page 29 record), Waitlist |
| 1637 | Jessica C | Clinical Social Work/Therapist | Attachment wounds + helping professionals |
| 1638 | Kelly J. Miklas | MA, LPCC | Branded practice (KJ Psychotherapy & Intensives) |
| 1639 | Daniel A. Christensen | PsyD, LP, 1E | Developmental trauma + family of origin |
| 1640 | Michal Sarah Rischall | PhD, LP | Child/adolescent neuropsych testing |
| 1641 | Susie Cadena Wold | MA, Pre-Licensed, 2E | HELD GRADUATE — 9 cycles since #151 |
| 1642 | Julia Clowney | MSW, LICSW, 1E | Branded LLC + mind/body approach |
| 1643 | Allison Bjork | MSW, LICSW | HELD GRADUATE — 6 cycles since #153 + Waitlist |
| 1644 | Allison MacDonald | LPC, LIAC, 1E | Dual license LPC+LIAC, 8+ years |
| 1645 | Dr. Hadiya Adams | PhD, Pre-Licensed | PhD pre-licensed, multi-setting |

## Held Reserves (4)

- Michelle Lembeck — MS, Verified, Serves Area, NO PHONE
- Abby Swandal — MA, LMFT, 1E, Not accepting new clients
- Dr. Worawan C Turner — PsyD, LP, 1E, Not accepting new clients
- Trista Adele Paulson — LPCC, MA, 1E, Online Only, Not accepting (held since #157)

## Notable Discoveries

- **PAGE 29 FIRST ACTIVATION** — 17 fresh candidates from 29 cards
- **TWO HELD-RESERVE GRADUATES in one cycle** — Susie Cadena Wold (9 cycles!) and Allison Bjork (6 cycles). First multi-graduate deployment.
- **9 ENDORSED (#1636):** Renee Segal ties pipeline record with Ryanne T Mellick (#1617)
- **DUAL LICENSE LPC+LIAC (#1644):** Allison MacDonald — substance use + general mental health crossover
- **PHD PRE-LICENSED (#1645):** Dr. Hadiya Adams — multi-setting hospital/school/agency experience
- **BRANDED PRACTICES:** Kelly J. Miklas (KJ Psychotherapy & Intensives) and Julia Clowney (LICSW, LLC)
- **PAGINATION EXPANDED:** 32 → 33 pages confirmed
- **100% PHONE EXTRACTION** — all 10 deployed have phones
- **Zero cross-page duplicates** in deployment

## Technical Notes

- Cross-reference: batch grep all 17 candidates; 7 non-zero counts verified via context grep
- 3 already-deployed filtered: Tamar M. Marmor #1633, Morgan Grahovec #1514, Dr. Stacey Solakian #1613
- 2 cross-page from prior cycles: Jessica Schiller #1569, Jamie Larson Jones #1491
- 2 summary-only mentions confirmed fresh: Allison MacDonald, Hadiya Adams (both in Cycle #157 fresh-candidate list, line 1115)
- 2 held-reserve graduates: Susie Cadena Wold (held since #151, count=5 but all held-list mentions), Allison Bjork (held since #153, count=4 but all held-list mentions)
- Insertion: Python script at /tmp/gb_insert_cycle159.py — write_file + terminal execute
- Zero 7-pipe contamination confirmed
- Header updated via Python script (not patch)
- Backup: leads-found.md.bak.cycle159 created

## Strategy for #160

1. PRIMARY: Page 29 held deployment + rotation check (Michelle Lembeck, Abby Swandal, Dr. Worawan C Turner + rotation fresh candidates)
2. SECONDARY: Page 30 first activation (completely untapped)
3. TERTIARY: Page 27 below-carousel name cards (53 from #156, untapped)
4. TARGET: 349+ by Cycle #160
