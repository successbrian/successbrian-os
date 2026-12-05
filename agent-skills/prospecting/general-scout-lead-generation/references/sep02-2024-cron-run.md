# Sep 2 2026 20:24 Cron Run — General Scout

**Run time:** 2026-09-02 20:24–20:27 UTC

## Scripts Executed

| Script | Type | Terms/Datasets | Result |
|--------|------|----------------|--------|
| `general_scout_podcast_scrape_0821.py` | Podcast RSS | 10 terms (wine, homesteading, sustainable living, small business, real estate investing, local food, farm to table, artisan food, gourmet cooking, wellness) | 97 podcasts checked, 14 unique emails, **0 new inserts** (all dupes) |
| `general_scout_licensing_combined.py` | Licensing Boards | 22 Socrata datasets | 36,050 raw → 49 post-dedup → **28 new inserts** |
| `general_scout_str_orlando_dch_0830.py` | STR + TX CACFP | 11 TX CACFP + 1 Orlando STR | 490 fetched → **0 new inserts** (all dupes) |
| `general_scout_tx_ed_lead_gen_0830.py` | TX Education | 9 TX School Nutrition/SFSP datasets | 11,086 rows → **0 new inserts** (all dupes) |

## Summary

- **Total new leads inserted: 28** (all from `general-scout:licensing-board`)
- **Podcast RSS:** Saturated for this term cluster — same terms ran at 02:47 yielded 7 inserts; by 20:24 all 14 unique emails were already in DB
- **Licensing boards:** Still producing low-yield tail (28 inserts from 36K fetched = 0.08% insert rate)
- **STR/TX CACFP / TX Ed:** Fully drained — all contacts already harvested

## DB State After Run

| Source | Total Leads |
|--------|-------------|
| `general-scout:licensing-board` | 528,713 |
| `general-scout:podcast-rss` | 10,646 |

## Observations

1. **Term rotation timing matters** — Running the same 10 terms twice in one day (02:47 and 20:24) yielded diminishing returns. The second run found zero net-new podcast leads because the first run already captured them.

2. **Licensing board combined script is the current workhorse** — 22 productive datasets across Montgomery County, NJ, TX, DE, Austin, Chicago, Vermont, Orlando. The 28 inserts came from the long tail of these datasets.

3. **STR/TX CACFP and TX Ed sources are exhausted** — Both scripts report 0 new inserts consistently. These can be retired from the regular cron rotation.

4. **Podcast RSS canonical script (0821) still works** — The TERMS rotation to food/health niches is valid, but yield is low (5-7 inserts per 10-term run). Deep-cut niche rotation (76-100 terms) remains the higher-yield strategy when licensing board is low.

## Recommendations

- Retire `general_scout_str_orlando_dch_0830.py` and `general_scout_tx_ed_lead_gen_0830.py` from daily cron (run monthly/quarterly only for refresh)
- Focus podcast RSS on deep-cut batches (50-100 fresh terms) rather than 10-term maintenance runs
- Licensing board combined script remains the primary daily driver — monitor for further yield decay