# Cycle #157 — Page 28 First Activation

**Date:** 2026-08-07
**Deployed:** 10 (#1616-#1625)
**Total leads:** 309 → 319

## Source

Psychology Today Edina page 28 — FIRST ACTIVATION. Page 28 was completely untapped before this cycle.

## Scrape Data

- 20 above-carousel profiles with full details
- ~15 below-carousel cards (untapped)
- 11 fresh candidates discovered above carousel
- 9 above-carousel already deployed from prior pages (Martha Lind #1501, Kristi Ische #1587, Laurie Dwyer #1591, Susan E Boyer #1489, Hope Z White #1605, Nikhil Kaistha #1542, Amanda Sullivan #1479, Kiel Walters #1480, Kai Korpak #1572)
- 19 phones extracted via browser_console (Array.from querySelectorAll tel: links)

## Deployed

| # | Name | Credentials | Key Differentiator |
|---|------|-------------|-------------------|
| 1616 | Kristen Doucette | LPCC, MA, DARTT, 1E | DARTT-certified developmental trauma (2nd in pipeline) |
| 1617 | Ryanne T Mellick | LPCC, 9E | 9 ENDORSED — walk-and-talk nature therapy pioneer |
| 1618 | Todd Mehlhoff | PsyD, LP, 1E | Doctoral psychologist, practical solutions focus |
| 1619 | Taylor Maranda | LICSW | Anxiety+depression, comfort-centered practice |
| 1620 | Anna M. Morgan | LPCC, MA, CCTP | CCTP-certified trauma psychophysiology specialist |
| 1621 | Joelle Arlt | LPCC, LMHC, NCC | Dual-state EMDR, 5-modality integration, NO PHONE |
| 1622 | Nicolle Dirksen | LPC, MA, 2E | Couples+intimacy specialist, NO PHONE |
| 1623 | Abby Peterfeso | LPCC, MA, 1E | Self-acceptance+meaningful change specialist |
| 1624 | Patrick Tallon Schulte | LPC, MA | Male therapist, cognitive-behavioral pragmatist |
| 1625 | Eli Blase | LICSW | Teen+adult dual-demographic LICSW |

## Held Reserves (1)

- Trista Adele Paulson — LPCC, MA, 1E, Online Only, Not accepting new clients. Older adolescents/young adults specialist, emotional regulation + identity exploration focus.

## Notable Discoveries

- **Pagination expanded 30→32:** Page 28 navigation bar showed links to pages 1-32. Two new pages appeared since Cycle #156's page 27 scrape.
- **LMHC credential first:** Joelle Arlt (#1621) is the first therapist with LMHC (Licensed Mental Health Counselor) explicitly listed — indicating multi-state licensure (LPCC MN + LMHC other state + NCC national certification).
- **DARTT 2nd occurrence:** Kristen Doucette (#1616) is the second DARTT-certified therapist after Lisa Rauschendorfer (#1608). DARTT remains one of the rarest credentials in the pipeline.
- **9 ENDORSED:** Ryanne T Mellick (#1617) has the highest endorsement count on page 28 — walk-and-talk nature-based therapy is a unique practice model.
- **2 NO-PHONE entries:** Joelle Arlt and Nicolle Dirksen — both profile cards lack tel: links. Deployed with [NO PHONE LISTED] marker.

## Technical Notes

- Phone extraction: `browser_console` with `Array.from(document.querySelectorAll('a[href^="tel:"]')).map(a => a.textContent.trim()).join('\n')` — returned 19 phones successfully mapped to 17 therapists (2 no-phone).
- Cross-reference: batch `grep -ci` in terminal for all 15 above-carousel candidates. 9 count>0 hits verified with `grep -ni` context checks.
- Insertion: Python script at `/tmp/gb_insert_cycle157.py` — write_file + terminal execute pattern. Header replacement had minor stale-text artifact on line 5 that was corrected with follow-up `patch` calls.
- **PITFALL — header replacement in Python script:** The script attempted to replace text on both header lines 4 and 5 simultaneously, but the line 5 replacement missed (partial match + residual old text). Fixed with two subsequent `patch` calls targeting lines individually. Lesson: use `patch` for header updates rather than embedding replacements in the insertion script, or use more precise unique old_string targets.
- No 7-pipe contamination (file confirmed clean after insertion).

## Strategy for #158

1. PRIMARY: Page 28 below-carousel activation (~15 cards)
2. SECONDARY: Page 29 first activation (untapped, pagination now to 32)
3. TERTIARY: Page 27 below-carousel name cards (53 fresh from #156)
4. QUATERNARY: Held reserves rotation check (Trista Adele Paulson, page 27 held: Heather Barrett, Elise Meger)
5. TARGET: 329+ by Cycle #158
