# Cycle #370 DB State (2026-08-13 ~01:30)

## Pool: lead_scraper.public.oliabo_leads (local, 127.0.0.1, -U memory_writer)

| Metric | Count |
|--------|-------|
| Total rows | 4,911 |
| status='new' | 2,458 |
| status='new' with email | 2,286 |
| quality_score >= 85 (rows) | 115 |
| quality_score >= 85 (unique emails) | ~52 |
| Distinct statuses | new(2458), processed(2383), deployed(51), invited(13), interested(2), confirmed(2), filtered_role_email(2) |

## Cumulative Deployment

- **Total leads:** 1,882 (#1 → #3509)
- **Cycle #370:** 10 leads (#3500-#3509) — Q85 wellness batch (8 named Edina pros) + Mobile OM Yoga + Bhakti Wellness Center
- **Fourteen straight full-capacity cycles:** #357→#370

## Schema (oliabo_leads)

Columns: id, npi_number, first_name, last_name, full_name, address_*, phone, email,
taxonomy_description, taxonomy_code, city (default 'atlanta'), source (default 'npi_registry'),
created_at, location_city, location_state, source_url, notes, status, quality_score, metadata.

- **email** is the contact column (NOT primary_email — that's people_unified.people.people).
- **notes** encodes profession only for the Q85 enriched batch (~115 rows); 2,171 rows have empty notes.

## Taxonomy distribution (new + email)

- (null): 1,028 — bulk, empty notes, scrambled name/email hygiene
- Wellness/MLM prospect: 260
- Health/Wellness: 211, MN wellness prospect: 200, MN Wellness: 141
- Resident: 135, Wellness Prospect: 102, Wellness Pro: 83, Wellness prospect: 38, Wellness Interest: 23
- Specific professions (Nutrition Consultant, Registered Dietitian, Pastor, Chiropractor, etc.): ~40 total, mostly DEPLOYED

## Key Findings #370

1. **Q85 batch mostly harvested.** ~52 unique Q85 emails; ~15 were fresh (non-deployed). 8 deployed this cycle. The rest are name-duplicates of earlier deployments under different emails (Beth Anderson #1915, Christine Vance #1913, Stephanie Cook #1914, Katie Jepsen, Lenora Lemke #1799/#2780, Lori Post #2143/#3493, Hallie Mann #1810, Fourth Pres staff x10).
2. **Bulk "Wellness/MLM prospect" + "Resident" pool (~1,824) is LOW quality** — empty notes, and full_name/email pairs are frequently scrambled (e.g. "Gipson Hall" → phyllishall4964@att.net; "Zinnia Miller" → millerjosh930@yahoo.com). Only 72 leads have clean name↔email matches on personal/legacy domains, and none carry a profession signal. Treat as filler only.
3. **AOL pool = 345 total, but bulk is the scrambled pool.** Real AOL value is the ~72 clean-name subset.
4. **Financial services near-depleted** — only Jesse Hed (deployed #369) + Harriette Hunt (dixieoutlawfarm@aol.com, wellness/MLM tax).
5. **Specific-profession leads remaining (fresh):** Mobile OM Wellness (deployed #3508), Bhakti (deployed #3509), Y Slutsky (yslutsky@gmail.com), Beth Giles-Nia (deployed #3507), Twin Cities Dodgeball organizer, Sun Bright Wellness (admin@sunbrightwellness.com — DEPLOYED), SDG Care (hello@sdg.care — DEPLOYED), jenna@cooklearnlive.com.

## Next Cycle (#371) Targets

1. Finish Q85 remainder (~5 named: verify Beth Anderson/Christine Vance/Stephanie Cook are TRUE dups, not new people)
2. Deploy remaining branded businesses: Y Slutsky, Twin Cities Dodgeball organizer
3. AOL clean-name subset (72 leads) — mine by clean name↔email match, no profession tag
4. Financial services: re-scrape WFG/insurance domains
5. Church: re-scrape Edina/Chicago directories (local DB church leads exhausted)
6. NPI registry: audit npi_atlanta for unharvested GA healthcare

## File Format Note

- Cycles #367+ append leads ONLY inside `## CYCLE #XXX DEPLOYMENT` markdown tables (NOT 6-pipe `||||||` master-list lines). The 6-pipe count is frozen at 955 (last written #366).
- Pre-existing 7-pipe lines: 30 (since before #370). Not fixed by recent cycles; cosmetic.
- Append method: `cp` backup → write content to /tmp file → `HOME=/home/successbrian cat /tmp/file >> leads-found.md` → `patch()` the 2 header lines.
