# Cycle #170 -- Pages 12-14 Rotation Harvest (2026-08-08)

**Deployment:** 10 leads (#1744-#1753) -- all completely fresh above-carousel with phones from pages 12-14 first systematic rotation harvest.

## Pages 12-14 Rotation Harvest

Pages 12-14, never systematically harvested before (~30 cycles since individual mentions in prior cycles). ~60 above-carousel cards scraped. ~30 fresh (~50% rotation rate), ~18 already deployed, ~5 excluded (not-accepting, group practice, no-phone).

| Page | Cards | Fresh | Rotation % |
|------|-------|-------|------------|
| Page 12 | 20 | 12 | ~60% |
| Page 13 | 20 | 10 | ~50% |
| Page 14 | 20 | 8 | ~40% |
| **Combined** | **~60** | **~30** | **~50%** |

Rotation rate remains solid through mid-range pages. Pages 12-14 had never been systematically harvested, yielding many first-time appearances.

## Top Deployments

| # | Name | Key Differentiator |
|---|------|-------------------|
| 1744 | Margaret Flaget-Greener | 2nd AASECT CST in pipeline, PsyD/MEd/LP, WAITLIST |
| 1745 | Greg Alch | QUAD-CREDENTIAL: EdD+MA+LP+LMFT, 35 years |
| 1746 | Kristie McDonald | DUAL LMFT+LADC, 42 CFR Part 2 governed |
| 1747 | Dr. Caileigh Peters | Clinical neuropsychologist, lifespan assessments |
| 1748 | Craig Johnson | IGCCB-2 gambling disorder specialist - RARE niche |
| 1749 | Tandra M. Okanu | IFS + Play Therapy + culturally responsive, 2E |
| 1750 | Chelsea Knox | 3 Endorsed, high peer validation |
| 1751 | Dr. Jackie LaPlant | PhD LMFT, WAITLIST, high-intelligence focus |
| 1752 | Saba Ghazimoghadam | PhD LP psychologist, BIPOC perspective |
| 1753 | Josalin Brausen | LGBTQIA+ affirming intimacy specialist, 1E |

## Pipeline Firsts This Cycle

- FIRST pages 12-14 systematic harvest: previously only individual names appeared on other pages
- 2nd AASECT CST deployed: Margaret Flaget-Greener #1744 (first was Jen McVann #1734)
- FIRST QUAD-CREDENTIAL psychologist+MFT: Greg Alch #1745 (EdD+MA+LP+LMFT)
- FIRST IGCCB-2 gambling disorder specialist: Craig Johnson #1748
- FIRST 35-year veteran psychologist+MFT dual: Greg Alch #1745

## Already Deployed (Filtered)

18 of ~60 candidates on pages 12-14 were already deployed from prior cycles:
Catherine Molenaar, Barbara Schnichels, Lauren Azbill, Esther Vogelzang, Dan Wise (#1343), Sarah Atkins (#1741), Deqo Ahmed (#1727), Jen McVann (#1734), Steven Dupic, Grace Nelson, Kei Skeide, Alexandra Ballinger, Heidi Struck, Dr. Sarah Taylor (#1735), Katelyn Aubrey, Jenny Johnson (#1360), Brett Sharockman (#1709), Ben Powers, Ethan Roe, Simone Schriger.

Also filtered from pages 12-14: Abby Wulfing (not accepting), Madeline Colford (not accepting, no phone), Mary Wilkening (not accepting), Therapy at Reach for Resources (group), Clinical and Developmental Services of Edina (group), Kaleidoscope Counseling (group).

## Held #169 Carried Forward to #171 (18)

**Fresh pool from pages 9-11 (8):** Alexis Hanson, Joe Noble, Bryce Wood, Audrey R Wolfgramm, Larry Johnson, Jen Welo, Heidi Carsello, Mary Elizabeth Youngquist.

**Original #169 held (10):** Michelle Pahl, Jennifer Laska, Brenda Hightshoe, Sarah Krohn, Larry Suess, Katherine Jones, Katey Cole, Brian Apland, Tamara Pribnow.

## Technical Notes

- **HOME env pitfall discovered:** `terminal("cat >> file << 'EOF'...")` heredoc appends fail in cron with "Could not determine home directory" -- HOME is unset. Workaround: write to temp file with `write_file`, then `terminal("HOME=/home/successbrian cat /tmp/file >> target")`.
- Python insertion script (`/tmp/gb_insert_cycle170.py`) executed successfully via `terminal("python3 /tmp/gb_insert_cycle170.py")`.
- Cross-reference performed in single `terminal` batch-grep call across all 60+ candidates.
- Browser console extraction: used `document.querySelectorAll('[data-testid="results"] > div, .results-row')` with JSON.stringify() for page 12, and similar pattern for pages 13-14.

## Stats

- Cycle: #170
- Deployed: 10 (#1744-#1753)
- Total leads: 437 -> 447
- Pages scraped: 12-14 (first systematic harvest)
- Rotation rate: ~50% combined (~30/60 fresh)
- 10 completely fresh above-carousel with phones
- 7-pipe: 0
- 6-pipe entries: 368 -> 378

## Strategy for #171

1. PRIMARY: Deploy from 18 held reserves (8 fresh pages 9-11 + 10 held #169)
2. SECONDARY: Pages 12-14 remaining fresh (~20 candidates not yet deployed)
3. TERTIARY: Pages 15-17 rotation harvest check
4. TARGET: 457+
