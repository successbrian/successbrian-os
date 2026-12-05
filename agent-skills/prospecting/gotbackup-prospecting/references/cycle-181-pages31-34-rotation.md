# Cycle #181 — Pages 31-34 Rotation Harvest (2026-08-08)

**Deployment:** 10 leads (#1847-#1856) — ALL fresh from Psychology Today pages 31-34 rotation harvest. First systematic rotation check of pages 31-34 since initial activation in Cycles #161-#165. Page 31 was the dominant producer with 5 fresh therapists. Pages 32-34 showed moderate rotation with pockets of fresh candidates.

## Scrape Method

All 4 pages scraped via `browser_navigate` + `browser_console` with `document.body.innerText`. Candidates parsed with Python regex from page text. Cross-reference via `write_file` Python script + `terminal("python3 /tmp/gb_crossref_cycle181.py")` — batch `grep -c "||||||.*\*\*Name\*\*"` against leads file.

## Rotation Analysis

Pages 31-34 showed ~17% overall rotation (10/59 listings checked). 

| Page | Candidates | Fresh | Rotation Rate |
|------|-----------|-------|---------------|
| Page 31 | 23 | 5 (22%) | ~22% — dominant producer |
| Page 32 | 19 | 2 (11%) | ~11% — moderate |
| Page 33 | 18 | 3 (17%) | ~17% — moderate |
| Page 34 | 11 | 1 (9%) | ~9% — lowest but 2 fresh candidates total (Hanzal deployed, Boyte held) |

**Page 34 turnover confirmation:** Page 34 was fully harvested in Cycle #165 (8 deployed, 3 email-only excluded, 0 held). In #181, the page showed 2 fresh candidates (Carolynn Hanzal + Maisa Boyte) — confirming deep pages DO refresh over 16 cycles. Hanzal deployed (#1855), Boyte held (no phone).

## Deployed (10)

| # | Name | Credentials | Phone | Location | Page |
|---|------|-------------|-------|----------|------|
| 1847 | Jocelyn Skye Byrd | LICSW | (612) 255-9498 | Serves Area | 31 |
| 1848 | Paige Rolfing | Pre-Licensed, MEd, MS | (651) 401-8638 | Serves Area | 31 |
| 1849 | Ann Miskovich | MA, LPCC | (651) 390-1667 | Online Only | 31 |
| 1850 | Jackson Therapy Collective | PsyD, LP | (612) 217-2888 | Serves Area | 31b |
| 1851 | Lisa Rauschendorfer | MSW, LICSW, DARTT | (952) 395-6297 | Serves Area | 31b |
| 1852 | Katie McCoy | MA, LPCC, LADC | (952) 800-9251 | Serves Area | 32 |
| 1853 | Karen Willette | PhD, LP | (612) 294-8207 | Serves Area | 32 |
| 1854 | Tammie Rosenbloom | MSW, LICSW | (952) 260-1005 | Serves Area | 33 |
| 1855 | Carolynn Hanzal | MSW, LICSW | (612) 482-1711 | Online Only | 34 |
| 1856 | Monica Heino | LICSW | (612) 260-7399 | Serves Area | 33b |

## False Positives Caught

The cross-reference script identified 23 "fresh" candidates but manual verification caught 2 false positives:

- **Holly A. Bailey (#1512, #1578):** Python script searched `\*\*Holly A. Bailey\*\*` but deployed entries use `**Dr. Holly A. Bailey**` — the "Dr." prefix caused a false negative. Confirmed deployed twice.
- **Judi Ross Holistic Therapy (#1575):** Deployed as "Judi Ross Agustin" — name variant mismatch.

**NEW PITFALL:** Always grep for the LAST NAME fragment when verifying: `grep -c "||||||.*Bailey"` catches all variants. The exact-name pattern `\*\*Full Name\*\*` can miss entries with title prefixes (Dr., practice names).

## Already Deployed (Filtered)

36 of 59 candidates already deployed across prior cycles: Bruce E Fischer, Sonya Wallestad, Michael P Browne, Jodi Leirness, Molly L Nicholson, Devin Bard, Victoria Nohl (#1842), Abby Peterfeso, Marcia Bennett, Marsha Molinari (#1564), Morgan Grahovec, Beth Luwandi Lofstrom (#1662), Myeida Beasley (#1556), Barbara R Hove (#1682), Hannah Rothausen, Jane Gallagher (#1558), Suzanne M Johnson, Timothy Bechtel (#1675), Martha Lind (#1501), Megan Lahti, Mitchell Olson, Laurie Dwyer (#1591), Jessi Leader (#1688), Allison Bjork (#1644), Anna Krull (#1560), Lizzy Kroll (#1596), Natasha Parekh, Renee Segal (#1636), Madelyn Steen (#1839), Katie Johnson, Rachel O'Connor (#1599), Brooke Anderson, Kirsten Lind Seal, Georgeanna Lewis (#1660), Chantelle Ebben, Holly A. Bailey (#1512/#1578), Judi Ross Agustin (#1575), Hadiya Adams (#1645), Portage Psychology.

Page 34 holdovers from #165 (all previously deployed): Joyce White (#1699), Heather Verjovsky (#1698), Jody Schreiber (#1700), Christine Melissa Warren (#1703), Oludara Awosika (#1702), Chrissy Holm Haider (#1701). Email-only holdovers: Stephanie Michaels, Jaelyn Richter, Ryan D. Hovis.

## Notable

- **FIRST pre-licensed MEd+MS dual degree:** Paige Rolfing (#1848)
- **FIRST nature therapy + CBT-i dual specialist:** Carolynn Hanzal (#1855)
- **DARTT-certified trauma LICSW:** Lisa Rauschendorfer (#1851) — 2nd DARTT in pipeline
- **DUAL LPCC+LADC addiction specialist:** Katie McCoy (#1852) — 5th dual addiction credential
- **35-year veteran PhD psychologist:** Karen Willette (#1853) — 3rd longest tenure in pipeline
- **Jackson Therapy Collective:** GROUP PRACTICE actively accepting clients (#1850)
- **Page 34 turnover confirmation:** 2 fresh candidates after 16 cycles since full-saturation harvest (#165)

## Stats

- Cycle: #181
- Deployed: 10 (#1847-#1856)
- Total leads: 540 → 550
- Pages 31-34: ~17% rotation (10/59)
- Page 31: 50% of deployments (5/10)
- 7-pipe contamination: 0
- 6-pipe entries: 454 (+10)
- Phones: 10/10 (100%)
- Held: Maisa Boyte (no phone, page 34)

## Strategy for #182

1. PRIMARY: Pages 1-8 re-rotation check (early pages may have refreshed since #166-#168)
2. SECONDARY: Competitive intel
3. TERTIARY: New profession vertical exploration
