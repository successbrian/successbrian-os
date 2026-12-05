# People Unified Database — Edina's CRM

**Database:** `people_unified` (same Postgres instance, 127.0.0.1:5432)
**Schema:** `people`
**Size:** ~883 MB
**Rows:** 1,772,053 person records (as of Jun 12, 2026)
**Status:** ✅ Fully loaded with enrichment data from Edina's migration

## Schema Overview

### Core Table: `people.people`

| Column | Type | Notes |
|--------|------|-------|
| id | SERIAL PK | |
| first_name | text | |
| last_name | text | |
| source | text | Origin (e.g. unified_agents, instagram_sipology_followers) |
| sources | text[] | Multiple source tracking |
| city | text | |
| state | text | |
| country | text | Default 'US' |
| primary_email | text | Canonical email |
| whatsapp | text | |
| lead_score | smallint | 0-99, constrained |
| msv_date/result | timestamptz/text | Enrichment tracking — nullable |
| maigret_date/result | timestamptz/text | Enrichment tracking — nullable |
| searxng_date/result | timestamptz/text | Enrichment tracking — nullable |
| tags | text[] | GIN-indexed |
| mlm_companies | text[] | GIN-indexed |
| interests | text[] | |
| occupation | text | |
| birthdate | date | |
| deceased | boolean | |
| extra_data | jsonb | GIN-indexed with jsonb_path_ops |
| status | text | suspect → prospect → customer → downline/upline/vendor/other |

### Current Data Volumes

| Table | Rows | Size | Notes |
|-------|------|------|-------|
| `people.people` | **1,772,053** | 883 MB | Core person records |
| `people.phones` | **2,970,787** | 359 MB | Phone numbers |
| `people.emails` | **1,474,687** | 306 MB | Email addresses |
| `people.addresses` | **1,295,909** | 228 MB | Physical addresses |
| `people.personal_connections` | **357,496** | 41 MB | Person-to-person links |
| `people.tasks` | **185,070** | 140 MB | Work items |
| `people.pipelines` | 6,576 | — | Pipeline stages |
| `people.social_profiles` | 62 | — | Social media links (Sipology batch) |
| `people.mlm_affiliations` | 56 | — | MLM tags (Sipology batch) |
| `people.email_tracking` | 161 | — | Email engagement |
| `people.bios` | 56 | — | Bio text (Sipology batch) |
| `people.urls` | 56 | — | URLs (Sipology batch) |

Also present: `people.people_fec_deduped` (21 MB) — deduplicated FEC records.

### Tasks Table: `people.tasks`

| Column | Type | Default | Notes |
|--------|------|---------|-------|
| id | SERIAL PK | | |
| person_id | FK → people.people | NOT NULL | Who this task is for |
| task_type | text | NOT NULL | e.g. msv_lookup, maigret_deep, holehe_check |
| event_date | text | | Optional date context |
| due_date | timestamptz | | When it's due |
| status | text | 'pending' | pending / in_progress / completed / cancelled |
| priority | smallint | 5 | 1-10, higher = more urgent |
| assigned_to | text | | Who handles this |
| notes | text | | What exactly to do |
| created_at | timestamptz | now() | |
| completed_at | timestamptz | | When done |

**Task creation — use direct INSERT, NOT PL/pgSQL DO block (avoids subquery duplication bugs):**

```sql
INSERT INTO people.tasks (person_id, task_type, priority, assigned_to, notes)
VALUES (123, 'msv_lookup', 8, 'altair', 'Run MSV lookup on John Doe');
```

**Priority guidelines:**
- 8: MSV lookup (highest value — finds phones/emails)
- 7: Holehe (needs email first)
- 6: Maigret deep retry (cross-platform, --top-sites 100)
- 5: SearXNG name search (find LinkedIn/portfolio/blog)
- 4: Instagram bio scrape (requires IG access)

**Task types used:**
- `msv_lookup` — menstoppingviolence.org name search
- `maigret_deep` — maigret with more sites
- `holehe_check` — email verification across 120+ services
- `searxng_name_search` — web search for LinkedIn, portfolio, blog
- `instagram_bio_scrape` — fetch bio/external URL from Instagram

### Data Sources (current)

| Source | Rows | Type |
|--------|------|------|
| unified_agents | ~800K | Licensed professionals (CA DRE, FL DBPR, NY Socrata, AZ ADRE, CO DORA, NV Red) |
| nashville_tennessean | 20K | Nashville business searches |
| frazer_cms_funeral_* | ~31K | Funeral home obituary names |
| instagram_sipology_followers | 56 | Our enrichment test batch |
| SearXNG-web | varied | Web search results |

## Working Example: Sipology Instagram Followers Import

On June 12, 2026, 56 Sipology Instagram followers were imported as a working example of the full pipeline. All 56 person records are in `people.people` with source='instagram_sipology_followers', properly cross-referenced to child tables.

### Insert Pattern

```sql
-- 1. Insert person, capture the returning ID
INSERT INTO people.people (first_name, last_name, source, primary_email, lead_score, tags, status)
VALUES ('Jane', 'Doe', 'instagram_sipology_followers', 'jane@example.com', 20,
  '{sipology_follower,ugc_creator}'::text[],
  CASE WHEN score >= 20 THEN 'prospect' WHEN score >= 10 THEN 'suspect' ELSE 'suspect' END);

-- 2. Insert child records using known person_id
INSERT INTO people.emails (person_id, email, email_type, source) VALUES (pid, 'jane@example.com', 'primary', 'instagram_sipology_followers');
INSERT INTO people.phones (person_id, phone, phone_type) VALUES (pid, '555-0100', 'mobile');
INSERT INTO people.social_profiles (person_id, platform, profile_url, handle) VALUES (pid, 'instagram', 'https://www.instagram.com/jane_doe/', 'jane_doe');
INSERT INTO people.mlm_affiliations (person_id, company, role, source) VALUES (pid, 'Sipology', 'social_follower', 'instagram_sipology_followers');
INSERT INTO people.bios (person_id, bio_text, source) VALUES (pid, 'Full enrichment notes here', 'instagram_sipology_followers');
INSERT INTO people.urls (person_id, url, url_type, source) VALUES (pid, 'https://www.instagram.com/jane_doe/', 'social', 'instagram_sipology_followers');
INSERT INTO people.personal_connections (person_id, connected_name, source, notes) VALUES (pid, 'Sipology', 'instagram_sipology_followers', 'Follows @sipology on Instagram');
```

### Enrichment Results from 56 Leads

- 7 leads with confirmed emails (MSV + Twitter bios)
- 5 leads with phone numbers
- 15 UGC Creators tagged
- 62 social profiles across 3 platforms (Instagram, Twitter, YouTube)
- 138 tasks created across 5 categories

## Child Table Reference

All child tables use `person_id` as FK to `people.people(id)` with ON DELETE CASCADE.

| Table | FK Column | Purpose |
|-------|-----------|---------|
| `people.emails` | person_id | Normalized email addresses |
| `people.phones` | person_id | Phone numbers |
| `people.addresses` | person_id | Physical addresses |
| `people.bios` | person_id | Bio/description text |
| `people.social_profiles` | person_id | Social media accounts |
| `people.social_connections` | person_id | Social graph edges |
| `people.mlm_affiliations` | person_id | MLM company history |
| `people.personal_connections` | person_id + connected_person_id | Person-to-person relationships |
| `people.conversations` | person_id | Conversation history |
| `people.email_tracking` | person_id | Email engagement logs |
| `people.pipelines` | person_id | Pipeline stage tracking |
| `people.tasks` | person_id | Per-person work items |
| `people.urls` | person_id | Websites and links |

## Useful Queries

```bash
# Count by source
sudo -u postgres psql -d people_unified -c "
SELECT source, count(*) FROM people.people 
GROUP BY source ORDER BY count(*) DESC LIMIT 10;"

# Enrichment status
sudo -u postgres psql -d people_unified -c "
SELECT count(*) FILTER (WHERE msv_result IS NOT NULL) as msv_done,
       count(*) FILTER (WHERE maigret_result IS NOT NULL) as maigret_done,
       count(*) FILTER (WHERE searxng_result IS NOT NULL) as searxng_done,
       count(*) FILTER (WHERE primary_email != '') as with_email
FROM people.people;"

# Pending tasks by type
sudo -u postgres psql -d people_unified -c "
SELECT task_type, status, count(*) FROM people.tasks t
JOIN people.people p ON t.person_id = p.id
WHERE p.source = 'instagram_sipology_followers'
GROUP BY task_type, status ORDER BY task_type;"

# People with specific tags
SELECT first_name, last_name, tags FROM people.people 
WHERE tags && '{ugc_creator}'::text[] LIMIT 10;
```

## Relationship to Other Databases

- `ecosystem_central.lead_scraper.oliabo_leads` — 1.3M raw leads, pipeline table
- `leads_db.public.leads` — 89K enriched leads (after Jun 12 purge of 108M scout junk)
- `leads_db.public.leads_enriched` — 342K enriched records
- `people_unified.people.people` — 1.77M unified person records (CRM layer)

Ideal flow: scout → oliabo_leads → enrichment pipeline → people_unified (deduplicated CRM)
