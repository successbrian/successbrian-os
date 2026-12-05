# Cycle #171 — Pages 15-16 Dual-Page Harvest

**Date:** 2026-08-08
**Deployment:** 10 leads (#1754-#1763)
**Source:** Psychology Today Edina pages 15-16 (both above and below-carousel)
**Rotation rate:** ~40% (~12/30 cards fresh)

## Strategy

Pages 15-16 had never been systematically harvested before #171. Both pages were scraped via browser_navigate, extracting above-carousel full listing cards (10 each page) and below-carousel listings.

## Deployed (10)

| # | Name | Credentials | Phone | ZIP | Hook |
|---|------|------------|-------|-----|------|
| 1754 | Gretchen Snyder | MSPC, LPC, NCC, SLT | (480) 780-3429 | 55424 | FIRST TRIPLE LPC+SLT+ASL interpreter in pipeline |
| 1755 | Dr. Patricia Lindsey | PhD, LPCC, LSC, 1E | (952) 260-5665 | 55439 | TRIPLE PhD+counselor+school counselor, 16yr |
| 1756 | Brenda Hightshoe | LPCC | (763) 373-5853 | 55435 | HELD RESERVE GRADUATE (since #168), 15yr anxiety specialist |
| 1757 | Megan Shane | LICSW, CCTS-I, CCTS-P, CAGCS, 2E | (612) 445-2978 | 55436 | TRIPLE trauma certification, EMDR+NICU |
| 1758 | Holly Moser | MS, LPC, 1E | (952) 592-5388 | 55439 | LGBTQIA+ youth affirming, trans/nonbinary |
| 1759 | Melanie Johnson | MEd, LPCC, 1E | (952) 230-0479 x21 | 55439 | 15yr trauma-informed, teens+adults+families |
| 1760 | Dr. Trinh Tran | PsyD, LP | (952) 303-0780 | 55439 | 10+yr culturally responsive psychologist |
| 1761 | Cali Fielder | MSW, LICSW, 2E | (952) 260-1497 | 55439 | Sandwich gen + young adult transition |
| 1762 | Matthew Atkins | LP, 3E | (612) 444-1006 | 55435 | Counseling psychologist, high endorsement |
| 1763 | John M Lampert | MA, LMFT, 1E | (612) 562-6918 | 55435 | WAITLIST, rare male LMFT, couples |

## Page 15 Details

**Above-carousel (10 cards):**
- Patti Brown — DEPLOYED (existing)
- Marguerite Ohrtman — DEPLOYED #1357
- Dr. Patricia Lindsey — DEPLOYED #1755
- Melanie Johnson — DEPLOYED #1759
- Holly Moser — DEPLOYED #1758
- Brenda Hightshoe — HELD RESERVE → DEPLOYED #1756
- Anna Weiland — NOT accepting new clients
- John M Lampert — WAITLIST → DEPLOYED #1763
- Dr. Trinh Tran — DEPLOYED #1760
- Cali Fielder — DEPLOYED #1761

**Below-carousel:** Troy J Mund (#1738 deployed), carousel-only cards, Matthew Atkins (#1762), Lauren Gavin (deployed existing), Dayspring Goforth (held), Janice Maidman (held)

## Page 16 Details

**Above-carousel (10 cards):**
- Mimi M Chough — Online Only (held)
- Marina A. Feldman — held
- Erin C Peterson — DEPLOYED #1358
- Stacy Ellman — NOT accepting
- Margaret McCormick — DEPLOYED #1356
- Siobhan Fitzgerald — DEPLOYED existing
- Madeline Colford — NOT accepting
- Sarah Barrett — held
- Dr. Meg Boyer — NO PHONE (held)
- Reece Forrester — WAITLIST (held)

**Below-carousel:** Megan Shane (#1757), Michelle Pahl (HELD RESERVE, Online Only), Jessica Dahlman (held), Carolyn Berger (deployed existing), Pam Sutton (held), Kelle Kasner (deployed existing), Jess Holly (held), Gretchen Snyder (#1754), Stacia Hanson/Lilium Center (held, group practice), Anna Shouse (Online Only, held)

## Already Deployed Encountered (cross-page)

Marguerite Ohrtman #1357, Erin C Peterson #1358, Margaret McCormick #1356, Brett Sharockman #1709, Sonja Benson #1742, Troy J Mund #1738, Patti Brown, Siobhan Fitzgerald, Carolyn Berger, Kelle Kasner

## Held for #172 (~25)

**Fresh from pages 15-16 (9):** Michelle Pahl, Dayspring Goforth, Janice Maidman, Sarah Barrett, Jess Holly, Reece Forrester, Jessica Dahlman, Pam Sutton, Anna Shouse
**Original held pool (16):** Alexis Hanson, Joe Noble, Bryce Wood, Audrey R Wolfgramm, Larry Johnson, Jen Welo, Heidi Carsello, Mary Elizabeth Youngquist, Jennifer Laska, Sarah Krohn, Larry Suess, Katherine Jones, Katey Cole, Brian Apland, Tamara Pribnow, Michelle Pahl (now page 16 confirmed)

## Notable Pipeline Firsts

- FIRST TRIPLE LPC+SLT+ASL interpreter (Gretchen Snyder #1754)
- FIRST TRIPLE PhD+LPCC+LSC credential (Patricia Lindsey #1755)
- FIRST TRIPLE trauma certification CCTS-I+CCTS-P+CAGCS (Megan Shane #1757)
- HELD RESERVE GRADUATE: Brenda Hightshoe (3 cycles, since #168)
- SECOND held reserve spotted: Michelle Pahl on page 16 (Online Only — held for #172)

## Pitfall: Python Insertion Script Forgot to Append Cycle Summary

The first insertion script defined `cycle_summary` as a list but only inserted `new_leads` into the file — the `cycle_summary` variable was never written. This required a second script to append. **Always verify the cycle summary is at the end of the file after insertion.** Pattern: after the `lines.writelines()` call, either append the summary or include it in the insertion logic. The leads file went from 2332 to 2332 lines (same count) because the summary was missing — only after the fix script did it go to 2379 lines.

## Strategy for #172

1. Pages 15-16 remaining fresh + held deployment (~9 candidates)
2. Pages 17-18 rotation harvest (never systematically harvested)
3. Original held pool deployment (16 remaining from #170)
4. Target: 467+
