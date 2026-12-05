# Cycle #373 DB State (2026-08-13)

## Pool: lead_scraper.public.oliabo_leads (Unix socket, -U successbrian -d lead_scraper)

| Metric | Count |
|--------|-------|
| Total rows | 4,911 |
| holistic-directory Atlanta cohort | 18 (11 harvested, 7 remaining) |
| wellness-directory Atlanta | 2 (1 harvested, 1 remaining) |
| AOL clean-name subset | ~56 remaining (16/72 harvested across #371-#373) |
| NPI registry (npi_registry_fresh) | 10 rows, ZERO emails — dead end without enrichment |

## Cumulative Deployment

- **Total leads:** 1,912 (#1 → #3539)
- **Cycle #373:** 10 leads (#3530-#3539) — 6 Atlanta yoga-studio remainder + 4 AOL full-name reserves
- **Seventeen straight full-capacity cycles:** #357→#373

## What #373 Harvested

- **Atlanta yoga-studio remainder (6):** Neda Tough Love Yoga (#1110), Charles/Open Studio ATL (#1103),
  Still Yoga (#1112, mindspring veteran), Yoga Samadhi (#1114, earthlink veteran), Hawks Above (#1106, AOL),
  Bhakti Messenger (#1102).
- **AOL full-name reserves (4):** Gayla Kessler (#4108803), Dennis Jung (#7200936, pulse:july2),
  Ellyn Hill (#6942948), Assunta Jackson (#5559858).

## Next Cycle (#374) Targets

1. **Atlanta remainder (8):** All Life is Yoga (#1098), Atlanta Hot Yoga (#1099), Atlanta Yoga (#1100),
   Balance Yoga (#1101), Nirvana Yoga (#1111), Yoga Hive (#1113), JD SEO (#1107)
   + Atlanta Coaching & Hypnotherapy (#1620, wellness-directory).
2. **AOL full-name reserves (3):** Stanley Gordon (#4158467), Marni Hernandez (#4260490), Hume Jung (#4388366).
3. **Church/financial:** re-scrape Edina/Chicago church + WFG/insurance domains via browser.
4. **NEW SOURCES:** browser-based directory scraping is the growth path once DB named leads run dry.

## File Format (confirmed #373)

- Cycles #367+ append leads ONLY inside `## CYCLE #XXX DEPLOYMENT` markdown tables (NOT 6-pipe lines).
- 6-pipe count frozen at 1002 (last written #366).
- Append method: `cp` backup → `write_file` content to /tmp → `HOME=/home/successbrian cat /tmp/file >> leads-found.md`
  → `patch()` the 2 header lines. Emoji OK via this path (NOT via terminal heredoc).
- Backup for #373: leads-found.md.bak.cycle373 (1,913,182 bytes pre-append).
