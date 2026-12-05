# Cycle #123 — Psychology Today Page 6 First Activation

**Date:** 2026-08-07
**Deployment:** 10 leads (#1277–#1286)
**Source:** Psychology Today Edina directory, page 6 (https://www.psychologytoday.com/us/therapists/mn/edina?page=6)
**Total Psychology Today deployments:** 130 (across Cycles #111–#123)

## Summary

PAGE 6 FIRST ACTIVATION. Page 6 revealed a STRUCTURAL DIFFERENCE from pages 1-5: listing cards appear in TWO groups — 11 above the carousel grid AND 8 below it — for 19 total cards. The below-carousel group is invisible until you scroll past the carousel. 6 cards were previously deployed from other pages and filtered. 10 verified fresh deployed. 3 additional fresh held as reserves (#124 Josalin Brausen, Kevin Challender, Lauren Becker — Becker has no phone listed). Page 6 ~53% deployed (10/19).

## Structural Discovery: Page 6 Has Two Listing Groups

Unlike pages 1-5 where all listing cards appear contiguously before the carousel grid, Page 6 splits its 19 listing cards:

- **Group 1 (11 cards):** Above the carousel — visible on initial page load. This is the standard position.
- **Carousel grid:** ~40 image-only cards with names but no credentials/phones/descriptions.
- **Group 2 (8 cards):** BELOW the carousel — requires scrolling past the entire carousel grid to discover. These have full listing data (names, credentials, phones, practice descriptions).

**Detection technique:** After the initial browser_snapshot(), scroll down (`browser_scroll(direction="down")`) past the carousel image grid, then take a second snapshot. The Group 2 listings appear between the carousel and the pagination bar. In the full snapshot text, Group 2 listings are at roughly lines 780-930 (after 400+ lines of carousel elements).

## Cross-Reference Filtering

Of the 19 therapist listing cards on Psychology Today page 6:
- **6** were previously deployed from other pages/cycles and filtered:
  - Siobhan Fitzgerald (#1164, Cycle #111) — deployed from page 1
  - Samantha Kaiser (#1260, Cycle #121) — deployed from page 5
  - Eric Christopher Larson (#1276, Cycle #122) — deployed from page 5
  - Paul Bebus (#1166, Cycle #111) — deployed from page 1
  - Jean Naymark (#1142/#1159, Cycles #109+#111) — deployed from DB + page 1
  - Saba Ghazimoghadam (#1225, Cycle #117) — deployed from page 3
- **3** held as Cycle #124 reserves:
  - Josalin Brausen — Pre-Licensed Professional, MA, Edina MN 55435, LGBTQIA+ & intimacy/sexuality. (651) 384-1720
  - Kevin Challender — Pre-Licensed Professional, Edina MN 55435, anxiety/ADHD/autism/LGBTQ+. (952) 299-5878
  - Lauren Becker — Marriage & Family Therapist, MS, LMFT, Online Only, breakup/relationship transition. 1 Endorsed. [NO PHONE LISTED]
- **10** verified fresh — deployed this cycle

## Deployed This Cycle

| # | Name | Credentials | Phone | Standout Factor |
|---|------|-------------|-------|-----------------|
| 1277 | Danielle Mohie | Pre-Licensed Professional, MA, MHP | (952) 260-2887 x1 | Trauma-informed collaborative |
| 1278 | Alicia Ogard | Pre-Licensed Professional, MA, MHP | (952) 395-2482 x1 | Anxiety + trauma, 1 Endorsed |
| 1279 | Marina A. Feldman | Counselor, MSEd, LPCC | (651) 237-8191 | Multi-domain: trauma, ADHD, couples |
| 1280 | Dana Gilbertson | Clinical Social Work/Therapist, MSW, LICSW | (952) 522-6296 | FULL CASELOAD — not accepting new clients |
| 1281 | Heidi Carsello | Clinical Social Work/Therapist, MSW, LICSW | (612) 662-6813 | MPS school social worker + private LICSW — dual documentation ecosystems |
| 1282 | Stefanie Rose | Marriage & Family Therapist, MA, LMFT, SEP | (952) 592-1586 | SEP-CERTIFIED somatic trauma — rare 3-year training, 2 Endorsed |
| 1283 | Emily Landsverk | Clinical Social Work/Therapist, LICSW, LCSW, APHSW-C, CGP, CAGCS | (651) 413-9597 | FIVE CREDENTIALS — palliative/hospice + grief, multi-state |
| 1284 | Charlie Kane | Licensed Professional Clinical Counselor, MS, LPCC | (952) 299-0523 | LGBTQIA+ young adult identity, 2 Endorsed |
| 1285 | Jessy Conners | Marriage & Family Therapist, MA, LMFT | (952) 206-8877 | Perinatal mental health — miscarriage/stillbirth |
| 1286 | Simone Schriger | Pre-Licensed Professional | (952) 209-0882 | Strengths-based, behavioral function analysis |

## Notable Additions

- **Emily Landsverk (#1283):** 5 credentials: LICSW, LCSW (multi-state), APHSW-C (Advanced Palliative/Hospice), CGP (Certified Grief Professional), CAGCS (Certified Advanced Grief Counseling Specialist). Her documentation spans end-of-life, bereavement, and multi-state medical-legal boundaries — among the most sensitive clinical records on the list.
- **Heidi Carsello (#1281):** Minneapolis Public Schools social worker + private practice LICSW. Manages TWO completely separate documentation ecosystems: school IEP/504 records AND HIPAA-governed therapy notes. Effectively double data vulnerability.
- **Stefanie Rose (#1282):** SEP (Somatic Experiencing Practitioner) certification — a rare 3-year post-graduate trauma training that generates unique somatic tracking and nervous-system assessment documentation.
- **Dana Gilbertson (#1280):** FULL caseload — not accepting new clients. Maximum documentation volume at all times. No room for data loss.
- **Jessy Conners (#1285):** Perinatal mental health specialist covering mood disorders, infertility, miscarriage, and stillbirth. Her records bridge mental health AND obstetric medical systems simultaneously.

## Credential Distribution

- 2 Clinical Social Workers (LICSW x2)
- 2 Marriage & Family Therapists (LMFT x2)
- 2 Pre-Licensed Professionals (MA, MHP)
- 1 LPCC
- 1 MSEd, LPCC
- 1 LMFT + SEP
- 1 LICSW+LCSW+palliative+grief (5-credential)

## Geographic Distribution

- Edina 55435: 5 (Feldman, Gilbertson, Rose, Kane, Conners)
- Edina 55439: 3 (Mohie, Ogard, Schriger)
- Online Only: 2 (Carsello, Landsverk)

## Scraping Method

Used `browser_navigate` to `https://www.psychologytoday.com/us/therapists/mn/edina?page=6`. Initial snapshot captured 11 Group 1 listings + carousel. After `browser_scroll(direction="down")` and a second snapshot, discovered 8 additional Group 2 listings below the carousel. Read full snapshot from disk (`read_file` on ~/.hermes/profiles/altair/cache/web/browser-snapshot-*.txt`) to extract all 19 listings. Batch cross-referenced all names against `leads-found.md` with single `for name in ... grep -ci` call. Inserted via write_file + terminal("python3 /tmp/script.py") targeting the last `|` separator line.

## Pool Status Post-#123

- Pages 1-5: 100% EXHAUSTED (100/100 cards)
- Page 6: ~53% deployed (10/19 — 6 duplicates + 3 reserves remaining)
- Pages 7-10: Untapped
- Bloomington/Richfield/SLP/Eden Prairie/Minneapolis directories: ~5,000+ untapped combined
- All DB tag pools: 100% EXHAUSTED
- Holistic/Reiki DB: 5 candidates held in reserve
- Cycle #122 reserves: Scott Hanneman + Hannah Bech (2)
- Cycle #123 reserves: Josalin Brausen, Kevin Challender, Lauren Becker (3)
- **Total Psychology Today deployments: 130 (#111-#123)**
