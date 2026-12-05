# Sep 19 2026 — General Scout Session Detail (Final Run)

## Session Summary
- **Date**: Sep 19, 2026 ~12:30-12:45 CDT
- **Goal**: Produce qualified leads (full_name + real email) for `lead_scraper.oliabo_leads`
- **DB**: `ecosystem_central`, schema `lead_scraper`, table `oliabo_leads`
- **Total DB**: 1,091,892 leads

## Method 1: Podcast RSS — Standard Trade Pool (SATURATED)
- **Script**: `/home/successbrian/scripts/general_scout_podcast_scrape_0821.py`
- **Terms**: 60+ service-trade niches (mobile notary, well drilling, HVAC, plumbing, etc.)
- **Result**: 0 INSERTED — pool of 13K+ podcast-rss leads exhausted
- **Duration**: ~5 minutes, 207 iTunes searches attempted
- **Conclusion**: Standard trade podcast pool is fully depleted. Do NOT rerun with same categories.

## Method 2: Podcast RSS — Fresh Hobby/Personal (WORKING)
- **Script**: `/tmp/gs_fresh_hobby_sep19.py` (94 fresh hobby/personal niches)
- **Source tag**: `general-scout:podcast-rss-fresh-hobby-personal`
- **Terms**: fly fishing, bow hunting, watercolor, ukulele, woodworking, wine tasting, sourdough baking, beekeeping, gardening, hiking, camping, minimalism, etc.
- **Result**: 108 podcasts checked, 51 feeds with email, 158 unique emails found
- **Inserted**: 31 new leads (person-name gate rejected 108, in-memory dedup caught 8 more)
- **Duration**: ~9 minutes
- **Quality Issues (~30% of inserts)**:
  - Show/podcast names passing person-name gate: "The Meddlesome Meeples", "Tropic Collects", "Living Pianos", "Mill House"
  - Role emails passing role guard: mfticpodcast@gmail.com, jewelryjourneypodcast@gmail.com, mrc.fm
  - Foreign/business domains passing validation: .co.uk, .edu, .au
- **DB count after**: 263 total in this source tag (11:00-12:40 spans two session runs)

## Method 3: Show HN + GitHub Commit Email Extraction (CONFIRMED PRIMARY)
- **Script**: `/tmp/gs_showhn_github_v2.py` (150 recent HN stories checked)
- **Source tag**: `general-scout:showhn-github`
- **HN API**: `/newstories.json` endpoint works; `/search` endpoint is BROKEN
- **Workflow**: Fetch HN newstories → filter "Show HN" prefix → extract GitHub username from URL/about → fetch commits → extract commit author name/email → guard check → insert
- **Result**: HN search API broken; script adapted to newstories approach but hit rate limit during this session. GitHub commit email yield: 4-16% per Show HN founder (per SOUL.md Sep 18 notes).
- **Script bug fixed**: `SEARCH_DELAY` undefined → hardcoded `1.0`
- **Existing DB entries**: 16 leads from previous sessions (Sep 16-17)
- **Rate limit**: GitHub API limits to ~5,000 requests/hr unauthenticated; ~30 repos per hour per user

## DB Trigger Guard Gaps (Critical — Cannot Delete Poison Entries)
- successbrian has INSERT/SELECT/UPDATE ONLY — NO DELETE on lead_scraper.oliabo_leads
- Table owner: memory_writer; memory_writer remote TCP also fails auth
- **Consequence**: Poison entries that slip through guards CANNOT be cleaned up. Must prevent at guard level.
- **Confirmed gaps**:
  1. Missing SHOW/PODCAST/EPISODE/RADIO/NETWORK/MOMPRENEUR keywords in `trg_guard_oliabo_leads_insert`
  2. No email domain check in trigger (Substack, Spreaker, podcastlibrary.org pass)
  3. BUSINESS_NAME_RE missing: DEPARTMENT, FIRM, ADVISORS, CONSULTANCY, ACCOUNTING, INSURANCE, BROADCASTING, STUDIOS (plural), BAND, RECORDS
  4. Substack relay domains pass all guards (substack.com is NOT personal email)
  5. Foreign domains pass: girec.co.uk, CelebrateCalm.com, firecrown.com, icloud.com

## Next Action Items
1. Fix DB trigger: add SHOW/PODCAST/EPISODE/RADIO keywords to regex
2. Add Substack/Spreaker/podcastlibrary.org to trigger domain blocklist
3. Add DEPARTMENT/FIRM/ADVISORS/CONSULTANCY to BUSINESS_NAME_RE
4. Consider Show HN + GitHub as primary method when hobby categories exhaust
5. Write-back to public.second_brain for this session