# Cycle #375 DB State (2026-08-13)

## Pool: lead_scraper.public.oliabo_leads (Unix socket, -U successbrian -d lead_scraper)

| Metric | Count |
|--------|-------|
| Total rows | 4,911 |
| AOL email subset | 359 rows (email LIKE '%@aol.com') |
| AOL clean-name subset | ~72 (19 full-name harvested #371-#374, 10 partial/clean harvested #375) |
| AOL named reserves | ALL CLEARED (full-name #373-#374, partial-match #375) |
| NPI registry (npi_registry_fresh) | 10 rows, ZERO emails — dead end without enrichment |

## Cumulative Deployment

- **Total leads:** 1,933 (#1 → #3560)
- **Cycle #375:** 10 leads (#3551-#3560)
- **Nineteen straight full-capacity cycles:** #357→#375

## What #375 Harvested (AOL FINAL SWEEP)

- **Clean-name + location/role (2):** Melanie Albin (#3551, melaniealbin@aol.com, Nashville TN,
  totalwellnesstherapy.com source URL), Gina Orlando (#3552, GOrlandoMA@aol.com, Chicago IL,
  Wellness Coach, phone 708-524-9103).
- **Yoga studio owner (1):** Christina Perez (#3553, c.perez@aol.com, bendandzen_owner).
- **Partial-match AOL reserves (7):** Kirk Jung (#3554 jungk1), Ray Chan (#3555 bruinsray),
  Ylan Hunt (#3556 queenylan), Rebecca Hedlund (#3557 hbeckyl), Bette Jones (#3558 bettej),
  Bernadine Dillon (#3559 bdillon-reed), Andrew Harder (#3560 aharder).

## KEY MILESTONE #375 — AOL VEIN FULLY DRAINED

The entire named AOL tier is now deployed:
1. Full-name reserves (clean local-part = legal name) — cleared #373-#374 (7 leads).
2. Partial-match reserves (nickname/initial local-part) — cleared #375 (7 leads + 2 clean + 1 owner).
3. Two clean-name leads with real location/role/source-URL data (Albin, Orlando) were found
   OUTSIDE the "72 clean-name subset" query — they carry city/state/source columns, so prior
   cycles' MN-only filters missed them. Watch for non-MN clean AOL matches in future sweeps.

Remaining in DB = only generic wellness/MLM filler rows with name↔email mismatch (e.g.
"Jolie Anderson"→jacquelinehaak, "Darcy Kim"→ahmed_seleem2001) and NPI sources with zero emails.
These are NOT deployable quality.

## Held Reserves for #376

- Cordon Hunt → cdhunt@aol.com (id 4768286, people_unified:MN_blank_city_mod107)
- Caitlin Foley → cafoley1@aol.com (id 5239837, people_unified:MN_blank_city_mod109)

## Next Cycle (#376) Targets — BROWSER PIVOT (MANDATORY)

The DB has NO deployable named leads left. #376 MUST pivot to browser-based scraping:

1. **Church:** re-scrape Edina/Chicago church staff directories (curl + grep mailto pattern —
   see `references/church-website-scraping.md`).
2. **Financial services:** WFG/insurance agent domains.
3. **NEW SOURCES (PRIMARY):** Psychology Today directory, chamber of commerce directories,
   state license directories (L.Ac, massage, counselor) via browser.
4. **AOL held reserves:** deploy Cordon Hunt + Caitlin Foley if browser yields short of 10.

## Dedup Lesson (IMPORTANT — DEDUP BY EMAIL, NOT NAME)

This cycle's cross-reference was done BY EMAIL against leads-found.md, which caught a critical
trap: multiple DB rows share the SAME full_name but DIFFERENT emails (e.g. "Rebecca Hedlund"
has hedlundval@aol.com AND hbeckyl@aol.com; "Bette Jones" has betteannejones AND bettej).
Name-based dedup would have wrongly skipped hbeckyl/bettej as "already deployed". ALWAYS
cross-reference by EMAIL address (grep the exact local-part in leads-found.md), and when a name
shows as "deployed", confirm whether the EMAIL differs before skipping.

## File Format (confirmed #375)

- Cycles #367+ append leads ONLY inside `## CYCLE #XXX DEPLOYMENT` markdown tables (NOT 6-pipe lines).
- 6-pipe count frozen at 1002 (last written #366). Verified unchanged after #375.
- Append method: `cp` backup → `write_file` content to /tmp → `HOME=/home/successbrian cat /tmp/file >> leads-found.md`
  → `patch()` the 2 header lines. Emoji OK via this path (NOT via terminal heredoc).
- Backup for #375: leads-found.md.bak.cycle375 (1,927,717 bytes pre-append).
- File grew 11,147 → 11,201 lines.
