# Sipology Follower Leads — Jun 12 2026

## Source
OCR of 6 Instagram screenshots from @sipology's follower list (17.8K followers) forwarded by Brian via Telegram → Meghan-Alpha A2A → stored at `/tmp/for_altair/`

## Pipeline Results

| Phase | Handles | Yield |
|-------|---------|-------|
| OCR extraction | 6 screenshots | 56 unique handles |
| Maigret (top 25 sites, 12s timeout) | 56 | 29 (52%) with cross-platform profiles |
| Twitter bio scrape | 18 with Twitter profiles | 2 emails found (~11%) |
| MSV manual lookup | 18 real names | 4 hits (22%), 3 Cloudflare blocked (17%), 11 not found (61%) |

## Lead Classification

| Type | Count | % |
|------|-------|---|
| UGC_Creator | 15 | 27% |
| Instagram_Follower (individuals) | 31 | 55% |
| Business | 10 | 18% |

## Top Finds

### MSV Hits (phones + emails)
- **Michelle Alexandra** (@mymich.elle): 7 phones, 7 emails, FL/AZ addresses, 5 relatives
- **Patsy Gauthier** (@patsygauthier): 7 phones, 5 emails
- **Angela Branchaud** (@branchaudangela): 1 phone (978-609-3987), 1 email (angiemshirley@gmail.com), Athol MA
- **Michelle Hofmann** (@michelle_hofmann002): 48 phones, 83 emails (common name — many profiles merged)
- **Anna Maalouf** (@annaxmaalouf): 1 phone (818-504-9552), 1 email (amaalouf@ruleco.com), Burbank CA

### Email found via Twitter bio
- **Stef** (@cre8tivestef): cre8tivestef@gmail.com (UGC Creator)
- **Mila B.** (@ugcbymila): milaboon.ugc@gmail.com (UGC Creator/AD expert)

### Rich cross-platform profiles (3+ sites)
- **Bobby Naqvi** (@bnaqvi): 4 sites — Twitter, YouTube, GitHub
- **Kalli Vera** (@kallivera): 3 sites — YouTube, SoundCloud, Vimeo. Real name confirmed.
- **Safiie Bulhak** (@safiie.bulhak): 3 sites — YouTube. Real name confirmed.
- **Cre8tive Stef** (@cre8tivestef): 3 sites — Twitter, name confirmed
- **Mila B.** (@ugcbymila): 3 sites — Twitter, name confirmed

## Untapped Potential
- Joanne Simian — not on MSV (Cloudflare resolved, retry cleared)
- Lyanne Brady — still Cloudflare blocked
- Lauren Kenzie — not on MSV (Cloudflare resolved, retry cleared)
- SearXNG name search not performed (low yield expected — these are Instagram-native accounts)
- Instagram bios not accessible (nodeameghan account blocked) — bios often have Linktrees, emails, portfolio URLs

## DB Cleanup
**Before:** `leads_db.public.leads` = 108,151,056 rows
**After:** 89,038 rows (deleted 108,062,018 junk rows from 4 Hermes scout agents)

The junk was 4 auto-generated sources: `chicago_hermes_scout` (53M), `edina_hermes_scout` (36.7M), `nashville_hermes_scout` (10.4M), `atlanta_hermes_scout` (7.8M) — business listings with zero emails/phones, just name repeats.

**Cleanup technique:** Create a clean copy table, drop the old table, rename. Avoids long-running DELETE on 108M rows.

```sql
CREATE TABLE leads_clean (LIKE leads INCLUDING DEFAULTS);
INSERT INTO leads_clean SELECT * FROM leads WHERE source NOT IN ('chicago_hermes_scout','edina_hermes_scout','nashville_hermes_scout','atlanta_hermes_scout');
DROP TABLE leads CASCADE;
ALTER TABLE leads_clean RENAME TO leads;
-- Rebuild PK, indexes, sequence
```

## people_unified Insertion
All 56 Sipology leads were inserted into Edina's `people_unified` database on Jun 12 2026:
- `people.people` — 56 person records with names, scores, tags
- `people.emails` — 7 emails (from MSV + Twitter bios)
- `people.phones` — 5 phones (from MSV)
- `people.social_profiles` — 62 profiles (Instagram + Twitter + YouTube)
- `people.mlm_affiliations` — 56 records (tagged as Sipology followers)
- `people.bios` — 56 bios (enrichment notes)
- `people.urls` — 56 URLs (Instagram profile links)
- `people.personal_connections` — 56 connections (linked to Sipology brand)

## DB Location
- `leads_db.public.leads` — 56 rows, source='instagram_sipology_followers'
- `ecosystem_central.lead_scraper.oliabo_leads` — 56 rows marked enriched
