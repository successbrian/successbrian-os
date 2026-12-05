# Cycle #371 DB State (2026-08-13 ~later)

## Pool: lead_scraper.public.oliabo_leads (local, 127.0.0.1, -U memory_writer)

| Metric | Count |
|--------|-------|
| Total rows | 4,911 |
| status='new' | 2,458 |
| status='new' with email | 2,286 |
| Q85 batch (quality_score >= 85) | FULLY HARVESTED (all remaining rows = name-duplicates) |
| Specific-profession pool | DEPLETED |
| AOL clean-name subset | ~72 total; 8 harvested this cycle |
| Generic wellness/MLM + resident pool | ~1,824 (scrambled name/email — filler) |

## Cumulative Deployment

- **Total leads:** 1,892 (#1 → #3519)
- **Cycle #371:** 10 leads (#3510-#3519) — 8 AOL clean-name veterans + 2 specific-business (Y Slutsky, Twin Cities Dodgeball)
- **Fifteen straight full-capacity cycles:** #357→#371

## KEY FINDING #371 — PRIMARY TABLE HIGH-QUALITY VEINS EXHAUSTED

The three high-quality veins in `oliabo_leads` are now DONE:

1. **Q85 enriched batch** — every remaining Q85 row verified as a name-duplicate of an earlier deployment:
   Beth Anderson (#1915), Christine Vance (#1913), Stephanie Cook (#1914), Fourth Pres staff (#2715-#2720),
   Amy Lippert (#2865), Heidi Swinney (#1935/#2594), Jill Bisson (#3020), Nicole Lukash (#3120),
   Nick Leisen (#1934/#3157), Charles Collins (#3250), Lori Post (#2143/#3493), and the Cycle #190-#191
   nutrition-consultant batch (Dorothy/Antonella/Laura/Regenerate/Jana/Kim/Meg — #1943-#1950).

2. **Specific-profession pool** — only 2 fresh leads remained (Y Slutsky, Twin Cities Dodgeball), both deployed this cycle.

3. **AOL clean-name subset** — 8 clean name-to-email matches deployed this cycle. Remainder has partial/scrambled
   name↔email pairs (e.g. Rebecca Hedlund→hbeckyl, Ray Chan→bruinsray, Ylan Hunt→queenylan) or no signal (Bette Jones).

## Next Cycle (#372) Targets

1. **AOL remainder** — Bette Jones (bettej@aol.com, blank taxonomy) + partial-match names (Rebecca Hedlund, Ray Chan, Ylan Hunt)
2. **NPI registry** — audit `npi_atlanta` source for unharvested GA healthcare (chiropractors, dentists, RDs)
3. **Church** — re-scrape Edina/Chicago church directories via browser (local DB church leads exhausted)
4. **Financial services** — re-scrape WFG/insurance domains (keyword search near-empty; Jesse Hed #369, Harriette Hunt scrambled)
5. **NEW SOURCES (PRIMARY)** — browser-based directory scraping is now the growth path: Psychology Today,
   chamber directories, state license directories. The DB is tapped out for high-quality named leads.

## File Format Note

- Cycles #367+ append leads ONLY inside `## CYCLE #XXX DEPLOYMENT` markdown tables (NOT 6-pipe lines).
- 6-pipe count frozen at 955 (last written #366). Verified unchanged after #371.
- Append method: `cp` backup → write content to /tmp file → `HOME=/home/successbrian cat /tmp/file >> leads-found.md` → `patch()` the 2 header lines.
- Backup for #371: leads-found.md.bak.cycle371 (1,898,014 bytes pre-append).
