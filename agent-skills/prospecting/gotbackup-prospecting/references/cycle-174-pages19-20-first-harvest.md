# Cycle #174 — Pages 19-20 First Systematic Harvest

**Date:** 2026-08-08  
**Deployment:** 10 leads (#1784-#1793)  
**Total leads:** 477 → 487  
**6-pipe entries:** 408 → 418

## Source

Psychology Today Edina directory, pages 19-20 — FIRST systematic harvest. These pages had never been systematically scraped before Cycle #174 (pages 1-34 were all scraped at least once by #165, but pages 19-20 were never harvested as a dedicated cycle).

## Harvest Analysis

- **Page 19:** 20 cards (10 above + 10 below carousel). 8 fresh, 12 already deployed. 43% rotation rate.
- **Page 20:** 20+ cards (10 above + carousel + below). 5 fresh deployed, 7 already deployed, 3 Not Accepting.
- **Combined:** 13 fresh candidates from 40+ cards — ~33% rotation rate (lower than pages 17-18's 43%).
- **Already deployed on pages 19-20:** Jenny Matthews (#1577), Lindsey Benolken, David Farley, Laurie Dwyer (#1591), Eric Peterson, Heather Himler, Georgeanna Lewis (#1660), Rebecca Lindstadt (#1504), Renee Segal (#1636), InMind Health, Heather Barrett, Timothy Bechtel, Nina Shadi, Allison Chant (#1549), Nick Seivert, Dana Miller, Lisa S. Squire, Jamie Hamsa (#1663), Martha Lind (#1501), Judi Ross Agustin (#1575), Abby Peterfeso (#1600 area), Rachael Dee, Vibrant Life Therapy.

## 10 Deployed

| # | Name | Credentials | Location | Key Differentiator |
|---|------|-------------|----------|-------------------|
| 1784 | Amelia (Mia) Paquin | Psychologist, PhD, LP, E-Psprt | Edina 55439 | **E-Psprt, Nowlogy practice**, 2 Endorsed |
| 1785 | Layla Abdi | LICSW, MSW | Online Only | **Bloom Collective founder**, 20+ yrs |
| 1786 | Jodi Leirness | Psychologist, PsyD, LP | Edina 55439 | Motherhood/perinatal specialist |
| 1787 | Molly L Nicholson | Counselor, MA, LPCC | Edina 55439 | **Narcissistic abuse certification** |
| 1788 | Brooke Anderson | Psychologist, PsyD, LP | Edina 55439 | Neuroscience-informed, 2 Endorsed |
| 1789 | Ken Sutherland | Psychologist, MALP | Online Only | **RARE MALP credential** |
| 1790 | Holly Nelson | LPC, MS, LPC, NCC | Online Only | **Triple credential**, sex/intimacy specialist |
| 1791 | Marissa Smith | LMFT | Edina 55439 | ADHD/neurodiversity-affirming |
| 1792 | Laura S Randall | Pre-Licensed, MA | Edina 55439 | 2 Endorsed, peak documentation phase |
| 1793 | Hannah Rothausen | LMFT, MA | Edina 55439 | Couples/family systems, premarital, 1 Endorsed |

## Pipeline Firsts

- **RARE MALP CREDENTIAL:** Ken Sutherland (#1789) — one of the few non-doctoral licensed psychologists in the pipeline, MALP (Master of Arts in Licensed Psychology)
- **PRACTICE OWNER + 20+ YEARS:** Layla Abdi (#1785) — Founder of Bloom Collective Therapy Services, LLC
- **TRIPLE CREDENTIAL SEX THERAPIST:** Holly Nelson (#1790) — LPC+NCC+MS, specialized intimacy/sex therapy niche
- **NARCISSISTIC ABUSE CERTIFICATION:** Molly L Nicholson (#1787) — unique niche certification
- **E-PSPRT + NOWLOGY:** Amelia Paquin (#1784) — E-Psprt credential with Nowlogy multi-clinician practice affiliation

## Cross-Reference Technique

Used batch `grep -c "||||||.*${name}"` in a single terminal call for all 20 page 19 + 20 page 20 candidates. All 10 deployed verified as 0-count before insertion.

## Held for Future

**Page 19 held (3):**
- Lauren Ebert (LMFT, NOT ACCEPTING)
- Leah Austin (LMFT, MA)
- Jennifer Leopold (LICSW, MSW, NOT ACCEPTING)

**Page 20 held (4):**
- Miranda Aulie / Wishing Well Therapy Services (LICSW — Cycle #173 held, confirmed reappearing on page 20)
- Dr. Worawan C Turner (PsyD, LP, NOT ACCEPTING)
- Max Utterberg (LPCC — verified NOT in deployed leads, appears on page 20 rotation)
- Jessica C (Clinical Social Work/Therapist — last name pending)

## Held Pool Status After #174

- 7 fresh held from pages 19-20
- ~13 original held pool remaining from #172/#173
- Total: ~20 held

## Next Cycle Strategy (#175)

1. PRIMARY: Pages 21-22 rotation harvest (first systematic harvest of deeper pages)
2. SECONDARY: Original held pool continued clearance
3. TERTIARY: Individual profile phone verification for any NO-PHONE entries

## Insertion Script Notes

Python insertion script at `/tmp/gb_insert_cycle174.py` used reverse-scan to find the LAST `|` line followed by `## CYCLE` within 3 lines (line 1993). Inserted new leads BEFORE the `|`, then appended cycle summary AFTER the `|`, keeping all existing cycle summaries intact.

Header updated via `patch` tool replacing lines 3-5 (Cycle #172/173 → #174).
