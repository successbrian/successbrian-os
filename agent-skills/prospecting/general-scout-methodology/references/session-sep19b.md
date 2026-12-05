# General Scout Session — Sep 19b, 2026 (14:47 CDT)

## Session Results
- **Script**: `/tmp/gs_fresh_hobby_sep19b.py` (edited from `general_scout_podcast_scrape_0821.py`)
- **63 fresh hobby/personal niches**, 151 total terms (88 duplicates removed by assertion)
- **837 podcasts checked**, 319 feeds with email, 140 unique personal emails, 182 business-name rejections
- **46 new leads INSERTED** into `lead_scraper.oliabo_leads` (source: `general-scout:podcast-rss`)
- **Runtime**: ~8 minutes (14:39-14:47 CDT)

## Post-Run Verification (15-minute window)
- Business-name trigger leaks: **0**
- Role-email prefix leaks: **0**
- Invalid email format: **0**
- Cross-join dedup violations: **0**

## Quality Issues (documented, consistent with known guard gaps)
- Substack relay emails (~2-3): `@substack.com` not in trigger BAD_EMAIL_HOST_DOMAINS
- Show/podcast names passing person-name gate (~6): "Camping Millers", "Acoustic Guitar IO", "Outrun Parkour", etc.
- Foreign domains accepted (~6): `.de` (2), `.ca` (1), `.au` (1), `.net` (1), `.org` (1)
- `successbrian` lacks DELETE privilege — cannot clean poison entries

## Licensing Board Check (same session)
- Checked 9 portals (CO, FL, CA, MA, WA, NJ, VT, PA, MD + Austin TX hub)
- All portals DNS-fail or return 404
- Socrata catalog API returns 404 (confirmed broken)
- **All known datasets already in DB** (535,021 records, 70+ datasets)
- **Conclusion**: Licensing board fully exhausted

## Key Findings
1. Fresh hobby categories still yield 5.5% insert rate (46/837) but declining from Sep 19's 34% (31/94)
2. Standard trade niches confirmed saturated across different 207 terms (0 inserts)
3. Fresh hobby pool exhausting faster each session — expect 2-3 more sessions before saturation
4. Show HN + GitHub commit extraction is confirmed next pivot target

## Script Guard Stack (used in this session)
- `_is_business_name()` — BUSINESS_NAME_RE with legal suffixes + org keywords + & + SHOW/PODCAST/etc.
- `_is_person_name()` — positive gate (2-6 tokens, no digits, no stopwords)
- `_valid_email()` — blocklist approach (no allowlist), BAD_EMAIL_HOST_DOMAINS, BAD_TLDS, ROLE_LOCAL_RE
- DB trigger `trg_guard_oliabo_leads_insert` — final guard at INSERT time
- Dedup: unique(email) + cross-join(email→different_name) via temp-table pattern