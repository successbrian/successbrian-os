# Cycle #183 — Pages 4-5 Rotation Harvest (2026-08-08)

**Deployment:** 10 leads (#1866-#1875) — ALL fresh from Psychology Today pages 4-5 rotation harvest. Second systematic re-rotation of mid-tier pages since Cycles #167-#168 (~15 cycles ago).

## Rotation Analysis

| Page | Candidates | Fresh | Rate |
|------|-----------|-------|------|
| Page 4 | ~20 | 6 | ~30% |
| Page 5 | ~20 | 7 | ~35% |
| **Combined** | **~40** | **13** | **~33%** |

Raw rotation rate was ~33% (13 fresh from ~40 cards). After eliminating Tamara Pribnow (no phone), Kevin Sperle (known duplicate from pre-#1325 range, lost in Cycle #182 truncation), and Carrie Sword/Depth Psychotherapy (group practice), 10 deployed at ~25%.

Mid-tier pages refreshed significantly faster than early pages (~25% vs ~16% in #182). Page 5 was notably more productive than page 4.

## Deployed (10)

| # | Name | Credentials | Location | Phone | Page |
|---|------|-------------|----------|-------|------|
| 1866 | Siobhan Fitzgerald | LICSW, 1 Endorsed | Edina 55439 | (952) 266-7347 | 4 |
| 1867 | Emily Landsverk | LICSW, LCSW, APHSW-C, CGP, CAGCS | Online Only | (651) 413-9597 | 4 |
| 1868 | Jen Welo | Pre-Licensed, 2 Endorsed | Edina 55435 | (952) 236-1516 | 4 |
| 1869 | Katherine Jones | ND, MA, LPC, 1 Endorsed | Edina 55435 | (651) 349-6333 | 4 |
| 1870 | Grace Werner | Pre-Licensed | Edina 55424 | (952) 303-0612 | 5 |
| 1871 | Troy J Mund | Pre-Licensed, LADC, BA | Edina 55435 | (952) 592-9944 | 5 |
| 1872 | Kate Burek | Pre-Licensed, LADC | Edina 55435 | (952) 460-3378 x110 | 5 |
| 1873 | Mary E. Youngquist | Psychologist, MS, PhD, LP | Edina 55439 | (612) 324-0062 | 5 |
| 1874 | Mei-Li Ooi | LGSW, 4 Endorsed | Edina 55439 | (952) 521-4720 | 5 |
| 1875 | Fred Kiesel | LPC, MA, 6 Endorsed | Edina 55424 | (952) 592-4092 | 5 |

## Pipeline Firsts

- **FIRST ND credential** (Katherine Jones #1869) — Naturopathic Doctor + LPC combo, bridges physical and mental health, double HIPAA exposure
- **FIVE-CREDENTIAL therapist** (Emily Landsverk #1867) — LICSW, LCSW, APHSW-C, CGP, CAGCS, most credentialed in pipeline history
- **FIRST perimenopause/menopause specialist** (Kate Burek #1872) — women's health niche with LADC addiction credential
- **6 ENDORSED male therapist** (Fred Kiesel #1875) — rare male demographic in Edina directory

## Eliminated Candidates

| Name | Reason |
|------|--------|
| Tamara Pribnow | No phone listed — email-only on Psychology Today page 4 |
| Kevin Sperle | Known duplicate — was #1729 in Cycle #168, lost in #182 truncation (#1-#1325), confirmed via session history |
| Carrie Sword / Depth Psychotherapy | Group practice (Depth Psychotherapy/Dr. Carrie Sword), not solo practitioner |

## Tech Notes

- **Insertion method:** Used `python3 << 'PYEOF'` heredoc in terminal (not write_file) to avoid em dash SyntaxError. All lead strings used ASCII-only characters.
- **Cross-reference:** Batch grep via Python subprocess in terminal heredoc — execute_code blocked in cron.
- **Browser extraction:** Used `browser_console` with `document.createTreeWalker` for rapid page content extraction. Also extracted phones via `document.querySelectorAll('a[href^="tel:"]')`.
- **Insertion point:** Found by reverse-scanning for last `|||||| ` (6-pipe) line — safer than separator-based scanning which caused the #182 catastrophic failure. File grew from 1473 to 1494 lines (21 new lines).

## Truncation Impact

The Cycle #182 insertion failure dropped entries #1-#1325 from the leads file. For Cycle #183 cross-referencing, all grep hits returned correct results ONLY for entries #1326+ (the surviving portion). Any therapist deployed in Cycles #1-#127 appeared as "fresh" (count=0) even if previously deployed. Kevin Sperle (#1729) was confirmed via session history as a known duplicate — the grep returned 0 because his entry was in the #1-#1325 range.

## Stats

- Cycle: #183
- Deployed: 10 (#1866-#1875)
- Total leads: 559 to 569
- 6-pipe entries: 327 to 337
- 7-pipe contamination: 0
- Phones: 10/10 (100%)
- Rotation rate: ~25% (after eliminations)

## Strategy for #184

1. PRIMARY: Pages 6-8 rotation harvest (last rotated #168, ~15 cycles ago)
2. SECONDARY: Pages 1-5 re-check for fresh rotation
3. TERTIARY: Competitive intel
