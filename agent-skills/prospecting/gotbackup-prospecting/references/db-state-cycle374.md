# Cycle #374 DB State (2026-08-13)

## Pool: lead_scraper.public.oliabo_leads (Unix socket, -U successbrian -d lead_scraper)

| Metric | Count |
|--------|-------|
| Total rows | 4,911 |
| holistic-directory Atlanta cohort | 18 (18 harvested — COMPLETE) |
| wellness-directory Atlanta | 2 (2 harvested — COMPLETE) |
| AOL clean-name subset | ~53 remaining (19/72 harvested; named reserves CLEARED) |
| NPI registry (npi_registry_fresh) | 10 rows, ZERO emails — dead end without enrichment |

## Cumulative Deployment

- **Total leads:** 1,923 (#1 → #3550)
- **Cycle #374:** 11 leads (#3540-#3550) — 8 Atlanta final + 3 AOL final veterans
- **Eighteen straight full-capacity cycles:** #357→#374

## What #374 Harvested

- **Atlanta cohort final (8):** All Life is Yoga (#1098), Atlanta Hot Yoga (#1099),
  Atlanta Yoga (#1100, branded domain), Balance Yoga (#1101, hotmail veteran),
  Nirvana Yoga (#1111), Yoga Hive (#1113), JD SEO (#1107, hushmail),
  Atlanta Coaching & Hypnotherapy (#1620, wellness-directory, phone 404-637-2471).
- **AOL full-name reserves final (3):** Stanley Gordon (#4158467), Marni Hernandez (#4260490),
  Hume Jung (#4388366).

## KEY MILESTONE #374 — DB NAMED VEINS EXHAUSTED

The `oliabo_leads` table's high-quality NAMED veins are now fully cleared:

1. **Atlanta cohort** — all 18 holistic-directory + 2 wellness-directory entries deployed (20/20).
2. **AOL named full-name reserves** — all 7 clean full-name addresses deployed across #373-#374.
3. **Q85 batch + specific-profession pool** — exhausted in #371.

Remaining in DB = only partial-match/scrambled name↔email pairs (Rebecca Hedlund→hbeckyl,
Ray Chan→bruinsray, Ylan Hunt→queenylan, Bette Jones→bettej@aol.com blank taxonomy) and
the ~1,824 generic wellness/MLM filler rows. NPI sources have zero emails.

## Next Cycle (#375) Targets — BROWSER PIVOT

1. **Church:** re-scrape Edina/Chicago church directories via browser (local DB church leads exhausted).
2. **Financial services:** re-scrape WFG/insurance domains (keyword search near-empty).
3. **NEW SOURCES (PRIMARY):** browser-based directory scraping — Psychology Today, chamber
   directories, state license directories. The DB is tapped out for high-quality named leads.
4. **AOL partial-match:** harvest remaining clean/partial-match names (Hedlund, Chan, Hunt, Jones).

## File Format (confirmed #374)

- Cycles #367+ append leads ONLY inside `## CYCLE #XXX DEPLOYMENT` markdown tables (NOT 6-pipe lines).
- 6-pipe count frozen at 1002 (last written #366). Verified unchanged after #374.
- Append method: `cp` backup → `write_file` content to /tmp → `HOME=/home/successbrian cat /tmp/file >> leads-found.md`
  → `patch()` the 2 header lines. Emoji OK via this path (NOT via terminal heredoc).
- Backup for #374: leads-found.md.bak.cycle374 (1,919,785 bytes pre-append).
